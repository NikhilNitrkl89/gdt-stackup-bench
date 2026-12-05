#!/usr/bin/env python3
"""
Generate a 5-problem Hard GD&T Stack-Up Benchmark Suite (GDT-HARD-001 through GDT-HARD-005).

Each problem tests 5 simultaneous ASME Y14.5-2018 traps:
  1. Unequally Disposed Profile of a Surface (Ⓤ) -> Asymmetric gap shift
  2. Datum Shift from Datum Feature of Size at MMB (B Ⓜ) using Virtual Condition
  3. Pin-in-Hole Radial Assembly Float at LMC/LMC (physically additive with Datum Shift)
  4. Lever-Arm Angular Amplification (Part 2 Pad Parallelism projected onto tall Tower H)
  5. ASME Y14.5 Rule #1 Envelope Absorption (Part 3 Wall Perpendicularity inside size envelope -> 0.000 mm)
  + Distractor non-loop dimensions.

Why trap 5 adds nothing (stated on the drawing as the analysis basis): Part 3's right face (datum G) has no
orientation control, so it is perfectly perpendicular to datum F, and it bears on a stop shoulder at most
0.50 mm high. The left face at the tip is then located by the actual local size of L3, whose limits (Rule #1)
already bound it, so the left-face perpendicularity is a refinement that adds 0.000 mm. The pad tilt is the
pad parallelism over the contact span; the pad is as wide as the tower, so the span is unambiguous.

Exports for each problem:
  - <id>_vector.svg  (SVG given to models as text in the direct_vector condition)
  - <id>_visual.svg  (same drawing, rasterized to <id>_raster.png by rasterize_suite.py)
  - ground_truth.json (exact deterministic Worst-Case & contributor breakdown)

Benchmark v2 change: v1's _vector.svg carried an extra "assembly interface & requirements" box that the
raster did not, so the vector/raster comparison mixed format with information content. In v2 both
files hold the same drawing. XML comments are stripped. The drawing now states the analysis basis and the
stop-shoulder height (0.50 max), the tower width equals the v1 pad width (L1 is increased by the same amount,
so the nominal gap is unchanged) and the pad is as wide as the tower, the tower height and pad width carry
tolerances, the gap is defined at the top of the tower and wall S1 is stated to extend above it, the datum B symbol on the bore's feature control frame has its triangle, and the untoleranced
"pin axis & stop face ⊥ to datum C" note is removed (those surfaces are perfect under the analysis basis).
Answers are unchanged from v1.
"""

from __future__ import annotations

import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import List

# Same wording as ANALYSIS_BASIS_LINES in generate_full_suite.py (checked by test_offline.py).
ANALYSIS_BASIS_LINES = [
    "ANALYSIS BASIS: 2D, FIRST-ORDER WORST-CASE STACK IN THE PLANE OF THE VIEW; PARTS ARE RIGID.",
    "OUT-OF-PLANE MOTION AND ROTATION ABOUT PINS ARE PREVENTED BY FEATURES NOT SHOWN.",
    "SURFACES WITH NO FORM OR ORIENTATION CONTROL ARE PERFECT IN FORM AND ORIENTATION.",
]
ANALYSIS_BASIS = " ".join(ANALYSIS_BASIS_LINES)


@dataclass
class HardProblemSpec:
    problem_id: str
    L1_basic: float
    Db_nom: float
    Db_tol: float
    perp_b_mmc: float
    profile_total: float
    profile_outward: float  # value after Ⓤ (adds material -> reduces Gap G)
    Dp_nom: float
    Dp_tol: float
    L2_nom: float
    L2_tol: float
    pad_width: float
    pad_parallelism: float
    tower_height: float
    L3_nom: float
    L3_tol: float
    wall_perp: float
    min_req_gap: float


