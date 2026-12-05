#!/usr/bin/env python3
"""Rasterize every <id>/<id>_visual.svg in a suite directory to a 2x PNG (<id>_raster.png) via headless Chrome.

Usage:
  python3 prototype/rasterize_suite.py                       # prototype/hard_suite (default)
  python3 prototype/rasterize_suite.py prototype/full_suite
"""

import re
import subprocess
import sys
from pathlib import Path

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
DEFAULT_DIR = Path(__file__).resolve().parent / "hard_suite"


def svg_size(svg_path: Path) -> tuple:
    head = svg_path.read_text(encoding="utf-8")[:400]
    w = re.search(r'width="(\d+)"', head)
    h = re.search(r'height="(\d+)"', head)
    if not (w and h):
        raise ValueError(f"No width/height on root <svg> in {svg_path}")
    return int(w.group(1)), int(h.group(1))


def main() -> None:
    suite_dir = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else DEFAULT_DIR
    for pdir in sorted(suite_dir.iterdir()):
        if not pdir.is_dir():
            continue
        vis_svg = pdir / f"{pdir.name}_visual.svg"
        out_png = pdir / f"{pdir.name}_raster.png"
        if not vis_svg.exists():
            continue
        w, h = svg_size(vis_svg)
        cmd = [
            CHROME,
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            "--force-device-scale-factor=2",
            f"--window-size={w},{h}",
            f"--screenshot={out_png}",
            vis_svg.resolve().as_uri(),
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print(f"Rendered {pdir.name}/{out_png.name} ({out_png.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
