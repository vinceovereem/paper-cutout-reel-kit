#!/usr/bin/env python3
"""Render the cover / thumbnail PNG (1080x1920) from project.json "cover".

  python scripts/make_cover.py <project>

project.json:
  "cover": {"image": "img/s1_anchor.png", "line1": "One day in", "highlight": "Suzy's",
            "line3": "life", "badge": "Tutor · paid on WhatsApp", "position": "center 40%"}
Writes <out>/cover-<name>.png. Keep the title inside the centre of the frame: Instagram
crops covers to a 3:4 or 1:1 tile in the profile grid.
"""
import html
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import build_dir, find_chrome, load_project, out_dir, project_dir, rel, stage_assets  # noqa: E402

pdir = project_dir()
proj = load_project(pdir)
bdir = build_dir(pdir, proj)
stage_assets(bdir)
C = proj["cover"]
img = os.path.relpath(rel(pdir, C["image"]), bdir)
E = html.escape
doc = f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:Bakbak;src:url(assets/brand/bakbak-one.woff2) format('woff2')}}
@font-face{{font-family:JBM;src:url(assets/brand/jetbrains-mono.ttf)}}
*{{margin:0;padding:0;box-sizing:border-box}}html,body{{width:1080px;height:1920px;overflow:hidden}}
.bg{{position:absolute;inset:0;background:url({img}) {C.get("position", "center 40%")}/cover}}
.t{{position:absolute;left:60px;right:60px;top:330px;text-align:center;font-family:Bakbak;font-size:128px;line-height:1.02;text-transform:uppercase;color:#fff;-webkit-text-stroke:16px #1E3A32;paint-order:stroke fill;text-shadow:0 8px 24px rgba(0,0,0,.35)}}
.t span{{color:#10B981}}
.s{{position:absolute;left:0;right:0;top:1340px;display:flex;justify-content:center}}
.s div{{font-family:JBM;font-weight:700;font-size:40px;letter-spacing:.08em;color:#F6F5F1;background:rgba(30,58,50,.94);padding:18px 30px;border-radius:16px;text-transform:uppercase}}
.s i{{display:inline-block;width:16px;height:16px;border-radius:50%;background:#10B981;margin-right:14px;vertical-align:3px}}
</style></head><body><div class="bg"></div><div class="t">{E(C.get("line1", "One day in"))}<br><span>{E(C["highlight"])}</span> {E(C.get("line3", "life"))}</div><div class="s"><div><i></i>{E(C.get("badge", ""))}</div></div></body></html>"""
(bdir / "cover.html").write_text(doc, encoding="utf-8")
out = out_dir(pdir, proj) / f"cover-{proj.get('name', 'reel')}.png"
from playwright.sync_api import sync_playwright  # noqa: E402
with sync_playwright() as p:
    exe = find_chrome()
    b = p.chromium.launch(**({"executable_path": exe} if exe else {}), args=["--no-sandbox", "--allow-file-access-from-files"])
    pg = b.new_page(viewport={"width": 1080, "height": 1920})
    pg.goto((bdir / "cover.html").resolve().as_uri(), wait_until="networkidle")
    pg.evaluate("document.fonts.ready")
    pg.screenshot(path=str(out))
    b.close()
print("cover written:", out)