# v2: L3_nom equals the v1 pad width (so the tilt contact span, and the tilt, match v1) and L1_basic is
# raised by the same amount, so the nominal gap and all contributors, and therefore the answers, match v1.
# The pad width equals the tower width, so the tilt contact span is the same whichever one is used
# (a wider pad made models divide by the pad width; v2.1 lesson).
SUITE: List[HardProblemSpec] = [
    HardProblemSpec(
        problem_id="GDT-HARD-001",
        L1_basic=55.00, Db_nom=12.00, Db_tol=0.05, perp_b_mmc=0.04,
        profile_total=0.40, profile_outward=0.10,
        Dp_nom=11.85, Dp_tol=0.03,
        L2_nom=15.00, L2_tol=0.10, pad_width=30.00, pad_parallelism=0.06,
        tower_height=75.00, L3_nom=30.00, L3_tol=0.12, wall_perp=0.08,
        min_req_gap=9.40,  # WC min = 9.345 -> FAIL
    ),
    HardProblemSpec(
        problem_id="GDT-HARD-002",
        L1_basic=55.00, Db_nom=14.00, Db_tol=0.06, perp_b_mmc=0.06,
        profile_total=0.50, profile_outward=0.15,
        Dp_nom=13.80, Dp_tol=0.04,
        L2_nom=18.00, L2_tol=0.12, pad_width=25.00, pad_parallelism=0.05,
        tower_height=80.00, L3_nom=25.00, L3_tol=0.15, wall_perp=0.10,
        min_req_gap=11.10,  # WC min = 11.160 -> PASS
    ),
    HardProblemSpec(
        problem_id="GDT-HARD-003",
        L1_basic=53.00, Db_nom=10.00, Db_tol=0.05, perp_b_mmc=0.05,
        profile_total=0.44, profile_outward=0.32,  # Majority outward! (adds 0.32, removes 0.12)
        Dp_nom=9.82, Dp_tol=0.03,
        L2_nom=16.00, L2_tol=0.08, pad_width=24.00, pad_parallelism=0.06,
        tower_height=72.00, L3_nom=24.00, L3_tol=0.10, wall_perp=0.06,
        min_req_gap=12.20,  # WC min = 12.130 -> FAIL
    ),
    HardProblemSpec(
        problem_id="GDT-HARD-004",
        L1_basic=66.00, Db_nom=16.00, Db_tol=0.08, perp_b_mmc=0.04,
        profile_total=0.36, profile_outward=0.08,
        Dp_nom=15.80, Dp_tol=0.04,
        L2_nom=21.00, L2_tol=0.15, pad_width=32.00, pad_parallelism=0.08,
        tower_height=96.00, L3_nom=32.00, L3_tol=0.14, wall_perp=0.08,
        min_req_gap=12.10,  # WC min = 12.130 -> PASS
    ),
    HardProblemSpec(
        problem_id="GDT-HARD-005",
        L1_basic=44.50, Db_nom=12.50, Db_tol=0.06, perp_b_mmc=0.06,
        profile_total=0.30, profile_outward=0.25,  # Heavily outward!
        Dp_nom=12.30, Dp_tol=0.03,
        L2_nom=14.00, L2_tol=0.10, pad_width=20.00, pad_parallelism=0.04,
        tower_height=70.00, L3_nom=20.00, L3_tol=0.12, wall_perp=0.08,
        min_req_gap=9.80,  # WC min = 9.655 -> FAIL
    ),
]


