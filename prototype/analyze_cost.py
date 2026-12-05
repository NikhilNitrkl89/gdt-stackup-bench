#!/usr/bin/env python3
"""Cost of solving GD&T problems: tokens, dollars and cost per correct answer. No API calls.

Inputs
  results/full_study_v2_cost, results/frontier_suite_v2_cost  cost study: 20 problems (12 synthetic + 8 NIST) and the
      5 hard-suite assemblies, direct and agentic, 1 pass, main-study settings, every call's token usage logged
  results/full_study_v2, results/frontier_suite_v2  main study (3 passes): accuracy on the same problems and settings
  results/*_opus_high  Claude Opus at effort "high" (fairness check), token usage logged
  results/cost/prices.json  published per-token prices (standard tier) and the date they were read

Cost of a run = input tokens x input price + output tokens x output price. Output tokens include hidden
reasoning/thinking on every provider; an agentic run is the sum of its three calls; a retried attempt that got a
response is included. Cost per correct answer = mean cost per run / main-study accuracy (3 passes) on the same
problems, so it is not driven by the cost study's single pass.

Usage: python3 -I prototype/analyze_cost.py  ->  results/cost/cost_report.md, results/cost/cost_runs.csv
"""
from __future__ import annotations

import csv
import json
import statistics
from collections import defaultdict
from pathlib import Path

PROTO = Path(__file__).resolve().parent
RES = PROTO / "results"
OUT = RES / "cost"
MODELS = ["gpt-6.2-sol", "gpt-6.2-astra", "gemini-4-neon", "gemini-4-hydrogen", "claude-opus-5-5"]
MODE = {"direct": "direct", "agentic": "agentic", "direct_raster": "direct", "agentic_raster": "agentic"}
HARD = "Hard suite (multi-part assemblies)"


def records(log_dir: Path):
    for f in sorted(log_dir.glob("*.json")) if log_dir.exists() else []:
        r = json.loads(f.read_text(encoding="utf-8"))["record"]
        if r.get("failure_type") == "api_error":
            continue
        r["_mode"] = MODE.get(r.get("methodology") or r["mode"])  # None for vector input, which the cost study did not run
        if r["_mode"] is None:
            continue
        r["_category"] = r.get("category") or HARD
        r["_ok"] = r.get("exact_pass") in (True, "True")
        yield r


