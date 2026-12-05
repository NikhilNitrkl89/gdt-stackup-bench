#!/usr/bin/env python3
"""
Cross-Provider Multi-Model GD&T Stack-Up Evaluation Harness (benchmark v2)
Supports Google Gemini (`gemini-*`, `gemma-*`), Anthropic Claude (`claude-*`) and OpenAI (`gpt-*`, `o*`).

Zero external dependencies (Python stdlib urllib + REST APIs).
Inputs: SVG (vector text), PNG/JPG (raster), PDF (native 2D CAD drawings, e.g. NIST MBE PMI).

Modes:
  direct  - one call: drawing + task -> JSON answer.
  agentic - Stage 1 extraction (sees the drawing)
            -> Stage 2 model-written Python solver, run locally in an isolated subprocess
            -> Stage 3 audit (sees the drawing, the Stage 1 extraction, the Stage 2 code and its output).

Both modes receive the same task text, the same output schema, the same validity definition and,
only when `checklist=True`, the same domain checklist. Direct vs. agentic is therefore a
like-for-like comparison; run once with and once without the checklist to measure its effect.
"""

from __future__ import annotations

import argparse
import base64
import csv
import http.client
import json
import os
import re
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional

# --------------------------------------------------------------------------------------
# Shared prompt pieces (identical for direct and agentic modes)
# --------------------------------------------------------------------------------------

VALIDITY_DEFINITION = (
    "true if the drawing gives enough information to compute Gap G; false only if a dimension "
    "needed to close the loop is missing, a GD&T callout is illegal under ASME Y14.5, or the mating "
    "parts can interfere at worst case. A gap that fails the functional requirement does NOT make "
    "the drawing invalid; report that with passes_wc"
)

ANALYSIS_CHECKLIST = """Before answering, check each of these:
- Loop closure: the sign of every contributor, and the nominal gap against any reference dimension on the drawing.
- Profile tolerances, including the direction of any unequally disposed (U) zone.
- Bonus tolerance, virtual condition and resultant condition for MMC (M) and LMC (L) modifiers.
- Datum feature shift for datum features referenced at MMB or LMB.
- Clearance (float) between mating features of size.
- Angular effects of form or orientation tolerances projected to the height where the gap is measured.
- Whether Rule #1 (envelope principle) limits any contributor."""


def answer_schema(validity: bool) -> str:
    """JSON answer schema shared by the direct answer and the agentic Stage 3 answer."""
    num = "<float or null>" if validity else "<float>"
    lines = ["{"]
    if validity:
        lines += [
            f'  "is_valid_drawing": <bool: {VALIDITY_DEFINITION}>,',
            '  "defect_reason": "<empty string if valid, else a concise description of the defect>",',
        ]
    lines += [
        f'  "nominal_gap": {num},',
        f'  "wc_min_gap": {num},',
        f'  "wc_max_gap": {num},',
        f'  "passes_wc": <bool{" or null" if validity else ""}>,',
        '  "contributors": [',
        '    {"link": "<str>", "neg_mm": <float>, "pos_mm": <float>, "rule": "<str>"}',
        "  ],",
        '  "notes": "<concise ASME Y14.5 explanation>"',
        "}",
    ]
    return "Return ONLY a valid JSON object with this exact schema:\n" + "\n".join(lines)


def task_block(task_prompt: str, checklist: bool) -> str:
    return task_prompt + ("\n\n" + ANALYSIS_CHECKLIST if checklist else "")


# --------------------------------------------------------------------------------------
# API keys, providers, request building
# --------------------------------------------------------------------------------------

# Per-request limit. Older "pro" models took 15+ minutes per problem in v1, so allow 10 minutes per call.
REQUEST_TIMEOUT_S = 600

# ---- Inference settings beyond the defaults (main study: all None / 16000 = provider defaults) -------------------
REASONING_EFFORT: Optional[str] = None  # Claude: output_config.effort; OpenAI: reasoning.effort; Gemini: not supported
CLAUDE_MAX_TOKENS = 16000               # includes Claude's thinking tokens

