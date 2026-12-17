#!/usr/bin/env python3
"""Shake check: estimate frame-to-frame shifts in chosen time ranges.

  python scripts/check_motion.py <reel.mp4> morning=4.8-11.4 spelling=12.55-13.7

For each consecutive frame pair it finds the (dx, dy) shift (within +-6 px at half size)
that best matches the previous frame. A smooth push-in or clip gives mostly (0, 0) or
slow drift; a jittered still shows many moves that reverse direction ("reversals").
Reversals well above zero in a still scene mean it is shaking: animate it with
image-to-video or use only a smooth push-in.
"""
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

video = sys.argv[1]
ranges = {}
for arg in sys.argv[2:]:
    name, r = arg.split("=")
    a, b = r.split("-")
    ranges[name] = (float(a), float(b))
if not ranges:
    sys.exit(__doc__)

with tempfile.TemporaryDirectory() as td:
    def frames(a, b):
        out, t, k = [], a, 0
        while t < b:
            f = Path(td) / "m.png"
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.3f}", "-i", video, "-frames:v", "1",
                            "-vf", "scale=540:-1", str(f)], check=True)
            out.append(np.asarray(Image.open(f).convert("L")).astype(float)[150:850, :])
            t += 1 / 30
            k += 1
        return out

    for name, (a, b) in ranges.items():
        F = frames(a, b)
        res = []
        for i in range(1, len(F)):
            A, C = F[i - 1], F[i]
            best = None
            for dy in range(-6, 7):
                for dx in range(-6, 7):
                    d = np.abs(A[8:-8, 8:-8] - np.roll(np.roll(C, dy, 0), dx, 1)[8:-8, 8:-8]).mean()
                    if best is None or d < best[0]:
                        best = (d, dx, dy)
            res.append((best[1], best[2]))
        moved = sum(1 for x in res if x != (0, 0))
        rev = sum(1 for i in range(1, len(res)) if res[i] != (0, 0) and res[i - 1] != (0, 0)
                  and np.sign(res[i][0]) == -np.sign(res[i - 1][0]) and res[i][0] != 0)
        print(f"{name}: moved pairs {moved}/{len(res)}, horizontal reversals {rev}")
