#!/usr/bin/env python3
"""Word timestamps for captions. This does not use ElevenLabs or any other API.

  python scripts/align_words.py <audio> <out_words.json> [--model small.en]
  python scripts/align_words.py <audio> <out_words.json> --words vo/words.json
  python scripts/align_words.py <audio> <out_words.json> --even-text "This is Suzy. She can ..."

The default is faster-whisper on this machine (model files download on first use;
set WHISPER_MODEL to change it). --words and --even-text need no install and no network.

--words accepts a JSON list of {"w", "s", "e"} (seconds), or {"word","start","end"},
or lines of "start end word". --even-text spreads the words evenly across the audio.
That timing is rough: fine for a first caption pass, not a substitute for a real aligner.

Writes [{"w": word, "s": start, "e": end}, ...]. The Whisper path decodes with ffmpeg
to a 16 kHz numpy array first, because some 'av' builds fail when faster-whisper opens a path.
"""
import argparse
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import decode, probe_duration  # noqa: E402


def transcribe(path, model="small.en"):
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        sys.exit(
            "faster-whisper is not installed. Alignment does not use ElevenLabs.\n"
            "Install it with: pip install faster-whisper\n"
            "Or pass timings you already have:\n"
            "  python scripts/align_words.py <audio> <out.json> --words vo/words.json\n"
            "  python scripts/align_words.py <audio> <out.json> --even-text \"the narration\""
        )
    m = WhisperModel(model, device="cpu", compute_type="int8")
    a = decode(path, sr=16000)
    segs, _ = m.transcribe(a, beam_size=5, word_timestamps=True)
    W = []
    for s in segs:
        for w in s.words:
            W.append({"w": w.word.strip(), "s": round(w.start, 3), "e": round(w.end, 3)})
    return W


def normalise_words(data):
    if isinstance(data, dict):
        data = data.get("words", data.get("segments"))
    if not isinstance(data, list) or not data:
        sys.exit("words file must be a non-empty list of {w, s, e}")
    out = []
    for i, item in enumerate(data):
        if not isinstance(item, dict):
            sys.exit(f"word {i} is not an object")
        w = item.get("w", item.get("word", item.get("text")))
        s = item.get("s", item.get("start"))
        e = item.get("e", item.get("end"))
        if not str(w or "").strip() or s is None or e is None:
            sys.exit(f"word {i} needs w/s/e (or word/start/end)")
        s, e = float(s), float(e)
        if e < s:
            sys.exit(f"word {i} ({w}) ends before it starts")
        out.append({"w": str(w).strip(), "s": round(s, 3), "e": round(e, 3)})
    return out


def load_words_file(path):
    raw = Path(path).read_text(encoding="utf-8").strip().lstrip("\ufeff")
    if not raw:
        sys.exit(f"empty words file: {path}")
    if raw[0] in "[{":
        return normalise_words(json.loads(raw))
    out = []
    for line in raw.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        if len(parts) < 3:
            sys.exit(f"expected 'start end word' in {path}: {line}")
        try:
            s, e = float(parts[0]), float(parts[1])
        except ValueError:
            sys.exit(f"expected 'start end word' in {path}: {line}")
        out.append({"w": " ".join(parts[2:]), "s": s, "e": e})
    return normalise_words(out)


def even_words(text, duration):
    words = [w for w in text.replace("\n", " ").split(" ") if w]
    if not words:
        sys.exit("no words in --even-text")
    if duration <= 0:
        sys.exit("audio duration is 0")
    lead = min(0.05, duration / 10)
    tail = min(0.15, duration / 10)
    span = max(duration - lead - tail, 0.05)
    step = span / len(words)
    out = []
    for i, w in enumerate(words):
        s = lead + i * step
        e = min(duration, s + step * 0.92)
        if e < s:
            e = s
        out.append({"w": w, "s": round(s, 3), "e": round(e, 3)})
    return out


def write_words(path, words):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(words, ensure_ascii=False), encoding="utf-8")
    print(" ".join(w["w"] for w in words))
    print([(w["w"], w["s"]) for w in words])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("audio")
    ap.add_argument("out")
    ap.add_argument("--model", default=os.environ.get("WHISPER_MODEL", "small.en"))
    ap.add_argument("--words", help="manual timing file. No Whisper and no API.")
    ap.add_argument("--even-text", help="spread these words evenly across the audio. Rough, offline.")
    a = ap.parse_args()
    if a.words and a.even_text:
        sys.exit("pass only one of --words and --even-text")
    if a.words:
        W = load_words_file(a.words)
    elif a.even_text:
        W = even_words(a.even_text, probe_duration(a.audio))
        print("even timings are rough; replace them with --words or faster-whisper before you lock the edit")
    else:
        W = transcribe(a.audio, a.model)
    write_words(a.out, W)


if __name__ == "__main__":
    main()
