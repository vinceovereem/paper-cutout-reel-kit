#!/usr/bin/env python3
"""Local checks for the bring-your-own path and --dry-run. No network.

  python scripts/test_byo.py

Uses the Suzy prompts for dry-run, and the Suzy cover PNG as a placeholder still.
Fails if requests.get/post is called.
"""
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
EXAMPLE = ROOT / "examples" / "suzy-tutor"
sys.path.insert(0, str(SCRIPTS))

os.environ.pop("ELEVENLABS_API_KEY", None)
os.environ.pop("OPENAI_API_KEY", None)
os.environ["http_proxy"] = "http://127.0.0.1:9"
os.environ["https_proxy"] = "http://127.0.0.1:9"
os.environ["HTTP_PROXY"] = "http://127.0.0.1:9"
os.environ["HTTPS_PROXY"] = "http://127.0.0.1:9"

import requests  # noqa: E402

CALLS = []


def _boom(*args, **kwargs):
    CALLS.append(args[:2])
    raise AssertionError(f"network call: {args[:2]}")


requests.get = _boom
requests.post = _boom
requests.Session.request = _boom

import generate  # noqa: E402
from align_words import even_words, load_words_file  # noqa: E402


def run_main(argv):
    buf = io.StringIO()
    old_argv, old_out = sys.argv, sys.stdout
    sys.argv = argv
    sys.stdout = buf
    code = 0
    try:
        try:
            generate.main()
        except SystemExit as e:
            code = 0 if e.code in (None, 0) else (e.code if isinstance(e.code, int) else 1)
    finally:
        sys.argv, sys.stdout = old_argv, old_out
    return code, buf.getvalue()


def expect(cond, msg):
    if not cond:
        raise SystemExit(msg)


