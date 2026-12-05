#!/usr/bin/env python3
"""Problem-level statistics for the GD&T benchmark (v2). No API calls; numpy only.

Reads the raw per-run logs (not the summary CSVs, which a partial rerun overwrites) of:
  Experiment B: results/full_study_v2 (image: direct, agentic) and results/full_study_v2_text (direct_text)
  Hard suite:   results/frontier_suite_v2 (direct_vector, direct_raster, agentic_raster) and
                results/frontier_suite_v2_text (direct_text)

Unit of analysis = the problem. Passes repeat the same problems, so they are not independent samples:
  accuracy  mean over problems of the share of passes solved; 95% CI = Wilson interval with n = problems
  reliable  problems solved in every pass (all 3); 95% CI = Wilson interval with n = problems
  paired    same problems under two conditions (or two models): mean per-problem difference in accuracy,
            95% CI from a bootstrap over problems (10,000 resamples, fixed seed), and a two-sided exact
            sign test over the problems whose accuracy differs
  reading   share of image-input errors that disappear when the drawing is given as text:
            (text accuracy - image accuracy) / (1 - image accuracy), direct mode, same problems

A logistic mixed model (model x condition, random problem effect) is not fitted: several models score 100%
in some cells, which makes the maximum-likelihood coefficients unbounded (complete separation).

Usage: python3 -I prototype/analyze_stats.py   ->   prototype/results/stats/stats_report.md (+ CSVs)
"""
from __future__ import annotations

import csv
import json
import math
import re
from collections import defaultdict
from pathlib import Path

import numpy as np

PROTO = Path(__file__).resolve().parent
RES = PROTO / "results"
OUT = RES / "stats"
SEED, N_BOOT, Z = 20261204, 10_000, 1.96

MODELS = ["gpt-6.2-sol", "gpt-6.2-astra", "gemini-4-neon", "gemini-4-hydrogen", "claude-opus-5-5", "claude-sonnet-5-5",
          "gemini-3.1-pro-preview", "gemini-3.5-flash", "gemma-4-31b-it", "gpt-5.4"]
# newer vs earlier model from the same provider (generational trend), compared on the same problems
GENERATION_PAIRS = [("gpt-6.2-sol", "gpt-5.4"), ("gpt-6.2-astra", "gpt-5.4"),
                    ("gemini-4-neon", "gemini-3.1-pro-preview"), ("gemini-4-hydrogen", "gemini-3.1-pro-preview"),
                    ("gemini-4-neon", "gemini-3.5-flash"), ("gemini-4-hydrogen", "gemini-3.5-flash")]

EXPERIMENTS = {
    "B": {"title": "Experiment B: 12 synthetic problems + NIST production drawings",
          "image": RES / "full_study_v2" / "logs", "text": RES / "full_study_v2_text" / "logs",
          "conditions": ["direct", "agentic", "direct_text"], "baseline": "direct",
          "comparisons": [("agentic", "direct"), ("direct_text", "direct")],
          "gt": lambda pid: (PROTO / "full_suite" / pid / "ground_truth.json")},
    "H": {"title": "Hard suite: 5 multi-part assemblies",
          "image": RES / "frontier_suite_v2" / "logs", "text": RES / "frontier_suite_v2_text" / "logs",
          "conditions": ["direct_vector", "direct_raster", "agentic_raster", "direct_text"], "baseline": "direct_raster",
          "comparisons": [("direct_vector", "direct_raster"), ("agentic_raster", "direct_raster"), ("direct_text", "direct_raster")],
          "gt": lambda pid: (PROTO / "hard_suite" / pid / "ground_truth.json")},
    "V": {"title": "Problem variants: 130 problems from the original designs (generate_variants.py)",
          "image": RES / "full_study_v2_variants" / "logs", "text": RES / "full_study_v2_variants_text" / "logs",
          "conditions": ["direct", "agentic", "direct_text"], "baseline": "direct",
          "comparisons": [("agentic", "direct"), ("direct_text", "direct")],
          "gt": lambda pid: (PROTO / "variant_suite" / pid / "ground_truth.json")},
}


