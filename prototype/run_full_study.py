#!/usr/bin/env python3
"""
Experiment B runner (benchmark v2): all 6 synthetic categories + NIST MBE PMI PDFs.

  - 12 synthetic raster PNG problems (2 per category) from prototype/full_suite/
  - NIST MBE PMI PDFs from datasets/nist_mbe/nist_benchmark.json (entries with "excluded": true are skipped)
  - Models x modes (direct, agentic) x passes, every cell run fresh under the same protocol

Protocol:
  - direct and agentic share one task text, one answer schema and one validity definition (eval_harness)
  - agentic Stage 3 sees the drawing and the Stage 1 extraction
  - the domain checklist is off by default and, with --checklist, is given to both modes
  - --passes N asks every question N times; pass 1 logs keep their original names, pass k>1 adds "_p<k>"
  - a model that gives no usable answer (unparseable output, or no response within the time limit) is
    scored WRONG; only API-side errors (billing, auth, persistent rate limits/server errors) are excluded,
    reported, and rerun on the next invocation
  - elapsed_s is the duration of the successful attempt only; attempts are counted separately

Usage:
  python3 prototype/run_full_study.py --dry-run
  python3 prototype/run_full_study.py --passes 3
  python3 prototype/run_full_study.py --checklist          # checklist ablation (separate output dir)
  python3 prototype/run_full_study.py --input text --modes direct --passes 3
      # reading-vs-reasoning test: the drawing is given as a text transcript instead of an image
      # (separate output dir); a model that fails with the image but passes with the text misread the drawing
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
from typing import Any, Dict, List

PROTO = Path(__file__).resolve().parent
ROOT = PROTO.parent
sys.path.insert(0, str(PROTO))
import eval_harness as eh  # noqa: E402

FULL_DIR = PROTO / "full_suite"
VARIANT_DIR = PROTO / "variant_suite"  # generate_variants.py
DEGRADED_DIR = PROTO / "degraded_suite"  # degrade_drawings.py
NIST_BENCH = ROOT / "datasets" / "nist_mbe" / "nist_benchmark.json"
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
MODES = ["direct", "agentic"]
MAX_ATTEMPTS = 5          # for rate-limit / server / connection errors
MAX_TIMEOUT_ATTEMPTS = 2  # a model that times out twice has not answered
CATEGORIES = [
    "Cat 1: 1D Linear Coordinate",
    "Cat 2: Form & Orientation",
    "Cat 3: Position & Profile (RFS)",
    "Cat 4: Modifiers (MMC + Float)",
    "Cat 5: Multi-Part Coupled (5 Traps)",
    "Cat 6: Adversarial / Invalid",
    "NIST Real-World (MBE PMI)",
]


def load_all_tasks(input_kind: str = "image", suite: str = "main") -> List[Dict[str, Any]]:
    """input_kind "image": raster PNG / NIST PDF (the main study); "text": the drawing's text transcript.
    suite "main": the 12 synthetic problems + NIST; "variants": the 130 problem variants (no NIST)."""
    src = {"variants": VARIANT_DIR, "degraded": DEGRADED_DIR}.get(suite, FULL_DIR)
    text = input_kind == "text"
    items: List[Dict[str, Any]] = []
    manifest = json.loads((src / "manifest.json").read_text(encoding="utf-8"))
    for m in manifest:
        pid = m["problem_id"]
        pdir = src / pid
        items.append({
            "problem_id": pid,
            "track": "Synthetic (Text transcript)" if text else "Synthetic (Raster PNG)",
            "category": m["category"],
            "drawing_path": pdir / "transcript.txt" if text else pdir / f"{pid}_raster.png",
            "gt": json.loads((pdir / "ground_truth.json").read_text(encoding="utf-8")),
            "prompt": (pdir / "prompt.txt").read_text(encoding="utf-8").strip(),
            "tol": 0.005,
        })
    for n in ([] if suite != "main" else json.loads(NIST_BENCH.read_text(encoding="utf-8"))):
        if n.get("excluded"):
            print(f"[SKIP]  {n['problem_id']}: {n.get('exclusion_reason', 'excluded')}", flush=True)
            continue
        gt = dict(n["ground_truth"])
        gt["is_valid_drawing"] = True
        items.append({
            "problem_id": n["problem_id"],
            "track": "Real-World NIST (Text excerpt)" if text else "Real-World NIST (PDF)",
            "category": "NIST Real-World (MBE PMI)",
            "drawing_path": ROOT / n["transcript"] if text else ROOT / n["pdf"],
            "gt": gt,
            "prompt": n["prompt"],
            "tol": gt.get("tolerance", gt.get("tolerance_mm", 0.005)),
        })
    return items


def log_name(pid: str, model: str, mode: str, pass_no: int) -> str:
    return f"{pid}_{model}_{mode}.json" if pass_no == 1 else f"{pid}_{model}_{mode}_p{pass_no}.json"


def _empty_record(item: Dict[str, Any], model: str, mode: str, is_valid_gt: bool) -> Dict[str, Any]:
    return {
        "problem_id": item["problem_id"],
        "track": item["track"],
        "category": item["category"],
        "provider": eh.detect_provider(model),
        "model": model,
        "mode": mode,
        "pass": 1,
        "elapsed_s": None,
        "attempts": 0,
        "is_valid_gt": is_valid_gt,
        "is_valid_pred": None,
        "gt_min": None,
        "gt_max": None,
        "pred_min": None,
        "pred_max": None,
        "max_err_mm": None,
        "exact_pass": False,
        "failure_type": "",
        "error": "",
    }


def score(item: Dict[str, Any], parsed: Dict[str, Any], record: Dict[str, Any]) -> None:
    gt = item["gt"]
    is_valid_pred = eh.as_bool(parsed.get("is_valid_drawing"), default=True)
    record["is_valid_pred"] = is_valid_pred
    record["pred_min"] = eh.as_float(parsed.get("wc_min_gap"))
    record["pred_max"] = eh.as_float(parsed.get("wc_max_gap"))
    if not record["is_valid_gt"]:
        record["exact_pass"] = is_valid_pred is False
        return
    wc = gt["worst_case"]
    record["gt_min"], record["gt_max"] = float(wc["min_gap"]), float(wc["max_gap"])
    if record["pred_min"] is None or record["pred_max"] is None:
        record["exact_pass"] = False
        return
    record["max_err_mm"] = round(max(abs(record["pred_min"] - record["gt_min"]),
                                     abs(record["pred_max"] - record["gt_max"])), 4)
    record["exact_pass"] = bool(is_valid_pred) and record["max_err_mm"] <= item["tol"] + 1e-9


def run_one(keys: Dict[str, str], item: Dict[str, Any], model: str, mode: str,
            log_dir: Path, checklist: bool, pass_no: int = 1) -> Dict[str, Any]:
    pid = item["problem_id"]
    log_path = log_dir / log_name(pid, model, mode, pass_no)
    if log_path.exists():
        r = json.loads(log_path.read_text(encoding="utf-8")).get("record")
        if r:
            r.setdefault("pass", pass_no)
            r.setdefault("failure_type", "")
            print(f"[CACHE] {pid:11s} | {model:22s} | {mode:7s} | p{pass_no} | pass={r['exact_pass']}", flush=True)
            return r

    provider = eh.detect_provider(model)
    is_valid_gt = bool(eh.as_bool(item["gt"].get("is_valid_drawing"), default=True))
    record = _empty_record(item, model, mode, is_valid_gt)
    record["pass"] = pass_no
    drawing_part = eh.build_drawing_part(item["drawing_path"], provider=provider)

    t_wall = time.time()
    eh.reset_usage()  # token usage of every attempt of this run
    last_err, kind, timeouts = None, None, 0
    for attempt in range(1, MAX_ATTEMPTS + 1):
        record["attempts"] = attempt
        t0 = time.time()
        try:
            res = eh.run_mode(mode, keys[provider], model, drawing_part, item["prompt"],
                              validity=True, checklist=checklist)
            record["elapsed_s"] = round(time.time() - t0, 2)  # successful attempt only
            record["wall_s"] = round(time.time() - t_wall, 2)  # includes retries and back-off
            score(item, res["parsed"], record)
            record["usage"] = eh.usage_summary()
            log_path.write_text(json.dumps({"record": record, "result": res}, indent=2), encoding="utf-8")
            print(f"[OK]    {pid:11s} | {model:22s} | {mode:7s} | p{pass_no} | pass={record['exact_pass']} | "
                  f"err={record['max_err_mm']} | valid={record['is_valid_pred']}/{is_valid_gt} ({record['elapsed_s']}s)",
                  flush=True)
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
    record["error"] = (last_err or "unknown")[:400]
    if kind in ("unparseable", "timeout"):
        # The model gave no usable answer: scored as wrong and kept.
        record["failure_type"] = kind
        record["usage"] = eh.usage_summary()
        log_path.write_text(json.dumps({"record": record, "result": None}, indent=2), encoding="utf-8")
        print(f"[NOANS] {pid:11s} | {model:22s} | {mode:7s} | p{pass_no} | {kind}: {record['error'][:90]}", flush=True)
    else:
        # API-side problem: excluded from accuracy, no log written, rerun on the next invocation.
        record["failure_type"] = "api_error"
        print(f"[ERR]   {pid:11s} | {model:22s} | {mode:7s} | p{pass_no} | {record['error'][:110]}", flush=True)
    return record


def write_report(rows: List[Dict[str, Any]], out_md: Path, models: List[str], checklist: bool, passes: int) -> None:
    graded = [r for r in rows if r["failure_type"] != "api_error"]
    pct = lambda k, n: f"{k}/{n} ({100 * k / n:.0f}%)" if n else "0/0"

    lines = [
        "# Full Cross-Provider GD&T Benchmark Report (v2)",
        "",
        "Drawing given as: **" + ("text transcript, no image (reading-vs-reasoning test)" if any("Text" in r["track"] for r in rows)
                                  else "image (raster PNG; NIST as PDF)") + "**.",
        "",
        f"Passes: **{passes}**. Checklist given to both modes: **{'yes' if checklist else 'no'}**. "
        "Accuracy pools all passes; runs where the model gave no usable answer (unparseable output or no "
        "response within the time limit) count as wrong; API-side errors are excluded and counted separately. "
        "Consistent = problems solved in every pass. Latency is the median successful attempt.",
        "",
        "## 1. Accuracy by model and mode",
        "",
        "| Model | Mode | Accuracy (all passes) | 95% CI | Per pass | Consistent | Synthetic | NIST | No answer | API errors | Median latency |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for model in models:
        for mode in MODES:
            allr = [r for r in rows if r["model"] == model and r["mode"] == mode]
            sub = [r for r in allr if r["failure_type"] != "api_error"]
            if not allr:
                continue
            k = sum(1 for r in sub if r["exact_pass"])
            lo, hi = eh.wilson_interval(k, len(sub))
            per_pass = []
            for p in range(1, passes + 1):
                ps = [r for r in sub if r.get("pass", 1) == p]
                per_pass.append(f"{sum(1 for r in ps if r['exact_pass'])}/{len(ps)}" if ps else "-")
            by_prob = defaultdict(list)
            for r in sub:
                by_prob[r["problem_id"]].append(bool(r["exact_pass"]))
            consistent = sum(1 for v in by_prob.values() if len(v) == passes and all(v))
            syn = [r for r in sub if r["track"].startswith("Synthetic")]
            nist = [r for r in sub if r["track"].startswith("Real-World")]
            ts = [r["elapsed_s"] for r in sub if r.get("elapsed_s") is not None]
            ci = f"{100 * lo:.0f}–{100 * hi:.0f}%" if sub else "n/a"
            lines.append(
                f"| `{model}` | `{mode}` | **{pct(k, len(sub))}** | {ci} | {' · '.join(per_pass)} | "
                f"{consistent}/{len(by_prob)} | {pct(sum(r['exact_pass'] for r in syn), len(syn))} | "
                f"{pct(sum(r['exact_pass'] for r in nist), len(nist))} | "
                f"{sum(1 for r in sub if r['failure_type'] in ('unparseable', 'timeout'))} | "
                f"{len(allr) - len(sub)} | {f'{statistics.median(ts):.1f}s' if ts else 'n/a'} |"
            )

    header_cols = " | ".join(f"`{m}` (Dir→Ag)" for m in models)
    sep_cols = " | ".join(":---:" for _ in models)
    lines += ["", "## 2. Accuracy by category, all passes (direct → agentic)", "",
              f"| Category | {header_cols} |", f"| :--- | {sep_cols} |"]
    for cat in CATEGORIES:
        cells = []
        for model in models:
            d = [r for r in graded if r["category"] == cat and r["model"] == model and r["mode"] == "direct"]
            a = [r for r in graded if r["category"] == cat and r["model"] == model and r["mode"] == "agentic"]
            cells.append(f"{sum(r['exact_pass'] for r in d)}/{len(d)} → **{sum(r['exact_pass'] for r in a)}/{len(a)}**")
        lines.append(f"| {cat} | " + " | ".join(cells) + " |")

    lines += ["", "## 3. Passes solved per problem (direct / agentic)", "",
              f"| Problem | Category | {' | '.join(f'`{m}`' for m in models)} |",
              f"| :--- | :--- | {sep_cols} |"]
    problems = sorted({r["problem_id"] for r in rows})
    for pid in problems:
        cat = next(r["category"] for r in rows if r["problem_id"] == pid)
        cells = []
        for model in models:
            part = []
            for mode in MODES:
                rs = [r for r in graded if r["problem_id"] == pid and r["model"] == model and r["mode"] == mode]
                part.append(f"{sum(r['exact_pass'] for r in rs)}/{len(rs)}")
            cells.append(" / ".join(part))
        lines.append(f"| {pid} | {cat} | " + " | ".join(cells) + " |")
    out_md.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--models", nargs="+", default=MODELS)
    ap.add_argument("--modes", nargs="+", choices=MODES, default=MODES)
    ap.add_argument("--passes", type=int, default=1, help="Ask every question this many times")
    ap.add_argument("--checklist", action="store_true", help="Give the same domain checklist to both modes")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--input", choices=["image", "text"], default="image",
                    help="image: raster PNG / NIST PDF; text: the drawing's text transcript (reading-vs-reasoning test)")
    ap.add_argument("--suite", choices=["main", "variants", "degraded"], default="main",
                    help="main: 12 synthetic + NIST problems; variants: the 130 problem variants (generate_variants.py); "
                         "degraded: the 12 synthetic drawings at scan / poor-copy image quality (degrade_drawings.py)")
    ap.add_argument("--problems", nargs="+", default=None, metavar="PREFIX",
                    help="Run only problems whose id starts with one of these prefixes (e.g. V-CAT2 V-CAT3)")
    ap.add_argument("--effort", default=None, help="Reasoning effort for Claude (output_config.effort) and OpenAI "
                    "(reasoning.effort); default: provider default, as in the main study")
    ap.add_argument("--claude-max-tokens", type=int, default=16000, help="Claude max_tokens (includes thinking)")
    ap.add_argument("--out-suffix", default="", help="Append _<suffix> to the output directory (separate experiment)")
    ap.add_argument("--dry-run", action="store_true", help="Validate inputs and print prompts; no API calls")
    args = ap.parse_args()

    eh.REASONING_EFFORT, eh.CLAUDE_MAX_TOKENS = args.effort, args.claude_max_tokens
    out_dir = RESULTS_DIR / ("full_study_v2" + ({"variants": "_variants", "degraded": "_degraded"}.get(args.suite, "")) + ("_checklist" if args.checklist else "")
                             + ("_text" if args.input == "text" else "") + (f"_{args.out_suffix}" if args.out_suffix else ""))
    log_dir = out_dir / "logs"
    items = load_all_tasks(args.input, args.suite)
    if args.problems:
        items = [it for it in items if it["problem_id"].startswith(tuple(args.problems))]
    jobs = [(it, m, md, p) for p in range(1, args.passes + 1) for it in items for m in args.models for md in args.modes]

    missing = [str(it["drawing_path"]) for it in items if not it["drawing_path"].exists()]
    if missing:
        raise SystemExit("Missing drawing files:\n  " + "\n  ".join(missing))

    if args.dry_run:
        todo = sum(1 for (it, m, md, p) in jobs if not (log_dir / log_name(it["problem_id"], m, md, p)).exists())
        print(f"{len(items)} problems x {len(args.models)} models x {len(args.modes)} modes x {args.passes} passes = "
              f"{len(jobs)} runs ({len(jobs) - todo} already logged, {todo} to run)")
        print(f"Output directory: {out_dir}")
        sample = items[0]
        print("\n--- Direct-mode prompt for", sample["problem_id"], "---")
        print(f"{eh.task_block(sample['prompt'], args.checklist)}\n\n{eh.answer_schema(True)}")
        return

    out_dir.mkdir(parents=True, exist_ok=True)
    log_dir.mkdir(parents=True, exist_ok=True)
    providers = sorted({eh.detect_provider(m) for m in args.models})
    keys = {p: eh.load_api_key(p) for p in providers}
    print(f"Running {len(jobs)} evaluations ({len(items)} problems x {len(args.models)} models x "
          f"{len(args.modes)} modes x {args.passes} passes)...", flush=True)

    rows: List[Dict[str, Any]] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = [ex.submit(run_one, keys, it, m, md, log_dir, args.checklist, p) for (it, m, md, p) in jobs]
        for fut in concurrent.futures.as_completed(futs):
            rows.append(fut.result())

    csv_path = out_dir / "full_study_results.csv"
    fieldnames = [
        "problem_id", "track", "category", "provider", "model", "mode", "pass", "elapsed_s", "wall_s", "attempts",
        "is_valid_gt", "is_valid_pred", "gt_min", "gt_max", "pred_min", "pred_max",
        "max_err_mm", "exact_pass", "failure_type", "error",
    ]
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        w.writeheader()
        w.writerows(sorted(rows, key=lambda x: (x["problem_id"], x["model"], x["mode"], x.get("pass", 1))))

    md_path = out_dir / "full_study_report.md"
    write_report(rows, md_path, args.models, args.checklist, args.passes)
    n_api = sum(1 for r in rows if r["failure_type"] == "api_error")
    print(f"\nDONE! Saved CSV -> {csv_path}\nSaved Report -> {md_path}\nAPI errors (rerun to retry): {n_api}")


if __name__ == "__main__":
    main()
