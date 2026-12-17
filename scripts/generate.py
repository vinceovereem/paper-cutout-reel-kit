#!/usr/bin/env python3
"""Generate the stills, the image-to-video clips and the narration for a project.

  python scripts/generate.py <project> credits                 # balance before/after (read-only)
  python scripts/generate.py <project> voices [search]         # list voices, e.g. "Archer"
  python scripts/generate.py <project> images [--only NAME] [--dry-run]
  python scripts/generate.py <project> videos [--only NAME] [--dry-run]
  python scripts/generate.py <project> tts [--out vo/take.mp3] [--dry-run]

Reads <project>/prompts.json:
{
  "style_refs": ["../../assets/style/bob-style.jpg"],
  "image_model": "gemini-3-pro-image", "aspect_ratio": "9:16", "resolution": "2K",
  "images": [{"name": "s1_anchor", "prompt": "...", "refs": ["style"], "anchor": false},
             {"name": "s2_morning", "prompt": "...", "refs": ["anchor", "style"]}],
  "video_model": "<image-to-video model id>", "video_params": {"duration_secs": 5},
  "videos": [{"name": "s1_anchor", "source": "s1_anchor", "prompt": "..."}],
  "voice": {"voice_id": "...", "model_id": "eleven_v4"},
  "tts_text": "... Vee-cents ..."
}
Image "refs" may contain "style" (all style_refs), "anchor" (the image marked "anchor": true)
or a path / earlier image name. Outputs go to <project>/img/<name>.png and <project>/vid/<name>.mp4.
Existing outputs are skipped unless --force is given. Every generation costs credits, so run
--dry-run first and check the balance with "credits".
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import elevenlabs_api as el  # noqa: E402
from common import KIT, load_json, project_dir, rel  # noqa: E402


def image_refs(pdir, spec, cfg, done):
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
    fixed = []
    for r in refs:
        r = Path(r)
        if not r.exists() and "assets" in r.parts:
            alt = KIT / Path(*r.parts[r.parts.index("assets"):])
            if alt.exists():
                r = alt
        fixed.append(r)
    refs = fixed
    for r in refs:
        if not Path(r).exists():
            sys.exit(f"reference image not found: {r}")
    return refs


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project")
    ap.add_argument("cmd", choices=["credits", "voices", "images", "videos", "tts"])
    ap.add_argument("search", nargs="?")
    ap.add_argument("--only")
    ap.add_argument("--out")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    pdir = project_dir(a.project)
    cfg = load_json(pdir / "prompts.json") if (pdir / "prompts.json").exists() else {}

    if a.cmd == "credits":
        used, limit = el.subscription()
        print(f"credits used: {used} / {limit}")
        return
    if a.cmd == "voices":
        for v in el.list_voices(a.search):
            print(v.get("voice_id"), "|", v.get("name"))
        return

    if a.cmd == "images":
        done = {}
        for spec in cfg["images"]:
            if a.only and spec["name"] != a.only:
                continue
            out = pdir / "img" / f"{spec['name']}.png"
            refs = image_refs(pdir, spec, cfg, done)
            body = {"model_id": cfg.get("image_model", "gemini-3-pro-image"), "prompt": spec["prompt"],
                    "aspect_ratio": cfg.get("aspect_ratio", "9:16"), "resolution": cfg.get("resolution", "2K")}
            if refs:
                body["images"] = [el.inline_image(r) for r in refs]
            if out.exists() and not a.force:
                print("skip (exists):", out.name); done[spec["name"]] = out; continue
            if a.dry_run:
                print("would generate", out.name, "refs:", [Path(r).name for r in refs]); continue
            gid = el.start("image", body)
            print(spec["name"], "generation", gid)
            el.wait("image", gid, out)
            done[spec["name"]] = out
            print("saved", out)

    if a.cmd == "videos":
        model = cfg.get("video_model")
        if not model and not a.dry_run:
            sys.exit("set \"video_model\" in prompts.json (the image-to-video model available on your account)")
        for spec in cfg["videos"]:
            if a.only and spec["name"] != a.only:
                continue
            out = pdir / "vid" / f"{spec['name']}.mp4"
            src = pdir / "img" / f"{spec.get('source', spec['name'])}.png"
            body = {"model_id": model, "prompt": spec["prompt"], "aspect_ratio": cfg.get("aspect_ratio", "9:16"),
                    "generate_audio": False}
            body.update(cfg.get("video_params", {}))
            if cfg.get("negative_prompt"):
                body["negative_prompt"] = cfg["negative_prompt"]
            body.update(spec.get("params", {}))
            if out.exists() and not a.force:
                print("skip (exists):", out.name); continue
            if a.dry_run:
                print("would animate", src.name, "->", out.name, json.dumps({k: v for k, v in body.items()})); continue
            if not src.exists():
                sys.exit(f"source still not found: {src}")
            body["start_frame"] = el.inline_image(src)
            gid = el.start("video", body)
            print(spec["name"], "generation", gid)
            el.wait("video", gid, out, timeout=1800)
            print("saved", out)

    if a.cmd == "tts":
        v = cfg.get("voice", {})
        out = rel(pdir, a.out) if a.out else pdir / "vo" / "take.mp3"
        text = cfg["tts_text"]
        if a.dry_run:
            print("would speak with", v, "->", out, "\n", text); return
        el.tts(text, v["voice_id"], out, v.get("model_id", "eleven_v4"))
        print("saved", out)


if __name__ == "__main__":
    main()