def main():
    example = str(EXAMPLE / "project")
    for provider in ("elevenlabs", "openai", "manual"):
        for cmd in ("images", "videos", "tts"):
            code, out = run_main(["generate.py", example, cmd, "--dry-run", "--provider", provider])
            expect(code == 0, f"dry-run {provider} {cmd} exited {code}\n{out}")
            expect(CALLS == [], f"dry-run {provider} {cmd} called the network: {CALLS}")
    el_images, _ = run_main(["generate.py", example, "images", "--dry-run"])
    _, el_out = run_main(["generate.py", example, "images", "--dry-run", "--provider", "elevenlabs"])
    expect("would generate" in el_out, "elevenlabs dry-run lost its plan line")
    _, vid_out = run_main(["generate.py", example, "videos", "--dry-run"])
    expect("would animate" in vid_out, "elevenlabs video dry-run lost its plan line")
    _, tts_out = run_main(["generate.py", example, "tts", "--dry-run"])
    expect("would speak with" in tts_out and "Vee-cents" in tts_out, "elevenlabs tts dry-run lost the script")
    _, oai = run_main(["generate.py", example, "images", "--dry-run", "--provider", "openai"])
    expect("gpt-image-2.6-sunburst" in oai and "1024x1536" in oai, f"openai plan missing model:\n{oai}")
    _, oai_vid = run_main(["generate.py", example, "videos", "--dry-run", "--provider", "openai"])
    expect("would not call openai for video" in oai_vid, oai_vid)
    code, oai_real_vid = run_main(["generate.py", example, "videos", "--provider", "openai"])
    expect(code != 0 and "would not call openai for video" in oai_real_vid and CALLS == [], oai_real_vid)
    code, manual = run_main(["generate.py", example, "images", "--provider", "manual"])
    expect(code == 1 and "MISSING" in manual, f"manual images should report missing files, got {code}\n{manual}")
    code, _ = run_main(["generate.py", example, "images", "--provider", "openai"])
    expect(code != 0 and CALLS == [], "openai without a key tried the network or exited 0")
    code, voices = run_main(["generate.py", example, "voices", "--provider", "openai"])
    expect(code == 0 and "onyx" in voices and CALLS == [], voices)
    expect(el_images == 0, "default provider dry-run failed")

    words = even_words("This is Suzy", 2.0)
    expect([w["w"] for w in words] == ["This", "is", "Suzy"], words)
    expect(all(w["s"] <= w["e"] for w in words), words)
    expect(all(words[i]["e"] <= words[i + 1]["s"] + 1e-9 for i in range(len(words) - 1)), words)
    expect(words[-1]["e"] <= 2.0, words)
    manual_path_text = "0.10 0.40 This\n0.40 0.70 is\n"
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "words.txt"
        p.write_text(manual_path_text, encoding="utf-8")
        loaded = load_words_file(p)
        expect(loaded[0] == {"w": "This", "s": 0.1, "e": 0.4}, loaded)
        (Path(td) / "words.json").write_text(json.dumps([{"word": "is", "start": 0.4, "end": 0.7}]), encoding="utf-8")
        loaded = load_words_file(Path(td) / "words.json")
        expect(loaded == [{"w": "is", "s": 0.4, "e": 0.7}], loaded)

        proj = Path(td) / "reel"
        (proj / "img").mkdir(parents=True)
        (proj / "vid").mkdir()
        (proj / "vo").mkdir()
        shutil.copy(EXAMPLE / "cover-suzy-tutor.png", proj / "img" / "cover.png")
        (proj / "project.json").write_text(json.dumps({
            "name": "byo-test", "character": "Suzy", "trade": "tutor", "duration": 0.5, "fps": 30,
        }), encoding="utf-8")
        (proj / "prompts.json").write_text(json.dumps({
            "images": [{"name": "cover", "prompt": "test"}],
            "videos": [{"name": "cover", "prompt": "test"}],
            "tts_text": "This is Suzy.",
        }), encoding="utf-8")
        (proj / "timeline.json").write_text(json.dumps({
            "duration": 0.5,
            "images": {"cover": "img/cover.png"},
            "clips": {"cover": "vid/cover.mp4"},
            "segments": [{"start": 0, "end": 0.5, "type": "still", "src": "cover", "zoom": [1.0, 1.02]}],
        }), encoding="utf-8")
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "sine=frequency=220:duration=2",
             "-ar", "48000", "-ac", "1", str(proj / "vo" / "take.wav")],
            check=True,
        )
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "color=c=0xF6F5F1:s=1080x1920:d=1",
             "-r", "24", str(proj / "vid" / "cover.mp4")],
            check=True,
        )
        env = os.environ.copy()
        subprocess.run([sys.executable, str(SCRIPTS / "prepare_vo.py"), str(proj), "vo/take.wav",
                        "--name", "vo", "--no-align", "--speed", "1", "--max-gap", "10"], check=True, env=env)
        wav = proj / "build" / "vo" / "vo.wav"
        words_out = proj / "build" / "vo" / "vo_words.json"
        expect(wav.exists() and not words_out.exists(), "prepare_vo --no-align should not write words or call whisper")
        subprocess.run([sys.executable, str(SCRIPTS / "align_words.py"), str(wav), str(words_out),
                        "--even-text", "This is Suzy"], check=True, env=env)
        got = json.loads(words_out.read_text())
        expect([w["w"] for w in got] == ["This", "is", "Suzy"], got)
        hand = proj / "vo" / "words.json"
        hand.write_text(json.dumps([{"w": "This", "s": 0.0, "e": 0.5}, {"w": "is", "s": 0.5, "e": 1.0},
                                     {"w": "Suzy", "s": 1.0, "e": 1.5}]), encoding="utf-8")
        subprocess.run([sys.executable, str(SCRIPTS / "align_words.py"), str(wav), str(words_out),
                        "--words", str(hand)], check=True, env=env)
        expect(json.loads(words_out.read_text())[2]["w"] == "Suzy", "manual words were not copied")
        checked = subprocess.run([sys.executable, str(SCRIPTS / "check_assets.py"), str(proj)],
                                 env=env, capture_output=True, text=True)
        expect(checked.returncode == 0, checked.stdout + checked.stderr)
        expect("MISSING" not in checked.stdout, checked.stdout)
        expect("could not read" not in checked.stdout, checked.stdout)
        code, listing = run_main(["generate.py", str(proj), "images", "--provider", "manual"])
        expect(code == 0 and "ok" in listing and CALLS == [], listing)
        subprocess.run([sys.executable, str(SCRIPTS / "build_background.py"), str(proj)], check=True, env=env)
        bg = proj / "build" / "bg.mp4"
        expect(bg.exists(), "background was not written")
        probe = subprocess.run(
            ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
             "-of", "csv=p=0", str(bg)],
            capture_output=True, text=True, check=True,
        ).stdout.strip()
        expect(probe == "1080,1920", f"background size {probe}")

    expect(CALLS == [], f"unexpected network calls: {CALLS}")
    print("byo tests passed")


if __name__ == "__main__":
    main()
