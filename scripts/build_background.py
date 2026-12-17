#!/usr/bin/env python3
"""Render the paper-cutout background video from <project>/timeline.json.

  python scripts/build_background.py <project>

Writes <build>/bg.mp4 (1080x1920, 30 fps, no audio).

timeline.json:
  "duration": 43.3,
  "images": {"s1": "img/s1.png", ...},          # stills (PNG/JPG)
  "clips":  {"c1": "vid/c1.mp4", ...},           # image-to-video clips
  "segments": [ {"start": 0, "end": 4.75, "type": "clip", "src": "c1", "offset": 0,
                 "zoom": [1.0, 1.03], "anchor": [0.5, 0.5]}, ... ]

Segment types
  clip       play a clip, stepped to 12 fps for a stop-motion feel. "offset" is where in
             the clip to start. When the clip runs out, its last frame is held and the
             "zoom" ramp continues (a smooth push-in, never shake).
  hold       hold one frame of a clip ("at": seconds into the clip) with an optional push-in.
  still      a still image with a smooth slow push-in ("zoom": [from, to]). No jitter.
  flick      quick cuts between frames every "every" seconds (montage). Items are
             {"clip": name, "at": t} or {"image": name}. No shake.
  blur       a clip frame or still ("src", "at"), blurred and tinted forest, for phone scenes.
  endcard    plain cream (#F6F5F1).
Rules baked in: every frame covers the whole 1080x1920 frame (cover scaling at >= 1.02x),
and stills only ever move with a smooth push-in.
"""
import math
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import FPS, H, W, build_dir, load_project, project_dir, rel  # noqa: E402

STEP = 12  # clips are sampled at 12 fps


def main():
    pdir = project_dir()
    proj = load_project(pdir)
    tl = proj["timeline"] if "timeline" in proj else None
    if tl is None:
        import json
        tl = json.loads((pdir / "timeline.json").read_text())
    bdir = build_dir(pdir, proj)
    dur = float(tl.get("duration", proj.get("duration")))

    IM = {}
    for n, p in tl.get("images", {}).items():
        im = Image.open(rel(pdir, p)).convert("RGB")
        IM[n] = im.resize((1240, round(im.height * 1240 / im.width)), Image.LANCZOS)
    V = {}
    for n, p in tl.get("clips", {}).items():
        d = bdir / "clip_frames" / n
        d.mkdir(parents=True, exist_ok=True)
        if not any(d.iterdir()):
            subprocess.run(["ffmpeg", "-v", "error", "-i", str(rel(pdir, p)), "-vf", "scale=1240:-1",
                            str(d / "%04d.png")], check=True)
        V[n] = sorted(d.glob("*.png"))
    cache = {}

    def clip_fps(n):
        return tl.get("clip_fps", {}).get(n, 24)

    def frame_at(n, tt):
        """Stepped frame: floor(tt*12)/12, mapped onto the clip's own frame rate."""
        fs = V[n]
        i = min(len(fs) - 1, int(math.floor(max(tt, 0) * STEP)) * int(round(clip_fps(n) / STEP)))
        return load(fs[i])

    def frame_exact(n, tt):
        fs = V[n]
        return load(fs[min(len(fs) - 1, int(round(tt * clip_fps(n))))])

    def load(p):
        if p not in cache:
            if len(cache) > 60:
                cache.clear()
            cache[p] = Image.open(p).convert("RGB")
        return cache[p]

    def place(src, zoom=1.0, ax=0.5, ay=0.5):
        sw, sh = src.size
        s = max(W / sw, H / sh) * zoom * 1.02
        ox, oy = (W - sw * s) * ax, (H - sh * s) * ay
        # output -> input affine
        return src.transform((W, H), Image.AFFINE, (1 / s, 0, -ox / s, 0, 1 / s, -oy / s),
                             resample=Image.BILINEAR)

    def lin(t, a, b):
        return min(1, max(0, (t - a) / (b - a))) if b > a else 1.0

    def zoom_at(seg, t):
        z = seg.get("zoom", 1.0)
        if isinstance(z, (int, float)):
            return float(z)
        return z[0] + (z[1] - z[0]) * lin(t, seg["start"], seg["end"])

    cream = Image.new("RGB", (W, H), (246, 245, 241))

    def make(seg):
        a, b = seg["start"], seg["end"]
        ax, ay = seg.get("anchor", [0.5, 0.5])
        kind = seg["type"]
        if kind == "clip":
            n, off = seg["src"], seg.get("offset", 0)
            clip_len = len(V[n]) / clip_fps(n)
            usable = seg.get("use_until", clip_len)

            def fn(t):
                tt = off + (t - a)
                if tt < usable:
                    return place(frame_at(n, tt), zoom_at(seg, t), ax, ay)
                # clip exhausted: hold its last usable frame with the push-in
                held = (frame_at(n, seg["hold_at"]) if seg.get("hold_stepped") else frame_exact(n, seg["hold_at"])) \
                    if "hold_at" in seg else frame_at(n, usable - 1 / STEP)
                z = seg.get("hold_zoom")
                if z:
                    zz = z[0] + (z[1] - z[0]) * lin(t, a + usable - off, b)
                else:
                    zz = zoom_at(seg, t)
                hax, hay = seg.get("hold_anchor", [ax, ay])
                return place(held, zz, hax, hay)
            return fn
        if kind == "hold":
            im = frame_exact(seg["src"], seg.get("at", 0))
            return lambda t: place(im, zoom_at(seg, t), ax, ay)
        if kind == "still":
            im = IM[seg["src"]]
            return lambda t: place(im, zoom_at(seg, t), ax, ay)
        if kind == "flick":
            items, every = seg["items"], seg.get("every", 0.425)

            def fn(t):
                it = items[min(len(items) - 1, int((t - a) / every))]
                z = it.get("zoom", seg.get("zoom", 1.0))
                z = z if isinstance(z, (int, float)) else z[0]
                iax, iay = it.get("anchor", [ax, ay])
                src = frame_exact(it["clip"], it.get("at", 0)) if "clip" in it else IM[it["image"]]
                return place(src, z, iax, iay)
            return fn
        if kind == "blur":
            src = frame_exact(seg["src"], seg.get("at", 0)) if seg["src"] in V else IM[seg["src"]]
            bl = src.filter(ImageFilter.GaussianBlur(seg.get("blur", 10)))
            bl = Image.blend(bl, Image.new("RGB", bl.size, (30, 58, 50)), seg.get("tint", 0.28))
            return lambda t: place(bl, zoom_at(seg, t), ax, ay)
        if kind == "endcard":
            return lambda t: cream
        sys.exit(f"unknown segment type {kind}")

    segs = [(s["start"], s["end"], make(s)) for s in tl["segments"]]
    out = bdir / "bg.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s",
                          f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
                          "-crf", "15", "-pix_fmt", "yuv420p", str(out)], stdin=subprocess.PIPE)
    N = round(dur * FPS)
    for f in range(N):
        t = f / FPS
        im = None
        for s0, s1, fn in segs:
            if s0 <= t < s1:
                im = fn(t)
                break
        if im is None:
            im = segs[-1][2](t)
        p.stdin.write(im.tobytes())
    p.stdin.close()
    p.wait()
    print("background written:", out, N, "frames")


if __name__ == "__main__":
    main()
