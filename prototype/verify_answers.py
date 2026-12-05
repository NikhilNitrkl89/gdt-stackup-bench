#!/usr/bin/env python3
"""Independent check of every answer key (originals and variants). No API calls.

The answer keys come from closed-form contributor sums (generate_full_suite.py, generate_hard_suite.py). This
script recomputes each worst case a second way: it places the parts at every combination of their tolerance
limits (corner enumeration), builds the gap from the actual geometry, including the exact rotation of a block
tilted by the pad parallelism (sin/cos, not the small-angle sum), and takes the extreme gaps. It checks:
  - which limits act together (e.g. position bonus and pin float both peak at the hole's LMC),
  - signs (e.g. the profile's Ⓤ share that adds material narrows the gap),
  - the lever-arm projection of the tilt.
It does not re-decide conventions stated on the drawings (analysis basis; tilt over the block's contact width;
perpendicularity bounded by the size limits); those are for expert review.
Invalid variants are checked for their defect instead.

Usage: python3 -I prototype/verify_answers.py
"""
from __future__ import annotations

import itertools
import json
import math
import sys
from pathlib import Path

PROTO = Path(__file__).resolve().parent
sys.path.insert(0, str(PROTO))
import generate_full_suite as gfs  # noqa: E402
import generate_hard_suite as ghs  # noqa: E402

TOL = 0.002  # mm; exact trigonometry vs. first-order key differs by < 0.001 mm on these problems


def pm(nom: float, t: float) -> tuple:
    return (nom - t, nom + t)


def extremes(gaps) -> tuple:
    g = list(gaps)
    return (min(g), max(g))


def tilted_left_top_x(pivot_x: float, width_top: float, height: float, theta: float) -> float:
    """x of a block's top-left corner when it pivots on its bottom-right corner by theta (positive leans left)."""
    return pivot_x - width_top * math.cos(theta) - height * math.sin(theta)


def cat1(p):
    return extremes(A - B - C - D for A, B, C, D in itertools.product(pm(p["A"], p["tA"]), pm(p["B"], p["tB"]), pm(p["C"], p["tC"]), pm(p["D"], p["tD"])))


def cat2(p):
    th = p["par"] / p["L2"]  # tilt over the block's contact width
    return extremes(tilted_left_top_x(L1, w, H, t) for L1, w, H, t in itertools.product(
        pm(p["L1"], p["tL1"]), pm(p["L2"], p["tL2"]), pm(p["H"], 0.20), (-th, th)))


def cat3(p):
    wall = (-(p["prof_tot"] - p["prof_out"]), p["prof_out"])  # + = wall face moves into the gap (adds material)
    return extremes(p["L1"] + eb - L2 - ew for eb, L2, ew in itertools.product(pm(0, p["pos_rfs"] / 2), pm(p["L2"], p["tL2"]), wall))


def cat4(p):
    mmc_h = p["Dh"] - p["tDh"]
    gaps = []
    for h, d, L2 in itertools.product(pm(p["Dh"], p["tDh"]), pm(p["Dp"], p["tDp"]), pm(p["L2"], p["tL2"])):
        pos = (p["pos_mmc"] + (h - mmc_h)) / 2  # bonus grows as the hole departs from MMC
        flt = (h - d) / 2                       # pin floats in the actual hole
        gaps += [p["L1"] + e + f - L2 for e in (-pos, pos) for f in (-flt, flt)]
    return extremes(gaps)


def cat5(p):
    vc_b = p["Db_nom"] - p["Db_tol"] - p["perp_b_mmc"]
    th = p["pad_parallelism"] / p["L3_nom"]
    wall = (-(p["profile_total"] - p["profile_outward"]), p["profile_outward"])
    gaps = []
    for b, d, L2, L3, H, t, ew in itertools.product(pm(p["Db_nom"], p["Db_tol"]), pm(p["Dp_nom"], p["Dp_tol"]), pm(p["L2_nom"], p["L2_tol"]),
                                                    pm(p["L3_nom"], p["L3_tol"]), pm(p["tower_height"], 0.20), (-th, th), wall):
        for shift in (-(b - vc_b) / 2, (b - vc_b) / 2):      # datum B (bore) referenced at MMB
            for flt in (-(b - d) / 2, (b - d) / 2):          # pin float in the actual bore
                shoulder = p["L1_basic"] + shift + flt - L2
                gaps.append(tilted_left_top_x(shoulder, L3, H, t) - ew)
    return extremes(gaps)


CHECK = {"cat1": cat1, "cat2": cat2, "cat3": cat3, "cat4": cat4, "cat5": cat5}


def problems():
    """(problem id, template, params, ground truth) for every problem with parameters."""
    for pid, (template, params) in gfs.ORIGINAL_PARAMS.items():
        yield pid, template, params, json.loads((PROTO / "full_suite" / pid / "ground_truth.json").read_text(encoding="utf-8"))
    for spec in ghs.SUITE:
        yield spec.problem_id, "cat5", ghs.asdict(spec), json.loads((PROTO / "hard_suite" / spec.problem_id / "ground_truth.json").read_text(encoding="utf-8"))
    for pid, src in (("CAT5-01", "GDT-HARD-001"), ("CAT5-02", "GDT-HARD-003")):
        gt = json.loads((PROTO / "full_suite" / pid / "ground_truth.json").read_text(encoding="utf-8"))
        yield pid, "cat5", gt["spec"], gt
    vdir = PROTO / "variant_suite"
    if vdir.exists():
        for m in json.loads((vdir / "manifest.json").read_text(encoding="utf-8")):
            gt = json.loads((vdir / m["dir"] / "ground_truth.json").read_text(encoding="utf-8"))
            yield m["problem_id"], gt["template"], gt["params"], gt


def check_invalid(template: str, p: dict, gt: dict, pdir: Path) -> str:
    if gt.get("is_valid_drawing", True):
        return "invalid template but key says valid"
    if template == "cat6a":
        tr = (pdir / "transcript.txt").read_text(encoding="utf-8")
        return "" if "width of Part 2" not in tr and "SPACER =" not in tr else "spacer width is present"
    hole_mmc, hole_vc, pin_mmc = p["Dh"] - p["tDh"], p["Dh"] - p["tDh"] - p["pos"], p["Dp"] + p["tDp"]
    return "" if pin_mmc > hole_mmc > hole_vc else "pin can assemble"


def main() -> int:
    worst, bad, n = 0.0, [], 0
    for pid, template, params, gt in problems():
        n += 1
        if template in ("cat6a", "cat6b"):
            err = check_invalid(template, params, gt, PROTO / "variant_suite" / pid)
            if err:
                bad.append(f"{pid}: {err}")
            continue
        lo, hi = CHECK[template](params)
        wc = gt["worst_case"]
        d = max(abs(lo - wc["min_gap"]), abs(hi - wc["max_gap"]))
        worst = max(worst, d)
        if d > TOL or (wc["min_gap"] >= wc["min_required_gap"]) != wc["passes_wc"]:
            bad.append(f"{pid}: key [{wc['min_gap']}, {wc['max_gap']}] vs corners [{lo:.4f}, {hi:.4f}]")
    print(f"Checked {n} answer keys; largest difference from corner enumeration {worst:.4f} mm (allowed {TOL}).")
    for b in bad:
        print("  MISMATCH", b)
    print("ALL ANSWER KEYS AGREE" if not bad else f"{len(bad)} MISMATCHES")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
