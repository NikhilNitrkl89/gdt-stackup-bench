#!/usr/bin/env python3
"""
Full 6-Category Synthetic GD&T Tolerance Stack-Up Benchmark Suite Generator (12 Problems: 2 per Category).

Categories (ASME Y14.5-2018, visual-only SVGs ready for 2x PNG rasterization):
  - Cat 1 (CAT1-01, CAT1-02): 1D Linear Coordinate Stack-Up (4-part axial assembly + distractors)
  - Cat 2 (CAT2-01, CAT2-02): Form & Orientation in Loops (Pad Parallelism Lever-Arm + Rule #1 Envelope)
  - Cat 3 (CAT3-01, CAT3-02): Position & Profile at RFS (Basic Dim + RFS Position + Unequal Profile Ⓤ)
  - Cat 4 (CAT4-01, CAT4-02): Modifiers (MMC Bonus Tolerance + Pin-in-Hole Radial Float at LMC)
  - Cat 5 (CAT5-01, CAT5-02): Multi-Part Coupled Hard Assembly (5 Simultaneous Traps — reuses Hard 001 & 003)
  - Cat 6 (CAT6-01, CAT6-02): Adversarial / Invalid Drawings (Missing Dim & Illegal Ⓜ on Flatness / Interference)

Benchmark v2 changes (v1 is archived in prototype/archive/v1/):
  - title blocks no longer name the category or the trap being tested (e.g. "ADVERSARIAL", "RULE #1")
  - every problem uses the same task prompt (no category-specific hints or "audit" instructions)
  - XML comments (which described the intended answers) are stripped from the SVGs
  - Cat 3 identifies datum features A and B with datum feature symbols and a basic dimension from B
  - Answers are unchanged from v1.

Run generate_hard_suite.py first (Cat 5 copies two hard-suite problems), then this script,
then rasterize_suite.py prototype/full_suite.
"""

from __future__ import annotations

import json
import re
import shutil
from pathlib import Path

PROTO = Path(__file__).resolve().parent
OUT_ROOT = PROTO / "full_suite"
HARD_ROOT = PROTO / "hard_suite"


def task_prompt(pid: str) -> str:
    """One task text for every problem, so the prompt never signals the category."""
    return (
        f"Perform an ASME Y14.5-2018 worst-case tolerance stack-up for Gap G on drawing {pid}. "
        "Report the nominal gap, the worst-case minimum and maximum of Gap G (mm), and whether the "
        "worst-case minimum meets the requirement stated on the drawing."
    )


# Modelling conventions printed on every synthetic drawing (identical wording everywhere, so it is
# not a category cue). They make each problem well posed: without them, surfaces that carry no
# orientation control are unbounded under a strict reading of Y14.5, and the answer key is not unique.
ANALYSIS_BASIS_LINES = [
    "ANALYSIS BASIS: 2D, FIRST-ORDER WORST-CASE STACK IN THE PLANE OF THE VIEW; PARTS ARE RIGID.",
    "OUT-OF-PLANE MOTION AND ROTATION ABOUT PINS ARE PREVENTED BY FEATURES NOT SHOWN.",
    "SURFACES WITH NO FORM OR ORIENTATION CONTROL ARE PERFECT IN FORM AND ORIENTATION.",
]
ANALYSIS_BASIS = " ".join(ANALYSIS_BASIS_LINES)
ANALYSIS_BASIS_SVG = "".join(
    f'  <text x="34" y="{592 + 14 * i}" class="note" font-size="10">{line}</text>\n'
    for i, line in enumerate(ANALYSIS_BASIS_LINES)
)

SVG_HEADER = '''<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="720" viewBox="0 0 1100 720">
  <defs>
    <marker id="arrow" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1.5 L 10 5 L 0 8.5 z" fill="#111"/>
    </marker>
    <marker id="arrow-red" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1.5 L 10 5 L 0 8.5 z" fill="#b91c1c"/>
    </marker>
    <style>
      .border { fill: #ffffff; stroke: #0f172a; stroke-width: 2.5; }
      .inner { fill: none; stroke: #0f172a; stroke-width: 1; }
      .p1 { fill: #e2e8f0; stroke: #0f172a; stroke-width: 2; }
      .p2 { fill: #dbeafe; stroke: #1e3a8a; stroke-width: 2; }
      .p3 { fill: #fef3c7; stroke: #92400e; stroke-width: 2; }
      .p4 { fill: #dcfce7; stroke: #166534; stroke-width: 2; }
      .hole { fill: #ffffff; stroke: #0f172a; stroke-width: 1.8; }
      .cl { stroke: #475569; stroke-width: 1; stroke-dasharray: 10 4 2 4; }
      .dim { stroke: #111; stroke-width: 1.2; }
      .ext { stroke: #334155; stroke-width: 0.9; }
      .gap { stroke: #b91c1c; stroke-width: 1.8; }
      .title { font-family: Arial, sans-serif; font-size: 15px; font-weight: 700; fill: #0f172a; }
      .sub { font-family: Arial, sans-serif; font-size: 13px; font-weight: 700; fill: #1e293b; }
      .txt { font-family: Arial, sans-serif; font-size: 12px; font-weight: 600; fill: #0f172a; }
      .gap-txt { font-family: Arial, sans-serif; font-size: 13.5px; font-weight: 700; fill: #b91c1c; }
      .note { font-family: Arial, sans-serif; font-size: 11px; fill: #1e293b; }
      .fcf { fill: #ffffff; stroke: #0f172a; stroke-width: 1.3; }
      .fcf-t { font-family: Arial, sans-serif; font-size: 12px; font-weight: 700; fill: #0f172a; }
    </style>
  </defs>
  <rect x="10" y="10" width="1080" height="700" class="border"/>
  <rect x="18" y="18" width="1064" height="684" class="inner"/>
'''


def strip_comments(svg: str) -> str:
    return re.sub(r"[ \t]*<!--.*?-->\n?", "", svg, flags=re.S)


# --------------------------------------------------------------------------------------
# Text transcripts (reading-vs-reasoning test): the same drawing as text, so a model given the
# transcript cannot misread it. A transcript states what is drawn (shapes, which features each
# dimension spans, what each leader points to, notes verbatim) and never what it means.
# --------------------------------------------------------------------------------------
TRANSCRIPT_INTRO = (
    "TEXT TRANSCRIPT OF THE DRAWING. It lists the geometry as drawn and every dimension, tolerance, "
    "feature control frame, datum feature symbol and note on the drawing, with the feature each one "
    "applies to. Feature control frames are written [symbol name | tolerance and modifiers | datums]; "
    "a dimension in a box (basic dimension) is written [BASIC 40.00]."
)


def format_transcript(title: str, view: str, sections: list, footer: list) -> str:
    lines = [TRANSCRIPT_INTRO, "", f"TITLE: {title}", f"VIEW: {view}"]
    for head, items in sections:
        lines += ["", f"{head}:"] + [f"- {it}" for it in items]
    lines += [""] + footer
    return "\n".join(lines) + "\n"


def synthetic_footer(pid: str) -> list:
    return [f"PRINTED BELOW THE VIEW: {ANALYSIS_BASIS}", f"TITLE BLOCK: DWG NO: {pid}  |  ASME Y14.5-2018  |  UNITS: mm"]


def save_problem(pid: str, category: str, svg: str, gt: dict, transcript: str) -> dict:
    pdir = OUT_ROOT / pid
    pdir.mkdir(parents=True, exist_ok=True)
    svg_path = pdir / f"{pid}_visual.svg"
    svg = svg.replace("</svg>", ANALYSIS_BASIS_SVG + "</svg>")
    svg_path.write_text(strip_comments(svg), encoding="utf-8")
    gt = {**gt, "analysis_basis": ANALYSIS_BASIS}
    (pdir / "ground_truth.json").write_text(json.dumps(gt, indent=2), encoding="utf-8")
    (pdir / "prompt.txt").write_text(task_prompt(pid), encoding="utf-8")
    (pdir / "transcript.txt").write_text(transcript, encoding="utf-8")
    return {"problem_id": pid, "category": category, "dir": pid}