# ------------------------------------------------------------------------------------------- loading
def load(exp: str) -> dict:
    """runs[(model, condition)][problem] = list of run dicts (one per pass), API-error runs excluded."""
    runs: dict = defaultdict(lambda: defaultdict(list))
    cfg = EXPERIMENTS[exp]
    for kind in ("image", "text"):
        if not cfg[kind].exists():
            continue
        for f in sorted(cfg[kind].glob("*.json")):
            r = json.loads(f.read_text(encoding="utf-8"))["record"]
            if r.get("failure_type") == "api_error":
                continue
            cond = r.get("methodology") or r["mode"]
            if kind == "text" and not cond.endswith("_text"):
                cond = f"{cond}_text"
            m = re.search(r"_p(\d+)\.json$", f.name)
            runs[(r["model"], cond)][r["problem_id"]].append({
                "pass": int(m.group(1)) if m else 1,
                "ok": r.get("exact_pass") in (True, "True"),
                "valid_pred": r.get("is_valid_pred"),
                "pred": (r.get("pred_min"), r.get("pred_max")),
            })
    return runs


# ------------------------------------------------------------------------------------------- statistics
def wilson(p: float, n: int) -> tuple:
    if n == 0:
        return (float("nan"), float("nan"))
    d = 1 + Z * Z / n
    c = (p + Z * Z / (2 * n)) / d
    h = Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def sign_test(n_pos: int, n_neg: int) -> float:
    n, k = n_pos + n_neg, min(n_pos, n_neg)
    if n == 0:
        return 1.0
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n)


def cell_stats(cell: dict, passes: int = 3) -> dict:
    rates = {pid: sum(x["ok"] for x in v) / len(v) for pid, v in cell.items()}
    n = len(rates)
    acc = sum(rates.values()) / n if n else float("nan")
    full = [pid for pid, v in cell.items() if len(v) >= passes]
    rel = sum(all(x["ok"] for x in cell[pid]) for pid in full)
    return {"n_problems": n, "n_runs": sum(len(v) for v in cell.values()), "accuracy": acc, "acc_ci": wilson(acc, n),
            "reliable": rel, "n_full": len(full), "rel_ci": wilson(rel / len(full), len(full)) if full else (float("nan"),) * 2,
            "rates": rates}


def paired(a: dict, b: dict, rng: np.random.Generator) -> dict | None:
    common = sorted(set(a) & set(b))
    if not common:
        return None
    d = np.array([a[p] - b[p] for p in common])
    boot = d[rng.integers(0, len(d), size=(N_BOOT, len(d)))].mean(axis=1)
    n_pos, n_neg = int((d > 0).sum()), int((d < 0).sum())
    return {"n": len(common), "diff": float(d.mean()), "ci": (float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))),
            "better": n_pos, "worse": n_neg, "tied": len(common) - n_pos - n_neg, "p": sign_test(n_pos, n_neg)}


# ------------------------------------------------------------------------------------------- sensitivity
def alt_key(gt: dict) -> tuple | None:
    """Alternative answer if the size-absorbed perpendicularity were added on top of the size tolerance."""
    perp = None
    if "spec" in gt:
        perp = gt["spec"]["wall_perp"]
    for c in gt.get("contributors_wc", []):
        m = re.search(r"perpendicularity \((\d+\.\d+) \| F\), absorbed", c["link"])
        if m:
            perp = float(m.group(1))
    if perp is None:
        return None
    wc = gt["worst_case"]
    return (round(wc["min_gap"] - perp, 4), round(wc["max_gap"] + perp, 4))


def ok_alt(run: dict, alt: tuple | None, tol: float = 0.005) -> bool:
    if run["ok"]:
        return True
    lo, hi = run["pred"]
    if alt is None or lo in (None, "") or hi in (None, ""):
        return False
    return abs(float(lo) - alt[0]) <= tol and abs(float(hi) - alt[1]) <= tol


# ------------------------------------------------------------------------------------------- report
def pct(x: float) -> str:
    return "–" if x != x else f"{100 * x:.0f}%"


