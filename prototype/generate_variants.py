#!/usr/bin/env python3
"""Problem variants (benchmark v2): the original drawing designs with new dimensions and tolerances.

Purpose: statistical power (more problems; the problem is the unit of analysis) and resistance to memorisation.
Each variant is drawn by the same builder as its original, so drawing layout, notes, task prompt, text transcript
and answer-key formula are the original's; only the numbers change. A model that has the design's reasoning right
should solve every variant of it, so variants also measure consistency across isomorphic problems.

Sampling is seeded (reproducible) and constrained so every variant is physically valid: nominal gap > 0, the pin
assembles (hole virtual condition > pin MMC), perpendicularity is smaller than the size tolerance it sits in, the
tilt projection has at most 3 decimals, and the requirement sits close to the worst-case minimum so that about
half of the variants pass. The two invalid designs keep their defects (missing spacer width; flatness with an
MMC modifier and a pin that cannot assemble).

Output: prototype/variant_suite/<ID>/ (<ID>_visual.svg, ground_truth.json with template + parameters, prompt.txt,
transcript.txt) and manifest.json. Then rasterize:  python3 -I prototype/rasterize_suite.py prototype/variant_suite
"""
from __future__ import annotations

import json
import random
import shutil
import sys
import tempfile
from dataclasses import asdict
from pathlib import Path

PROTO = Path(__file__).resolve().parent
sys.path.insert(0, str(PROTO))
import generate_full_suite as gfs  # noqa: E402
import generate_hard_suite as ghs  # noqa: E402

OUT = PROTO / "variant_suite"
SEED = 20261204
COUNTS = {"CAT1": 20, "CAT2": 20, "CAT3": 20, "CAT4": 20, "CAT5": 30, "CAT6A": 10, "CAT6B": 10}


class Sampler:
    def __init__(self, seed: int):
        self.rng = random.Random(seed)

    def grid(self, lo: float, hi: float, step: float) -> float:
        return round(lo + step * self.rng.randint(0, int(round((hi - lo) / step))), 4)

    def choice(self, seq):
        return self.rng.choice(list(seq))

    def requirement(self, wc_min: float) -> float:
        """A requirement within 0.15 mm of the worst-case minimum, never equal to it (about half pass)."""
        return round(wc_min + self.choice([-0.15, -0.10, -0.05, -0.02, 0.02, 0.05, 0.10, 0.15]), 2)


def sample_cat1(s: Sampler) -> dict:
    B, C, D, g = s.grid(10, 25, 0.5), s.grid(20, 40, 0.5), s.grid(8, 20, 0.5), s.grid(4, 10, 0.5)
    p = dict(A=round(B + C + D + g, 2), tA=s.choice([0.10, 0.15, 0.20, 0.25]), B=B, tB=s.choice([0.04, 0.05, 0.08, 0.10]),
             C=C, tC=s.choice([0.08, 0.10, 0.12, 0.15]), D=D, tD=s.choice([0.03, 0.05, 0.08]))
    p["req"] = s.requirement(g - (p["tA"] + p["tB"] + p["tC"] + p["tD"]))
    return p


def sample_cat2(s: Sampler) -> dict:
    L2, ratio, g = s.choice([20, 24, 25, 28, 30, 32, 35, 36, 38, 40]), s.choice([2.0, 2.5, 3.0, 3.5]), s.grid(10, 20, 0.5)
    p = dict(L1=round(L2 + g, 2), tL1=s.choice([0.08, 0.10, 0.12, 0.15]), par=s.choice([0.03, 0.04, 0.05, 0.06, 0.08]),
             H=round(L2 * ratio, 2), L2=float(L2), tL2=s.choice([0.08, 0.10, 0.12, 0.15]), perp=s.choice([0.05, 0.06, 0.08, 0.10]))
    p["req"] = s.requirement(g - (p["tL1"] + p["tL2"] + p["par"] * ratio))
    return p


