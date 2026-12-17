#!/usr/bin/env python3
"""Screenshot window.render(t) of <build>/overlay.html (or cover.html) for every frame.

  python scripts/render_overlay.py <project> [--fps 30] [--only 1.5,9.6] [--html overlay.html]

Writes transparent PNGs to <build>/frames/00000.png ... A full 43 s reel is ~1,300 frames
and takes a few minutes. Use --only to re-render single times (saved as t<seconds>.png).
Uses $CHROME_PATH, an installed Chrome/Chromium, or Playwright's bundled Chromium.
"""
import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import FPS, build_dir, find_chrome, load_json, load_project, project_dir  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--fps", type=float, default=FPS)
    ap.add_argument("--only")
    ap.add_argument("--html", default="overlay.html")
    ap.add_argument("--out")
    a = ap.parse_args()
    from playwright.sync_api import sync_playwright
    pdir = project_dir(a.project)
    proj = load_project(pdir)
    bdir = build_dir(pdir, proj)
    dur = float(proj["duration"])
    html = bdir / a.html
    outdir = Path(a.out) if a.out else bdir / ("frames" if a.html == "overlay.html" else "cover_frames")
    outdir.mkdir(parents=True, exist_ok=True)
    exe = find_chrome()
    with sync_playwright() as p:
        kw = dict(args=["--no-sandbox", "--font-render-hinting=none", "--force-color-profile=srgb",
                        "--allow-file-access-from-files"])
        if exe:
            kw["executable_path"] = exe
        b = p.chromium.launch(**kw)
        pg = b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
        pg.on("pageerror", lambda e: print("PAGE ERROR", e))
        pg.goto(html.resolve().as_uri(), wait_until="networkidle")
        pg.evaluate("document.fonts.ready")
        print(pg.evaluate("['Bakbak','Rob','JBM','Inter','Caveat'].map(f=>f+':'+document.fonts.check('40px '+f)).join(' ')"))
        if a.only:
            times = [float(x) for x in a.only.split(",")]
        else:
            times = [i / a.fps for i in range(round(a.fps * dur))]
        for i, t in enumerate(times):
            pg.evaluate("t=>window.render(t)", t)
            name = f"t{t:.2f}.png" if a.only else f"{i:05d}.png"
            pg.screenshot(path=str(outdir / name), omit_background=True)
        b.close()
    print("frames", len(times), "->", outdir)


if __name__ == "__main__":
    main()
