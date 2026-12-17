#!/usr/bin/env python3
"""Generate stills, image-to-video clips and narration, or check files you made elsewhere.

  python scripts/generate.py <project> credits                 # balance (ElevenLabs only; read-only)
  python scripts/generate.py <project> voices [search]
  python scripts/generate.py <project> images [--only NAME] [--dry-run] [--provider NAME]
  python scripts/generate.py <project> videos [--only NAME] [--dry-run] [--provider NAME]
  python scripts/generate.py <project> tts [--out vo/take.mp3] [--dry-run] [--provider NAME]
  python scripts/generate.py <project> assets                  # bring-your-own file check, no key

Provider (flag, or "provider" in prompts.json, default elevenlabs):
  elevenlabs   images, image-to-video and speech. Needs ELEVENLABS_API_KEY.
  openai       images (GPT Image) and speech. Needs OPENAI_API_KEY. Video is bring-your-own.
  manual       no API. Prints the files to drop in. Aliases: byo, files, local.

--dry-run prints the plan and does not call a provider, so it needs no key.
The local build (build_background, captions, mix, loudness, QA) never uses this module.

Reads <project>/prompts.json. See the docstring history in this file and README
"Choose your tools" for the JSON shape. Outputs are img/<name>.png, vid/<name>.mp4
and vo/take.mp3 unless --out is set. Existing outputs are skipped unless --force.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_assets import CLIP_SPEC, IMAGE_SPEC, VOICE_SPEC  # noqa: E402
from common import load_json, project_dir, rel  # noqa: E402
from providers import get_provider  # noqa: E402


def image_refs(pdir, spec, cfg, done, strict=True):
    refs = []
    anchor = next((i["name"] for i in cfg["images"] if i.get("anchor")), None)
    for r in spec.get("refs", []):
        if r == "style":
            refs += [rel(pdir, s) for s in cfg.get("style_refs", [])]
        elif r == "anchor":
            if not anchor:
                sys.exit("refs include 'anchor' but no image is marked \"anchor\": true")
            refs.append(done.get(anchor) or pdir / "img" / f"{anchor}.png")
        elif r in done or (pdir / "img" / f"{r}.png").exists():
            refs.append(done.get(r) or pdir / "img" / f"{r}.png")
        else:
            refs.append(rel(pdir, r))
    # bundled kit assets (e.g. ../../assets/style/...) resolve against the kit if not found in the project
    from common import KIT
    fixed = []
    for r in refs:
        r = Path(r)
        if not r.exists() and "assets" in r.parts:
            alt = KIT / Path(*r.parts[r.parts.index("assets"):])
            if alt.exists():
                r = alt
        fixed.append(r)
    refs = fixed
    missing = [r for r in refs if not Path(r).exists()]
    if missing and strict:
        sys.exit("reference image not found: " + ", ".join(str(m) for m in missing))
    return refs


def _need(cfg, key, label):
    if key not in cfg:
        sys.exit(f"prompts.json has no \"{key}\" ({label})")


def do_images(a, pdir, cfg, prov):
    _need(cfg, "images", "scene stills")
    if prov.name == "manual":
        print("bring-your-own images (no API call).", IMAGE_SPEC)
    missing = []
    done = {}
    for spec in cfg["images"]:
        if a.only and spec["name"] != a.only:
            continue
        out = pdir / "img" / f"{spec['name']}.png"
        strict = (not a.dry_run) and prov.name != "manual"
        refs = image_refs(pdir, spec, cfg, done, strict=strict)
        if prov.name == "manual":
            if out.exists():
                print("  ok", out.relative_to(pdir))
            else:
                alt = next((pdir / "img" / f"{spec['name']}{ext}" for ext in (".jpg", ".jpeg", ".webp")
                            if (pdir / "img" / f"{spec['name']}{ext}").exists()), None)
                extra = f" (found {alt.name}; timeline.json can point at it)" if alt else ""
                print("  MISSING", out.relative_to(pdir), extra)
                missing.append(out)
            continue
        if out.exists() and not a.force:
            print("skip (exists):", out.name)
            done[spec["name"]] = out
            continue
        if a.dry_run:
            if prov.name == "elevenlabs":
                print("would generate", out.name, "refs:", [Path(r).name for r in refs])
            else:
                print("would generate", out.name, "with", prov.name, prov.image_plan(cfg),
                      "refs:", [Path(r).name for r in refs])
            continue
        prov.image(spec, cfg, refs, out)
        done[spec["name"]] = out
        print("saved", out)
    if missing and not a.dry_run:
        sys.exit(f"{len(missing)} image(s) missing. Drop them in, or pass --dry-run to list every name.")


def do_videos(a, pdir, cfg, prov):
    _need(cfg, "videos", "image-to-video clips")
    if prov.name == "elevenlabs" and not cfg.get("video_model") and not a.dry_run:
        sys.exit("set \"video_model\" in prompts.json (the image-to-video model available on your account)")
    if prov.name == "manual":
        print("bring-your-own clips (no API call).", CLIP_SPEC)
    missing = []
    for spec in cfg["videos"]:
        if a.only and spec["name"] != a.only:
            continue
        out = pdir / "vid" / f"{spec['name']}.mp4"
        src = pdir / "img" / f"{spec.get('source', spec['name'])}.png"
        if prov.name == "manual":
            if out.exists() or (pdir / "vid" / f"{spec['name']}.mov").exists():
                print("  ok", out.relative_to(pdir) if out.exists() else f"vid/{spec['name']}.mov")
            else:
                print("  MISSING", out.relative_to(pdir))
                missing.append(out)
            continue
        if out.exists() and not a.force:
            print("skip (exists):", out.name)
            continue
        if a.dry_run or prov.name == "openai":
            if prov.name == "elevenlabs":
                print("would animate", src.name, "->", out.name, json.dumps(prov.video_body(spec, cfg)))
            else:
                print("would not call", prov.name, "for video.", src.name, "->", out.name)
                print(" ", CLIP_SPEC)
                if prov.name == "openai" and not a.dry_run:
                    missing.append(out)
            continue
        if prov.name == "elevenlabs" and not src.exists():
            sys.exit(f"source still not found: {src}")
        prov.video(spec, cfg, src, out)
        print("saved", out)
    if missing and not a.dry_run:
        sys.exit(f"{len(missing)} clip(s) missing. Make them in any video tool and save the mp4s. No video API was called.")


def do_tts(a, pdir, cfg, prov):
    _need(cfg, "tts_text", "narration")
    text = cfg["tts_text"]
    if prov.name == "manual":
        print("bring-your-own voice (no API call).", VOICE_SPEC)
        candidates = [rel(pdir, a.out)] if a.out else [pdir / "vo" / "take.wav", pdir / "vo" / "take.mp3"]
        found = next((c for c in candidates if c.exists()), None)
        if found:
            print("  ok", found if a.out else found.relative_to(pdir))
            return
        shown = candidates[0]
        print("  MISSING", shown if a.out else shown.relative_to(pdir))
        if not a.dry_run:
            sys.exit("voiceover missing. Record one or export any TTS to vo/take.wav or vo/take.mp3.")
        return
    out = rel(pdir, a.out) if a.out else pdir / "vo" / "take.mp3"
    if a.dry_run:
        print("would speak with", prov.voice_plan(cfg), "->", out, "\n", text)
        return
    prov.tts(cfg, text, out)
    print("saved", out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project")
    ap.add_argument("cmd", choices=["credits", "voices", "images", "videos", "tts", "assets"])
    ap.add_argument("search", nargs="?")
    ap.add_argument("--only")
    ap.add_argument("--out")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--provider", help="elevenlabs (default), openai, or manual. Aliases: byo, files, local, oai")
    a = ap.parse_args()
    pdir = project_dir(a.project)
    cfg = load_json(pdir / "prompts.json") if (pdir / "prompts.json").exists() else {}

    if a.cmd == "assets":
        from check_assets import check
        sys.exit(check(pdir))

    prov = get_provider(a.provider or cfg.get("provider") or "elevenlabs")

    if a.cmd == "credits":
        prov.credits()
        return
    if a.cmd == "voices":
        prov.voices(a.search)
        return
    if a.cmd == "images":
        do_images(a, pdir, cfg, prov)
    elif a.cmd == "videos":
        do_videos(a, pdir, cfg, prov)
    elif a.cmd == "tts":
        do_tts(a, pdir, cfg, prov)


if __name__ == "__main__":
    main()