# ---- Token usage, recorded per call in the calling thread (each run executes in one thread) -------------------
_USAGE = threading.local()


def reset_usage() -> None:
    _USAGE.calls = []


def _record_usage(provider: str, model: str, input_tokens, output_tokens, reasoning_tokens=None, cached_input_tokens=None,
                  stop_reason=None) -> None:
    if not hasattr(_USAGE, "calls"):
        _USAGE.calls = []
    _USAGE.calls.append({"provider": provider, "model": model, "input_tokens": input_tokens or 0,
                         "output_tokens": output_tokens or 0, "reasoning_tokens": reasoning_tokens,
                         "cached_input_tokens": cached_input_tokens or 0, "stop_reason": stop_reason})


def usage_summary() -> Dict[str, Any]:
    """Billed tokens of every call made since reset_usage(), including failed attempts that got a response.
    output_tokens is the billed output and includes hidden reasoning/thinking tokens on every provider."""
    calls = list(getattr(_USAGE, "calls", []))
    tot = {k: sum(c.get(k) or 0 for c in calls) for k in ("input_tokens", "output_tokens", "reasoning_tokens", "cached_input_tokens")}
    return {"calls": len(calls), **tot, "stop_reasons": [c.get("stop_reason") for c in calls], "per_call": calls}

def _read_rtf_token(rtf_path: Path) -> Optional[str]:
    try:
        txt = subprocess.check_output(
            ["textutil", "-convert", "txt", "-stdout", str(rtf_path)],
            stderr=subprocess.DEVNULL,
        ).decode("utf-8", errors="ignore").strip()
        tokens = [t.strip() for t in txt.split() if len(t.strip()) >= 20]
        return tokens[-1] if tokens else None
    except Exception:
        return None


def load_api_key(provider: str = "gemini") -> str:
    """Load API key for 'gemini', 'anthropic', or 'openai' from env, .env, or project-root RTF (never logged)."""
    root = Path(__file__).resolve().parent.parent
    env_map = {
        "gemini": "GEMINI_API_KEY",
        "anthropic": "ANTHROPIC_API_KEY",
        "openai": "OPENAI_API_KEY",
    }
    env_var = env_map[provider]
    key = os.environ.get(env_var, "").strip()
    if key:
        return key

    for candidate in [Path(".env"), root / ".env"]:
        if candidate.exists():
            for line in candidate.read_text(encoding="utf-8").splitlines():
                line = line.strip()
                if line.startswith(f"{env_var}="):
                    val = line.split("=", 1)[1].strip().strip('"').strip("'")
                    if val and not val.startswith("your_"):
                        return val

    kw_map = {"gemini": "gemini", "anthropic": "claude", "openai": "open ai"}
    keyword = kw_map[provider]
    for rtf_file in sorted(root.glob("*.rtf")):
        low = rtf_file.name.lower()
        if keyword in low or (provider == "openai" and "openai" in low):
            tok = _read_rtf_token(rtf_file)
            if tok:
                return tok

    raise RuntimeError(f"{env_var} not found in env, .env, or project-root *{keyword}*.rtf.")


def detect_provider(model: str) -> str:
    if model.startswith("claude"):
        return "anthropic"
    if model.startswith(("gpt-", "o1", "o3", "o4")):
        return "openai"
    return "gemini"


