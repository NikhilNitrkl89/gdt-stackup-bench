"""Offline checks for benchmark v2. No API calls are made: call_model is replaced by a stub.

Usage: python3 prototype/test_offline.py
"""
import json, os, sys, time, tempfile
from pathlib import Path
PROTO = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent
sys.path.insert(0, str(PROTO))
import eval_harness as eh
import run_full_study as rfs
import run_suite_benchmark as rsb

fails = []
def check(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond: fails.append(msg)

TRAP_WORDS = ["adds 0.000", "lever-arm", "datum shift", "pin-in-hole", "unequally disposed", "rule #1"]
DRAWING = {"inline_data": {"mime_type": "image/png", "data": "SENTINEL_DRAWING"}}
os.environ["OPENAI_API_KEY"] = "TEST-SENTINEL-NOT-A-REAL-KEY"

calls = []
def fake_call(api_key, model, parts, temperature=0.0, json_mode=False):
    calls.append(parts)
    text = parts[-1]["text"]
    if text.startswith("STAGE 1"):
        return json.dumps({"extraction": "S1_SENTINEL_EXTRACTION"})
    if text.startswith("STAGE 2"):
        return "```python\nimport os\nprint('KEY=' + str(os.environ.get('OPENAI_API_KEY')))\nprint('CWD_FILES=' + str(sorted(os.listdir('.'))))\n```"
    return json.dumps({"is_valid_drawing": "false", "defect_reason": "x", "nominal_gap": 1, "wc_min_gap": 0.9, "wc_max_gap": 1.1, "passes_wc": "true"})
real_call_model, real_build_part, real_call_once = eh.call_model, eh.build_drawing_part, eh.call_model_once
eh.call_model = fake_call

for checklist in (False, True):
    calls.clear()
    res = eh.run_agentic_mode("k", "gemini-x", DRAWING, "TASK_SENTINEL", validity=True, checklist=checklist)
    s1, s2, s3 = calls
    check(s1[0] is DRAWING and s3[0] is DRAWING, f"[checklist={checklist}] Stage 1 and Stage 3 both receive the drawing")
    check(len(s2) == 1, f"[checklist={checklist}] Stage 2 is text-only (extraction -> code)")
    p3 = s3[-1]["text"]
    check("S1_SENTINEL_EXTRACTION" in p3 and "print('KEY='" in p3, f"[checklist={checklist}] Stage 3 prompt contains Stage 1 extraction and Stage 2 code")
    check(eh.VALIDITY_DEFINITION in p3, f"[checklist={checklist}] Stage 3 schema carries the validity definition")
    check("KEY=None" in res["stage2_stdout"], f"[checklist={checklist}] solver subprocess cannot see API keys in the environment ({res['stage2_stdout'].splitlines()[0]})")
    check("CWD_FILES=['solver.py']" in res["stage2_stdout"], f"[checklist={checklist}] solver runs in an empty temp directory")
    all_prompts = " ".join(c[-1]["text"].lower() for c in calls)
    trap_hits = [w for w in TRAP_WORDS if w in all_prompts]
    if checklist:
        check(eh.ANALYSIS_CHECKLIST in s1[-1]["text"] and eh.ANALYSIS_CHECKLIST in p3, "[checklist=True] agentic prompts include the checklist")
        check("adds 0.000" not in all_prompts, "[checklist=True] checklist does not assert the contested Rule #1 answer")
    else:
        check(not trap_hits, f"[checklist=False] agentic prompts name no traps (found: {trap_hits})")

    calls.clear()
    d = eh.run_direct_mode("k", "gemini-x", DRAWING, "TASK_SENTINEL", validity=True, checklist=checklist)
    dp = calls[0][-1]["text"]
    check(eh.VALIDITY_DEFINITION in dp, f"[checklist={checklist}] direct prompt carries the same validity definition")
    check((eh.ANALYSIS_CHECKLIST in dp) == checklist, f"[checklist={checklist}] direct prompt has checklist only when enabled")
    check(dp.split("Return ONLY")[1] == p3.split("Return ONLY")[1], f"[checklist={checklist}] direct and agentic use an identical answer schema")

# boolean parsing (v1 bug: bool("false") == True)
check(eh.as_bool("false") is False and eh.as_bool("False") is False and eh.as_bool(True) is True and eh.as_bool(None, True) is True, "as_bool parses string booleans")
item = {"problem_id": "T", "track": "Synthetic", "category": "c", "gt": {"is_valid_drawing": True, "worst_case": {"min_gap": 0.9, "max_gap": 1.1}}, "tol": 0.005, "prompt": "TASK_SENTINEL"}
rec = rfs._empty_record(item, "gemini-x", "direct", True)
rfs.score(item, {"is_valid_drawing": "false", "wc_min_gap": 0.9, "wc_max_gap": 1.1}, rec)
check(rec["is_valid_pred"] is False and rec["exact_pass"] is False, "string 'false' validity is scored as a rejection")

# solver timeout is handled, not raised
r = eh.run_generated_code("while True: pass", timeout_s=2)
check(r["returncode"] == -1 and "TIMEOUT" in r["stderr"], "solver timeout is reported to Stage 3 instead of crashing the run")

# timing: retry then success -> elapsed_s counts only the successful attempt
attempts = {"n": 0}
real_sleep = time.sleep
def flaky(mode, key, model, part, prompt, validity=False, checklist=False):
    attempts["n"] += 1
    if attempts["n"] == 1:
        real_sleep(0.3); raise RuntimeError("HTTP 429 rate limit")
    real_sleep(0.05)
    return {"parsed": {"is_valid_drawing": True, "wc_min_gap": 0.9, "wc_max_gap": 1.1}}
rfs.eh.run_mode = flaky
rfs.eh.build_drawing_part = lambda p, provider="gemini": DRAWING
rfs.time.sleep = lambda s: None
with tempfile.TemporaryDirectory() as td:
    rec = rfs.run_one({"gemini": "k"}, {**item, "drawing_path": Path("x.png")}, "gemini-x", "direct", Path(td), False)
check(rec["attempts"] == 2 and rec["elapsed_s"] < 0.2 and rec["wall_s"] >= 0.3 and rec["exact_pass"], f"latency excludes the failed attempt (elapsed {rec['elapsed_s']}s, wall {rec['wall_s']}s, attempts {rec['attempts']})")

# protocol: no Experiment A reuse, new output dirs, NIST exclusion
src = (PROTO / "run_full_study.py").read_text()
check("CAT5_SOURCE_MAP" not in src and "FRONTIER_LOGS" not in src, "Experiment B no longer copies Cat 5 results from Experiment A")
items = rfs.load_all_tasks()
ids = [i["problem_id"] for i in items]
check("NIST-CTC-01" not in ids and {"NIST-CTC-02", "NIST-FTC-06"} <= set(ids), "NIST-CTC-01 excluded; CTC-02 and FTC-06 kept")
nist = {i["problem_id"]: i for i in items if i["problem_id"].startswith("NIST")}
check(nist["NIST-FTC-06"]["tol"] == 0.001 and nist["NIST-CTC-02"]["tol"] == 0.005, "NIST tolerances read correctly (0.001 in / 0.005 mm)")
check(all("Ø1" not in i["prompt"] and ".025" not in i["prompt"] for i in nist.values()), "NIST prompts no longer give the tolerance values")
check(len(set(i["prompt"].split(" on drawing ")[0] for i in items if not i["problem_id"].startswith("NIST"))) == 1, "all 12 synthetic problems share one prompt template")
# error classification, failure accounting, passes
check(eh.classify_error(ValueError("Could not parse JSON object from response")) == "unparseable"
      and eh.classify_error(RuntimeError("Gemini API HTTP 402 for x: credits depleted")) == "api_error"
      and eh.classify_error(RuntimeError("Anthropic API HTTP 529 for x")) == "retry"
      and eh.classify_error(TimeoutError("The read operation timed out")) == "timeout"
      and eh.classify_error(__import__("http.client").client.IncompleteRead(b"")) == "retry"
      and eh.classify_error(RuntimeError('OpenAI API HTTP 429 for gpt-x: {"error": {"code": "credit_balance_exhausted"}}')) == "api_error"
      and eh.classify_error(RuntimeError("Gemini API HTTP 429 for gemma-x: You exceeded your current quota")) == "retry",
      "errors are classified correctly (an empty balance reported as HTTP 429 is a billing error, not a rate limit)")
# a rate-limited stage is re-sent on its own after a wait; other errors are not retried here
_n = {"calls": 0, "waits": []}
def _once(*a, **k):
    _n["calls"] += 1
    if _n["calls"] <= 2: raise RuntimeError("Gemini API HTTP 429 for gemma-x: quota")
    return "ANSWER"
eh.call_model_once, eh.time.sleep = _once, lambda s: _n["waits"].append(s)
out = real_call_model("k", "gemma-x", [{"text": "STAGE 3"}])
def _bad(*a, **k): raise RuntimeError("Gemini API HTTP 400 for gemma-x: bad request")
eh.call_model_once = _bad
try: real_call_model("k", "gemma-x", [{"text": "x"}]); raised = False
except RuntimeError: raised = True
check(out == "ANSWER" and _n["calls"] == 3 and _n["waits"] == [65, 90] and raised,
      f"HTTP 429 re-sends just that call after a wait (calls {_n['calls']}, waits {_n['waits']}); HTTP 400 is not retried")
def _unparseable(*a, **k): raise ValueError("Could not parse JSON object from response:\nsome prose")
def _billing(*a, **k): raise RuntimeError("Gemini API HTTP 402 for gemini-x: credits depleted")
with tempfile.TemporaryDirectory() as td:
    rfs.eh.run_mode = _unparseable
    r1 = rfs.run_one({"gemini": "k"}, {**item, "drawing_path": Path("x.png")}, "gemini-x", "direct", Path(td), False, 2)
    rfs.eh.run_mode = _billing
    r2 = rfs.run_one({"gemini": "k"}, {**item, "drawing_path": Path("x.png")}, "gemini-x", "agentic", Path(td), False, 1)
    logged = sorted(p.name for p in Path(td).iterdir())
    rfs.write_report([{**r1, "track": "Synthetic"}, {**rec, "pass": 1, "track": "Synthetic"}, {**r2, "track": "Synthetic"}],
                     Path(td) / "r.md", ["gemini-x"], False, 2)
    report = (Path(td) / "r.md").read_text()
check(r1["failure_type"] == "unparseable" and r1["exact_pass"] is False and logged == ["T_gemini-x_direct_p2.json"],
      "no-answer runs are scored wrong and logged; pass 2 gets its own log file")
check(r2["failure_type"] == "api_error" and r2["attempts"] == 1, "billing errors are excluded, not retried, not logged")
check("**1/2 (50%)**" in report and "1/1 · 0/1" in report and "| 1 | 0 |" in report and "| 0 | 1 |" in report,
      "report pools passes and counts no-answer and API-error runs separately")

# drawings: identical analysis basis everywhere, no untoleranced orientation notes, answers match v1
import re
import generate_full_suite as gfs
import generate_hard_suite as ghs
check(gfs.ANALYSIS_BASIS_LINES == ghs.ANALYSIS_BASIS_LINES, "both generators print the same analysis basis")
svgs = sorted(p for d in ("full_suite", "hard_suite") for p in PROTO.glob(f"{d}/*/*_visual.svg"))
check(len(svgs) == 17 and all("PERFECT IN FORM AND ORIENTATION" in p.read_text() for p in svgs), f"analysis basis printed on all {len(svgs)} drawings")
check(not [p for p in svgs if re.search(r"⊥ TO (MATING FACE|DATUM C)\.", p.read_text())], "no orientation notes without a tolerance value")
v1 = PROTO / "archive" / "v1"
if v1.exists():
    diffs = []
    for gt in sorted(p for d in ("full_suite", "hard_suite") for p in PROTO.glob(f"{d}/*/ground_truth.json")):
        old = json.loads((v1 / gt.relative_to(PROTO)).read_text())
        new = json.loads(gt.read_text())
        diffs += [f"{gt.parent.name}:{k}" for k in ("worst_case", "is_valid_drawing") if old.get(k) != new.get(k)]
    check(not diffs, f"all 17 answers identical to v1 {diffs or ''}")

# reading-vs-reasoning test: each transcript carries exactly the numbers and GD&T symbols on its drawing
import html
from collections import Counter
SYM_WORDS = {"[perpendicularity": "[⊥", "[parallelism": "[//", "[profile of a surface": "[⌒", "[position": "[⌖", "[flatness": "[⏥"}
glyphs = lambda s: Counter(c for c in s if c in "ⓊⓂⓁ⊥⌒⌖⏥") + Counter({"//": s.count("//")})
transcripts = sorted(PROTO.glob("full_suite/*/transcript.txt")) + sorted(PROTO.glob("hard_suite/*/*_transcript.txt"))
tr_bad = []
for t in transcripts:
    svg = next(t.parent.glob("*_visual.svg")).read_text()
    svg_txt = " ".join(html.unescape(x) for x in re.findall(r"<text[^>]*>(.*?)</text>", svg, flags=re.S))
    body = t.read_text().split("\n", 1)[1]  # the first line explains the notation (it holds an example number)
    for w, s in SYM_WORDS.items():
        body = body.replace(w, s)
    if set(re.findall(r"\d+\.\d+", svg_txt)) != set(re.findall(r"\d+\.\d+", body)) or glyphs(svg_txt) != glyphs(body):
        tr_bad.append(t.parent.name)
check(len(transcripts) == 17 and not tr_bad, f"all {len(transcripts)} transcripts hold exactly their drawing's numbers and symbols {tr_bad or ''}")
def _added_words(t):  # interpretive words in a transcript that its drawing does not itself contain
    drawing = next(t.parent.glob("*_visual.svg")).read_text().lower()
    return [w for w in TRAP_WORDS + ["absorb", "bonus", "virtual condition", "float"] if w in t.read_text().lower() and w not in drawing]
check(not [w for t in transcripts for w in _added_words(t)], "transcripts add no trap name or interpretation that is not on the drawing")
text_items = rfs.load_all_tasks("text")
tp = real_build_part(text_items[0]["drawing_path"], "anthropic")
check(len(text_items) == len(items) == 20 and all(i["drawing_path"].exists() and i["drawing_path"].suffix == ".txt" for i in text_items)
      and tp["type"] == "text" and "NO IMAGE IS PROVIDED" in tp["text"],
      "text input: all 20 problems (12 synthetic + 8 NIST excerpts) load as text transcripts")

# NIST tasks: every PDF exists, each excerpt states the units and standard, and each key is re-derived from the
# size and tolerance values written in its excerpt (inner = MMC - tolerance at MMC, outer = LMC + tolerance at LMC)
nist_items = [i for i in items if i["problem_id"].startswith("NIST")]
NIST_KEYS = {  # problem: (MMC, LMC, tolerance at MMC, tolerance at LMC) of the internal feature, from the excerpt
    "NIST-CTC-02": (51.85, 52.15, 1.0 + 0.30, 1.0), "NIST-FTC-06": (0.605, 0.645, 0.025, 0.025 + 0.040),
    "NIST-CTC-03": (0.620, 0.630, 0.05, 0.05 + 0.010), "NIST-CTC-04": (6.53, 6.77, 1.5, 1.5),
    "NIST-FTC-06B": (0.554, 0.570, 0.015, 0.015), "NIST-FTC-07": (0.592, 0.606, 0.040, min(0.040 + 0.014, 0.045)),
    "NIST-FTC-09": (0.367, 0.383, 0.030, 0.030 + 0.016), "NIST-FTC-10": (3.3, 3.7, 0.0 + 0.4, 0.0)}
nist_bad = []
for it in nist_items:
    mmc, lmc, t_mmc, t_lmc = NIST_KEYS[it["problem_id"]]
    wc, ex = it["gt"]["worst_case"], (rfs.ROOT / [n for n in json.loads(rfs.NIST_BENCH.read_text()) if n["problem_id"] == it["problem_id"]][0]["transcript"]).read_text()
    if abs(wc["min_gap"] - (mmc - t_mmc)) > 1e-6 or abs(wc["max_gap"] - (lmc + t_lmc)) > 1e-6 or "Y14.5M-1994" not in ex or "UNITS" not in ex \
            or not it["drawing_path"].exists():
        nist_bad.append(it["problem_id"])
check(len(nist_items) == 8 and not nist_bad, f"8 NIST tasks: PDFs present, excerpts state units and standard, keys re-derive from MMC/LMC {nist_bad or ''}")

# problem variants: same checks as the originals, plus the independent answer check
vdir = PROTO / "variant_suite"
if vdir.exists():
    v_bad = []
    v_tr = sorted(vdir.glob("*/transcript.txt"))
    for t in v_tr:
        svg_txt = " ".join(html.unescape(x) for x in re.findall(r"<text[^>]*>(.*?)</text>", next(t.parent.glob("*_visual.svg")).read_text(), flags=re.S))
        body = t.read_text().split("\n", 1)[1]
        for w, s in SYM_WORDS.items():
            body = body.replace(w, s)
        if set(re.findall(r"\d+\.\d+", svg_txt)) != set(re.findall(r"\d+\.\d+", body)) or glyphs(svg_txt) != glyphs(body):
            v_bad.append(t.parent.name)
    check(len(v_tr) == 130 and not v_bad, f"all {len(v_tr)} variant transcripts hold exactly their drawing's numbers and symbols {v_bad[:5] or ''}")
    v_items = rfs.load_all_tasks("image", "variants")
    check(len(v_items) == 130 and all(i["drawing_path"].exists() for i in v_items)
          and len({i["prompt"].split(" on drawing ")[0] for i in v_items}) == 1
          and v_items[0]["prompt"].split(" on drawing ")[0] == items[0]["prompt"].split(" on drawing ")[0],
          "130 variants load as images and use the originals' prompt template")
    import io, contextlib, verify_answers
    with contextlib.redirect_stdout(io.StringIO()) as buf:
        rc = verify_answers.main()
    check(rc == 0, "every answer key (originals and variants) agrees with corner enumeration: " + buf.getvalue().splitlines()[0])

# image-quality stress test: degraded copies keep their source's prompt and answer key exactly
ddir = PROTO / "degraded_suite"
if ddir.exists():
    d_items = rfs.load_all_tasks("image", "degraded")
    src = {i["problem_id"]: i for i in items}
    d_bad = [i["problem_id"] for i in d_items
             if not i["drawing_path"].exists() or i["prompt"] != src[i["gt"]["source_problem"]]["prompt"]
             or i["gt"].get("worst_case") != src[i["gt"]["source_problem"]]["gt"].get("worst_case")
             or i["gt"]["is_valid_drawing"] != src[i["gt"]["source_problem"]]["gt"]["is_valid_drawing"]]
    check(len(d_items) == 24 and not d_bad, f"24 degraded drawings keep their source's prompt and answer key {d_bad or ''}")

# token logging and the effort setting: a fake HTTP layer checks the request bodies and the usage parsing
import io as _io, urllib.request as _ur
FAKE = {
    "openai": {"output_text": "OK", "status": "completed", "usage": {"input_tokens": 1000, "output_tokens": 500,
               "output_tokens_details": {"reasoning_tokens": 400}, "input_tokens_details": {"cached_tokens": 0}}},
    "anthropic": {"content": [{"type": "thinking", "thinking": ""}, {"type": "text", "text": "OK"}], "stop_reason": "end_turn",
                  "usage": {"input_tokens": 2000, "output_tokens": 900}},
    "gemini": {"candidates": [{"content": {"parts": [{"text": "OK"}]}, "finishReason": "STOP"}],
               "usageMetadata": {"promptTokenCount": 3000, "candidatesTokenCount": 100, "thoughtsTokenCount": 700}},
}
sent = []
class _Resp(_io.BytesIO):
    def __enter__(self): return self
    def __exit__(self, *a): return False
def _fake_urlopen(req, timeout=None):
    body = json.loads(req.data.decode())
    sent.append((req.full_url, body))
    prov = "openai" if "openai" in req.full_url else "anthropic" if "anthropic" in req.full_url else "gemini"
    return _Resp(json.dumps(FAKE[prov]).encode())
_real_urlopen, _ur.urlopen = _ur.urlopen, _fake_urlopen
eh.call_model_once = real_call_once
eh.reset_usage()
for m in ("gpt-x", "claude-x", "gemini-x"):
    real_call_once("k", m, [{"text": "hi"}])
u = eh.usage_summary()
default_bodies = [b for _, b in sent]
eh.REASONING_EFFORT, eh.CLAUDE_MAX_TOKENS = "high", 32000
sent.clear()
real_call_once("k", "gpt-x", [{"text": "hi"}]); real_call_once("k", "claude-x", [{"text": "hi"}])
try:
    real_call_once("k", "gemini-x", [{"text": "hi"}]); gem_refused = False
except ValueError:
    gem_refused = True
eh.REASONING_EFFORT, eh.CLAUDE_MAX_TOKENS = None, 16000
_ur.urlopen = _real_urlopen
check(u["calls"] == 3 and u["input_tokens"] == 6000 and u["output_tokens"] == 500 + 900 + 800 and u["reasoning_tokens"] == 1100
      and u["stop_reasons"] == ["completed", "end_turn", "STOP"],
      f"token usage parsed for all three providers (in {u['input_tokens']}, out {u['output_tokens']} incl. reasoning)")
check("reasoning" not in default_bodies[0] and "output_config" not in default_bodies[1] and default_bodies[1]["max_tokens"] == 16000
      and sent[0][1]["reasoning"] == {"effort": "high"} and sent[1][1]["output_config"] == {"effort": "high"}
      and sent[1][1]["max_tokens"] == 32000 and gem_refused,
      "effort is sent only when set (Claude output_config, OpenAI reasoning); default requests match the main study; Gemini refuses")

print("\nFAILURES:", len(fails))
sys.exit(1 if fails else 0)
