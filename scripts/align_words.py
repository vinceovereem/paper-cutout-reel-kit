#!/usr/bin/env python3
"""Word timestamps with faster-whisper.

  python scripts/align_words.py <audio> <out_words.json> [--model small.en]

Writes [{"w": word, "s": start, "e": end}, ...]. The audio is decoded with ffmpeg to a
16 kHz numpy array first, because some 'av' builds fail when faster-whisper opens a file path.
Model files are downloaded on first use (set WHISPER_MODEL to change the default).
"""
import argparse
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import decode  # noqa: E402


def transcribe(path, model="small.en"):
    from faster_whisper import WhisperModel
    m = WhisperModel(model, device="cpu", compute_type="int8")
    a = decode(path, sr=16000)
    segs, _ = m.transcribe(a, beam_size=5, word_timestamps=True)
    W = []
    for s in segs:
        for w in s.words:
            W.append({"w": w.word.strip(), "s": round(w.start, 3), "e": round(w.end, 3)})
    return W


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("audio")
    ap.add_argument("out")
    ap.add_argument("--model", default=os.environ.get("WHISPER_MODEL", "small.en"))
    a = ap.parse_args()
    W = transcribe(a.audio, a.model)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(W, ensure_ascii=False), encoding="utf-8")
    print(" ".join(w["w"] for w in W))
    print([(w["w"], w["s"]) for w in W])


if __name__ == "__main__":
    main()