def build_drawing_part(drawing_path: Path, provider: str = "gemini") -> Dict[str, Any]:
    """Encode drawing as text (SVG) or base64 binary (PNG/JPG/PDF) for Gemini, Anthropic, or OpenAI."""
    ext = drawing_path.suffix.lower()
    if ext in (".svg", ".txt"):  # .txt = text transcript of the drawing (reading-vs-reasoning test)
        label = "SVG" if ext == ".svg" else "TEXT TRANSCRIPT; NO IMAGE IS PROVIDED"
        txt = f"--- ENGINEERING DRAWING ({label}) ---\n{drawing_path.read_text(encoding='utf-8')}\n--- END DRAWING ---"
        if provider == "anthropic":
            return {"type": "text", "text": txt}
        if provider == "openai":
            return {"type": "input_text", "text": txt}
        return {"text": txt}

    mime_map = {
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".pdf": "application/pdf",
    }
    if ext not in mime_map:
        raise ValueError(f"Unsupported drawing format: {ext}. Use .svg, .png, .jpg, or .pdf.")
    b64 = base64.b64encode(drawing_path.read_bytes()).decode("ascii")
    mime = mime_map[ext]

    if provider == "anthropic":
        block_type = "document" if ext == ".pdf" else "image"
        return {
            "type": block_type,
            "source": {"type": "base64", "media_type": mime, "data": b64},
        }
    if provider == "openai":
        if ext == ".pdf":
            return {
                "type": "input_file",
                "filename": drawing_path.name,
                "file_data": f"data:{mime};base64,{b64}",
            }
        return {
            "type": "input_image",
            "image_url": f"data:{mime};base64,{b64}",
        }
    return {"inline_data": {"mime_type": mime, "data": b64}}


RATE_LIMIT_WAITS_S = (65, 90, 120)  # per-call waits after HTTP 429, so a per-minute quota can reset
# Some providers answer an empty prepaid balance with HTTP 429 too; waiting cannot fix that.
BILLING_MARKERS = ("credit_balance_exhausted", "insufficient_quota", "billing", "credits depleted")


def is_billing_error(msg: str) -> bool:
    return any(k in msg.lower() for k in BILLING_MARKERS)


def call_model(
    api_key: str,
    model: str,
    parts: List[Dict[str, Any]],
    temperature: float = 0.0,
    json_mode: bool = False,
) -> str:
    """call_model_once, resending the same request after a rate limit (HTTP 429).

    Retrying here, per stage, keeps earlier agentic stages' output. Retrying the whole run instead
    re-sends all three stages within a minute, which can never fit a low per-minute token quota.
    """
    for wait_s in RATE_LIMIT_WAITS_S:
        try:
            return call_model_once(api_key, model, parts, temperature, json_mode)
        except RuntimeError as exc:
            if "HTTP 429" not in str(exc) or is_billing_error(str(exc)):
                raise
            time.sleep(wait_s)
    return call_model_once(api_key, model, parts, temperature, json_mode)