def sample_cat3(s: Sampler) -> dict:
    L2, g = s.grid(18, 40, 0.5), s.grid(8, 20, 0.5)
    tot = s.choice([0.20, 0.24, 0.30, 0.36, 0.40, 0.50])
    out = s.choice([round(k * 0.02, 2) for k in range(1, int(round(tot / 0.02))) if abs(k * 0.02 - tot / 2) > 1e-9])
    p = dict(L1=round(L2 + g, 2), prof_tot=tot, prof_out=out, L2=L2, tL2=s.choice([0.08, 0.10, 0.12, 0.15]),
             pos_rfs=s.choice([0.10, 0.12, 0.16, 0.20, 0.25, 0.30]))
    p["req"] = s.requirement(g - (out + p["pos_rfs"] / 2 + p["tL2"]))
    return p


def sample_cat4(s: Sampler) -> dict:
    Dh, tDh, pos, tDp = s.grid(8, 16, 0.05), s.choice([0.05, 0.08, 0.10, 0.12]), s.choice([0.10, 0.15, 0.20, 0.24, 0.30]), s.choice([0.02, 0.03, 0.04, 0.05])
    vc_h = Dh - tDh - pos
    Dp = round(vc_h - tDp - s.choice([0.10, 0.15, 0.20, 0.25, 0.30]), 2)
    L2, g = s.grid(20, 40, 0.5), s.grid(10, 20, 0.5)
    p = dict(L1=round(L2 + g, 2), Dh=Dh, tDh=tDh, pos_mmc=pos, L2=L2, tL2=s.choice([0.08, 0.10, 0.12, 0.15]), Dp=Dp, tDp=tDp)
    assert vc_h > Dp + tDp
    p["req"] = s.requirement(g - (p["tL2"] + pos / 2 + tDh + ((Dh + tDh) - (Dp - tDp)) / 2))
    return p


def sample_cat5(s: Sampler, pid: str) -> ghs.HardProblemSpec:
    Db, Db_tol, perp_b, Dp_tol = s.grid(10, 16, 0.5), s.choice([0.04, 0.05, 0.06, 0.08]), s.choice([0.03, 0.04, 0.05, 0.06]), s.choice([0.02, 0.03, 0.04])
    Dp = round(Db - Db_tol - perp_b - Dp_tol - s.choice([0.02, 0.04, 0.06, 0.08, 0.10]), 2)
    L3 = s.choice([20, 24, 25, 28, 30, 32])
    ratio = s.choice([r for r in (2.5, 3.0, 3.5) if L3 * r < 100])  # "H = 100.00" would run into Wall S1 in the assembled view
    L2, g = s.grid(12, 22, 0.5), s.grid(8, 14, 0.5)
    tot = s.choice([0.30, 0.36, 0.40, 0.44, 0.50])
    out = s.choice([round(k * 0.02, 2) for k in range(1, int(round(tot / 0.02))) if abs(k * 0.02 - tot / 2) > 1e-9])
    spec = ghs.HardProblemSpec(
        problem_id=pid, L1_basic=round(L2 + L3 + g, 2), Db_nom=Db, Db_tol=Db_tol, perp_b_mmc=perp_b,
        profile_total=tot, profile_outward=out, Dp_nom=Dp, Dp_tol=Dp_tol, L2_nom=L2, L2_tol=s.choice([0.08, 0.10, 0.12, 0.15]),
        pad_width=float(L3), pad_parallelism=s.choice([0.04, 0.05, 0.06, 0.08]), tower_height=round(L3 * ratio, 2),
        L3_nom=float(L3), L3_tol=s.choice([0.10, 0.12, 0.14, 0.15]), wall_perp=s.choice([0.06, 0.08, 0.10]), min_req_gap=0.0)
    spec.min_req_gap = s.requirement(ghs.compute_gt(spec)["worst_case"]["min_gap"])
    return spec


