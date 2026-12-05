#!/usr/bin/env python3
"""
Experiment A runner (benchmark v2): the 5-problem hard GD&T suite (GDT-HARD-001..005).

Methodologies:
  1. direct_vector  : single call on *_vector.svg (same drawing content as the raster, as SVG text)
  2. direct_raster  : single call on *_raster.png
  3. agentic_raster : 3-stage pipeline (extract -> model-written Python solver -> audit) on *_raster.png

Protocol (same as run_full_study.py):
  - no trap names in any prompt; --checklist gives the same neutral checklist to all methodologies
  - agentic Stage 3 sees the drawing and the Stage 1 extraction
  - --passes N asks every question N times; pass 1 logs keep their original names, pass k>1 adds "_p<k>"
  - no usable answer (unparseable output, or no response within the time limit) is scored WRONG;
    only API-side errors are excluded, reported, and rerun on the next invocation
  - elapsed_s is the successful attempt only

Usage:
  python3 prototype/run_suite_benchmark.py --dry-run
  python3 prototype/run_suite_benchmark.py --passes 3
"""

from __future__ import annotations

import argparse
import concurrent.futures
import csv
import json
import statistics
import sys
import time
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Tuple

PROTO = Path(__file__).resolve().parent
sys.path.insert(0, str(PROTO))
import eval_harness as eh  # noqa: E402

SUITE_DIR = PROTO / "hard_suite"
RESULTS_DIR = PROTO / "results"

MODELS = [
    # current frontier models
    "gemini-4-hydrogen",
    "gemini-4-neon",
    "claude-sonnet-5-5",
    "claude-opus-5-5",
    "gpt-6.2-astra",
    "gpt-6.2-sol",
    # earlier generations, for the trend over time
    "gpt-5.4",
    "gemini-3.5-flash",
    "gemini-3.1-pro-preview",
    # gemini-2.5-pro removed 2026-12-04: the API returns 404 "no longer available to new users"
    "gemma-4-31b-it",
]

METHODOLOGIES = [
    ("direct_vector", "vector.svg", "direct"),
    ("direct_raster", "raster.png", "direct"),
    ("agentic_raster", "raster.png", "agentic"),
]
# --input text (reading-vs-reasoning test): the drawing as a text transcript, compared with direct_raster
TEXT_METHODOLOGIES = [
    ("direct_text", "transcript.txt", "direct"),
]
MAX_ATTEMPTS = 5
MAX_TIMEOUT_ATTEMPTS = 2

TASK_PROMPT = (
    "Perform an ASME Y14.5-2018 worst-case tolerance stack-up on this engineering drawing to find the "
    "horizontal tip clearance Gap G at the top of the Sensor Tower (between Part 1 Wall S1 and the Part 3 "
    "left vertical face). Report the nominal gap, the worst-case minimum and maximum gap, and whether the "
    "worst-case minimum meets the functional specification on the drawing."
)


def log_name(problem_id: str, model: str, method_name: str, pass_no: int) -> str:
    base = f"{problem_id}_{model}_{method_name}"
    return f"{base}.json" if pass_no == 1 else f"{base}_p{pass_no}.json"