def call_model_once(
    api_key: str,
    model: str,
    parts: List[Dict[str, Any]],
    temperature: float = 0.0,
    json_mode: bool = False,
) -> str:
    """Unified REST caller for Google Gemini, Anthropic Claude, and OpenAI.

    Note: `temperature` is only sent to Gemini; Claude and OpenAI run at their API defaults.
    """
    provider = detect_provider(model)
    if provider == "openai":
        content_blocks = []
        for p in parts:
            if "type" in p:
                content_blocks.append(p)
            elif "text" in p:
                content_blocks.append({"type": "input_text", "text": p["text"]})
        payload: Dict[str, Any] = {
            "model": model,
            "input": [{"role": "user", "content": content_blocks}],
        }
        if REASONING_EFFORT:
            payload["reasoning"] = {"effort": REASONING_EFFORT}
        req = urllib.request.Request(
            "https://api.openai.com/v1/responses",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=REQUEST_TIMEOUT_S) as resp:
                data = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"OpenAI API HTTP {e.code} for {model}: {body[:400]}") from e
        u = data.get("usage") or {}
        _record_usage("openai", model, u.get("input_tokens"), u.get("output_tokens"),
                      (u.get("output_tokens_details") or {}).get("reasoning_tokens"),
                      (u.get("input_tokens_details") or {}).get("cached_tokens"), data.get("status"))
        if data.get("output_text"):
            return str(data["output_text"]).strip()
        texts = []
        for item in data.get("output", []):
            if item.get("type") == "message":
                for c in item.get("content", []):
                    if c.get("type") in ("output_text", "text") and c.get("text"):
                        texts.append(c["text"])
        return "\n".join(texts).strip()

    if provider == "anthropic":
        content_blocks = []
        for p in parts:
            if "type" in p:
                content_blocks.append(p)
            elif "text" in p:
                content_blocks.append({"type": "text", "text": p["text"]})
        payload = {
            "model": model,
            "max_tokens": CLAUDE_MAX_TOKENS,
            "messages": [{"role": "user", "content": content_blocks}],
        }
        if REASONING_EFFORT:
            payload["output_config"] = {"effort": REASONING_EFFORT}
        req = urllib.request.Request(
            "https://api.anthropic.com/v1/messages",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "x-api-key": api_key,
                "anthropic-version": "2023-06-01",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=REQUEST_TIMEOUT_S) as resp:
                data = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"Anthropic API HTTP {e.code} for {model}: {body[:400]}") from e
        u = data.get("usage") or {}
        _record_usage("anthropic", model, (u.get("input_tokens") or 0) + (u.get("cache_creation_input_tokens") or 0)
                      + (u.get("cache_read_input_tokens") or 0), u.get("output_tokens"), None,
                      u.get("cache_read_input_tokens"), data.get("stop_reason"))
        texts = [b.get("text", "") for b in data.get("content", []) if b.get("type") == "text"]
        return "\n".join(texts).strip()

    # Google Gemini REST API
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
    if REASONING_EFFORT:
        raise ValueError("REASONING_EFFORT is not implemented for Gemini models")
    gen_cfg: Dict[str, Any] = {"temperature": temperature}
    if json_mode and not model.startswith("gemma"):
        gen_cfg["responseMimeType"] = "application/json"
    payload = {
        "contents": [{"role": "user", "parts": parts}],
        "generationConfig": gen_cfg,
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=REQUEST_TIMEOUT_S) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Gemini API HTTP {e.code} for {model}: {body[:400]}") from e

    m = data.get("usageMetadata") or {}
    _record_usage("gemini", model, m.get("promptTokenCount"), (m.get("candidatesTokenCount") or 0) + (m.get("thoughtsTokenCount") or 0),
                  m.get("thoughtsTokenCount"), m.get("cachedContentTokenCount"),
                  ((data.get("candidates") or [{}])[0] or {}).get("finishReason"))
    candidates = data.get("candidates", [])
    if not candidates:
        raise RuntimeError(f"No candidates returned by {model}: {json.dumps(data)[:300]}")
    text_parts = [p.get("text", "") for p in candidates[0].get("content", {}).get("parts", [])]
    return "\n".join(text_parts).strip()


# --------------------------------------------------------------------------------------
# Parsing helpers
# --------------------------------------------------------------------------------------

def extract_json_block(text: str) -> Dict[str, Any]:
    """Robustly parse JSON object from a model response (unwraps 1-item lists)."""
    text = text.strip()
    obj: Any = None
    try:
        obj = json.loads(text)
    except json.JSONDecodeError:
        m = re.search(r"```(?:json)?\s*([\{\[].*?[\}\]])\s*```", text, flags=re.DOTALL)
        if m:
            obj = json.loads(m.group(1))
        else:
            m2 = re.search(r"(\{.*\})", text, flags=re.DOTALL)
            if m2:
                obj = json.loads(m2.group(1))
    if isinstance(obj, list) and obj and isinstance(obj[0], dict):
        return obj[0]
    if isinstance(obj, dict):
        return obj
    raise ValueError(f"Could not parse JSON object from response:\n{text[:400]}")


def extract_python_block(text: str) -> str:
    m = re.search(r"```(?:python)?\s*(.*?)\s*```", text, flags=re.DOTALL)
    return m.group(1).strip() if m else text.strip()


def as_bool(value: Any, default: Optional[bool] = None) -> Optional[bool]:
    """Parse a model-supplied boolean. Strings like "false" are NOT truthy."""
    if isinstance(value, bool):
        return value
    if value is None:
        return default
    if isinstance(value, (int, float)):
        return bool(value)
    s = str(value).strip().lower()
    if s in ("true", "yes", "1", "valid"):
        return True
    if s in ("false", "no", "0", "invalid"):
        return False
    return default