def sample_cat6a(s: Sampler) -> dict:
    cav = s.grid(40, 70, 0.5)
    return dict(cav=cav, tcav=s.choice([0.10, 0.15, 0.20]), gear=s.grid(15, 30, 0.5), tgear=s.choice([0.05, 0.08, 0.10]),
                req=s.grid(1, 4, 0.5), overall=round(cav + s.choice([16, 20, 24]), 2))


def sample_cat6b(s: Sampler) -> dict:
    L2, g = s.grid(20, 30, 0.5), s.grid(10, 20, 0.5)
    Dh, tDh, pos, tDp = s.grid(8, 14, 0.05), s.choice([0.08, 0.10]), s.choice([0.15, 0.20, 0.25]), 0.05
    hole_mmc = Dh - tDh
    Dp = round(hole_mmc + s.choice([0.10, 0.15, 0.20, 0.25]) - tDp, 2)  # pin MMC > hole MMC > hole VC: cannot assemble
    return dict(L1=round(L2 + g, 2), L2=L2, flat=s.choice([0.03, 0.05, 0.08]), Dh=Dh, tDh=tDh, pos=pos, Dp=Dp, tDp=tDp,
                req=round(g - 1.0, 2))


def substitute(text: str, pairs: list) -> str:
    """Replace exact strings via unique placeholders (so a new value never gets replaced again).
    The transcript's first line explains the notation with an example number and is left alone."""
    head, sep, body = text.partition("\n") if text.startswith(gfs.TRANSCRIPT_INTRO) else ("", "", text)
    for i, (old, _) in enumerate(pairs):
        assert old in body, f"{old!r} not found"
        body = body.replace(old, f"\x00{i}\x00")
    for i, (_, new) in enumerate(pairs):
        body = body.replace(f"\x00{i}\x00", new)
    return head + sep + body


def write_from_template(src_pid: str, vid: str, pairs: list, gt_update: dict, params: dict, src_root: Path) -> dict:
    src, dst = src_root / src_pid, OUT / vid
    dst.mkdir(parents=True, exist_ok=True)
    pairs = pairs + [(src_pid, vid)]
    (dst / f"{vid}_visual.svg").write_text(substitute((src / f"{src_pid}_visual.svg").read_text(encoding="utf-8"), pairs), encoding="utf-8")
    (dst / "transcript.txt").write_text(substitute((src / "transcript.txt").read_text(encoding="utf-8"), pairs), encoding="utf-8")
    gt = {**json.loads((src / "ground_truth.json").read_text(encoding="utf-8")), **gt_update, "problem_id": vid}
    (dst / "ground_truth.json").write_text(json.dumps(gt, indent=2), encoding="utf-8")
    (dst / "prompt.txt").write_text(gfs.task_prompt(vid), encoding="utf-8")
    return {"problem_id": vid, "category": gt["category"], "dir": vid}