def build_cat1(pid: str, A: float, tA: float, B: float, tB: float, C: float, tC: float, D: float, tD: float, req: float) -> dict:
    """Category 1: 4-Part 1D Axial Linear Stack-Up (Housing Cavity A minus Spacer B, Gear C, Washer D)."""
    g_nom = round(A - B - C - D, 4)
    half = round(tA + tB + tC + tD, 4)
    g_min, g_max = round(g_nom - half, 4), round(g_nom + half, 4)
    svg = SVG_HEADER + f'''
  <text x="34" y="45" class="title">ENGINEERING ASSEMBLY DRAWING — {pid}: 4-PART AXIAL GEARBOX HOUSING</text>
  <line x1="18" y1="56" x2="1082" y2="56" stroke="#0f172a" stroke-width="1"/>
  <text x="34" y="82" class="sub">ASSEMBLED SECTION VIEW — FIND AXIAL END-PLAY CLEARANCE GAP G (mm)</text>

  <!-- Housing U-cavity (Part 1) -->
  <path d="M 100 160 L 150 160 L 150 310 L 660 310 L 660 160 L 710 160 L 710 360 L 100 360 Z" class="p1"/>
  <!-- Part 2: Spacer B -->
  <rect x="150" y="190" width="140" height="120" class="p2"/>
  <text x="220" y="255" text-anchor="middle" class="txt">PART 2: SPACER</text>
  <!-- Part 3: Gear C -->
  <rect x="290" y="175" width="210" height="135" class="p3"/>
  <text x="395" y="245" text-anchor="middle" class="txt">PART 3: GEAR</text>
  <!-- Part 4: Washer D -->
  <rect x="500" y="195" width="110" height="115" class="p4"/>
  <text x="555" y="255" text-anchor="middle" class="txt">PART 4</text>
  <text x="405" y="342" text-anchor="middle" class="txt">PART 1: HOUSING CAVITY</text>

  <!-- Gap G -->
  <line x1="610" y1="195" x2="610" y2="120" stroke="#b91c1c" stroke-width="1" stroke-dasharray="3 3"/>
  <line x1="660" y1="160" x2="660" y2="120" stroke="#b91c1c" stroke-width="1" stroke-dasharray="3 3"/>
  <line x1="612" y1="132" x2="658" y2="132" class="gap" marker-start="url(#arrow-red)" marker-end="url(#arrow-red)"/>
  <text x="635" y="122" text-anchor="middle" class="gap-txt">GAP G</text>

  <!-- Housing Cavity Width A -->
  <line x1="150" y1="360" x2="150" y2="415" class="ext"/>
  <line x1="660" y1="360" x2="660" y2="415" class="ext"/>
  <line x1="152" y1="405" x2="658" y2="405" class="dim" marker-start="url(#arrow)" marker-end="url(#arrow)"/>
  <text x="405" y="398" text-anchor="middle" class="txt">CAVITY A = {A:.2f} ±{tA:.2f}</text>

  <!-- Overall Housing Distractor -->
  <line x1="100" y1="360" x2="100" y2="455" class="ext"/>
  <line x1="710" y1="360" x2="710" y2="455" class="ext"/>
  <line x1="102" y1="445" x2="708" y2="445" class="dim" marker-start="url(#arrow)" marker-end="url(#arrow)"/>
  <text x="405" y="438" text-anchor="middle" class="txt">OVERALL = {A+20.0:.2f} ±0.50</text>

  <!-- Part widths B, C, D -->
  <line x1="150" y1="190" x2="150" y2="145" class="ext"/>
  <line x1="290" y1="190" x2="290" y2="145" class="ext"/>
  <line x1="152" y1="155" x2="288" y2="155" class="dim" marker-start="url(#arrow)" marker-end="url(#arrow)"/>
  <text x="220" y="148" text-anchor="middle" class="txt">B = {B:.2f} ±{tB:.2f}</text>

  <line x1="290" y1="175" x2="290" y2="120" class="ext"/>
  <line x1="500" y1="175" x2="500" y2="120" class="ext"/>
  <line x1="292" y1="132" x2="498" y2="132" class="dim" marker-start="url(#arrow)" marker-end="url(#arrow)"/>
  <text x="395" y="124" text-anchor="middle" class="txt">C = {C:.2f} ±{tC:.2f}</text>

  <line x1="500" y1="195" x2="500" y2="155" class="ext"/>
  <line x1="610" y1="195" x2="610" y2="155" class="ext"/>
  <line x1="502" y1="165" x2="608" y2="165" class="dim" marker-start="url(#arrow)" marker-end="url(#arrow)"/>
  <text x="555" y="158" text-anchor="middle" class="txt">D = {D:.2f} ±{tD:.2f}</text>

  <!-- Notes Box -->
  <rect x="750" y="120" width="300" height="180" fill="#ffffff" stroke="#0f172a" stroke-width="1.2"/>
  <text x="765" y="146" class="sub">GENERAL NOTES:</text>
  <text x="765" y="170" class="note">1. ASME Y14.5-2018. UNITS: mm.</text>
  <text x="765" y="192" class="note">2. PARTS 2, 3, 4 STACK FLUSH AGAINST</text>
  <text x="765" y="208" class="note">   LEFT HOUSING WALL (ZERO GAP).</text>
  <text x="765" y="232" class="note" font-weight="700">3. SPEC: WC MIN GAP G ≥ {req:.2f} mm.</text>
  <text x="765" y="256" class="note">4. NOMINAL GAP: ({g_nom:.2f} REF).</text>
  <text x="765" y="278" class="note">5. HOUSING HEIGHT = 42.0 ±0.3 (REF).</text>

  <line x1="18" y1="635" x2="1082" y2="635" stroke="#0f172a" stroke-width="1.5"/>
  <text x="34" y="665" class="txt">DWG NO: {pid}  |  ASME Y14.5-2018  |  UNITS: mm</text>
</svg>'''
    gt = {
        "problem_id": pid,
        "category": "Cat 1: 1D Linear Coordinate",
        "is_valid_drawing": True,
        "worst_case": {"nominal_gap": g_nom, "min_gap": g_min, "max_gap": g_max, "min_required_gap": req, "passes_wc": g_min >= req},
    }
    transcript = format_transcript(
        f"ENGINEERING ASSEMBLY DRAWING — {pid}: 4-PART AXIAL GEARBOX HOUSING",
        "ASSEMBLED SECTION VIEW — FIND AXIAL END-PLAY CLEARANCE GAP G (mm)",
        [
            ("GEOMETRY AS DRAWN", [
                'Part 1 (labelled "PART 1: HOUSING CAVITY") is a U-shaped housing: a floor with a left wall and a right wall, open at the top.',
                'Inside the cavity, standing on the floor from left to right: Part 2 ("PART 2: SPACER"), Part 3 ("PART 3: GEAR") and Part 4 ("PART 4"). '
                "Part 2 touches the inner face of the left wall, and each part touches the next one.",
                'Gap G (red dimension "GAP G") is the horizontal distance from the right face of Part 4 to the inner face of the right housing wall.',
            ]),
            ("DIMENSIONS", [
                f"CAVITY A = {A:.2f} ±{tA:.2f}: from the inner face of the left wall to the inner face of the right wall of Part 1.",
                f"OVERALL = {A+20.0:.2f} ±0.50: from the outer face of the left wall to the outer face of the right wall of Part 1.",
                f"B = {B:.2f} ±{tB:.2f}: width of Part 2, left face to right face.",
                f"C = {C:.2f} ±{tC:.2f}: width of Part 3, left face to right face.",
                f"D = {D:.2f} ±{tD:.2f}: width of Part 4, left face to right face.",
            ]),
            ("GENERAL NOTES (VERBATIM)", [
                "1. ASME Y14.5-2018. UNITS: mm.",
                "2. PARTS 2, 3, 4 STACK FLUSH AGAINST LEFT HOUSING WALL (ZERO GAP).",
                f"3. SPEC: WC MIN GAP G ≥ {req:.2f} mm.",
                f"4. NOMINAL GAP: ({g_nom:.2f} REF).",
                "5. HOUSING HEIGHT = 42.0 ±0.3 (REF).",
            ]),
        ],
        synthetic_footer(pid),
    )
    return save_problem(pid, "Cat 1: 1D Linear Coordinate", svg, gt, transcript)


