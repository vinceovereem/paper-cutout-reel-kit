#!/usr/bin/env python3
"""Mix the voiceover with quiet synthetic UI sounds and normalise to about -14 LUFS.

  python scripts/mix_audio.py <project> [--vo build/vo/vo.wav]

overlays.json "mix" (all optional):
  "vo": "build/vo/vo.wav", "vo_offset": 0.15,
  "dings": [7.3, ...],          # notification arrivals (defaults to overlays notifications)
  "swishes": [4.75, ...],       # paper swishes on cuts (default: timeline segment starts)
  "taps": [...],                # button taps (default: chat presses + bank confirm)
  "extra_recv": [...], "extra_dings": [...]
Adds send/receive blips for chat rows, dings for notifications, taps, and soft paper
swishes. No music is added: the trending sound is added in the Instagram app.
Writes <build>/audio/premix.wav and <build>/audio/final.wav (stereo, 48 kHz, ~-14 LUFS).
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import SR, build_dir, decode, load_json, load_project, project_dir, rel, write_wav  # noqa: E402


def measure_lufs(path):
    import re
    m = subprocess.run(["ffmpeg", "-v", "info", "-i", str(path), "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    tail = m[m.rindex("Summary:"):] if "Summary:" in m else m
    g = re.search(r"I:\s+(-?[\d.]+) LUFS", tail)
    return float(g.group(1)) if g else None


def blip(f0, f1, dur, amp):
    t = np.arange(int(dur * SR)) / SR
    f = np.linspace(f0, f1, len(t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    env = np.exp(-t / (dur / 4)) * np.minimum(1, t / 0.003)
    return (np.sin(ph) * env * amp).astype(np.float32)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--vo")
    ap.add_argument("--lufs", type=float, default=-14.0)
    a = ap.parse_args()
    pdir = project_dir(a.project)
    proj = load_project(pdir)
    bdir = build_dir(pdir, proj)
    O = load_json(pdir / "overlays.json")
    M = O.get("mix", {})
    T = load_json(bdir / "timing.json")
    D = float(proj["duration"])
    off = float(M.get("vo_offset", O.get("vo_offset", 0.15)))
    vo_path = rel(pdir, a.vo or M.get("vo", "build/vo/vo.wav"))
    out = np.zeros(int(D * SR), np.float32)
    vo = decode(vo_path)
    i0 = int(off * SR)
    out[i0:i0 + len(vo)] += vo[:len(out) - i0]

    def add(x, t):
        i = int(t * SR)
        if i < 0 or i >= len(out):
            return
        n = min(len(x), len(out) - i)
        out[i:i + n] += x[:n]

    send = blip(900, 1500, 0.09, 0.10)
    recv = blip(1300, 800, 0.12, 0.09)
    ding = np.concatenate([blip(1568, 1568, 0.10, 0.06), blip(2093, 2093, 0.16, 0.06)])
    tap = blip(2500, 1800, 0.03, 0.08)
    for t in T.get("sends", []):
        add(send, t)
    for t in T.get("recv", []):
        add(recv, t)
    for t in M.get("dings", T.get("notifications", [])):
        add(ding * 0.8, t)
    for t in M.get("taps", T.get("presses", []) + ([T["confirm"]] if T.get("confirm", -1) >= 0 else [])):
        add(tap, t)
    for t in M.get("extra_recv", []):
        add(recv, t)
    for t in M.get("extra_dings", []):
        add(ding, t)
    swishes = M.get("swishes")
    if swishes is None:
        tl = load_json(pdir / "timeline.json")
        swishes = [s["start"] for s in tl["segments"][1:]]
        for s in tl["segments"]:
            if s["type"] == "flick":
                k = s["start"] + s.get("every", 0.425)
                while k < s["end"] - 0.01:
                    swishes.append(round(k, 3)); k += s.get("every", 0.425)
    rng = np.random.default_rng(3)

    def swish(dur=0.18, amp=0.05):
        n = int(dur * SR)
        x = rng.normal(0, 1, n).astype(np.float32)
        x = np.convolve(x, np.ones(30) / 30, "same") * np.hanning(n) * amp * 3
        return x.astype(np.float32)

    for t in sorted(swishes):
        add(swish(), t - 0.05)
    adir = bdir / "audio"
    adir.mkdir(exist_ok=True)
    write_wav(adir / "premix.wav", out)
    # two-pass loudnorm to the target
    meas = subprocess.run(["ffmpeg", "-v", "info", "-i", str(adir / "premix.wav"), "-af",
                           f"loudnorm=I={a.lufs}:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                          capture_output=True, text=True).stderr
    j = json.loads(meas[meas.rindex("{"):meas.rindex("}") + 1])
    flt = (f"loudnorm=I={a.lufs}:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
           f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:"
           f"linear=true,aresample={SR}")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(adir / "premix.wav"), "-af", flt, "-ac", "2",
                    "-ar", str(SR), "-c:a", "pcm_s16le", str(adir / "final.wav")], check=True)
    # loudnorm can land ~1 LU off on dynamic mixes; measure and correct with a plain gain.
    got = measure_lufs(adir / "final.wav")
    for _ in range(3):
        if got is None or abs(got - a.lufs) <= 0.3:
            break
        tmp = adir / "final_gain.wav"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(adir / "final.wav"), "-af",
                        f"volume={a.lufs - got:.2f}dB,alimiter=limit=0.84:level=false", "-c:a", "pcm_s16le",
                        str(tmp)], check=True)
        tmp.replace(adir / "final.wav")
        got = measure_lufs(adir / "final.wav")
    print(f"mixed: {adir / 'final.wav'} ({got} LUFS)")


if __name__ == "__main__":
    main()