def main() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    s = Sampler(SEED)
    manifest = []

    # Cats 1-4: the original builders, writing into the variant directory
    gfs.OUT_ROOT = OUT
    samplers = {"CAT1": ("cat1", sample_cat1), "CAT2": ("cat2", sample_cat2), "CAT3": ("cat3", sample_cat3), "CAT4": ("cat4", sample_cat4)}
    for key, (template, fn) in samplers.items():
        for i in range(1, COUNTS[key] + 1):
            vid, params = f"V-{key}-{i:02d}", fn(s)
            manifest.append(gfs.BUILDERS[template](vid, **params))
            gt_path = OUT / vid / "ground_truth.json"
            gt_path.write_text(json.dumps({**json.loads(gt_path.read_text(encoding="utf-8")), "template": template, "params": params,
                                           "seed": SEED}, indent=2), encoding="utf-8")

    # Cat 5: the hard-suite builder
    for i in range(1, COUNTS["CAT5"] + 1):
        vid = f"V-CAT5-{i:02d}"
        spec = sample_cat5(s, vid)
        gt = {**ghs.compute_gt(spec), "category": "Cat 5: Multi-Part Coupled (5 Traps)", "is_valid_drawing": True,
              "template": "cat5", "params": asdict(spec), "seed": SEED}
        d = OUT / vid
        d.mkdir(parents=True, exist_ok=True)
        (d / f"{vid}_visual.svg").write_text(ghs.render_svg(spec), encoding="utf-8")
        (d / "transcript.txt").write_text(ghs.render_transcript(spec), encoding="utf-8")
        (d / "ground_truth.json").write_text(json.dumps(gt, indent=2), encoding="utf-8")
        (d / "prompt.txt").write_text(gfs.task_prompt(vid), encoding="utf-8")
        manifest.append({"problem_id": vid, "category": gt["category"], "dir": vid})

    # Cat 6: the two invalid originals with new numbers (their builders are fixed drawings)
    with tempfile.TemporaryDirectory() as td:
        gfs.OUT_ROOT = Path(td)
        gfs.build_cat6_adversarial()
        for i in range(1, COUNTS["CAT6A"] + 1):
            p = sample_cat6a(s)
            pairs = [("CAVITY = 50.00 ±0.15", f"CAVITY = {p['cav']:.2f} ±{p['tcav']:.2f}"),
                     ("GEAR WIDTH = 22.00 ±0.10", f"GEAR WIDTH = {p['gear']:.2f} ±{p['tgear']:.2f}"),
                     ("≥ 2.00 mm", f"≥ {p['req']:.2f} mm"), ("70.00 ±0.40", f"{p['overall']:.2f} ±0.40")]
            manifest.append(write_from_template("CAT6-01", f"V-CAT6A-{i:02d}", pairs, {"template": "cat6a", "params": p, "seed": SEED}, p, Path(td)))
        for i in range(1, COUNTS["CAT6B"] + 1):
            p = sample_cat6b(s)
            hole_mmc, hole_vc, pin_mmc = round(p["Dh"] - p["tDh"], 4), round(p["Dh"] - p["tDh"] - p["pos"], 4), round(p["Dp"] + p["tDp"], 4)
            pairs = [("0.05 Ⓜ", f"{p['flat']:.2f} Ⓜ"), ("Ø0.20 Ⓜ", f"Ø{p['pos']:.2f} Ⓜ"),
                     ("Ø10.05 ±0.10 THRU", f"Ø{p['Dh']:.2f} ±{p['tDh']:.2f} THRU"), ("Ø10.10 ±0.05", f"Ø{p['Dp']:.2f} ±{p['tDp']:.2f}"),
                     ("40.00", f"{p['L1']:.2f}"), ("L2 = 25.00 ±0.10", f"L2 = {p['L2']:.2f} ±0.10"),
                     ("≥ 14.00 mm", f"≥ {p['req']:.2f} mm"), ("(15.00 REF)", f"({p['L1'] - p['L2']:.2f} REF)")]
            desc = (f"Two defects: (1) Illegal MMC modifier Ⓜ on planar surface flatness [⏥ {p['flat']:.2f} Ⓜ] (not a feature of "
                    f"size), and (2) Pin MMC ({pin_mmc}) > Hole VC ({hole_vc}) and even > Hole MMC ({hole_mmc}), causing worst-case interference.")
            manifest.append(write_from_template("CAT6-02", f"V-CAT6B-{i:02d}", pairs,
                                                {"template": "cat6b", "params": p, "seed": SEED, "defect_description": desc}, p, Path(td)))
    gfs.OUT_ROOT = PROTO / "full_suite"

    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    valid = [json.loads((OUT / m["dir"] / "ground_truth.json").read_text(encoding="utf-8")) for m in manifest]
    passes = sum(1 for g in valid if g.get("is_valid_drawing", True) and g["worst_case"]["passes_wc"])
    n_valid = sum(1 for g in valid if g.get("is_valid_drawing", True))
    print(f"Generated {len(manifest)} variants in {OUT} ({n_valid} valid, of which {passes} meet their requirement; "
          f"{len(manifest) - n_valid} invalid)")


if __name__ == "__main__":
    main()
