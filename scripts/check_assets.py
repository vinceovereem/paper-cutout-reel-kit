#!/usr/bin/env python3
"""Check the files the local build reads. No API key and no network.

  python scripts/check_assets.py <project>
  python scripts/generate.py <project> assets

The build (background, captions, cards, mix, loudness, QA) reads timeline.json
and a voice file. It does not care which tool made them.

Canonical names generate.py also uses:
  img/<name>.png     PNG or JPG, vertical 9:16, 1080x1920 or larger
  vid/<name>.mp4     MP4 or MOV, vertical 9:16, about 5 seconds; audio ignored
  vo/take.wav        or vo/take.mp3, speech only, no music
  vo/words.json      optional manual caption timings (see align_words.py)
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import load_json, project_dir, rel  # noqa: E402

IMAGE_SPEC = "PNG or JPG, vertical 9:16, ideally 1080x1920 or larger. No text in the picture."
CLIP_SPEC = "MP4 or MOV, vertical 9:16, about 5 seconds, 24 fps is fine. Audio is ignored."
VOICE_SPEC = "WAV or MP3, speech only, no music. Any sample rate."
VOICE_CANDIDATES = (
    "vo/take.wav", "vo/take.mp3", "vo/narration.wav", "vo/narration.mp3", "vo/vo.wav", "vo/vo.mp3",
)
WORD_CANDIDATES = (
    "build/vo/vo_words.json", "vo/words.json", "vo/take_words.json", "vo/vo_words.json",
)


def _ratio_note(w, h):
    if not h:
        return "unreadable size"
    ratio = w / h
    if 0.50 <= ratio <= 0.65:
        return ""
    return f"aspect {w}x{h} is not vertical 9:16"


def inspect_image(path):
    from PIL import Image
    with Image.open(path) as im:
        w, h = im.size
    notes = []
    aspect = _ratio_note(w, h)
    if aspect:
        notes.append(aspect)
    if w < 1080 or h < 1920:
        notes.append(f"{w}x{h} is below 1080x1920; the build will scale it up")
    return notes


def inspect_clip(path):
    cmd = ["ffprobe", "-v", "error", "-select_streams", "v:0",
           "-show_entries", "stream=width,height:format=duration", "-of", "json", str(path)]
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, check=True).stdout
        info = json.loads(out or "{}")
    except (OSError, subprocess.CalledProcessError, json.JSONDecodeError):
        return ["could not read with ffprobe"]
    st = (info.get("streams") or [{}])[0]
    w, h = int(st.get("width") or 0), int(st.get("height") or 0)
    dur = float((info.get("format") or {}).get("duration") or 0)
    notes = []
    aspect = _ratio_note(w, h)
    if aspect:
        notes.append(aspect)
    if dur and (dur < 2 or dur > 8):
        notes.append(f"duration {dur:.1f}s (about 5s is usual; a shorter clip is held on its last frame)")
    return notes


def find_first(pdir, candidates, explicit=None):
    if explicit:
        path = rel(pdir, explicit)
        if path.exists():
            return path
    for c in candidates:
        path = pdir / c
        if path.exists():
            return path
    return None


def check(pdir, strict=False):
    """Print a report. Return 0 when the timeline media and a voice file are present."""
    pdir = Path(pdir)
    problems = []
    warnings = []
    print(f"project: {pdir}")

    tl_path = pdir / "timeline.json"
    if not tl_path.exists():
        print("  MISSING timeline.json")
        problems.append("timeline.json")
        tl = {}
    else:
        tl = load_json(tl_path)
        print("timeline (these paths are what the build reads):")
        for kind, key, spec, inspect in (
            ("image", "images", IMAGE_SPEC, inspect_image),
            ("clip", "clips", CLIP_SPEC, inspect_clip),
        ):
            items = tl.get(key) or {}
            if not items and kind == "clip":
                print("  (no clips; stills and push-ins only)")
                continue
            for name, rel_path in items.items():
                path = rel(pdir, rel_path)
                if not path.exists():
                    print(f"  MISSING {kind} {name}: {rel_path}")
                    print(f"           {spec}")
                    problems.append(f"{kind}:{name}")
                    continue
                notes = inspect(path)
                flag = "ok" if not notes else "warn"
                print(f"  {flag} {kind} {name}: {rel_path}" + (f" — {'; '.join(notes)}" if notes else ""))
                if notes:
                    warnings.extend(notes)
                    if strict:
                        problems.append(f"{kind}:{name}")

    proj = load_json(pdir / "project.json") if (pdir / "project.json").exists() else {}
    voice = find_first(pdir, VOICE_CANDIDATES, proj.get("voice_file"))
    if voice:
        print(f"  ok voice: {voice.relative_to(pdir)} — {VOICE_SPEC}")
    else:
        print(f"  MISSING voice: vo/take.wav or vo/take.mp3 — {VOICE_SPEC}")
        problems.append("voice")

    words = find_first(pdir, WORD_CANDIDATES, proj.get("words_file"))
    if words:
        print(f"  ok words: {words.relative_to(pdir)}")
    else:
        print("  words not found yet (needed before captions, not before the background).")
        print("    python scripts/align_words.py <build/vo/vo.wav> <build/vo/vo_words.json>")
        print("    or --words vo/words.json, or --even-text \"the narration\"")

    prompts = pdir / "prompts.json"
    if prompts.exists():
        cfg = load_json(prompts)
        print("canonical names (what generate.py writes; JPG/MOV are fine if timeline.json points at them):")
        for spec in cfg.get("images") or []:
            path = pdir / "img" / f"{spec['name']}.png"
            alts = [p for ext in (".jpg", ".jpeg", ".webp") if (p := pdir / "img" / f"{spec['name']}{ext}").exists()]
            if path.exists():
                print(f"  ok img/{path.name}")
            elif alts:
                print(f"  ok {alts[0].relative_to(pdir)} (canonical PNG name would be img/{spec['name']}.png)")
            else:
                print(f"  missing img/{spec['name']}.png — {IMAGE_SPEC}")
        for spec in cfg.get("videos") or []:
            path = pdir / "vid" / f"{spec['name']}.mp4"
            mov = pdir / "vid" / f"{spec['name']}.mov"
            if path.exists() or mov.exists():
                found = path if path.exists() else mov
                print(f"  ok {found.relative_to(pdir)}")
            else:
                print(f"  missing vid/{spec['name']}.mp4 — {CLIP_SPEC}")

    if problems:
        print(f"{len(problems)} required item(s) missing or rejected. No API key is required to fix them.")
        return 1
    if warnings:
        print(f"bring-your-own files: present, with {len(warnings)} size or aspect warning(s).")
    else:
        print("bring-your-own files: required media is present.")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project")
    ap.add_argument("--strict", action="store_true",
                    help="also fail when an image or clip is not vertical 9:16 or a clip will not read")
    a = ap.parse_args()
    sys.exit(check(project_dir(a.project), strict=a.strict))


if __name__ == "__main__":
    main()