def run_one(keys: Dict[str, str], problem_id: str, model: str, method_name: str, file_suffix: str,
            mode: str, log_dir: Path, checklist: bool, pass_no: int = 1) -> Dict[str, Any]:
    log_path = log_dir / log_name(problem_id, model, method_name, pass_no)
    if log_path.exists():
        r = json.loads(log_path.read_text(encoding="utf-8")).get("record")
        if r:
            r.setdefault("pass", pass_no)
            r.setdefault("failure_type", "")
            print(f"[CACHE] {problem_id} | {model:22s} | {method_name:14s} | p{pass_no} | pass={r['exact_pass']}", flush=True)
            return r

    provider = eh.detect_provider(model)
    pdir = SUITE_DIR / problem_id
    drawing_path = pdir / f"{problem_id}_{file_suffix}"
    gt = json.loads((pdir / "ground_truth.json").read_text(encoding="utf-8"))
    drawing_part = eh.build_drawing_part(drawing_path, provider=provider)
    record: Dict[str, Any] = {
        "problem_id": problem_id,
        "provider": provider,
        "model": model,
        "methodology": method_name,
        "modality": drawing_path.suffix.lstrip("."),
        "mode": mode,
        "pass": pass_no,
        "checklist": checklist,
        "elapsed_s": None,
        "wall_s": None,
        "attempts": 0,
        "gt_min": gt["worst_case"]["min_gap"],
        "gt_max": gt["worst_case"]["max_gap"],
        "pred_min": None,
        "pred_max": None,
        "err_min_mm": None,
        "err_max_mm": None,
        "max_err_mm": None,
        "exact_pass": False,
        "verdict_match": False,
        "failure_type": "",
        "error": "",
    }

    t_wall = time.time()
    eh.reset_usage()  # token usage of every attempt of this run
    last_err, kind, timeouts = None, None, 0
    for attempt in range(1, MAX_ATTEMPTS + 1):
        record["attempts"] = attempt
        t0 = time.time()
        try:
            res = eh.run_mode(mode, keys[provider], model, drawing_part, TASK_PROMPT,
                              validity=False, checklist=checklist)
            record["elapsed_s"] = round(time.time() - t0, 2)
            record["wall_s"] = round(time.time() - t_wall, 2)
            parsed = res["parsed"]
            grade = eh.grade_result(parsed, gt, tol=0.005)
            record.update({
                "pred_min": eh.as_float(parsed.get("wc_min_gap")),
                "pred_max": eh.as_float(parsed.get("wc_max_gap")),
                "err_min_mm": grade.get("err_min_mm"),
                "err_max_mm": grade.get("err_max_mm"),
                "max_err_mm": grade.get("max_err_mm"),
                "exact_pass": grade.get("exact_pass"),
                "verdict_match": eh.as_bool(parsed.get("passes_wc")) == bool(gt["worst_case"]["passes_wc"]),
            })
            record["usage"] = eh.usage_summary()
            log_path.write_text(json.dumps({"record": record, "grade": grade, "result": res}, indent=2), encoding="utf-8")
            print(f"[OK] {problem_id} | {model:22s} | {method_name:14s} | p{pass_no} | "
                  f"WC=[{record['pred_min']}, {record['pred_max']}] | err={record['max_err_mm']} | "
                  f"pass={record['exact_pass']} ({record['elapsed_s']}s)", flush=True)
            return record
        except Exception as exc:
            last_err = f"{type(exc).__name__}: {exc}"
            kind = eh.classify_error(exc)
            timeouts += kind == "timeout"
            if kind == "retry" and attempt < MAX_ATTEMPTS:
                time.sleep(eh.backoff_s(attempt))
                continue
            if kind == "timeout" and timeouts < MAX_TIMEOUT_ATTEMPTS:
                continue
            break

    record["wall_s"] = round(time.time() - t_wall, 2)
    record["error"] = (last_err or "unknown error")[:400]
    if kind in ("unparseable", "timeout"):
        record["failure_type"] = kind
        record["usage"] = eh.usage_summary()
        log_path.write_text(json.dumps({"record": record, "result": None}, indent=2), encoding="utf-8")
        print(f"[NOANS] {problem_id} | {model:22s} | {method_name:14s} | p{pass_no} | {kind}: {record['error'][:90]}", flush=True)
    else:
        record["failure_type"] = "api_error"
        print(f"[ERR] {problem_id} | {model:22s} | {method_name:14s} | p{pass_no} | {record['error'][:110]}", flush=True)
    return record