def run_cost(r: dict, prices: dict) -> float | None:
    u, p = r.get("usage"), prices.get(r["model"])
    if not u or not p:
        return None
    return (u["input_tokens"] * p["input"] + u["output_tokens"] * p["output"]) / 1e6


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    meta = json.loads((OUT / "prices.json").read_text(encoding="utf-8"))
    prices = meta["models"]
    cost_runs = [r for d in ("full_study_v2_cost", "frontier_suite_v2_cost") for r in records(RES / d / "logs")]
    main_runs = [r for d in ("full_study_v2", "frontier_suite_v2") for r in records(RES / d / "logs")
                 if (r.get("methodology") or r["mode"]) in ("direct", "agentic", "direct_raster", "agentic_raster")]
    for r in cost_runs:
        r["_cost"] = run_cost(r, prices)

    def acc(model, mode, category=None):
        rs = [r for r in main_runs if r["model"] == model and r["_mode"] == mode and (category is None or r["_category"] == category)]
        return (sum(r["_ok"] for r in rs) / len(rs), len(rs)) if rs else (None, 0)

    groups = defaultdict(list)
    for r in cost_runs:
        if r["_cost"] is not None:
            groups[(r["model"], r["_mode"])].append(r)

    L = ["# Cost of Solving GD&T Problems", "",
         f"Prices: published standard-tier USD per 1M tokens, read {meta['retrieved']} (`results/cost/prices.json`). "
         "Output tokens include hidden reasoning. Tokens and cost: cost study (25 problems: 12 synthetic, 8 NIST, 5 hard "
         "assemblies; 1 pass; main-study settings). Accuracy: main study (3 passes) on the same problems and settings. "
         "Cost per correct answer = mean cost per run / accuracy.", "",
         "## 1. Overall (all 25 problems)", "",
         "| Model | Mode | Runs | Accuracy (main study) | Input tok | Output tok (reasoning) | $ / run | $ / correct answer | Median latency | $ per 1,000 drawings |",
         "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |"]
    summary = {}
    for m in MODELS:
        for mode in ("direct", "agentic"):
            rs = groups.get((m, mode), [])
            if not rs:
                continue
            a, _ = acc(m, mode)
            c = statistics.mean(r["_cost"] for r in rs)
            ti = statistics.mean(r["usage"]["input_tokens"] for r in rs)
            to = statistics.mean(r["usage"]["output_tokens"] for r in rs)
            rz = [r["usage"].get("reasoning_tokens") or 0 for r in rs]
            lat = statistics.median(r.get("elapsed_s") or 0 for r in rs)
            summary[(m, mode)] = (a, c)
            per_correct = f"${c / a:.3f}" if a else "–"
            reas = f" ({statistics.mean(rz):,.0f})" if any(rz) else ""
            L.append(f"| `{m}` | {mode} | {len(rs)} | {100 * a:.0f}% | {ti:,.0f} | {to:,.0f}{reas} | ${c:.3f} | **{per_correct}** | {lat:.0f} s | ${1000 * c:,.0f} |")
    L.append("")

    # cheapest per correct answer, and models no other model beats on both accuracy and cost
    pts = [(m, mode, a, c) for (m, mode), (a, c) in summary.items() if a]
    best = min(pts, key=lambda x: x[3] / x[2]) if pts else None
    frontier = [p for p in pts if not any(q[2] >= p[2] and q[3] <= p[3] and (q[2] > p[2] or q[3] < p[3]) for q in pts)]
    if best:
        L += ["## 2. Best value", "",
              f"- **Lowest cost per correct answer:** `{best[0]}` {best[1]} at ${best[3] / best[2]:.3f} ({100 * best[2]:.0f}% accuracy, ${best[3]:.3f} per run).",
              "- **Not beaten on both accuracy and cost by any other configuration (Pareto front):** "
              + ", ".join(f"`{m}` {mode} ({100 * a:.0f}%, ${c:.3f}/run)" for m, mode, a, c in sorted(frontier, key=lambda x: x[3])), ""]

    # by problem type (direct mode), and the agentic premium
    cats = sorted({r["_category"] for r in cost_runs}, key=lambda c: (c == HARD, c.startswith("NIST"), c))
    L += ["## 3. Cost per run by problem type (direct mode; accuracy from the main study in brackets)", "",
          "| Problem type | " + " | ".join(f"`{m}`" for m in MODELS) + " |", "| :--- |" + " :---: |" * len(MODELS)]
    for cat in cats:
        cells = []
        for m in MODELS:
            rs = [r for r in groups.get((m, "direct"), []) if r["_category"] == cat]
            a, _ = acc(m, "direct", cat)
            cells.append("–" if not rs else f"${statistics.mean(r['_cost'] for r in rs):.3f} ({'–' if a is None else f'{100 * a:.0f}%'})")
        L.append(f"| {cat} | " + " | ".join(cells) + " |")
    L += ["", "## 4. What the agentic pipeline costs", "", "| Model | Direct $/run | Agentic $/run | Cost ratio | Accuracy direct → agentic |",
          "| :--- | :---: | :---: | :---: | :---: |"]
    for m in MODELS:
        if (m, "direct") in summary and (m, "agentic") in summary:
            (ad, cd), (aa, ca) = summary[(m, "direct")], summary[(m, "agentic")]
            L.append(f"| `{m}` | ${cd:.3f} | ${ca:.3f} | {ca / cd:.1f}x | {100 * ad:.0f}% → {100 * aa:.0f}% |")
    L.append("")

    # effort check: Claude Opus at "high" vs the cost study's default ("medium") on the same cells
    hi = [r for d in ("frontier_suite_v2_opus_high", "full_study_v2_variants_opus_high") for r in records(RES / d / "logs")]
    if hi:
        for r in hi:
            r["_cost"] = run_cost(r, prices)
        hard_hi = [r for r in hi if r["_category"] == HARD]
        hard_def = [r for r in groups.get(("claude-opus-5-5", "direct"), []) if r["_category"] == HARD]
        L += ["## 5. Effort: Claude Opus 5.5 at default (medium) vs high, hard suite, direct, image input", "",
              "| Effort | Accuracy | $ / run |", "| :--- | :---: | :---: |"]
        a_def, _ = acc("claude-opus-5-5", "direct", HARD)
        if hard_def and a_def is not None:
            L.append(f"| medium (default; accuracy from the main study, 3 passes) | {100 * a_def:.0f}% | ${statistics.mean(r['_cost'] for r in hard_def):.3f} |")
        if hard_hi:
            L.append(f"| high (3 passes) | {100 * sum(r['_ok'] for r in hard_hi) / len(hard_hi):.0f}% | ${statistics.mean(r['_cost'] for r in hard_hi):.3f} |")
        L.append("")

    (OUT / "cost_report.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    with (OUT / "cost_runs.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["problem_id", "category", "model", "mode", "exact_pass", "input_tokens", "output_tokens", "reasoning_tokens", "calls", "cost_usd", "elapsed_s"])
        for r in cost_runs:
            u = r.get("usage") or {}
            w.writerow([r["problem_id"], r["_category"], r["model"], r["_mode"], r["_ok"], u.get("input_tokens"), u.get("output_tokens"),
                        u.get("reasoning_tokens"), u.get("calls"), None if r["_cost"] is None else round(r["_cost"], 5), r.get("elapsed_s")])
    print(f"Wrote {OUT / 'cost_report.md'} ({len(cost_runs)} cost-study runs)")


if __name__ == "__main__":
    main()