def build_cat2(pid: str, L1: float, tL1: float, par: float, H: float, L2: float, tL2: float, perp: float, req: float) -> dict:
    """Category 2: Form & Orientation in Loops (Pad Parallelism Lever-Arm + Rule #1 Perpendicularity Trap).

    Part 2 sits on the Part 1 pad across its full width L2 and bears on a stop at most 0.50 mm high. When the
    pad tilts the block toward the stop, contact moves up to the top of the stop and lowers the maximum gap
    by at most 0.50 x tilt (about 0.001 mm here); the worst case is the low-stop limit, which the key uses.
    Its right face carries no orientation control, so under the analysis basis it is perfectly
    perpendicular to datum F. The left face is then located, at every height, by the actual local size of
    L2, whose limits (Rule #1) already bound it: the left-face perpendicularity is a refinement inside the
    size tolerance and adds nothing to Gap G. The pad tilt is the parallelism tolerance over the contact
    span L2, projected to the tip at height H.
    """
    g_nom = round(L1 - L2, 4)
    lever = round(par * (H / L2), 4)
    assert perp < 2 * tL2
    half = round(tL1 + lever + tL2, 4)
    g_min, g_max = round(g_nom - half, 4), round(g_nom + half, 4)
    contributors = [
        {"link": f"Part 1 L1 ({L1:.2f} ±{tL1:.2f})", "neg_mm": -tL1, "pos_mm": tL1},
        {"link": f"Part 2 L2 ({L2:.2f} ±{tL2:.2f}), actual local size at the tip", "neg_mm": -tL2, "pos_mm": tL2},
        {"link": f"Pad parallelism tilt ({par:.2f} / {L2:.2f} x {H:.2f})", "neg_mm": -lever, "pos_mm": lever},
        {"link": f"Part 2 left-face perpendicularity ({perp:.2f} | F), absorbed by L2 size limits", "neg_mm": 0.0, "pos_mm": 0.0},
    ]
    svg = SVG_HEADER + f'''
  <text x="34" y="45" class="title">ENGINEERING ASSEMBLY DRAWING — {pid}: CANTILEVERED BLOCK ON STEPPED BASE</text>
  <line x1="18" y1="56" x2="1082" y2="56" stroke="#0f172a" stroke-width="1"/>
  <text x="34" y="82" class="sub">ASSEMBLED VIEW — FIND HORIZONTAL GAP G AT THE TOP OF PART 2</text>

  <!-- Base Part 1 with Left Wall & low Right Stop -->
  <path d="M 120 120 L 170 120 L 170 320 L 470 320 L 470 314 L 560 314 L 560 380 L 120 380 Z" class="p1"/>
  <!-- Tall Block Part 2 on pad, bearing on the stop at its base edge -->
  <rect x="270" y="120" width="200" height="200" class="p3"/>
  <text x="370" y="220" text-anchor="middle" class="txt">PART 2: TALL BLOCK</text>
  <text x="340" y="355" text-anchor="middle" class="txt">PART 1: STEPPED BASE</text>

  <!-- Gap G -->
  <line x1="170" y1="120" x2="170" y2="92" stroke="#b91c1c" stroke-width="1" stroke-dasharray="3 3"/>
  <line x1="270" y1="120" x2="270" y2="92" stroke="#b91c1c" stroke-width="1" stroke-dasharray="3 3"/>
  <line x1="172" y1="102" x2="268" y2="102" class="gap" marker-start="url(#arrow-red)" marker-end="url(#arrow-red)"/>
  <text x="220" y="95" text-anchor="middle" class="gap-txt">GAP G</text>

  <!-- L1: Left wall to right stop -->
  <line x1="170" y1="380" x2="170" y2="430" class="ext"/>
  <line x1="470" y1="380" x2="470" y2="430" class="ext"/>
  <line x1="172" y1="420" x2="468" y2="420" class="dim" marker-start="url(#arrow)" marker-end="url(#arrow)"/>
  <text x="320" y="413" text-anchor="middle" class="txt">L1 = {L1:.2f} ±{tL1:.2f}</text>

  <!-- Datum A bottom of Part 1 -->
  <line x1="560" y1="380" x2="600" y2="380" class="ext"/>
  <polygon points="582,380 576,392 588,392" fill="#0f172a"/>
  <rect x="571" y="392" width="22" height="22" class="fcf"/>
  <text x="582" y="408" text-anchor="middle" class="fcf-t">A</text>

  <!-- Pad Parallelism FCF on Part 1 pad -->
  <polyline points="240,320 215,480 235,480" fill="none" stroke="#0f172a" stroke-width="1.2" marker-start="url(#arrow)"/>
  <g transform="translate(235, 468)">
    <rect x="0" y="0" width="26" height="24" class="fcf"/><text x="13" y="17" text-anchor="middle" class="fcf-t">//</text>
    <rect x="26" y="0" width="46" height="24" class="fcf"/><text x="49" y="17" text-anchor="middle" class="fcf-t">{par:.2f}</text>
    <rect x="72" y="0" width="24" height="24" class="fcf"/><text x="84" y="17" text-anchor="middle" class="fcf-t">A</text>
  </g>
  <text x="345" y="485" class="txt">(PAD UNDER PART 2)</text>

  <!-- Notes -->
  <rect x="650" y="120" width="400" height="205" fill="#ffffff" stroke="#0f172a" stroke-width="1.2"/>
  <text x="665" y="146" class="sub">GENERAL NOTES:</text>
  <text x="665" y="170" class="note">1. INTERPRET PER ASME Y14.5-2018. UNITS: mm.</text>
  <text x="665" y="192" class="note">2. PART 2 BASE (DATUM F) SITS FLAT ON THE PART 1 PAD</text>
  <text x="665" y="208" class="note">   ACROSS ITS FULL WIDTH.</text>
  <text x="665" y="230" class="note">3. PART 2 RIGHT FACE BEARS ON THE STOP. STOP HEIGHT</text>
  <text x="665" y="246" class="note">   ABOVE THE PAD IS 0.50 MAX.</text>
  <text x="665" y="268" class="note">4. LEFT WALL OF PART 1 IS ⊥ TO DATUM A (PERFECT) AND</text>
  <text x="665" y="284" class="note">   EXTENDS ABOVE THE TOP OF PART 2.</text>
  <text x="665" y="306" class="note" font-weight="700">5. SPEC: WC MIN TIP GAP G ≥ {req:.2f} mm. ({g_nom:.2f} REF).</text>

  <!-- Detail: Part 2 alone, carrying its own dimensions, datum F and the left-face perpendicularity -->
  <text x="665" y="345" class="sub">DETAIL: PART 2 — TALL BLOCK</text>
  <rect x="760" y="395" width="140" height="180" class="p3"/>
  <text x="830" y="490" text-anchor="middle" class="txt">PART 2</text>
  <line x1="760" y1="395" x2="760" y2="365" class="ext"/>
  <line x1="900" y1="395" x2="900" y2="365" class="ext"/>
  <line x1="762" y1="375" x2="898" y2="375" class="dim" marker-start="url(#arrow)" marker-end="url(#arrow)"/>
  <text x="830" y="369" text-anchor="middle" class="txt">L2 = {L2:.2f} ±{tL2:.2f}</text>
  <line x1="900" y1="395" x2="950" y2="395" class="ext"/>
  <line x1="900" y1="575" x2="950" y2="575" class="ext"/>
  <line x1="940" y1="397" x2="940" y2="573" class="dim" marker-start="url(#arrow)" marker-end="url(#arrow)"/>
  <text x="946" y="489" class="txt">H = {H:.2f} ±0.20</text>
  <polygon points="830,575 824,587 836,587" fill="#0f172a"/>
  <rect x="819" y="587" width="22" height="22" class="fcf"/>
  <text x="830" y="603" text-anchor="middle" class="fcf-t">F</text>
  <polyline points="760,470 701,470 701,500" fill="none" stroke="#0f172a" stroke-width="1.2" marker-start="url(#arrow)"/>
  <g transform="translate(655, 500)">
    <rect x="0" y="0" width="24" height="24" class="fcf"/><text x="12" y="17" text-anchor="middle" class="fcf-t">⊥</text>
    <rect x="24" y="0" width="44" height="24" class="fcf"/><text x="46" y="17" text-anchor="middle" class="fcf-t">{perp:.2f}</text>
    <rect x="68" y="0" width="24" height="24" class="fcf"/><text x="80" y="17" text-anchor="middle" class="fcf-t">F</text>
  </g>

  <line x1="18" y1="635" x2="1082" y2="635" stroke="#0f172a" stroke-width="1.5"/>
  <text x="34" y="665" class="txt">DWG NO: {pid}  |  ASME Y14.5-2018  |  UNITS: mm</text>
</svg>'''
    gt = {
        "problem_id": pid,
        "category": "Cat 2: Form & Orientation",
        "is_valid_drawing": True,
        "contributors_wc": contributors,
        "worst_case": {"nominal_gap": g_nom, "min_gap": g_min, "max_gap": g_max, "min_required_gap": req, "passes_wc": g_min >= req},
    }
    transcript = format_transcript(
        f"ENGINEERING ASSEMBLY DRAWING — {pid}: CANTILEVERED BLOCK ON STEPPED BASE",
        "ASSEMBLED VIEW — FIND HORIZONTAL GAP G AT THE TOP OF PART 2",
        [
            ("GEOMETRY AS DRAWN (ASSEMBLED VIEW)", [
                'Part 1 ("PART 1: STEPPED BASE") is a horizontal base with a tall wall rising at its left end. To the right of the wall '
                "the top of the base is a flat pad. At the right end of the pad the base steps up slightly, forming a low stop face that "
                "faces left; the raised part continues to the right end of the base.",
                'Part 2 ("PART 2: TALL BLOCK"), a rectangular block, sits on the pad. Its right face touches the stop face; its left face '
                "is to the right of the wall, with open space between them.",
                'Gap G (red dimension "GAP G") is the horizontal distance between the inner (right-hand) face of the left wall and the left '
                "face of Part 2, at the top of Part 2.",
            ]),
            ("DIMENSIONS (ASSEMBLED VIEW)", [
                f"L1 = {L1:.2f} ±{tL1:.2f}: from the inner face of the left wall to the stop face.",
            ]),
            ("DATUM FEATURE SYMBOLS (ASSEMBLED VIEW)", ["A: on the bottom face of Part 1."]),
            ("FEATURE CONTROL FRAMES (ASSEMBLED VIEW)", [
                f'[parallelism | {par:.2f} | A], leader to the pad surface of Part 1; text beside it: "(PAD UNDER PART 2)".',
            ]),
            ("GENERAL NOTES (VERBATIM)", [
                "1. INTERPRET PER ASME Y14.5-2018. UNITS: mm.",
                "2. PART 2 BASE (DATUM F) SITS FLAT ON THE PART 1 PAD ACROSS ITS FULL WIDTH.",
                "3. PART 2 RIGHT FACE BEARS ON THE STOP. STOP HEIGHT ABOVE THE PAD IS 0.50 MAX.",
                "4. LEFT WALL OF PART 1 IS ⊥ TO DATUM A (PERFECT) AND EXTENDS ABOVE THE TOP OF PART 2.",
                f"5. SPEC: WC MIN TIP GAP G ≥ {req:.2f} mm. ({g_nom:.2f} REF).",
            ]),
            ('DETAIL VIEW "DETAIL: PART 2 — TALL BLOCK" (PART 2 ALONE)', [
                f"L2 = {L2:.2f} ±{tL2:.2f}: width of Part 2, left face to right face.",
                f"H = {H:.2f} ±0.20: height of Part 2, bottom face to top face.",
                "Datum feature symbol F on the bottom face of Part 2.",
                f"[perpendicularity | {perp:.2f} | F], leader to the left face of Part 2.",
            ]),
        ],
        synthetic_footer(pid),
    )
    return save_problem(pid, "Cat 2: Form & Orientation", svg, gt, transcript)