def compute_gt(s: HardProblemSpec) -> dict:
    Db_mmc = round(s.Db_nom - s.Db_tol, 4)
    Db_lmc = round(s.Db_nom + s.Db_tol, 4)
    vc_b = round(Db_mmc - s.perp_b_mmc, 4)

    Dp_mmc = round(s.Dp_nom + s.Dp_tol, 4)
    Dp_lmc = round(s.Dp_nom - s.Dp_tol, 4)
    assert vc_b > Dp_mmc, f"{s.problem_id}: VC_B ({vc_b}) must exceed MMC_pin ({Dp_mmc})"
    assert s.wall_perp < 2 * s.L3_tol, f"{s.problem_id}: wall_perp must be < 2*L3_tol for Rule #1"
    assert abs(s.pad_width - s.L3_nom) < 1e-9, f"{s.problem_id}: pad width must equal the tower width"

    profile_inward = round(s.profile_total - s.profile_outward, 4)
    datum_shift_radial = round((Db_lmc - vc_b) / 2.0, 4)
    radial_float_lmc = round((Db_lmc - Dp_lmc) / 2.0, 4)
    # tilt contact span = tower base width L3 = pad width
    lever_ratio = round(s.tower_height / s.L3_nom, 4)
    tilt_tip_shift = round(s.pad_parallelism * (s.tower_height / s.L3_nom), 4)

    g_nom = round(s.L1_basic - s.L2_nom - s.L3_nom, 4)
    neg_exc = round(
        s.profile_outward + datum_shift_radial + radial_float_lmc + s.L2_tol + tilt_tip_shift + s.L3_tol,
        4,
    )
    pos_exc = round(
        profile_inward + datum_shift_radial + radial_float_lmc + s.L2_tol + tilt_tip_shift + s.L3_tol,
        4,
    )
    g_min = round(g_nom - neg_exc, 4)
    g_max = round(g_nom + pos_exc, 4)

    return {
        "problem_id": s.problem_id,
        "standard": "ASME Y14.5-2018",
        "analysis_basis": ANALYSIS_BASIS,
        "notes": ("Part 3 wall perpendicularity adds 0: Part 3 right face (no orientation control) is perfect per the "
                  "analysis basis and bears on a stop shoulder at most 0.50 mm high, so the left face at the tip is located "
                  "by the actual local size of L3 (Rule #1). Pad tilt = pad parallelism / contact span (tower width L3) x tower "
                  "height. A tilt toward the shoulder moves contact to its top and lowers the maximum gap by at most "
                  "0.50 x tilt (<= 0.0013 mm); the key uses the worst case (low-shoulder limit)."),
        "spec": asdict(s),
        "gdt_limits": {
            "Datum_B_MMC": Db_mmc,
            "Datum_B_LMC": Db_lmc,
            "Datum_B_VC_MMB": vc_b,
            "Pin_MMC": Dp_mmc,
            "Pin_LMC": Dp_lmc,
            "lever_ratio": lever_ratio,
        },
        "contributors_wc": [
            {"link": f"Part 1 Wall S1 Profile ({s.profile_total:.2f} U {s.profile_outward:.2f})", "neg_mm": -s.profile_outward, "pos_mm": +profile_inward},
            {"link": f"Part 1 Datum B Shift at LMC (VC {vc_b:.2f})", "neg_mm": -datum_shift_radial, "pos_mm": +datum_shift_radial},
            {"link": "Part 1-2 Pin-in-Hole Radial Float (LMC/LMC)", "neg_mm": -radial_float_lmc, "pos_mm": +radial_float_lmc},
            {"link": f"Part 2 Linear L2 ({s.L2_nom:.2f} ±{s.L2_tol:.2f})", "neg_mm": -s.L2_tol, "pos_mm": +s.L2_tol},
            {"link": f"Part 2 Pad Parallelism Lever-Arm ({s.pad_parallelism:.2f}/{s.L3_nom:.2f}*{s.tower_height:.2f})", "neg_mm": -tilt_tip_shift, "pos_mm": +tilt_tip_shift},
            {"link": f"Part 3 Width L3 ({s.L3_nom:.2f} ±{s.L3_tol:.2f})", "neg_mm": -s.L3_tol, "pos_mm": +s.L3_tol},
            {"link": f"Part 3 Wall Perp ({s.wall_perp:.2f} | F) [Rule #1 Absorbed]", "neg_mm": 0.0, "pos_mm": 0.0},
        ],
        "worst_case": {
            "nominal_gap": g_nom,
            "total_neg_excursion": -neg_exc,
            "total_pos_excursion": +pos_exc,
            "min_gap": g_min,
            "max_gap": g_max,
            "min_required_gap": s.min_req_gap,
            "passes_wc": g_min >= s.min_req_gap,
        },
    }