def ci(t: tuple) -> str:
    return "–" if t[0] != t[0] else f"{100 * t[0]:.0f}–{100 * t[1]:.0f}%"


def signed(x: float) -> str:
    return f"{100 * x:+.0f}"


def stress_test_section(rng: np.random.Generator, pair_rows: list) -> list:
    """Image-quality stress test: the 12 synthetic drawings, clean (Experiment B, direct) vs scan vs poor copy."""
    logs = RES / "full_study_v2_degraded" / "logs"
    if not logs.exists():
        return ["## Image-quality stress test", "", "No runs yet.", ""]
    runs: dict = defaultdict(lambda: defaultdict(list))
    for f in sorted(logs.glob("*.json")):
        r = json.loads(f.read_text(encoding="utf-8"))["record"]
        if r.get("failure_type") == "api_error":
            continue
        base, level = r["problem_id"].split("--")
        runs[(r["model"], level)][base].append({"ok": r.get("exact_pass") in (True, "True")})
    clean = load("B")
    models = [m for m in MODELS if any((m, lv) in runs for lv in ("scan", "poor"))]
    L = ["## Image-quality stress test (12 synthetic drawings, direct mode)", "",
         "Clean = Experiment B's 2x render. Scan = ~150 dpi, grayscale, blur, noise, 0.8-1.5 deg skew, JPEG 60. Poor copy = "
         "~100 dpi, more blur and noise, speckle, 2-3 deg skew, uneven exposure, JPEG 35 (degrade_drawings.py). Same prompts "
         "and answer keys; differences are paired by problem.", "",
         "| Model | Clean | Scan | Poor copy | Scan vs clean (pts, 95% CI, p) | Poor vs clean (pts, 95% CI, p) |",
         "| :--- | :---: | :---: | :---: | :---: | :---: |"]
    for m in models:
        c = {p: v for p, v in clean.get((m, "direct"), {}).items() if not p.startswith("NIST")}
        cells, diffs = [], []
        for cell in (c, runs.get((m, "scan"), {}), runs.get((m, "poor"), {})):
            s = cell_stats(cell) if cell else None
            cells.append("–" if not s else f"**{pct(s['accuracy'])}** ({ci(s['acc_ci'])})<br>reliable {s['reliable']}/{s['n_full']}")
        for lv in ("scan", "poor"):
            if runs.get((m, lv)) and c:
                r = paired(cell_stats(runs[(m, lv)])["rates"], cell_stats(c)["rates"], rng)
                diffs.append(f"{signed(r['diff'])} ({signed(r['ci'][0])} to {signed(r['ci'][1])}), p={r['p']:.3f}")
                pair_rows.append({"experiment": "D", "kind": "image_quality", "a": f"{m}:{lv}", "b": f"{m}:clean",
                                  **{k: r[k] for k in ("n", "diff", "better", "worse", "tied", "p")}, "ci_lo": r["ci"][0], "ci_hi": r["ci"][1]})
            else:
                diffs.append("–")
        L.append(f"| `{m}` | " + " | ".join(cells + diffs) + " |")
    return L + [""]


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)
    L = ["# Problem-Level Statistics (benchmark v2)", "",
         "Unit of analysis is the **problem**: the passes repeat the same problems, so they are not independent "
         "samples. Accuracy = mean over problems of the share of passes solved; its 95% CI is a Wilson interval with "
         "n = number of problems. Reliable = problems solved in all 3 passes (Wilson CI, n = problems). Paired "
         "differences are in percentage points with a 95% bootstrap CI over problems (10,000 resamples) and a two-sided "
         "exact sign test over problems whose accuracy differs. API-side errors are excluded; a model that gave no "
         "usable answer is scored wrong.", ""]
    cell_rows, pair_rows = [], []
    for exp, cfg in EXPERIMENTS.items():
        runs = load(exp)
        if not runs:
            L += [f"## {cfg['title']}", "", "No runs yet.", ""]
            continue
        stats = {k: cell_stats(v) for k, v in runs.items()}
        conds = [c for c in cfg["conditions"] if any((m, c) in stats for m in MODELS)]
        L += [f"## {cfg['title']}", "", "### Accuracy and reliability", "",
              "| Model | " + " | ".join(conds) + " |", "| :--- |" + " :---: |" * len(conds)]
        for m in MODELS:
            cells = []
            for c in conds:
                s = stats.get((m, c))
                if not s:
                    cells.append("–")
                    continue
                note = "" if s["n_runs"] == 3 * s["n_problems"] else f" ({s['n_runs']} runs)"
                cells.append(f"**{pct(s['accuracy'])}** ({ci(s['acc_ci'])})<br>reliable {s['reliable']}/{s['n_full']}{note}")
                cell_rows.append({"experiment": exp, "model": m, "condition": c, "problems": s["n_problems"], "runs": s["n_runs"],
                                  "accuracy": round(s["accuracy"], 4), "acc_ci_lo": round(s["acc_ci"][0], 4), "acc_ci_hi": round(s["acc_ci"][1], 4),
                                  "reliable": s["reliable"], "problems_all_passes": s["n_full"],
                                  "rel_ci_lo": round(s["rel_ci"][0], 4), "rel_ci_hi": round(s["rel_ci"][1], 4)})
            L.append(f"| `{m}` | " + " | ".join(cells) + " |")
        L.append("")

        L += ["### Paired comparisons (same model, same problems)", "",
              "| Model | Comparison | Difference (pts) | 95% CI | Better / worse / tied | Sign test p |", "| :--- | :--- | :---: | :---: | :---: | :---: |"]
        for m in MODELS:
            for a, b in cfg["comparisons"]:
                if (m, a) in stats and (m, b) in stats:
                    r = paired(stats[(m, a)]["rates"], stats[(m, b)]["rates"], rng)
                    L.append(f"| `{m}` | {a} vs {b} | {signed(r['diff'])} | {signed(r['ci'][0])} to {signed(r['ci'][1])} | "
                             f"{r['better']} / {r['worse']} / {r['tied']} | {r['p']:.3f} |")
                    pair_rows.append({"experiment": exp, "kind": "condition", "a": f"{m}:{a}", "b": f"{m}:{b}", **{k: r[k] for k in ("n", "diff", "better", "worse", "tied", "p")},
                                      "ci_lo": r["ci"][0], "ci_hi": r["ci"][1]})
        L.append("")

        base = cfg["baseline"]
        L += [f"### Generational trend ({base}, same problems)", "",
              "| Newer vs earlier | Difference (pts) | 95% CI | Better / worse / tied | Sign test p |", "| :--- | :---: | :---: | :---: | :---: |"]
        for new, old in GENERATION_PAIRS:
            if (new, base) in stats and (old, base) in stats:
                r = paired(stats[(new, base)]["rates"], stats[(old, base)]["rates"], rng)
                L.append(f"| `{new}` vs `{old}` | {signed(r['diff'])} | {signed(r['ci'][0])} to {signed(r['ci'][1])} | "
                         f"{r['better']} / {r['worse']} / {r['tied']} | {r['p']:.3f} |")
                pair_rows.append({"experiment": exp, "kind": "generation", "a": f"{new}:{base}", "b": f"{old}:{base}", **{k: r[k] for k in ("n", "diff", "better", "worse", "tied", "p")},
                                  "ci_lo": r["ci"][0], "ci_hi": r["ci"][1]})
        L.append("")

        if any((m, "direct_text") in stats for m in MODELS):
            L += [f"### Reading vs reasoning ({base} image vs direct_text, same problems)", "",
                  "Errors explained by reading = share of image-input errors that disappear when the drawing is given as text. "
                  "The remaining errors are reasoning errors (they persist with a perfect reading).", "",
                  "| Model | Image accuracy | Text accuracy | Errors explained by reading | Problems fixed / broken by text |",
                  "| :--- | :---: | :---: | :---: | :---: |"]
            for m in MODELS:
                if (m, base) in stats and (m, "direct_text") in stats:
                    img, txt = stats[(m, base)]["rates"], stats[(m, "direct_text")]["rates"]
                    common = sorted(set(img) & set(txt))
                    ai, at = sum(img[p] for p in common) / len(common), sum(txt[p] for p in common) / len(common)
                    expl = "– (no image errors)" if ai >= 1 else pct((at - ai) / (1 - ai))
                    fixed, broken = sum(txt[p] > img[p] for p in common), sum(txt[p] < img[p] for p in common)
                    L.append(f"| `{m}` | {pct(ai)} | {pct(at)} | {expl} | {fixed} / {broken} |")
            L.append("")

        # sensitivity: accept the alternative key where a perpendicularity is absorbed by the size limits
        alts = {pid: alt_key(json.loads(cfg["gt"](pid).read_text(encoding="utf-8"))) for (_, _), cell in runs.items() for pid in cell
                if cfg["gt"](pid).exists()}
        alt_pids = sorted(p for p, a in alts.items() if a)
        if alt_pids:
            L += ["### Sensitivity: perpendicularity added on top of the size limits", "",
                  f"Problems with an absorbed perpendicularity: {', '.join(alt_pids)}. The answer key bounds the face by the "
                  "size limits; the alternative reading adds the perpendicularity tolerance to both limits. Accuracy over all "
                  "problems, main key → either key accepted:", "",
                  "| Model | " + " | ".join(conds) + " |", "| :--- |" + " :---: |" * len(conds)]
            for m in MODELS:
                cells = []
                for c in conds:
                    cell = runs.get((m, c))
                    if not cell:
                        cells.append("–")
                        continue
                    main_acc = stats[(m, c)]["accuracy"]
                    alt_acc = sum(sum(ok_alt(x, alts.get(p)) for x in v) / len(v) for p, v in cell.items()) / len(cell)
                    cells.append(f"{pct(main_acc)} → {pct(alt_acc)}")
                L.append(f"| `{m}` | " + " | ".join(cells) + " |")
            L.append("")

        # item analysis: which problems separate the models (variants: grouped by design, with consistency)
        pids = sorted({p for m in MODELS if (m, base) in stats for p in stats[(m, base)]["rates"]})
        if exp == "V":
            designs = sorted({p.rsplit("-", 1)[0] for p in pids})
            L += [f"### Accuracy by design ({base}; mean over that design's variants, and the share of its variants solved in every pass)", "",
                  "| Design | " + " | ".join(f"`{m}`" for m in MODELS) + " |", "| :--- |" + " :---: |" * len(MODELS)]
            for d in designs:
                cells = []
                for m in MODELS:
                    cell = runs.get((m, base), {})
                    vs = [v for p, v in cell.items() if p.rsplit("-", 1)[0] == d]
                    cells.append("–" if not vs else f"{pct(sum(sum(x['ok'] for x in v) / len(v) for v in vs) / len(vs))} "
                                                    f"({sum(all(x['ok'] for x in v) for v in vs)}/{len(vs)} reliable)")
                L.append(f"| {d} | " + " | ".join(cells) + " |")
        else:
            L += [f"### Item difficulty ({base}; share of passes solved per model)", "",
                  "| Problem | " + " | ".join(f"`{m}`" for m in MODELS) + " | Mean |", "| :--- |" + " :---: |" * (len(MODELS) + 1)]
            for p in pids:
                vals = [stats[(m, base)]["rates"].get(p) if (m, base) in stats else None for m in MODELS]
                got = [v for v in vals if v is not None]
                L.append(f"| {p} | " + " | ".join("–" if v is None else f"{round(3 * v)}/3" for v in vals) + f" | {pct(sum(got) / len(got))} |")
        L.append("")

    L += stress_test_section(rng, pair_rows)
    (OUT / "stats_report.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    for name, rows in (("model_condition_stats.csv", cell_rows), ("paired_tests.csv", pair_rows)):
        if rows:
            with (OUT / name).open("w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=list(rows[0]))
                w.writeheader()
                w.writerows(rows)
    print(f"Wrote {OUT / 'stats_report.md'} ({len(cell_rows)} model-condition cells, {len(pair_rows)} paired tests)")


if __name__ == "__main__":
    main()