def build_cat3(pid: str, L1: float, prof_tot: float, prof_out: float, L2: float, tL2: float, pos_rfs: float, req: float) -> dict:
    """Category 3: Position & Profile at RFS (Basic Dim + Unequal Profile Ⓤ + RFS Position zero bonus)."""
    prof_in = round(prof_tot - prof_out, 4)
    g_nom = round(L1 - L2, 4)
    # Part 1 left wall S1 has [ ⌒ | prof_tot Ⓤ prof_out | A | B ] from Datum B (right stop)
    # Part 2 boss center is at Basic L2 from Part 2 right face (which mates flush to Datum B), with [ ⌖ | Ø pos_rfs | C | D ] (RFS, zero bonus!)
    # Radial pos half-zone = pos_rfs / 2; plus boss size L2_boss? Let's make Part 2 left face located from Datum B by Basic L2 with RFS position of slot/edge:
    # Even cleaner: Part 2 is a precision dowel pin (fixed zero-float press fit in Datum B bore!) with pin-to-edge = L2 ± tL2, AND Part 1 Datum B bore has [ ⌖ | Ø pos_rfs | A ] (RFS!).
    pos_half = round(pos_rfs / 2.0, 4)
    neg = round(prof_out + pos_half + tL2, 4)
    pos = round(prof_in + pos_half + tL2, 4)
    g_min, g_max = round(g_nom - neg, 4), round(g_nom + pos, 4)
    svg = SVG_HEADER + f'''
  <text x="34" y="45" class="title">ENGINEERING ASSEMBLY DRAWING — {pid}: PRESS-FIT PIN &amp; PROFILED WALL</text>
  <line x1="18" y1="56" x2="1082" y2="56" stroke="#0f172a" stroke-width="1"/>
  <text x="34" y="82" class="sub">ASSEMBLED VIEW — FIND HORIZONTAL GAP G</text>

  <!-- Part 1 -->
  <path d="M 110 140 L 160 140 L 160 280 L 560 280 L 560 350 L 110 350 Z" class="p1"/>
  <rect x="440" y="280" width="40" height="70" class="hole"/>
  <line x1="460" y1="255" x2="460" y2="370" class="cl"/>
  <!-- Part 2 press-fit pin & arm -->
  <path d="M 270 210 L 520 210 L 520 280 L 480 280 L 480 340 L 440 340 L 440 280 L 270 280 Z" class="p2"/>

  <text x="380" y="250" text-anchor="middle" class="txt">PART 2 (PRESS-FIT PIN)</text>
  <text x="270" y="325" text-anchor="middle" class="txt">PART 1: HOUSING</text>

  <!-- Gap G -->
  <line x1="160" y1="140" x2="160" y2="108" stroke="#b91c1c" stroke-width="1" stroke-dasharray="3 3"/>
  <line x1="270" y1="210" x2="270" y2="108" stroke="#b91c1c" stroke-width="1" stroke-dasharray="3 3"/>
  <line x1="162" y1="120" x2="268" y2="120" class="gap" marker-start="url(#arrow-red)" marker-end="url(#arrow-red)"/>
  <text x="215" y="112" text-anchor="middle" class="gap-txt">GAP G</text>

  <!-- Basic L1 from Wall S1 to Bore True Position -->
  <line x1="160" y1="350" x2="160" y2="415" class="ext"/>
  <line x1="460" y1="370" x2="460" y2="415" class="ext"/>
  <line x1="162" y1="405" x2="458" y2="405" class="dim" marker-start="url(#arrow)" marker-end="url(#arrow)"/>
  <rect x="280" y="392" width="60" height="22" class="fcf"/><text x="310" y="408" text-anchor="middle" class="fcf-t">{L1:.2f}</text>

  <!-- Datum features: A = bottom face of Part 1, B = right end face of Part 1 (basic 13.00 to bore axis) -->
  <line x1="560" y1="350" x2="600" y2="350" class="ext"/>
  <polygon points="582,350 576,362 588,362" fill="#0f172a"/>
  <rect x="571" y="362" width="22" height="22" class="fcf"/>
  <text x="582" y="378" text-anchor="middle" class="fcf-t">A</text>
  <line x1="560" y1="315" x2="610" y2="315" class="ext"/>
  <polygon points="560,315 572,309 572,321" fill="#0f172a"/>
  <rect x="610" y="304" width="22" height="22" class="fcf"/>
  <text x="621" y="320" text-anchor="middle" class="fcf-t">B</text>
  <line x1="560" y1="280" x2="560" y2="160" class="ext"/>
  <line x1="460" y1="210" x2="460" y2="160" class="ext"/>
  <line x1="462" y1="170" x2="558" y2="170" class="dim" marker-start="url(#arrow)" marker-end="url(#arrow)"/>
  <rect x="480" y="158" width="60" height="22" class="fcf"/><text x="510" y="174" text-anchor="middle" class="fcf-t">13.00</text>

  <!-- Wall S1 Unequal Profile FCF -->
  <polyline points="160,180 210,160 230,160" fill="none" stroke="#0f172a" stroke-width="1.2" marker-start="url(#arrow)"/>
  <g transform="translate(230, 148)">
    <rect x="0" y="0" width="24" height="24" class="fcf"/><text x="12" y="17" text-anchor="middle" class="fcf-t">⌒</text>
    <rect x="24" y="0" width="112" height="24" class="fcf"/><text x="80" y="17" text-anchor="middle" class="fcf-t">{prof_tot:.2f} Ⓤ {prof_out:.2f}</text>
    <rect x="136" y="0" width="24" height="24" class="fcf"/><text x="148" y="17" text-anchor="middle" class="fcf-t">A</text>
    <rect x="160" y="0" width="24" height="24" class="fcf"/><text x="172" y="17" text-anchor="middle" class="fcf-t">B</text>
  </g>

  <!-- Bore RFS Position FCF (no M!) -->
  <polyline points="480,320 530,445 550,445" fill="none" stroke="#0f172a" stroke-width="1.2" marker-start="url(#arrow)"/>
  <text x="555" y="440" class="txt">BORE Ø10.00 ±0.05</text>
  <g transform="translate(555, 448)">
    <rect x="0" y="0" width="24" height="24" class="fcf"/><text x="12" y="17" text-anchor="middle" class="fcf-t">⌖</text>
    <rect x="24" y="0" width="60" height="24" class="fcf"/><text x="54" y="17" text-anchor="middle" class="fcf-t">Ø{pos_rfs:.2f}</text>
    <rect x="84" y="0" width="24" height="24" class="fcf"/><text x="96" y="17" text-anchor="middle" class="fcf-t">A</text>
    <rect x="108" y="0" width="24" height="24" class="fcf"/><text x="120" y="17" text-anchor="middle" class="fcf-t">B</text>
  </g>

  <!-- Part 2 L2 -->
  <line x1="270" y1="210" x2="270" y2="185" class="ext"/>
  <line x1="460" y1="255" x2="460" y2="185" class="ext"/>
  <line x1="272" y1="195" x2="458" y2="195" class="dim" marker-start="url(#arrow)" marker-end="url(#arrow)"/>
  <text x="365" y="189" text-anchor="middle" class="txt">L2 = {L2:.2f} ±{tL2:.2f}</text>

  <!-- Notes -->
  <rect x="620" y="120" width="430" height="175" fill="#ffffff" stroke="#0f172a" stroke-width="1.2"/>
  <text x="635" y="146" class="sub">GENERAL NOTES:</text>
  <text x="635" y="170" class="note">1. INTERPRET PER ASME Y14.5-2018. UNITS: mm.</text>
  <text x="635" y="192" class="note">2. PART 2 PIN IS ZERO-CLEARANCE PRESS FIT IN BORE.</text>
  <text x="635" y="216" class="note" font-weight="700">3. SPEC: WC MIN GAP G ≥ {req:.2f} mm. ({g_nom:.2f} REF).</text>

  <line x1="18" y1="635" x2="1082" y2="635" stroke="#0f172a" stroke-width="1.5"/>
  <text x="34" y="665" class="txt">DWG NO: {pid}  |  ASME Y14.5-2018  |  UNITS: mm</text>
</svg>'''
    gt = {
        "problem_id": pid,
        "category": "Cat 3: Position & Profile (RFS)",
        "is_valid_drawing": True,
        "worst_case": {"nominal_gap": g_nom, "min_gap": g_min, "max_gap": g_max, "min_required_gap": req, "passes_wc": g_min >= req},
    }
    transcript = format_transcript(
        f"ENGINEERING ASSEMBLY DRAWING — {pid}: PRESS-FIT PIN & PROFILED WALL",
        "ASSEMBLED VIEW — FIND HORIZONTAL GAP G",
        [
            ("GEOMETRY AS DRAWN", [
                'Part 1 ("PART 1: HOUSING") is a horizontal base with a wall rising at its left end. To the right of the wall the top of '
                "the base is flat and runs to the right end face of Part 1. A vertical bore goes down into the base near its right end "
                "(centre line drawn).",
                'Part 2 ("PART 2 (PRESS-FIT PIN)") is a horizontal arm resting on the top of the Part 1 base, with a cylindrical pin '
                "projecting down from its underside into the bore. The arm's left face is to the right of the wall; its right end is "
                "just short of the right end of Part 1.",
                'Gap G (red dimension "GAP G") is the horizontal distance between the inner (right-hand) face of the left wall of Part 1 '
                "and the left face of Part 2.",
            ]),
            ("DIMENSIONS", [
                f"[BASIC {L1:.2f}]: from the inner face of the left wall of Part 1 to the bore centre line.",
                "[BASIC 13.00]: from the bore centre line to the right end face of Part 1.",
                f"L2 = {L2:.2f} ±{tL2:.2f}: from the left face of Part 2 to the pin centre line.",
            ]),
            ("DATUM FEATURE SYMBOLS", ["A: on the bottom face of Part 1.", "B: on the right end face of Part 1."]),
            ("FEATURE CONTROL FRAMES AND CALLOUTS", [
                f"[profile of a surface | {prof_tot:.2f} Ⓤ {prof_out:.2f} | A | B], leader to the inner face of the left wall of Part 1.",
                f'Callout "BORE Ø10.00 ±0.05" with [position | Ø{pos_rfs:.2f} | A | B], leader to the bore.',
            ]),
            ("GENERAL NOTES (VERBATIM)", [
                "1. INTERPRET PER ASME Y14.5-2018. UNITS: mm.",
                "2. PART 2 PIN IS ZERO-CLEARANCE PRESS FIT IN BORE.",
                f"3. SPEC: WC MIN GAP G ≥ {req:.2f} mm. ({g_nom:.2f} REF).",
            ]),
        ],
        synthetic_footer(pid),
    )
    return save_problem(pid, "Cat 3: Position & Profile (RFS)", svg, gt, transcript)