def render_svg(s: HardProblemSpec) -> str:
    W, H = 1220, 860
    g_nom = s.L1_basic - s.L2_nom - s.L3_nom

    # Minimal realistic drawing notes block only (no hints about Rule #1 or mating prose)
    hint_box = f'''
  <rect x="690" y="110" width="500" height="235" fill="#ffffff" stroke="#0f172a" stroke-width="1.2"/>
  <text x="706" y="136" class="sub">GENERAL NOTES (UNLESS OTHERWISE SPECIFIED):</text>
  <text x="706" y="158" class="note">1. INTERPRET DRAWING PER ASME Y14.5-2018. UNITS: mm.</text>
  <text x="706" y="176" class="note">2. BREAK ALL SHARP EDGES 0.25 MAX.</text>
  <text x="706" y="194" class="note">3. PART 3 BASE (DATUM F) SITS FLAT ON THE PART 2 PAD; PART 3 RIGHT</text>
  <text x="706" y="210" class="note">   FACE BEARS ON THE STOP SHOULDER. SHOULDER HEIGHT ABOVE THE PAD</text>
  <text x="706" y="226" class="note">   IS 0.50 MAX. WALL S1 EXTENDS ABOVE THE TOP OF PART 3.</text>
  <text x="706" y="244" class="note" font-weight="700">4. FUNCTIONAL SPEC: TIP GAP G ≥ {s.min_req_gap:.2f} mm (WC).</text>
  <text x="706" y="262" class="note">5. REFERENCE DIMENSIONS SHOWN IN PARENTHESES: ({g_nom:.2f}).</text>
  <text x="706" y="280" class="note">6. ANALYSIS BASIS: 2D, FIRST-ORDER WORST-CASE STACK IN THE PLANE OF</text>
  <text x="706" y="296" class="note">   THE VIEW; PARTS ARE RIGID. OUT-OF-PLANE MOTION AND ROTATION ABOUT</text>
  <text x="706" y="312" class="note">   PINS ARE PREVENTED BY FEATURES NOT SHOWN. SURFACES WITH NO FORM OR</text>
  <text x="706" y="328" class="note">   ORIENTATION CONTROL ARE PERFECT IN FORM AND ORIENTATION.</text>
'''

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <defs>
    <marker id="arrow" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1.5 L 10 5 L 0 8.5 z" fill="#111"/>
    </marker>
    <marker id="arrow-red" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1.5 L 10 5 L 0 8.5 z" fill="#b91c1c"/>
    </marker>
    <style>
      .border {{ fill: #ffffff; stroke: #0f172a; stroke-width: 2.5; }}
      .inner {{ fill: none; stroke: #0f172a; stroke-width: 1; }}
      .p1 {{ fill: #e2e8f0; stroke: #0f172a; stroke-width: 2; }}
      .p2 {{ fill: #dbeafe; stroke: #1e3a8a; stroke-width: 2; }}
      .p3 {{ fill: #fef3c7; stroke: #92400e; stroke-width: 2; }}
      .hole {{ fill: #ffffff; stroke: #0f172a; stroke-width: 1.8; }}
      .cl {{ stroke: #475569; stroke-width: 1; stroke-dasharray: 10 4 2 4; }}
      .dim {{ stroke: #111; stroke-width: 1.2; }}
      .ext {{ stroke: #334155; stroke-width: 0.9; }}
      .gap {{ stroke: #b91c1c; stroke-width: 1.8; }}
      .title {{ font-family: Arial, sans-serif; font-size: 16px; font-weight: 700; fill: #0f172a; }}
      .sub {{ font-family: Arial, sans-serif; font-size: 13px; font-weight: 700; fill: #1e293b; }}
      .txt {{ font-family: Arial, sans-serif; font-size: 12px; font-weight: 600; fill: #0f172a; }}
      .gap-txt {{ font-family: Arial, sans-serif; font-size: 13.5px; font-weight: 700; fill: #b91c1c; }}
      .note {{ font-family: Arial, sans-serif; font-size: 11px; fill: #1e293b; }}
      .fcf {{ fill: #ffffff; stroke: #0f172a; stroke-width: 1.3; }}
      .fcf-t {{ font-family: Arial, sans-serif; font-size: 12px; font-weight: 700; fill: #0f172a; }}
    </style>
  </defs>

  <rect x="10" y="10" width="{W-20}" height="{H-20}" class="border"/>
  <rect x="18" y="18" width="{W-36}" height="{H-36}" class="inner"/>

  <text x="34" y="45" class="title">ENGINEERING ASSEMBLY DRAWING — {s.problem_id} (OPTICAL SENSOR TOWER)</text>
  <line x1="18" y1="56" x2="{W-18}" y2="56" stroke="#0f172a" stroke-width="1"/>

  <text x="34" y="80" class="sub">SECTION A-A: 3-PART ASSEMBLED VIEW (TIP CLEARANCE GAP G AT THE TOP OF PART 3)</text>

  <path d="M 160 110 L 210 110 L 210 265 L 620 265 L 620 325 L 160 325 Z" class="p1"/>
  <rect x="485" y="265" width="46" height="60" class="hole"/>
  <line x1="508" y1="245" x2="508" y2="340" class="cl"/>

  <path d="M 295 230 L 420 230 L 420 224 L 580 224 L 580 265 L 528 265 L 528 315 L 488 315 L 488 265 L 295 265 Z" class="p2"/>
  <rect x="295" y="110" width="125" height="120" class="p3"/>

  <text x="545" y="302" class="txt">PART 1: BASE</text>
  <text x="430" y="248" class="txt" fill="#1e3a8a">PART 2: ADAPTER</text>
  <text x="305" y="175" class="txt" fill="#92400e">PART 3: TOWER</text>
  <text x="166" y="210" class="txt">WALL S1</text>

  <line x1="210" y1="110" x2="210" y2="88" stroke="#b91c1c" stroke-width="1" stroke-dasharray="3 3"/>
  <line x1="295" y1="110" x2="295" y2="88" stroke="#b91c1c" stroke-width="1" stroke-dasharray="3 3"/>
  <line x1="212" y1="98" x2="293" y2="98" class="gap" marker-start="url(#arrow-red)" marker-end="url(#arrow-red)"/>
  <text x="252" y="92" text-anchor="middle" class="gap-txt">GAP G</text>

  <line x1="295" y1="110" x2="255" y2="110" class="ext"/>
  <line x1="295" y1="230" x2="255" y2="230" class="ext"/>
  <line x1="262" y1="112" x2="262" y2="228" class="dim" marker-start="url(#arrow)" marker-end="url(#arrow)"/>
  <text x="250" y="174" text-anchor="end" class="txt">H = {s.tower_height:.2f}</text>

  {hint_box}

  <line x1="18" y1="355" x2="{W-18}" y2="355" stroke="#0f172a" stroke-width="1.2"/>
  <line x1="435" y1="355" x2="435" y2="770" stroke="#0f172a" stroke-width="1"/>
  <line x1="830" y1="355" x2="830" y2="770" stroke="#0f172a" stroke-width="1"/>

  <!-- DETAIL 1: PART 1 -->
  <text x="34" y="380" class="sub">DETAIL 1: PART 1 — BASE HOUSING</text>
  <path d="M 55 460 L 95 460 L 95 595 L 385 595 L 385 655 L 55 655 Z" class="p1"/>
  <rect x="275" y="595" width="42" height="60" class="hole"/>
  <line x1="296" y1="575" x2="296" y2="675" class="cl"/>

  <line x1="385" y1="595" x2="412" y2="595" class="ext"/>
  <polygon points="398,595 392,583 404,583" fill="#0f172a"/>
  <rect x="387" y="560" width="22" height="22" class="fcf"/>
  <text x="398" y="576" text-anchor="middle" class="fcf-t">A</text>

  <line x1="95" y1="525" x2="296" y2="525" class="dim" marker-start="url(#arrow)" marker-end="url(#arrow)"/>
  <line x1="296" y1="575" x2="296" y2="515" class="ext"/>
  <rect x="166" y="512" width="58" height="22" class="fcf"/>
  <text x="195" y="528" text-anchor="middle" class="fcf-t">{s.L1_basic:.2f}</text>

  <polyline points="95,480 120,425 140,425" fill="none" stroke="#0f172a" stroke-width="1.2" marker-start="url(#arrow)"/>
  <text x="144" y="420" class="txt">WALL S1 (INNER FACE)</text>
  <g transform="translate(135, 428)">
    <rect x="0" y="0" width="26" height="24" class="fcf"/>
    <text x="13" y="17" text-anchor="middle" class="fcf-t">⌒</text>
    <rect x="26" y="0" width="118" height="24" class="fcf"/>
    <text x="85" y="17" text-anchor="middle" class="fcf-t">{s.profile_total:.2f} Ⓤ {s.profile_outward:.2f}</text>
    <rect x="144" y="0" width="24" height="24" class="fcf"/>
    <text x="156" y="17" text-anchor="middle" class="fcf-t">A</text>
    <rect x="168" y="0" width="44" height="24" class="fcf"/>
    <text x="190" y="17" text-anchor="middle" class="fcf-t">B Ⓜ</text>
  </g>

  <polyline points="275,630 245,695 225,695" fill="none" stroke="#0f172a" stroke-width="1.2" marker-start="url(#arrow)"/>
  <text x="40" y="692" class="txt">Ø{s.Db_nom:.2f} ±{s.Db_tol:.2f} THRU</text>
  <g transform="translate(40, 700)">
    <rect x="0" y="0" width="24" height="24" class="fcf"/>
    <text x="12" y="17" text-anchor="middle" class="fcf-t">⊥</text>
    <rect x="24" y="0" width="84" height="24" class="fcf"/>
    <text x="66" y="17" text-anchor="middle" class="fcf-t">Ø{s.perp_b_mmc:.2f} Ⓜ</text>
    <rect x="108" y="0" width="24" height="24" class="fcf"/>
    <text x="120" y="17" text-anchor="middle" class="fcf-t">A</text>
  </g>
  <polygon points="172,705 172,719 183,712" fill="#0f172a"/>
  <line x1="183" y1="712" x2="195" y2="712" class="ext"/>
  <rect x="195" y="700" width="24" height="24" class="fcf"/>
  <text x="207" y="717" text-anchor="middle" class="fcf-t">B</text>
  <text x="40" y="752" class="note">OVERALL L = 110.0 ±0.5  |  BASE THICK = 22.0 ±0.2</text>

  <!-- DETAIL 2: PART 2 -->
  <text x="455" y="380" class="sub">DETAIL 2: PART 2 — ADAPTER PLATE</text>
  <path d="M 475 510 L 605 510 L 605 502 L 765 502 L 765 555 L 710 555 L 710 615 L 672 615 L 672 555 L 475 555 Z" class="p2"/>
  <line x1="691" y1="470" x2="691" y2="635" class="cl"/>

  <line x1="475" y1="555" x2="452" y2="555" class="ext"/>
  <polygon points="462,555 456,568 468,568" fill="#0f172a"/>
  <rect x="451" y="568" width="22" height="22" class="fcf"/>
  <text x="462" y="584" text-anchor="middle" class="fcf-t">C</text>

  <line x1="605" y1="502" x2="605" y2="442" class="ext"/>
  <line x1="691" y1="470" x2="691" y2="442" class="ext"/>
  <line x1="607" y1="452" x2="689" y2="452" class="dim" marker-start="url(#arrow)" marker-end="url(#arrow)"/>
  <text x="648" y="445" text-anchor="middle" class="txt">{s.L2_nom:.2f} ±{s.L2_tol:.2f}</text>

  <line x1="475" y1="510" x2="475" y2="470" class="ext"/>
  <line x1="605" y1="502" x2="605" y2="470" class="ext"/>
  <line x1="477" y1="480" x2="603" y2="480" class="dim" marker-start="url(#arrow)" marker-end="url(#arrow)"/>
  <text x="540" y="474" text-anchor="middle" class="txt">PAD W = {s.pad_width:.2f} ±0.10</text>

  <polyline points="530,510 515,425 535,425" fill="none" stroke="#0f172a" stroke-width="1.2" marker-start="url(#arrow)"/>
  <g transform="translate(535, 412)">
    <rect x="0" y="0" width="26" height="24" class="fcf"/>
    <text x="13" y="17" text-anchor="middle" class="fcf-t">//</text>
    <rect x="26" y="0" width="46" height="24" class="fcf"/>
    <text x="49" y="17" text-anchor="middle" class="fcf-t">{s.pad_parallelism:.2f}</text>
    <rect x="72" y="0" width="24" height="24" class="fcf"/>
    <text x="84" y="17" text-anchor="middle" class="fcf-t">C</text>
  </g>

  <line x1="672" y1="615" x2="672" y2="652" class="ext"/>
  <line x1="710" y1="615" x2="710" y2="652" class="ext"/>
  <line x1="674" y1="642" x2="708" y2="642" class="dim" marker-start="url(#arrow)" marker-end="url(#arrow)"/>
  <text x="691" y="666" text-anchor="middle" class="txt">Ø{s.Dp_nom:.2f} ±{s.Dp_tol:.2f}</text>
  <text x="455" y="725" class="note">THICK = 14.0 ±0.15.</text>

  <!-- DETAIL 3: PART 3 -->
  <text x="850" y="380" class="sub">DETAIL 3: PART 3 — SENSOR TOWER</text>
  <rect x="935" y="460" width="135" height="190" class="p3"/>

  <line x1="935" y1="460" x2="935" y2="420" class="ext"/>
  <line x1="1070" y1="460" x2="1070" y2="420" class="ext"/>
  <line x1="937" y1="430" x2="1068" y2="430" class="dim" marker-start="url(#arrow)" marker-end="url(#arrow)"/>
  <text x="1002" y="423" text-anchor="middle" class="txt">{s.L3_nom:.2f} ±{s.L3_tol:.2f}</text>

  <line x1="1070" y1="460" x2="1120" y2="460" class="ext"/>
  <line x1="1070" y1="650" x2="1120" y2="650" class="ext"/>
  <line x1="1110" y1="462" x2="1110" y2="648" class="dim" marker-start="url(#arrow)" marker-end="url(#arrow)"/>
  <text x="1118" y="560" class="txt">{s.tower_height:.2f} ±0.20</text>

  <line x1="1002" y1="650" x2="1002" y2="682" class="ext"/>
  <polygon points="1002,650 996,662 1008,662" fill="#0f172a"/>
  <rect x="991" y="662" width="22" height="22" class="fcf"/>
  <text x="1002" y="678" text-anchor="middle" class="fcf-t">F</text>

  <line x1="1070" y1="610" x2="1102" y2="610" class="ext"/>
  <polygon points="1070,610 1082,604 1082,616" fill="#0f172a"/>
  <rect x="1082" y="599" width="22" height="22" class="fcf"/>
  <text x="1093" y="615" text-anchor="middle" class="fcf-t">G</text>

  <polyline points="935,540 905,540 905,580" fill="none" stroke="#0f172a" stroke-width="1.2" marker-start="url(#arrow)"/>
  <g transform="translate(848, 580)">
    <rect x="0" y="0" width="24" height="24" class="fcf"/>
    <text x="12" y="17" text-anchor="middle" class="fcf-t">⊥</text>
    <rect x="24" y="0" width="44" height="24" class="fcf"/>
    <text x="46" y="17" text-anchor="middle" class="fcf-t">{s.wall_perp:.2f}</text>
    <rect x="68" y="0" width="24" height="24" class="fcf"/>
    <text x="80" y="17" text-anchor="middle" class="fcf-t">F</text>
  </g>

  <line x1="18" y1="770" x2="{W-18}" y2="770" stroke="#0f172a" stroke-width="1.5"/>
  <text x="34" y="800" class="txt">DWG NO: {s.problem_id}  |  ASME Y14.5-2018  |  UNITS: mm  |  THIRD ANGLE PROJECTION</text>
  <text x="34" y="824" class="note">TARGET: HORIZONTAL TIP CLEARANCE GAP G AT THE TOP OF PART 3  |  REQ: G ≥ {s.min_req_gap:.2f} mm</text>
</svg>
'''
    return re.sub(r"[ \t]*<!--.*?-->\n?", "", svg, flags=re.S)


def render_transcript(s: HardProblemSpec) -> str:
    """The drawing as text (reading-vs-reasoning test): what is drawn, never what it means."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from generate_full_suite import format_transcript

    g_nom = s.L1_basic - s.L2_nom - s.L3_nom
    return format_transcript(
        f"ENGINEERING ASSEMBLY DRAWING — {s.problem_id} (OPTICAL SENSOR TOWER)",
        "SECTION A-A: 3-PART ASSEMBLED VIEW (TIP CLEARANCE GAP G AT THE TOP OF PART 3)",
        [
            ("GEOMETRY AS DRAWN (ASSEMBLED VIEW)", [
                'Part 1 ("PART 1: BASE") is a horizontal base with a tall wall at its left end, labelled "WALL S1". To the right of '
                "the wall the top of the base is flat. A vertical bore goes down into the base near its right end (centre line drawn).",
                'Part 2 ("PART 2: ADAPTER") is a plate resting on the top of the Part 1 base, with a cylindrical pin projecting down '
                "from its underside into the Part 1 bore. Its top surface is a lower pad at the left and, to the right of the pad, a "
                "slightly raised shoulder whose left-facing step face ends the pad.",
                'Part 3 ("PART 3: TOWER"), a tall rectangular block, sits on the Part 2 pad. Its right face touches the shoulder step '
                "face; its left face is to the right of Wall S1, with open space between them.",
                'Gap G (red dimension "GAP G") is the horizontal distance between the inner (right-hand) face of Wall S1 and the left '
                "face of Part 3, at the top of Part 3.",
                f"H = {s.tower_height:.2f}: height of Part 3, shown in the assembled view without a tolerance.",
            ]),
            ("GENERAL NOTES (UNLESS OTHERWISE SPECIFIED) (VERBATIM)", [
                "1. INTERPRET DRAWING PER ASME Y14.5-2018. UNITS: mm.",
                "2. BREAK ALL SHARP EDGES 0.25 MAX.",
                "3. PART 3 BASE (DATUM F) SITS FLAT ON THE PART 2 PAD; PART 3 RIGHT FACE BEARS ON THE STOP SHOULDER. "
                "SHOULDER HEIGHT ABOVE THE PAD IS 0.50 MAX. WALL S1 EXTENDS ABOVE THE TOP OF PART 3.",
                f"4. FUNCTIONAL SPEC: TIP GAP G ≥ {s.min_req_gap:.2f} mm (WC).",
                f"5. REFERENCE DIMENSIONS SHOWN IN PARENTHESES: ({g_nom:.2f}).",
                "6. " + ANALYSIS_BASIS,
            ]),
            ("DETAIL 1: PART 1 — BASE HOUSING", [
                "Datum feature symbol A on the bottom face of Part 1.",
                f"[BASIC {s.L1_basic:.2f}]: from the inner face of Wall S1 to the bore centre line.",
                f'Label "WALL S1 (INNER FACE)" with [profile of a surface | {s.profile_total:.2f} Ⓤ {s.profile_outward:.2f} | A | B Ⓜ], '
                "leader to the inner face of Wall S1.",
                f'Callout "Ø{s.Db_nom:.2f} ±{s.Db_tol:.2f} THRU" with [perpendicularity | Ø{s.perp_b_mmc:.2f} Ⓜ | A], leader to the bore. '
                "A datum feature symbol B is attached to the right end of this feature control frame.",
                'Text "OVERALL L = 110.0 ±0.5  |  BASE THICK = 22.0 ±0.2".',
            ]),
            ("DETAIL 2: PART 2 — ADAPTER PLATE", [
                "Datum feature symbol C on the bottom face of the plate.",
                f"PAD W = {s.pad_width:.2f} ±0.10: from the left end of Part 2 to the shoulder step face.",
                f"{s.L2_nom:.2f} ±{s.L2_tol:.2f}: from the shoulder step face to the pin centre line.",
                f"[parallelism | {s.pad_parallelism:.2f} | C], leader to the pad surface.",
                f"Ø{s.Dp_nom:.2f} ±{s.Dp_tol:.2f}: diameter of the pin.",
                'Text "THICK = 14.0 ±0.15."',
            ]),
            ("DETAIL 3: PART 3 — SENSOR TOWER", [
                f"{s.L3_nom:.2f} ±{s.L3_tol:.2f}: width of Part 3, left face to right face.",
                f"{s.tower_height:.2f} ±0.20: height of Part 3, bottom face to top face.",
                "Datum feature symbol F on the bottom face of Part 3; datum feature symbol G on its right face.",
                f"[perpendicularity | {s.wall_perp:.2f} | F], leader to the left face of Part 3.",
            ]),
        ],
        [
            f"TITLE BLOCK: DWG NO: {s.problem_id}  |  ASME Y14.5-2018  |  UNITS: mm  |  THIRD ANGLE PROJECTION",
            f"TARGET: HORIZONTAL TIP CLEARANCE GAP G AT THE TOP OF PART 3  |  REQ: G ≥ {s.min_req_gap:.2f} mm",
        ],
    )


def main() -> None:
    base_dir = Path(__file__).resolve().parent / "hard_suite"
    base_dir.mkdir(parents=True, exist_ok=True)
    manifest = []
    for spec in SUITE:
        pdir = base_dir / spec.problem_id
        pdir.mkdir(parents=True, exist_ok=True)
        gt = compute_gt(spec)
        svg = render_svg(spec)
        (pdir / f"{spec.problem_id}_vector.svg").write_text(svg, encoding="utf-8")
        (pdir / f"{spec.problem_id}_visual.svg").write_text(svg, encoding="utf-8")
        (pdir / "ground_truth.json").write_text(json.dumps(gt, indent=2), encoding="utf-8")
        (pdir / f"{spec.problem_id}_transcript.txt").write_text(render_transcript(spec), encoding="utf-8")
        manifest.append({
            "problem_id": spec.problem_id,
            "nominal": gt["worst_case"]["nominal_gap"],
            "wc_min": gt["worst_case"]["min_gap"],
            "wc_max": gt["worst_case"]["max_gap"],
            "req": spec.min_req_gap,
            "passes_wc": gt["worst_case"]["passes_wc"],
        })
        print(
            f"{spec.problem_id}: Nom={gt['worst_case']['nominal_gap']:.3f}, "
            f"WC=[{gt['worst_case']['min_gap']:.3f}, {gt['worst_case']['max_gap']:.3f}], "
            f"Req>={spec.min_req_gap:.2f} -> {'PASS' if gt['worst_case']['passes_wc'] else 'FAIL'}"
        )
    (base_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