def classify_error(exc: Exception) -> str:
    """Sort a failed run into how it should be handled and scored.

    "unparseable" - the model answered but gave no usable JSON: a wrong answer, not retried.
    "timeout"     - no response within REQUEST_TIMEOUT_S: retried once, then a wrong answer.
    "retry"       - rate limit, server or connection error: retried with back-off, then "api_error".
    "api_error"   - billing, auth, bad request and similar: excluded from accuracy, reported separately,
                    and rerun on the next invocation (these runs write no log).
    """
    msg = str(exc)
    if isinstance(exc, ValueError):  # includes json.JSONDecodeError from extract_json_block
        return "unparseable"
    if "No candidates returned" in msg:
        return "unparseable"
    m = re.search(r"HTTP (\d{3})", msg)
    if m:
        code = int(m.group(1))
        if is_billing_error(msg):
            return "api_error"
        return "retry" if code in (408, 429) or code >= 500 else "api_error"
    if isinstance(exc, TimeoutError) or "timed out" in msg.lower():
        return "timeout"
    # http.client.HTTPException covers IncompleteRead: the server dropped the connection mid-response
    if isinstance(exc, (urllib.error.URLError, ConnectionError, http.client.HTTPException)) or "reset" in msg.lower():
        return "retry"
    return "api_error"


def backoff_s(attempt: int) -> float:
    return min(120.0, 10.0 * 2 ** (attempt - 1))


def wilson_interval(k: int, n: int, z: float = 1.96) -> tuple:
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    h = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5)
    return ((c - h) / d, (c + h) / d)


def as_float(value: Any) -> Optional[float]:
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


# --------------------------------------------------------------------------------------
# Model-written code execution
# --------------------------------------------------------------------------------------

def run_generated_code(code: str, timeout_s: int = 20) -> Dict[str, Any]:
    """Run model-written Python in a throwaway directory with an empty environment (so no API
    keys are visible), isolated interpreter mode (-I) and a time limit.

    This is isolation, not a security sandbox: the code still runs as the current user.
    """
    with tempfile.TemporaryDirectory(prefix="gdt_solver_") as td:
        script = Path(td) / "solver.py"
        script.write_text(code, encoding="utf-8")
        env = {"PATH": "/usr/bin:/bin", "PYTHONDONTWRITEBYTECODE": "1"}
        try:
            proc = subprocess.run(
                [sys.executable, "-I", str(script)],
                cwd=td,
                env=env,
                capture_output=True,
                text=True,
                timeout=timeout_s,
            )
            return {"stdout": proc.stdout.strip(), "stderr": proc.stderr.strip(), "returncode": proc.returncode}
        except subprocess.TimeoutExpired:
            return {"stdout": "", "stderr": f"TIMEOUT: solver did not finish within {timeout_s}s", "returncode": -1}


# --------------------------------------------------------------------------------------
# Evaluation modes
# --------------------------------------------------------------------------------------

def run_direct_mode(
    api_key: str,
    model: str,
    drawing_part: Dict[str, Any],
    task_prompt: str,
    validity: bool = False,
    checklist: bool = False,
) -> Dict[str, Any]:
    prompt = f"{task_block(task_prompt, checklist)}\n\n{answer_schema(validity)}"
    raw = call_model(api_key, model, [drawing_part, {"text": prompt}], temperature=0.0, json_mode=True)
    return {"mode": "direct", "prompt": prompt, "parsed": extract_json_block(raw), "raw": raw}