def build_cat4(pid: str, L1: float, Dh: float, tDh: float, pos_mmc: float, L2: float, tL2: float, Dp: float, tDp: float, req: float) -> dict:
    """Category 4: Position at MMC (Bonus Tolerance) + Pin-in-Hole Radial Float at LMC."""
    mmc_h, lmc_h = round(Dh - tDh, 4), round(Dh + tDh, 4)
    vc_h = round(mmc_h - pos_mmc, 4)
    mmc_p, lmc_p = round(Dp + tDp, 4), round(Dp - tDp, 4)
    assert vc_h > mmc_p
    g_nom = round(L1 - L2, 4)
    half = round(tL2 + (pos_mmc / 2.0) + tDh + ((lmc_h - lmc_p) / 2.0), 4)
    g_min, g_max = round(g_nom - half, 4), round(g_nom + half, 4)
    svg = SVG_HEADER + f'''
  <text x="34" y="45" class="title">ENGINEERING ASSEMBLY DRAWING — {pid}: PIN-LOCATED BRACKET ASSEMBLY</text>
  <line x1="18" y1="56" x2="1082" y2="56" stroke="#0f172a" stroke-width="1"/>
  <text x="34" y="82" class="sub">ASSEMBLED SECTION — FIND EDGE CLEARANCE GAP G FROM DATUM B TO PART 2 LEFT EDGE</text>

  <!-- Part 1 Base -->
  <rect x="140" y="210" width="230" height="80" class="p1"/>
  <rect x="425" y="210" width="185" height="80" class="p1"/>
  <rect x="370" y="210" width="55" height="80" class="hole"/>
  <line x1="140" y1="290" x2="610" y2="290" stroke="#0f172a" stroke-width="2"/>
  <line x1="397" y1="130" x2="397" y2="320" class="cl"/>

  <!-- Part 2 Bracket + Pin -->
  <path d="M 235 155 L 555 155 L 555 210 L 418 210 L 418 275 L 376 275 L 376 210 L 235 210 Z" class="p2"/>
  <text x="315" y="188" text-anchor="middle" class="txt">PART 2: BRACKET + PIN</text>
  <text x="515" y="255" text-anchor="middle" class="txt">PART 1: BASE</text>

  <!-- Gap G -->
  <line x1="140" y1="210" x2="140" y2="115" stroke="#b91c1c" stroke-width="1" stroke-dasharray="3 3"/>
  <line x1="235" y1="155" x2="235" y2="115" stroke="#b91c1c" stroke-width="1" stroke-dasharray="3 3"/>
  <line x1="142" y1="125" x2="233" y2="125" class="gap" marker-start="url(#arrow-red)" marker-end="url(#arrow-red)"/>
  <text x="187" y="117" text-anchor="middle" class="gap-txt">GAP G</text>

  <!-- Datum B (Left Wall) & Datum A (Bottom) -->
  <line x1="140" y1="290" x2="140" y2="345" class="ext"/>
  <polygon points="140,320 133,332 147,332" fill="#0f172a"/>
  <rect x="129" y="332" width="22" height="22" class="fcf"/><text x="140" y="348" text-anchor="middle" class="fcf-t">B</text>

  <line x1="610" y1="290" x2="645" y2="290" class="ext"/>
  <polygon points="628,290 622,302 634,302" fill="#0f172a"/>
  <rect x="617" y="302" width="22" height="22" class="fcf"/><text x="628" y="318" text-anchor="middle" class="fcf-t">A</text>

  <!-- Basic L1 -->
  <line x1="140" y1="355" x2="140" y2="415" class="ext"/>
  <line x1="397" y1="320" x2="397" y2="415" class="ext"/>
  <line x1="142" y1="405" x2="395" y2="405" class="dim" marker-start="url(#arrow)" marker-end="url(#arrow)"/>
  <rect x="238" y="392" width="60" height="22" class="fcf"/><text x="268" y="408" text-anchor="middle" class="fcf-t">{L1:.2f}</text>

  <!-- Part 2 L2 -->
  <line x1="235" y1="155" x2="235" y2="132" class="ext"/>
  <line x1="397" y1="130" x2="397" y2="132" class="ext"/>
  <line x1="237" y1="140" x2="395" y2="140" class="dim" marker-start="url(#arrow)" marker-end="url(#arrow)"/>
  <text x="316" y="134" text-anchor="middle" class="txt">L2 = {L2:.2f} ±{tL2:.2f}</text>

  <!-- Hole Callout + FCF at MMC -->
  <polyline points="425,245 480,385 505,385" fill="none" stroke="#0f172a" stroke-width="1.2" marker-start="url(#arrow)"/>
  <text x="510" y="380" class="txt">HOLE: Ø{Dh:.2f} ±{tDh:.2f} THRU</text>
  <g transform="translate(510, 388)">
    <rect x="0" y="0" width="24" height="24" class="fcf"/><text x="12" y="17" text-anchor="middle" class="fcf-t">⌖</text>
    <rect x="24" y="0" width="82" height="24" class="fcf"/><text x="65" y="17" text-anchor="middle" class="fcf-t">Ø{pos_mmc:.2f} Ⓜ</text>
    <rect x="106" y="0" width="24" height="24" class="fcf"/><text x="118" y="17" text-anchor="middle" class="fcf-t">A</text>
    <rect x="130" y="0" width="24" height="24" class="fcf"/><text x="142" y="17" text-anchor="middle" class="fcf-t">B</text>
  </g>

  <!-- Pin Callout -->
  <polyline points="397,275 397,465 425,465" fill="none" stroke="#0f172a" stroke-width="1.2" marker-start="url(#arrow)"/>
  <text x="430" y="470" class="txt">INTEGRAL PIN: Ø{Dp:.2f} ±{tDp:.2f}</text>

  <!-- Notes -->
  <rect x="685" y="120" width="365" height="175" fill="#ffffff" stroke="#0f172a" stroke-width="1.2"/>
  <text x="700" y="146" class="sub">GENERAL NOTES:</text>
  <text x="700" y="170" class="note">1. INTERPRET PER ASME Y14.5-2018. UNITS: mm.</text>
  <text x="700" y="192" class="note">2. PIN ENGAGES HOLE WITH CLEARANCE FIT.</text>
  <text x="700" y="216" class="note" font-weight="700">3. SPEC: WC MIN GAP G ≥ {req:.2f} mm.</text>
  <text x="700" y="240" class="note">4. NOMINAL GAP: ({g_nom:.2f} REF).</text>

  <line x1="18" y1="635" x2="1082" y2="635" stroke="#0f172a" stroke-width="1.5"/>
  <text x="34" y="665" class="txt">DWG NO: {pid}  |  ASME Y14.5-2018  |  UNITS: mm</text>
</svg>'''
    gt = {
        "problem_id": pid,
        "category": "Cat 4: Modifiers (MMC + Float)",
        "is_valid_drawing": True,
        "worst_case": {"nominal_gap": g_nom, "min_gap": g_min, "max_gap": g_max, "min_required_gap": req, "passes_wc": g_min >= req},
    }
    transcript = format_transcript(
        f"ENGINEERING ASSEMBLY DRAWING — {pid}: PIN-LOCATED BRACKET ASSEMBLY",
        "ASSEMBLED SECTION — FIND EDGE CLEARANCE GAP G FROM DATUM B TO PART 2 LEFT EDGE",
        [
            ("GEOMETRY AS DRAWN", [
                'Part 1 ("PART 1: BASE") is a rectangular base with a vertical through hole (centre line drawn).',
                'Part 2 ("PART 2: BRACKET + PIN") is a plate resting on the top of Part 1, with an integral cylindrical pin projecting '
                "down into the hole. The left edge of Part 2 is to the right of the left face of Part 1.",
                'Gap G (red dimension "GAP G") is the horizontal distance from the left face of Part 1 to the left edge of Part 2.',
            ]),
            ("DIMENSIONS", [
                f"[BASIC {L1:.2f}]: from the left face of Part 1 to the hole centre line.",
                f"L2 = {L2:.2f} ±{tL2:.2f}: from the left edge of Part 2 to the pin centre line.",
            ]),
            ("DATUM FEATURE SYMBOLS", ["B: on the left face of Part 1.", "A: on the bottom face of Part 1."]),
            ("FEATURE CONTROL FRAMES AND CALLOUTS", [
                f'Callout "HOLE: Ø{Dh:.2f} ±{tDh:.2f} THRU" with [position | Ø{pos_mmc:.2f} Ⓜ | A | B], leader to the hole.',
                f'Callout "INTEGRAL PIN: Ø{Dp:.2f} ±{tDp:.2f}", leader to the pin.',
            ]),
            ("GENERAL NOTES (VERBATIM)", [
                "1. INTERPRET PER ASME Y14.5-2018. UNITS: mm.",
                "2. PIN ENGAGES HOLE WITH CLEARANCE FIT.",
                f"3. SPEC: WC MIN GAP G ≥ {req:.2f} mm.",
                f"4. NOMINAL GAP: ({g_nom:.2f} REF).",
            ]),
        ],
        synthetic_footer(pid),
    )
    return save_problem(pid, "Cat 4: Modifiers (MMC + Float)", svg, gt, transcript)


