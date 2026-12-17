#!/usr/bin/env python3
"""Tighten and speed up a narration take, keeping word timestamps in sync.

  python scripts/prepare_vo.py <project> <take.mp3> [--name vo]

Steps (the settings used for the approved tutor reel):
  1. pauses longer than 0.45 s are shortened to 0.38 s (leading silence kept to 0.05 s,
     trailing silence to 0.25 s), with 8 ms fades at each join;
  2. the result is sped up 1.08x with ffmpeg atempo;
  3. faster-whisper aligns the words on the final file.
Writes <build>/vo/<name>.wav (48 kHz mono) and <build>/vo/<name>_words.json.
Listen to the result and read the printed transcript: pick the best take before going on.
"""
import argparse
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import SR, build_dir, decode, project_dir, rel, save_json, write_wav  # noqa: E402
from align_words import transcribe  # noqa: E402


def tighten(x, max_gap=0.45, keep=0.38, thresh_db=-46):
    w = int(0.01 * SR)
    rms = np.array([np.sqrt(np.mean(x[i:i + w] ** 2) + 1e-12) for i in range(0, len(x) - w, w)])
    sil = 20 * np.log10(rms) < thresh_db
    runs, i = [], 0
    while i < len(sil):
        if sil[i]:
            j = i
            while j < len(sil) and sil[j]:
                j += 1
            runs.append((i * 0.01, j * 0.01))
            i = j
        else:
            i += 1
    dur = len(x) / SR
    cuts = []
    for a, b in runs:
        if a < 0.05:
            if b > 0.08:
                cuts.append((0.0, b - 0.05))
            continue
        if b >= dur - 0.02:
            cuts.append((a + 0.25, dur))
            continue
        if b - a > max_gap:
            m = (a + b) / 2
            cuts.append((m - keep / 2, m + keep / 2))
    segs, t = [], 0.0
    for a, b in cuts:
        if a > t:
            segs.append((t, a))
        t = b
    if t < dur:
        segs.append((t, dur))
    fade = int(0.008 * SR)
    parts = []
    for a, b in segs:
        p = x[int(a * SR):int(b * SR)].copy()
        if len(p) > 2 * fade:
            p[:fade] *= np.linspace(0, 1, fade)
            p[-fade:] *= np.linspace(1, 0, fade)
        parts.append(p)
    return np.concatenate(parts), len(cuts)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("take")
    ap.add_argument("--name", default="vo")
    ap.add_argument("--max-gap", type=float, default=0.45)
    ap.add_argument("--keep", type=float, default=0.38)
    ap.add_argument("--speed", type=float, default=1.08)
    ap.add_argument("--model", default=None)
    a = ap.parse_args()
    pdir = project_dir(a.project)
    bdir = build_dir(pdir)
    vod = bdir / "vo"
    vod.mkdir(exist_ok=True)
    x = decode(rel(pdir, a.take))
    y, n = tighten(x, a.max_gap, a.keep)
    tight = vod / f"{a.name}_tight.wav"
    write_wav(tight, y)
    out = vod / f"{a.name}.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(tight), "-af", f"atempo={a.speed}",
                    "-ar", str(SR), "-ac", "1", str(out)], check=True)
    print(f"{len(x)/SR:.2f}s -> tightened {len(y)/SR:.2f}s ({n} pauses cut) -> x{a.speed}: "
          f"{len(decode(out))/SR:.2f}s")
    W = transcribe(out, a.model) if a.model else transcribe(out)
    save_json(vod / f"{a.name}_words.json", W, indent=0)
    print(" ".join(w["w"] for w in W))
    print("wrote", out)


if __name__ == "__main__":
    main()