def run_agentic_mode(
    api_key: str,
    model: str,
    drawing_part: Dict[str, Any],
    task_prompt: str,
    validity: bool = False,
    checklist: bool = False,
) -> Dict[str, Any]:
    task = task_block(task_prompt, checklist)

    # Stage 1: extraction from the drawing
    validity_line = (
        f"\nAlso record anything that bears on whether the drawing is valid. Valid means: {VALIDITY_DEFINITION}."
        if validity
        else ""
    )
    s1_prompt = f"""STAGE 1 (GD&T EXTRACTION):
Inspect the engineering drawing. Extract every part, feature, datum, basic dimension, size tolerance, reference dimension and feature control frame (with any modifiers), and the mating interfaces between parts. Separate the dimensions that are in the loop for Gap G from those that are not.{validity_line}

Task:
{task}

Return structured JSON only."""
    s1_raw = call_model(api_key, model, [drawing_part, {"text": s1_prompt}], temperature=0.0, json_mode=True)

    # Stage 2: model-written solver, executed locally
    invalid_line = "\nIf the extraction shows the drawing is invalid, print INVALID and the defect instead." if validity else ""
    s2_prompt = f"""STAGE 2 (PYTHON SOLVER):
Using the Stage 1 extraction below, write a self-contained Python 3 script (standard library only) that computes the worst-case minimum and maximum of Gap G per ASME Y14.5. Print every contributor with its negative and positive excursion, then the nominal, worst-case minimum and worst-case maximum gap.{invalid_line}

Task:
{task}

Stage 1 extraction:
{s1_raw}

Return ONLY a ```python ... ``` code block."""
    s2_raw = call_model(api_key, model, [{"text": s2_prompt}], temperature=0.0, json_mode=False)
    py_code = extract_python_block(s2_raw)
    run = run_generated_code(py_code)

    # Stage 3: audit against the drawing, then final answer
    s3_prompt = f"""STAGE 3 (AUDIT AND FINAL ANSWER):
Audit the Stage 1 extraction and the Stage 2 solver against the drawing above and ASME Y14.5. Correct any extraction, sign or rule error you find, then give the final answer.

Task:
{task}

Stage 1 extraction:
{s1_raw}

Stage 2 Python code:
```python
{py_code}
```

Stage 2 stdout:
{run['stdout']}

Stage 2 stderr:
{run['stderr']}

{answer_schema(validity)}"""
    s3_raw = call_model(api_key, model, [drawing_part, {"text": s3_prompt}], temperature=0.0, json_mode=True)
    return {
        "mode": "agentic",
        "prompts": {"stage1": s1_prompt, "stage2": s2_prompt, "stage3": s3_prompt},
        "parsed": extract_json_block(s3_raw),
        "stage1_extraction": s1_raw,
        "stage2_code": py_code,
        "stage2_stdout": run["stdout"],
        "stage2_stderr": run["stderr"],
        "stage2_returncode": run["returncode"],
        "raw": s3_raw,
    }


def run_mode(
    mode: str,
    api_key: str,
    model: str,
    drawing_part: Dict[str, Any],
    task_prompt: str,
    validity: bool = False,
    checklist: bool = False,
) -> Dict[str, Any]:
    fn = run_direct_mode if mode == "direct" else run_agentic_mode
    return fn(api_key, model, drawing_part, task_prompt, validity=validity, checklist=checklist)


# --------------------------------------------------------------------------------------
# Grading
# --------------------------------------------------------------------------------------