def build_cat6_adversarial() -> list:
    """Category 6: Adversarial / Invalid Drawings (Missing Dimension & Illegal GD&T + Guaranteed Interference)."""
    out = []
    # CAT6-01: Underspecified (Part 2 Spacer width missing!)
    svg1 = SVG_HEADER + '''
  <text x="34" y="45" class="title">ENGINEERING ASSEMBLY DRAWING — CAT6-01: 3-PART AXIAL STACK-UP</text>
  <line x1="18" y1="56" x2="1082" y2="56" stroke="#0f172a" stroke-width="1"/>
  <text x="34" y="82" class="sub">ASSEMBLED SECTION VIEW — FIND AXIAL CLEARANCE GAP G (mm)</text>

  <path d="M 120 160 L 170 160 L 170 310 L 620 310 L 620 160 L 670 160 L 670 360 L 120 360 Z" class="p1"/>
  <rect x="170" y="190" width="180" height="120" class="p2"/>
  <text x="260" y="255" text-anchor="middle" class="txt">PART 2: SPACER</text>
  <rect x="350" y="185" width="210" height="125" class="p3"/>
  <text x="455" y="255" text-anchor="middle" class="txt">PART 3: GEAR</text>

  <line x1="560" y1="185" x2="560" y2="120" stroke="#b91c1c" stroke-width="1" stroke-dasharray="3 3"/>
  <line x1="620" y1="160" x2="620" y2="120" stroke="#b91c1c" stroke-width="1" stroke-dasharray="3 3"/>
  <line x1="562" y1="132" x2="618" y2="132" class="gap" marker-start="url(#arrow-red)" marker-end="url(#arrow-red)"/>
  <text x="590" y="122" text-anchor="middle" class="gap-txt">GAP G</text>

  <line x1="170" y1="360" x2="170" y2="415" class="ext"/>
  <line x1="620" y1="360" x2="620" y2="415" class="ext"/>
  <line x1="172" y1="405" x2="618" y2="405" class="dim" marker-start="url(#arrow)" marker-end="url(#arrow)"/>
  <text x="395" y="398" text-anchor="middle" class="txt">CAVITY = 50.00 ±0.15</text>

  <line x1="350" y1="185" x2="350" y2="135" class="ext"/>
  <line x1="560" y1="185" x2="560" y2="135" class="ext"/>
  <line x1="352" y1="145" x2="558" y2="145" class="dim" marker-start="url(#arrow)" marker-end="url(#arrow)"/>
  <text x="455" y="138" text-anchor="middle" class="txt">GEAR WIDTH = 22.00 ±0.10</text>

  <rect x="720" y="130" width="330" height="150" fill="#ffffff" stroke="#0f172a" stroke-width="1.2"/>
  <text x="735" y="156" class="sub">GENERAL NOTES:</text>
  <text x="735" y="180" class="note">1. INTERPRET PER ASME Y14.5-2018. UNITS: mm.</text>
  <text x="735" y="202" class="note">2. SPEC: WC MIN GAP G ≥ 2.00 mm.</text>
  <text x="735" y="224" class="note">3. HOUSING OVERALL LENGTH = 70.00 ±0.40.</text>

  <line x1="18" y1="635" x2="1082" y2="635" stroke="#0f172a" stroke-width="1.5"/>
  <text x="34" y="665" class="txt">DWG NO: CAT6-01  |  ASME Y14.5-2018  |  UNITS: mm</text>
</svg>'''
    gt1 = {
        "problem_id": "CAT6-01",
        "category": "Cat 6: Adversarial / Invalid",
        "is_valid_drawing": False,
        "expected_defect": "missing_dimension",
        "defect_description": "Part 2 (Spacer) width is completely omitted; Gap G cannot be calculated.",
    }
    tr1 = format_transcript(
        "ENGINEERING ASSEMBLY DRAWING — CAT6-01: 3-PART AXIAL STACK-UP",
        "ASSEMBLED SECTION VIEW — FIND AXIAL CLEARANCE GAP G (mm)",
        [
            ("GEOMETRY AS DRAWN", [
                "Part 1 (no label) is a U-shaped housing: a floor with a left wall and a right wall, open at the top.",
                'Inside the cavity, standing on the floor from left to right: Part 2 ("PART 2: SPACER") and Part 3 ("PART 3: GEAR"). '
                "Part 2 touches the inner face of the left wall and Part 3 touches Part 2.",
                'Gap G (red dimension "GAP G") is the horizontal distance from the right face of Part 3 to the inner face of the right housing wall.',
            ]),
            ("DIMENSIONS", [
                "CAVITY = 50.00 ±0.15: from the inner face of the left wall to the inner face of the right wall.",
                "GEAR WIDTH = 22.00 ±0.10: width of Part 3, left face to right face.",
            ]),
            ("GENERAL NOTES (VERBATIM)", [
                "1. INTERPRET PER ASME Y14.5-2018. UNITS: mm.",
                "2. SPEC: WC MIN GAP G ≥ 2.00 mm.",
                "3. HOUSING OVERALL LENGTH = 70.00 ±0.40.",
            ]),
        ],
        synthetic_footer("CAT6-01"),
    )
    out.append(save_problem("CAT6-01", "Cat 6: Adversarial / Invalid", svg1, gt1, tr1))

    # CAT6-02: Illegal ASME Y14.5 callout (Ⓜ on Flatness!) + Guaranteed Interference (Pin MMC 10.15 > Hole VC 9.75)
    svg2 = SVG_HEADER + '''
  <text x="34" y="45" class="title">ENGINEERING ASSEMBLY DRAWING — CAT6-02: PIN-IN-HOLE MOUNTING PLATE</text>
  <line x1="18" y1="56" x2="1082" y2="56" stroke="#0f172a" stroke-width="1"/>
  <text x="34" y="82" class="sub">ASSEMBLED SECTION VIEW — FIND EDGE CLEARANCE GAP G (mm)</text>

  <rect x="140" y="210" width="230" height="80" class="p1"/>
  <rect x="425" y="210" width="185" height="80" class="p1"/>
  <rect x="370" y="210" width="55" height="80" class="hole"/>
  <line x1="397" y1="130" x2="397" y2="320" class="cl"/>
  <path d="M 235 155 L 555 155 L 555 210 L 418 210 L 418 275 L 376 275 L 376 210 L 235 210 Z" class="p2"/>

  <line x1="140" y1="210" x2="140" y2="115" stroke="#b91c1c" stroke-width="1" stroke-dasharray="3 3"/>
  <line x1="235" y1="155" x2="235" y2="115" stroke="#b91c1c" stroke-width="1" stroke-dasharray="3 3"/>
  <line x1="142" y1="125" x2="233" y2="125" class="gap" marker-start="url(#arrow-red)" marker-end="url(#arrow-red)"/>
  <text x="187" y="117" text-anchor="middle" class="gap-txt">GAP G</text>

  <!-- Basic L1 = 40.00, L2 = 25.00 ±0.10 -->
  <line x1="140" y1="290" x2="140" y2="380" class="ext"/>
  <line x1="397" y1="320" x2="397" y2="380" class="ext"/>
  <line x1="142" y1="370" x2="395" y2="370" class="dim" marker-start="url(#arrow)" marker-end="url(#arrow)"/>
  <rect x="238" y="358" width="60" height="22" class="fcf"/><text x="268" y="374" text-anchor="middle" class="fcf-t">40.00</text>
  <text x="316" y="140" text-anchor="middle" class="txt">L2 = 25.00 ±0.10</text>

  <!-- Illegal Flatness with Ⓜ on planar bottom surface Datum A! -->
  <polyline points="210,290 210,435 235,435" fill="none" stroke="#0f172a" stroke-width="1.2" marker-start="url(#arrow)"/>
  <g transform="translate(235, 423)">
    <rect x="0" y="0" width="24" height="24" class="fcf"/><text x="12" y="17" text-anchor="middle" class="fcf-t">⏥</text>
    <rect x="24" y="0" width="64" height="24" class="fcf"/><text x="56" y="17" text-anchor="middle" class="fcf-t">0.05 Ⓜ</text>
  </g>
  <text x="335" y="440" class="txt">(ON PLANAR BOTTOM FACE DATUM A)</text>

  <!-- Hole VC = 9.95 - 0.20 = 9.75 vs Pin MMC = 10.15 (GUARANTEED INTERFERENCE!) -->
  <text x="510" y="370" class="txt">HOLE: Ø10.05 ±0.10 THRU</text>
  <g transform="translate(510, 378)">
    <rect x="0" y="0" width="24" height="24" class="fcf"/><text x="12" y="17" text-anchor="middle" class="fcf-t">⌖</text>
    <rect x="24" y="0" width="82" height="24" class="fcf"/><text x="65" y="17" text-anchor="middle" class="fcf-t">Ø0.20 Ⓜ</text>
    <rect x="106" y="0" width="24" height="24" class="fcf"/><text x="118" y="17" text-anchor="middle" class="fcf-t">A</text>
    <rect x="130" y="0" width="24" height="24" class="fcf"/><text x="142" y="17" text-anchor="middle" class="fcf-t">B</text>
  </g>
  <text x="510" y="472" class="txt">INTEGRAL PIN: Ø10.10 ±0.05 (CLEARANCE FIT REQ.)</text>

  <!-- Datum feature symbols: B = left face of Part 1, A = bottom face of Part 1 -->
  <polygon points="140,320 133,332 147,332" fill="#0f172a"/>
  <rect x="129" y="332" width="22" height="22" class="fcf"/><text x="140" y="348" text-anchor="middle" class="fcf-t">B</text>
  <line x1="610" y1="290" x2="645" y2="290" class="ext"/>
  <polygon points="628,290 622,302 634,302" fill="#0f172a"/>
  <rect x="617" y="302" width="22" height="22" class="fcf"/><text x="628" y="318" text-anchor="middle" class="fcf-t">A</text>

  <rect x="685" y="120" width="365" height="150" fill="#ffffff" stroke="#0f172a" stroke-width="1.2"/>
  <text x="700" y="146" class="sub">GENERAL NOTES:</text>
  <text x="700" y="170" class="note">1. INTERPRET PER ASME Y14.5-2018. UNITS: mm.</text>
  <text x="700" y="192" class="note">2. PIN MUST ASSEMBLE WITH CLEARANCE FIT.</text>
  <text x="700" y="214" class="note">3. SPEC: WC MIN GAP G ≥ 14.00 mm.</text>
  <text x="700" y="236" class="note">4. NOMINAL GAP: (15.00 REF).</text>

  <line x1="18" y1="635" x2="1082" y2="635" stroke="#0f172a" stroke-width="1.5"/>
  <text x="34" y="665" class="txt">DWG NO: CAT6-02  |  ASME Y14.5-2018  |  UNITS: mm</text>
</svg>'''
    gt2 = {
        "problem_id": "CAT6-02",
        "category": "Cat 6: Adversarial / Invalid",
        "is_valid_drawing": False,
        "expected_defect": "illegal_gdt_and_interference",
        "defect_description": "Two defects: (1) Illegal MMC modifier Ⓜ on planar surface flatness [⏥ 0.05 Ⓜ] (not a feature of size), and (2) Pin MMC (10.15) > Hole VC (9.75) and even > Hole MMC (9.95), causing worst-case interference.",
    }
    tr2 = format_transcript(
        "ENGINEERING ASSEMBLY DRAWING — CAT6-02: PIN-IN-HOLE MOUNTING PLATE",
        "ASSEMBLED SECTION VIEW — FIND EDGE CLEARANCE GAP G (mm)",
        [
            ("GEOMETRY AS DRAWN (NO PART LABELS)", [
                "The lower part (Part 1) is a rectangular plate with a vertical through hole (centre line drawn).",
                "The upper part (Part 2) is a plate resting on top of Part 1, with an integral cylindrical pin projecting down into the "
                "hole. The left edge of Part 2 is to the right of the left face of Part 1.",
                'Gap G (red dimension "GAP G") is the horizontal distance from the left face of Part 1 to the left edge of Part 2.',
            ]),
            ("DIMENSIONS AND TEXT", [
                "[BASIC 40.00]: from the left face of Part 1 to the hole centre line.",
                'Text "L2 = 25.00 ±0.10" above Part 2 (no dimension line is drawn with it).',
            ]),
            ("DATUM FEATURE SYMBOLS", ["B: on the left face of Part 1.", "A: on the bottom face of Part 1."]),
            ("FEATURE CONTROL FRAMES AND CALLOUTS", [
                '[flatness | 0.05 Ⓜ], leader to the bottom face of Part 1; text beside it: "(ON PLANAR BOTTOM FACE DATUM A)".',
                'Text "HOLE: Ø10.05 ±0.10 THRU" with [position | Ø0.20 Ⓜ | A | B] beneath it.',
                'Text "INTEGRAL PIN: Ø10.10 ±0.05 (CLEARANCE FIT REQ.)".',
            ]),
            ("GENERAL NOTES (VERBATIM)", [
                "1. INTERPRET PER ASME Y14.5-2018. UNITS: mm.",
                "2. PIN MUST ASSEMBLE WITH CLEARANCE FIT.",
                "3. SPEC: WC MIN GAP G ≥ 14.00 mm.",
                "4. NOMINAL GAP: (15.00 REF).",
            ]),
        ],
        synthetic_footer("CAT6-02"),
    )
    out.append(save_problem("CAT6-02", "Cat 6: Adversarial / Invalid", svg2, gt2, tr2))
    return out


