#!/usr/bin/env python3
"""Composite the overlay frames over the background and mux the final audio.

  python scripts/assemble.py <project> [--version v1]

Writes <out>/reel-<name>[-<version>].mp4: 1080x1920, 30 fps, H.264 (crf 17) + AAC 192k.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import FPS, build_dir, load_project, out_dir, project_dir, run  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("project")
ap.add_argument("--version", default="")
ap.add_argument("--audio", default="audio/final.wav")
a = ap.parse_args()
pdir = project_dir(a.project)
proj = load_project(pdir)
bdir = build_dir(pdir, proj)
name = proj.get("name", "reel") + (f"-{a.version}" if a.version else "")
out = out_dir(pdir, proj) / f"reel-{name}.mp4"
run(["ffmpeg", "-y", "-v", "error", "-i", bdir / "bg.mp4", "-framerate", FPS, "-i", bdir / "frames" / "%05d.png",
     "-i", bdir / a.audio, "-filter_complex", "[0:v][1:v]overlay=0:0:format=auto,format=yuv420p[v]",
     "-map", "[v]", "-map", "2:a", "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-r", FPS,
     "-c:a", "aac", "-b:a", "192k", "-t", str(proj["duration"]), "-movflags", "+faststart", out])
print("reel written:", out)