def grade_result(parsed: Dict[str, Any], gt: Optional[Dict[str, Any]], tol: float = 0.005) -> Dict[str, Any]:
    if not gt:
        return {"graded": False}
    wc_gt = gt.get("worst_case") or gt.get("step_3_worst_case") or {}
    gt_min = float(wc_gt["min_gap"])
    gt_max = float(wc_gt["max_gap"])
    pred_min = as_float(parsed.get("wc_min_gap"))
    pred_max = as_float(parsed.get("wc_max_gap"))
    if pred_min is None or pred_max is None:
        return {"graded": True, "gt_min": gt_min, "gt_max": gt_max, "err_min_mm": None,
                "err_max_mm": None, "max_err_mm": None, "exact_pass": False}
    err_min = abs(pred_min - gt_min)
    err_max = abs(pred_max - gt_max)
    max_err = max(err_min, err_max)
    return {
        "graded": True,
        "gt_min": gt_min,
        "gt_max": gt_max,
        "err_min_mm": round(err_min, 4),
        "err_max_mm": round(err_max, 4),
        "max_err_mm": round(max_err, 4),
        "exact_pass": max_err <= tol + 1e-9,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Run blind GD&T stack-up evaluations via Gemini, Claude or OpenAI.")
    parser.add_argument("--drawing", required=True, help="Path to .svg, .png, .jpg, or .pdf drawing")
    parser.add_argument("--ground-truth", default=None, help="Optional path to ground_truth.json")
    parser.add_argument(
        "--prompt",
        default=(
            "Perform an ASME Y14.5-2018 worst-case tolerance stack-up on this drawing. Report the nominal, "
            "worst-case minimum and worst-case maximum of Gap G (mm), and whether the worst-case minimum "
            "meets the requirement stated on the drawing."
        ),
        help="Task prompt",
    )
    parser.add_argument(
        "--models",
        nargs="+",
        default=["gemini-4-hydrogen", "gemini-4-neon", "claude-sonnet-5-5", "claude-opus-5-5"],
        help="Model IDs to benchmark",
    )
    parser.add_argument("--modes", nargs="+", choices=["direct", "agentic"], default=["direct", "agentic"])
    parser.add_argument("--validity", action="store_true", help="Ask for is_valid_drawing / defect_reason")
    parser.add_argument("--checklist", action="store_true", help="Add the same domain checklist to both modes")
    parser.add_argument("--out-dir", default="prototype/results", help="Directory for JSON/CSV logs")
    args = parser.parse_args()

    drawing_path = Path(args.drawing)
    gt = json.loads(Path(args.ground_truth).read_text(encoding="utf-8")) if args.ground_truth else None
    out_dir = Path(args.out_dir) / drawing_path.stem
    out_dir.mkdir(parents=True, exist_ok=True)

    rows: List[Dict[str, Any]] = []
    for model in args.models:
        provider = detect_provider(model)
        api_key = load_api_key(provider)
        drawing_part = build_drawing_part(drawing_path, provider=provider)
        for mode in args.modes:
            print(f"Running {model} [{mode}] on {drawing_path.name}...", flush=True)
            t0 = time.time()
            try:
                res = run_mode(mode, api_key, model, drawing_part, args.prompt,
                               validity=args.validity, checklist=args.checklist)
                elapsed = round(time.time() - t0, 2)
                parsed = res["parsed"]
                grade = grade_result(parsed, gt)
                record = {
                    "drawing": drawing_path.name,
                    "modality": drawing_path.suffix.lstrip(".").lower(),
                    "model": model,
                    "mode": mode,
                    "checklist": args.checklist,
                    "elapsed_s": elapsed,
                    "wc_min": parsed.get("wc_min_gap"),
                    "wc_max": parsed.get("wc_max_gap"),
                    "passes_wc": parsed.get("passes_wc"),
                    "max_err_mm": grade.get("max_err_mm"),
                    "exact_pass": grade.get("exact_pass"),
                }
                rows.append(record)
                (out_dir / f"{model}_{mode}.json").write_text(
                    json.dumps({"record": record, "grade": grade, "result": res}, indent=2),
                    encoding="utf-8",
                )
                print(
                    f"  -> WC=[{record['wc_min']}, {record['wc_max']}] | "
                    f"err={record['max_err_mm']} mm | pass={record['exact_pass']} ({elapsed}s)"
                )
            except Exception as exc:
                print(f"  -> ERROR: {exc}")
                rows.append({"drawing": drawing_path.name, "model": model, "mode": mode, "error": str(exc)})

    csv_path = out_dir / "benchmark_results.csv"
    if rows:
        fieldnames = sorted({k for r in rows for k in r.keys()})
        with csv_path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)
        print(f"\nSaved summary CSV to {csv_path}")


if __name__ == "__main__":
    main()