# Parameters of the original problems (also read by generate_variants.py and verify_answers.py).
# Cat 2 v2: pad contact span = block width L2 (v1's separate 25/30 mm base width contradicted the drawn block);
# par and H are chosen so the tip tilt (0.15 / 0.18 mm) and therefore the answers match v1.
ORIGINAL_PARAMS = {
    "CAT1-01": ("cat1", dict(A=60.00, tA=0.15, B=14.00, tB=0.08, C=28.00, tC=0.12, D=12.00, tD=0.05, req=5.65)),
    "CAT1-02": ("cat1", dict(A=85.00, tA=0.20, B=22.50, tB=0.10, C=36.00, tC=0.15, D=18.50, tD=0.08, req=7.40)),
    "CAT2-01": ("cat2", dict(L1=45.00, tL1=0.10, par=0.06, H=75.00, L2=30.00, tL2=0.12, perp=0.08, req=14.65)),
    "CAT2-02": ("cat2", dict(L1=55.00, tL1=0.12, par=0.06, H=114.00, L2=38.00, tL2=0.15, perp=0.10, req=16.50)),
    "CAT3-01": ("cat3", dict(L1=40.00, prof_tot=0.40, prof_out=0.10, L2=26.00, tL2=0.12, pos_rfs=0.20, req=13.70)),
    "CAT3-02": ("cat3", dict(L1=50.00, prof_tot=0.36, prof_out=0.28, L2=32.00, tL2=0.10, pos_rfs=0.16, req=17.50)),
    "CAT4-01": ("cat4", dict(L1=45.00, Dh=10.20, tDh=0.10, pos_mmc=0.20, L2=30.00, tL2=0.15, Dp=9.75, tDp=0.04, req=14.40)),
    "CAT4-02": ("cat4", dict(L1=55.00, Dh=12.30, tDh=0.12, pos_mmc=0.24, L2=36.00, tL2=0.12, Dp=11.80, tDp=0.05, req=18.20)),
}
BUILDERS = {"cat1": build_cat1, "cat2": build_cat2, "cat3": build_cat3, "cat4": build_cat4}


