#!/usr/bin/env python3
"""Image-quality stress test (benchmark v2): degraded copies of the 12 synthetic drawings.

The reading-vs-reasoning test showed that, below the frontier, most errors come from reading the drawing. This
script asks whether the frontier models' near-perfect scores survive realistic image quality. Each clean 2x raster
is degraded in two seeded, reproducible levels:

  scan  office scan:  ~150 dpi (long side 1500 px), grayscale, slight blur, light sensor noise, 0.8-1.5 deg skew,
                      JPEG quality 60
  poor  poor copy:    ~100 dpi (long side 1150 px), grayscale, more blur and noise, 0.3% speckle, 2-3 deg skew,
                      uneven exposure (15% brightness gradient), JPEG quality 35

Every value on a degraded drawing must stay readable by a person (checked by eye before any model run); the
test is about realistic quality, not illegible images. Prompts and answer keys are the originals': the problem
id gets a suffix (CAT2-01--scan) but the prompt still names the drawing number printed on the sheet.

Output: prototype/degraded_suite/<ID>--<level>/ (<dir>_raster.png, ground_truth.json, prompt.txt) + manifest.json
"""
from __future__ import annotations

import io
import json
import random
import shutil
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

PROTO = Path(__file__).resolve().parent
SRC = PROTO / "full_suite"
OUT = PROTO / "degraded_suite"
SEED = 20261205
LEVELS = {
    "scan": dict(long_side=1500, blur=0.6, noise=8.0, speckle=0.0, skew=(0.8, 1.5), gradient=0.0, jpeg=60),
    "poor": dict(long_side=1150, blur=0.9, noise=14.0, speckle=0.003, skew=(2.0, 3.0), gradient=0.15, jpeg=35),
}


def degrade(img: Image.Image, p: dict, rng: random.Random, nrng: np.random.Generator) -> tuple:
    g = img.convert("L")
    w, h = g.size
    s = p["long_side"] / max(w, h)
    g = g.resize((round(w * s), round(h * s)), Image.LANCZOS)
    angle = rng.uniform(*p["skew"]) * rng.choice([-1, 1])
    g = g.rotate(angle, resample=Image.BICUBIC, expand=True, fillcolor=255)
    g = g.filter(ImageFilter.GaussianBlur(p["blur"]))
    a = np.asarray(g, dtype=np.float32)
    if p["gradient"]:
        ramp = np.linspace(1.0, 1.0 - p["gradient"], a.shape[1], dtype=np.float32)[None, :]
        a = a * (ramp if rng.random() < 0.5 else ramp[:, ::-1])
    a = a + nrng.normal(0.0, p["noise"], a.shape)
    if p["speckle"]:
        m = nrng.random(a.shape)
        a[m < p["speckle"] / 2] = 0
        a[m > 1 - p["speckle"] / 2] = 255
    g = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "L")
    buf = io.BytesIO()
    g.save(buf, "JPEG", quality=p["jpeg"])
    buf.seek(0)
    return Image.open(buf).convert("L"), round(angle, 2)


def main() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    rng, nrng = random.Random(SEED), np.random.default_rng(SEED)
    manifest = []
    for m in json.loads((SRC / "manifest.json").read_text(encoding="utf-8")):
        pid = m["problem_id"]
        clean = Image.open(SRC / pid / f"{pid}_raster.png")
        for level, p in LEVELS.items():
            did = f"{pid}--{level}"
            d = OUT / did
            d.mkdir()
            img, angle = degrade(clean, p, rng, nrng)
            img.save(d / f"{did}_raster.png")
            gt = json.loads((SRC / pid / "ground_truth.json").read_text(encoding="utf-8"))
            gt.update({"problem_id": did, "source_problem": pid, "degradation": {"level": level, **p, "skew_deg": angle, "seed": SEED}})
            (d / "ground_truth.json").write_text(json.dumps(gt, indent=2), encoding="utf-8")
            shutil.copyfile(SRC / pid / "prompt.txt", d / "prompt.txt")  # names the drawing number printed on the sheet
            manifest.append({"problem_id": did, "category": m["category"], "dir": did, "source_problem": pid, "level": level})
            print(f"{did:18s} {img.size[0]}x{img.size[1]}  skew {angle:+.2f} deg")
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Wrote {len(manifest)} degraded drawings to {OUT}")


if __name__ == "__main__":
    main()