def write_markdown_summary(rows: List[Dict[str, Any]], out_md: Path, models: List[str], checklist: bool, passes: int) -> None:
    graded = [r for r in rows if r["failure_type"] != "api_error"]
    grouped: Dict[Tuple[str, str], List[Dict[str, Any]]] = defaultdict(list)
    for r in rows:
        grouped[(r["model"], r["methodology"])].append(r)

    lines = [
        "# Hard GD&T Suite Results (v2)",
        "",
        f"Passes: **{passes}**. Checklist given to all methodologies: **{'yes' if checklist else 'no'}**. "
        "Exact match = WC min and max both within ±0.005 mm. Accuracy pools all passes; runs with no usable "
        "answer count as wrong; API-side errors are excluded and counted separately. Consistent = problems "
        "solved in every pass. Latency is the median successful attempt.",
        "",
        "| Provider | Model | Methodology | Exact (all passes) | 95% CI | Per pass | Consistent | Verdict | No answer | API errors | Median latency |",
        "| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for model in models:
        provider = eh.detect_provider(model)
        for method_name, _, _ in METHODOLOGIES:
            allr = grouped[(model, method_name)]
            if not allr:
                continue
            ok = [r for r in allr if r["failure_type"] != "api_error"]
            n = len(ok)
            exact = sum(1 for r in ok if r["exact_pass"])
            verdict = sum(1 for r in ok if r["verdict_match"])
            lo, hi = eh.wilson_interval(exact, n)
            per_pass = []
            for p in range(1, passes + 1):
                ps = [r for r in ok if r.get("pass", 1) == p]
                per_pass.append(f"{sum(1 for r in ps if r['exact_pass'])}/{len(ps)}" if ps else "-")
            by_prob = defaultdict(list)
            for r in ok:
                by_prob[r["problem_id"]].append(bool(r["exact_pass"]))
            consistent = sum(1 for v in by_prob.values() if len(v) == passes and all(v))
            ts = [r["elapsed_s"] for r in ok if r["elapsed_s"] is not None]
            lines.append(
                f"| {provider} | `{model}` | `{method_name}` | **{exact}/{n} ({100*exact/n:.0f}%)** | "
                f"{100*lo:.0f}–{100*hi:.0f}% | {' · '.join(per_pass)} | {consistent}/{len(by_prob)} | "
                f"{verdict}/{n} | {sum(1 for r in ok if r['failure_type'] in ('unparseable', 'timeout'))} | "
                f"{len(allr) - n} | {f'{statistics.median(ts):.1f}s' if ts else 'n/a'} |"
                if n else f"| {provider} | `{model}` | `{method_name}` | 0/0 | n/a | - | - | - | - | {len(allr)} | n/a |"
            )

    lines += ["", "## Passes solved per problem", "",
              "| Problem | Model | direct_vector | direct_raster | agentic_raster |",
              "| :--- | :--- | :---: | :---: | :---: |"]
    for pid in sorted({r["problem_id"] for r in rows}):
        for model in models:
            cells = []
            for method_name, _, _ in METHODOLOGIES:
                rs = [r for r in graded if r["problem_id"] == pid and r["model"] == model and r["methodology"] == method_name]
                cells.append(f"{sum(r['exact_pass'] for r in rs)}/{len(rs)}")
            lines.append(f"| {pid} | `{model}` | " + " | ".join(cells) + " |")
    out_md.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--models", nargs="+", default=MODELS)
    ap.add_argument("--passes", type=int, default=1, help="Ask every question this many times")
    ap.add_argument("--checklist", action="store_true", help="Give the same domain checklist to all methodologies")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--input", choices=["image", "text"], default="image",
                    help="image: vector SVG + raster PNG methodologies; text: the drawing's text transcript only")
    ap.add_argument("--methods", nargs="+", default=None, help="Run only these methodologies (e.g. direct_raster agentic_raster)")
    ap.add_argument("--effort", default=None, help="Reasoning effort for Claude (output_config.effort) and OpenAI "
                    "(reasoning.effort); default: provider default, as in the main study")
    ap.add_argument("--claude-max-tokens", type=int, default=16000, help="Claude max_tokens (includes thinking)")
    ap.add_argument("--out-suffix", default="", help="Append _<suffix> to the output directory (separate experiment)")
    ap.add_argument("--dry-run", action="store_true", help="Validate inputs and print prompts; no API calls")
    args = ap.parse_args()

    global METHODOLOGIES
    if args.input == "text":
        METHODOLOGIES = TEXT_METHODOLOGIES
    if args.methods:
        METHODOLOGIES = [m for m in METHODOLOGIES if m[0] in args.methods]
    eh.REASONING_EFFORT, eh.CLAUDE_MAX_TOKENS = args.effort, args.claude_max_tokens
    out_dir = RESULTS_DIR / ("frontier_suite_v2" + ("_checklist" if args.checklist else "") + ("_text" if args.input == "text" else "")
                             + (f"_{args.out_suffix}" if args.out_suffix else ""))
    log_dir = out_dir / "logs"
    problems = sorted(p.name for p in SUITE_DIR.iterdir() if p.is_dir() and p.name.startswith("GDT-HARD-"))
    tasks = [(prob, model, m_name, suffix, mode, p)
             for p in range(1, args.passes + 1)
             for prob in problems for model in args.models for (m_name, suffix, mode) in METHODOLOGIES]

    missing = [f"{SUITE_DIR / prob / f'{prob}_{suffix}'}" for prob in problems for (_, suffix, _) in METHODOLOGIES
               if not (SUITE_DIR / prob / f"{prob}_{suffix}").exists()]
    if missing:
        raise SystemExit("Missing drawing files:\n  " + "\n  ".join(sorted(set(missing))))

    if args.dry_run:
        todo = sum(1 for (prob, model, m_name, _, _, p) in tasks if not (log_dir / log_name(prob, model, m_name, p)).exists())
        print(f"{len(problems)} problems x {len(args.models)} models x {len(METHODOLOGIES)} methodologies x {args.passes} passes = "
              f"{len(tasks)} runs ({len(tasks) - todo} already logged, {todo} to run)")
        print(f"Output directory: {out_dir}")
        print("\n--- Direct-mode prompt ---")
        print(f"{eh.task_block(TASK_PROMPT, args.checklist)}\n\n{eh.answer_schema(False)}")
        return

    out_dir.mkdir(parents=True, exist_ok=True)
    log_dir.mkdir(parents=True, exist_ok=True)
    keys = {p: eh.load_api_key(p) for p in sorted({eh.detect_provider(m) for m in args.models})}
    print(f"Launching {len(tasks)} benchmark runs...", flush=True)

    rows: List[Dict[str, Any]] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = [ex.submit(run_one, keys, *t[:5], log_dir, args.checklist, t[5]) for t in tasks]
        for fut in concurrent.futures.as_completed(futs):
            rows.append(fut.result())

    csv_path = out_dir / "frontier_results.csv"
    fieldnames = [
        "problem_id", "provider", "model", "methodology", "modality", "mode", "pass", "checklist", "elapsed_s", "wall_s",
        "attempts", "gt_min", "gt_max", "pred_min", "pred_max", "err_min_mm", "err_max_mm",
        "max_err_mm", "exact_pass", "verdict_match", "failure_type", "error",
    ]
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        w.writeheader()
        w.writerows(sorted(rows, key=lambda x: (x["problem_id"], x["model"], x["methodology"], x.get("pass", 1))))

    md_path = out_dir / "frontier_summary.md"
    write_markdown_summary(rows, md_path, args.models, args.checklist, args.passes)
    n_api = sum(1 for r in rows if r["failure_type"] == "api_error")
    print(f"\nDONE! Saved CSV -> {csv_path}\nSaved Summary -> {md_path}\nAPI errors (rerun to retry): {n_api}")


if __name__ == "__main__":
    main()