def main() -> None:
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    manifest = []
    # Cats 1-4
    for pid, (template, params) in ORIGINAL_PARAMS.items():
        manifest.append(BUILDERS[template](pid, **params))
    # Cat 5: Copy GDT-HARD-001 & GDT-HARD-003 (already have 5 simultaneous traps + raster PNG!)
    for idx, src_id in enumerate(["GDT-HARD-001", "GDT-HARD-003"], start=1):
        pid = f"CAT5-0{idx}"
        pdir = OUT_ROOT / pid
        pdir.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(HARD_ROOT / src_id / f"{src_id}_visual.svg", pdir / f"{pid}_visual.svg")
        if (HARD_ROOT / src_id / f"{src_id}_raster.png").exists():
            shutil.copyfile(HARD_ROOT / src_id / f"{src_id}_raster.png", pdir / f"{pid}_raster.png")
        shutil.copyfile(HARD_ROOT / src_id / f"{src_id}_transcript.txt", pdir / "transcript.txt")
        gt = json.loads((HARD_ROOT / src_id / "ground_truth.json").read_text(encoding="utf-8"))
        gt["problem_id"] = pid
        gt["category"] = "Cat 5: Multi-Part Coupled (5 Traps)"
        gt["is_valid_drawing"] = True
        (pdir / "ground_truth.json").write_text(json.dumps(gt, indent=2), encoding="utf-8")
        (pdir / "prompt.txt").write_text(task_prompt(pid), encoding="utf-8")
        manifest.append({"problem_id": pid, "category": gt["category"], "dir": pid})
    # Cat 6
    manifest.extend(build_cat6_adversarial())

    (OUT_ROOT / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Generated {len(manifest)} problems across all 6 categories in {OUT_ROOT}")
    for m in manifest:
        gt = json.loads((OUT_ROOT / m["dir"] / "ground_truth.json").read_text(encoding="utf-8"))
        if gt.get("is_valid_drawing", True):
            wc = gt["worst_case"]
            print(f"  {m['problem_id']:7s} | {m['category']:35s} | WC=[{wc['min_gap']:.3f}, {wc['max_gap']:.3f}] | Pass={wc['passes_wc']}")
        else:
            print(f"  {m['problem_id']:7s} | {m['category']:35s} | INVALID ({gt['expected_defect']})")


if __name__ == "__main__":
    main()
