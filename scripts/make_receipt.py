#!/usr/bin/env python3
"""Make the Vcents WhatsApp receipt image shown in the chat, from the base receipt design.

  python scripts/make_receipt.py <out.png> '<json values>'
  python scripts/make_receipt.py --test <out.png>      # re-renders the base values and reports the difference

values: {"amount": "£35.00", "date": "17 Dec 2026 · 19:42", "note": "Maths lesson",
         "fromname": "Tom Harris", "fromdet": "+447700900123", "initfrom": "TH",
         "toname": "Suzy Clarke Tutoring", "initto": "SC", "ref": "3a9e77c1"}
Use English names and phone numbers from the Ofcom drama range (07700 900xxx).
Paths are relative to this kit: assets/receipt/receipt-base.png and assets/fonts/.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

KIT = Path(__file__).resolve().parent.parent
BASE = KIT / "assets" / "receipt" / "receipt-base.png"
BAK = str(KIT / "assets" / "fonts" / "BakbakOne-Regular.ttf")
GEI = str(KIT / "assets" / "fonts" / "Geist-VariableFont_wght.ttf")
GMO = str(KIT / "assets" / "fonts" / "GeistMono-VariableFont_wght.ttf")


def font(path, size):
    f = ImageFont.truetype(path, size)
    if path != BAK:
        try:
            f.set_variation_by_axes([400])
        except Exception:
            pass
    return f


orig = Image.open(BASE).convert("RGB")
O = np.array(orig).astype(int)


def ink(region, bg=(255, 255, 255), thr=60):
    x0, y0, x1, y1 = region
    sub = O[y0:y1, x0:x1]
    m = np.abs(sub - np.array(bg)).sum(axis=2) > thr
    ys, xs = np.where(m)
    return (xs.min() + x0, ys.min() + y0, xs.max() + x0 + 1, ys.max() + y0 + 1)


def fit(path, text, width):
    best = None
    for s2 in range(20, 300):
        s = s2 / 2
        f = font(path, s)
        b = f.getbbox(text, anchor="ls")
        d = abs((b[2] - b[0]) - width)
        if best is None or d < best[0]:
            best = (d, s)
    return best[1]


ITEMS = {
    "amount": ((100, 440, 800, 535), "£140.00", BAK, (255, 255, 255)),
    "date": ((300, 615, 600, 650), "24 Nov 2026 · 18:52", GEI, (255, 255, 255)),
    "note": ((360, 680, 540, 720), "Leak repair", GEI, (246, 245, 241)),
    "fromname": ((200, 825, 790, 865), "Priya Shah", BAK, (255, 255, 255)),
    "fromdet": ((200, 866, 790, 895), "+447700900456", GEI, (255, 255, 255)),
    "initfrom": ((120, 825, 185, 870), "PS", BAK, (246, 245, 241)),
    "toname": ((200, 975, 790, 1015), "Hughes Plumbing & Heating", BAK, (255, 255, 255)),
    "initto": ((120, 975, 185, 1020), "HP", BAK, (236, 253, 245)),
    "ref": ((672, 1085, 790, 1115), "8f2c41d0", GMO, (255, 255, 255)),
}
COLS = {"amount": (24, 24, 27), "date": (107, 114, 128), "note": (24, 24, 27), "fromname": (24, 24, 27),
        "fromdet": (107, 114, 128), "initfrom": (24, 24, 27), "toname": (24, 24, 27), "initto": (4, 120, 87),
        "ref": (24, 24, 27)}


def tdraw(d, text, f, x, base, col, tr):
    for i, ch in enumerate(text):
        d.text((x + f.getlength(text[:i]) + i * tr, base), ch, font=f, fill=col, anchor="ls")


def twidth(text, f, tr):
    fb = f.getbbox(text, anchor="ls")
    return fb[2] - fb[0] + tr * (len(text) - 1)


meta = {}
for k, (reg, t, fp, bg) in ITEMS.items():
    bb = ink(reg, bg)
    tw = bb[2] - bb[0]
    s0 = fit(fp, t, tw)
    best = None
    x0, y0, x1, y1 = reg
    for s in [s0 + dd / 2 for dd in range(-12, 17)]:
        f = font(fp, s)
        fb = f.getbbox(t, anchor="ls")
        n = max(1, len(t) - 1)
        tr = (tw - (fb[2] - fb[0])) / n
        base = bb[1] - fb[1]
        im = Image.new("RGB", (x1 - x0, y1 - y0), bg)
        d = ImageDraw.Draw(im)
        tdraw(d, t, f, bb[0] - fb[0] - x0, base - y0, COLS[k], tr)
        diff = np.abs(np.array(im).astype(int) - O[y0:y1, x0:x1]).sum()
        if best is None or diff < best[0]:
            best = (diff, s, tr, base)
    meta[k] = dict(bb=bb, size=best[1], tr=best[2], base=best[3], cx=(bb[0] + bb[2]) / 2)
    fb = font(fp, best[1]).getbbox(t, anchor="ls")
    meta[k]["left"] = bb[0] - fb[0]


def render(vals, out):
    im = orig.copy()
    d = ImageDraw.Draw(im)

    def put(k, text, align, right=None):
        m = meta[k]
        f = font(ITEMS[k][2], m["size"])
        fb = f.getbbox(text, anchor="ls")
        w = twidth(text, f, m["tr"])
        if align == "c":
            x = m["cx"] - w / 2 - fb[0]
        elif align == "r":
            x = right - w - fb[0]
        else:
            x = m["left"]
        tdraw(d, text, f, x, m["base"], COLS[k], m["tr"])

    def wipe(reg, col):
        d.rectangle([reg[0], reg[1], reg[2], reg[3]], fill=col)

    wipe(ITEMS["amount"][0], (255, 255, 255)); put("amount", vals["amount"], "c")
    wipe(ITEMS["date"][0], (255, 255, 255)); put("date", vals["date"], "c")
    d.rectangle([340, 665, 560, 735], fill=(255, 255, 255))
    f = font(GEI, meta["note"]["size"])
    w = twidth(vals["note"], f, meta["note"]["tr"])
    pw = w + 65
    d.rounded_rectangle([450 - pw / 2, 672, 450 + pw / 2 - 1, 727], radius=28, fill=(246, 245, 241))
    put("note", vals["note"], "c")
    wipe(ITEMS["fromname"][0], (255, 255, 255)); put("fromname", vals["fromname"], "l")
    wipe((200, 866, 790, 895), (255, 255, 255)); put("fromdet", vals["fromdet"], "l")
    d.ellipse([116, 810, 187, 881], fill=(246, 245, 241)); put("initfrom", vals["initfrom"], "c")
    wipe(ITEMS["toname"][0], (255, 255, 255)); put("toname", vals["toname"], "l")
    d.ellipse([116, 960, 187, 1031], fill=(236, 253, 245)); put("initto", vals["initto"], "c")
    wipe(ITEMS["ref"][0], (255, 255, 255)); put("ref", vals["ref"], "r", right=meta["ref"]["bb"][2])
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    im.save(out)


if __name__ == "__main__":
    if sys.argv[1] == "--test":
        render({k: v[1] for k, v in ITEMS.items()}, sys.argv[2])
        R = np.array(Image.open(sys.argv[2]).convert("RGB")).astype(int)
        diff = np.abs(R - O).sum(axis=2)
        print("mean diff", round(float(diff.mean()), 3), "pixels>90:", int((diff > 90).sum()))
    else:
        render(json.loads(sys.argv[2]), sys.argv[1])
        print("receipt written:", sys.argv[1])
