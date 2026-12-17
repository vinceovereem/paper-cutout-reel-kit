#!/usr/bin/env python3
"""Report loudness and format of a finished reel.

  python scripts/loudness.py <video.mp4>

Target: about -14 LUFS integrated, true peak <= -1.5 dBTP, 1080x1920, 30 fps, 35-45 s.
"""
import json
import subprocess
import sys

f = sys.argv[1]
p = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                    "stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate,channels:format=duration",
                    "-of", "json", f], capture_output=True, text=True, check=True).stdout
info = json.loads(p)
for s in info["streams"]:
    print(s)
print("duration", info["format"]["duration"])
m = subprocess.run(["ffmpeg", "-v", "info", "-i", f, "-af", "ebur128=peak=true", "-f", "null", "-"],
                   capture_output=True, text=True).stderr
tail = m[m.rindex("Summary:"):] if "Summary:" in m else m[-600:]
print(tail)
