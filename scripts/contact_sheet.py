#!/usr/bin/env python3
"""QA contact sheet: one frame per second, tiled, with the timestamp on each tile.

  python scripts/contact_sheet.py <reel.mp4> <out.png> [--fps 1] [--cols 8]
  python scripts/contact_sheet.py <reel.mp4> <out.png> --times 1.5,7.5,9.6   # key frames only

Check: every scene fills the frame, no card/bubble/caption covers a face, alerts match the
job on screen, captions stay in the safe zones and never sit on the end card.
"""
import argparse
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw

ap = argparse.ArgumentParser()
ap.add_argument("video")
ap.add_argument("out")
ap.add_argument("--fps", type=float, default=1.0)
ap.add_argument("--cols", type=int, default=8)
ap.add_argument("--times")
a = ap.parse_args()
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                            "default=nw=1:nk=1", a.video], capture_output=True, text=True).stdout)
times = [float(x) for x in a.times.split(",")] if a.times else \
    [i / a.fps for i in range(int(dur * a.fps) + 1) if i / a.fps < dur - 0.02]
w, h = 270, 480
cols = a.cols
rows = (len(times) + cols - 1) // cols
S = Image.new("RGB", (cols * (w + 8), rows * (h + 8)), "white")
d = ImageDraw.Draw(S)
with tempfile.TemporaryDirectory() as td:
    for i, t in enumerate(times):
        f = Path(td) / f"{i}.png"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.3f}", "-i", a.video, "-frames:v", "1",
                        "-vf", f"scale={w}:{h}", str(f)], check=True)
        x, y = (i % cols) * (w + 8), (i // cols) * (h + 8)
        S.paste(Image.open(f).convert("RGB"), (x, y))
        d.rectangle([x, y, x + 62, y + 20], fill="black")
        d.text((x + 4, y + 4), f"{t:.2f}s", fill="white")
S.save(a.out)
print(len(times), "frames ->", a.out)
