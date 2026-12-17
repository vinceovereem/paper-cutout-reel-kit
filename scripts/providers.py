#!/usr/bin/env python3
"""Provider layer for stills, image-to-video and narration.

ElevenLabs is the default. OpenAI is optional (OPENAI_API_KEY). "manual" does
not call any API: it only checks that you already saved the files.

Adding a provider
  1. Subclass Provider, set name, and implement image(), video() and tts().
     video() may refuse and tell the user to drop a clip in vid/ instead.
  2. Add the class to PROVIDERS below.
  3. Put the key's name (not a value) in .env.example.
  4. --dry-run is handled in generate.py and must not call image/video/tts.
     Do not open a network connection from __init__ or from a plan method.
  generate.py --provider <name> selects it. The local build (background, captions,
  mix, loudness, QA) does not import this module and never needs a key.
"""
import base64
import mimetypes
import os
import sys
from pathlib import Path

OPENAI_VOICES = {
    "alloy", "ash", "ballad", "coral", "echo", "fable", "onyx", "nova",
    "sage", "shimmer", "verse", "marin", "cedar",
}
# gpt-image-1 was shut down on 23 Oct 2026. This is the current GPT Image default.
DEFAULT_OPENAI_IMAGE_MODEL = "gpt-image-2.6-sunburst"
DEFAULT_OPENAI_TTS_MODEL = "gpt-4o-mini-tts"
DEFAULT_OPENAI_VOICE = "onyx"


class Provider:
    name = "base"

    def credits(self):
        sys.exit(f"{self.name}: this provider has no balance call.")

    def voices(self, search):
        sys.exit(f"{self.name}: this provider has no voice list.")

    def image(self, spec, cfg, refs, out):
        raise NotImplementedError(self.name)

    def video(self, spec, cfg, src, out):
        raise NotImplementedError(self.name)

    def tts(self, cfg, text, out):
        raise NotImplementedError(self.name)

    def image_plan(self, cfg):
        return self.name

    def video_body(self, spec, cfg):
        return {"provider": self.name, "prompt": spec.get("prompt", "")}

    def voice_plan(self, cfg):
        return self.name


class ElevenLabsProvider(Provider):
    name = "elevenlabs"

    def credits(self):
        import elevenlabs_api as el
        used, limit = el.subscription()
        print(f"credits used: {used} / {limit}")

    def voices(self, search):
        import elevenlabs_api as el
        for v in el.list_voices(search):
            print(v.get("voice_id"), "|", v.get("name"))

    def image(self, spec, cfg, refs, out):
        import elevenlabs_api as el
        body = {"model_id": cfg.get("image_model", "gemini-3-pro-image"), "prompt": spec["prompt"],
                "aspect_ratio": cfg.get("aspect_ratio", "9:16"), "resolution": cfg.get("resolution", "2K")}
        if refs:
            body["images"] = [el.inline_image(r) for r in refs]
        gid = el.start("image", body)
        print(spec["name"], "generation", gid)
        el.wait("image", gid, out)

    def video_body(self, spec, cfg):
        body = {"model_id": cfg.get("video_model"), "prompt": spec["prompt"],
                "aspect_ratio": cfg.get("aspect_ratio", "9:16"), "generate_audio": False}
        body.update(cfg.get("video_params", {}))
        if cfg.get("negative_prompt"):
            body["negative_prompt"] = cfg["negative_prompt"]
        body.update(spec.get("params", {}))
        return body

    def video(self, spec, cfg, src, out):
        import elevenlabs_api as el
        body = self.video_body(spec, cfg)
        body["start_frame"] = el.inline_image(src)
        gid = el.start("video", body)
        print(spec["name"], "generation", gid)
        el.wait("video", gid, out, timeout=1800)

    def tts(self, cfg, text, out):
        import elevenlabs_api as el
        v = cfg.get("voice") or {}
        if not v.get("voice_id"):
            sys.exit('prompts.json needs voice.voice_id for the ElevenLabs provider.')
        el.tts(text, v["voice_id"], out, v.get("model_id", "eleven_v4"))

    def image_plan(self, cfg):
        return cfg.get("image_model", "gemini-3-pro-image")

    def voice_plan(self, cfg):
        return cfg.get("voice") or {}


class OpenAIProvider(Provider):
    """Images and speech. Clips stay bring-your-own: this kit does not call a video API here."""

    name = "openai"

    def credits(self):
        from common import load_env
        load_env()
        set_ = "yes" if os.environ.get("OPENAI_API_KEY") else "no"
        print(f"OpenAI has no balance call in this kit. OPENAI_API_KEY is set: {set_}.")
        print("Usage: https://platform.openai.com/usage")

    def voices(self, search):
        names = sorted(OPENAI_VOICES)
        if search:
            names = [n for n in names if search.lower() in n]
        print("OpenAI TTS voices (no network call):")
        for n in names:
            print(n)
        print("Default voice is onyx. Set providers.openai.voice in prompts.json to change it.")

    def image(self, spec, cfg, refs, out):
        s = openai_settings(cfg)
        headers = {"Authorization": f"Bearer {_openai_key()}", "Content-Type": "application/json"}
        import requests
        body = {"model": s["image_model"], "prompt": spec["prompt"], "size": s["size"],
                "quality": s["quality"], "output_format": "png"}
        if refs:
            body["images"] = [_data_url(r) for r in refs]
            url = f"{_openai_base()}/images/edits"
        else:
            url = f"{_openai_base()}/images/generations"
        print(f"openai image {spec['name']} model {s['image_model']} size {s['size']}")
        r = _check(requests.post(url, json=body, headers=headers, timeout=300), "image")
        _write_image(r.json(), out)

    def video_body(self, spec, cfg):
        return {"provider": "openai", "note": "video is bring-your-own", "prompt": spec.get("prompt", "")}

    def video(self, spec, cfg, src, out):
        sys.exit(
            "OpenAI is not called for video in this kit. Make the clip in Kling, Runway, Pika, "
            f"Sora, Veo, CapCut, or any other tool and save it as {out} "
            "(MP4 or MOV, vertical 9:16, about 5 seconds; audio is ignored)."
        )

    def tts(self, cfg, text, out):
        s = openai_settings(cfg)
        _openai_key()
        import requests
        fmt = "wav" if str(out).lower().endswith(".wav") else "mp3"
        body = {"model": s["tts_model"], "voice": s["voice"], "input": text, "response_format": fmt}
        if s["tts_model"].startswith("gpt-4o"):
            body["instructions"] = "Warm British male narrator, conversational and clear. Pronounce the brand as Vee-cents."
        headers = {"Authorization": f"Bearer {_openai_key()}", "Content-Type": "application/json"}
        print(f"openai tts voice {s['voice']} model {s['tts_model']} -> {out}")
        r = _check(requests.post(f"{_openai_base()}/audio/speech", json=body, headers=headers, timeout=300), "speech")
        Path(out).parent.mkdir(parents=True, exist_ok=True)
        Path(out).write_bytes(r.content)

    def image_plan(self, cfg):
        s = openai_settings(cfg)
        return f"model {s['image_model']} size {s['size']}"

    def voice_plan(self, cfg):
        s = openai_settings(cfg)
        return {"voice": s["voice"], "model_id": s["tts_model"]}


class ManualProvider(Provider):
    """No API. generate.py prints which files to drop in, and never asks for a key."""

    name = "manual"

    def credits(self):
        print("manual provider: no account and no API key. Drop files into the project and run")
        print("  python scripts/check_assets.py <project>")

    def voices(self, search):
        print("manual provider: record a voice, or use any TTS (including a free one).")
        print("Save WAV or MP3, speech only, as vo/take.wav or vo/take.mp3.")

    def image(self, spec, cfg, refs, out):
        sys.exit(f"manual provider does not generate images. Save the still as {out}")

    def video(self, spec, cfg, src, out):
        sys.exit(f"manual provider does not generate clips. Save the clip as {out}")

    def tts(self, cfg, text, out):
        sys.exit(f"manual provider does not synthesise speech. Save the voiceover as {out}")

    def image_plan(self, cfg):
        return "bring-your-own file"

    def voice_plan(self, cfg):
        return "bring-your-own file"


PROVIDERS = {
    "elevenlabs": ElevenLabsProvider,
    "openai": OpenAIProvider,
    "manual": ManualProvider,
}
ALIASES = {
    "el": "elevenlabs", "11labs": "elevenlabs", "eleven": "elevenlabs",
    "oai": "openai",
    "byo": "manual", "files": "manual", "local": "manual",
}


def get_provider(name):
    name = (name or "elevenlabs").strip().lower()
    name = ALIASES.get(name, name)
    if name not in PROVIDERS:
        known = ", ".join(sorted(PROVIDERS))
        sys.exit(f"unknown provider {name!r}. Known: {known}. See README, Choose your tools.")
    return PROVIDERS[name]()


def openai_settings(cfg):
    block = {}
    providers = cfg.get("providers")
    if isinstance(providers, dict):
        block = providers.get("openai") or {}
    image_model = block.get("image_model") or os.environ.get("OPENAI_IMAGE_MODEL")
    if not image_model:
        current = cfg.get("image_model") or ""
        if current.startswith("gpt-image") or current.startswith("chatgpt-image"):
            image_model = current
        else:
            image_model = DEFAULT_OPENAI_IMAGE_MODEL
    voice = block.get("voice") or os.environ.get("OPENAI_TTS_VOICE")
    if not voice:
        vid = str((cfg.get("voice") or {}).get("voice_id") or "")
        voice = vid if vid in OPENAI_VOICES else DEFAULT_OPENAI_VOICE
    return {
        "image_model": image_model,
        "size": block.get("image_size") or os.environ.get("OPENAI_IMAGE_SIZE") or "1024x1536",
        "quality": block.get("image_quality") or os.environ.get("OPENAI_IMAGE_QUALITY") or "high",
        "tts_model": block.get("tts_model") or os.environ.get("OPENAI_TTS_MODEL") or DEFAULT_OPENAI_TTS_MODEL,
        "voice": voice,
    }


def _openai_key():
    from common import load_env
    load_env()
    k = os.environ.get("OPENAI_API_KEY")
    if not k:
        sys.exit("OPENAI_API_KEY is not set (export it or put it in the kit's .env).")
    return k


def _openai_base():
    return os.environ.get("OPENAI_API_BASE", "https://api.openai.com/v1").rstrip("/")


def _data_url(path):
    path = Path(path)
    mime = mimetypes.guess_type(path.name)[0] or "image/png"
    b64 = base64.b64encode(path.read_bytes()).decode()
    return {"image_url": f"data:{mime};base64,{b64}"}


def _check(r, what):
    if not r.ok:
        sys.exit(f"OpenAI API error {r.status_code} during {what}: {r.text[:800]}")
    return r


def _write_image(payload, out):
    data = (payload.get("data") or [None])[0] or {}
    if data.get("b64_json"):
        raw = base64.b64decode(data["b64_json"])
    elif data.get("url"):
        import requests
        raw = _check(requests.get(data["url"], timeout=300), "image download").content
    else:
        sys.exit("OpenAI response had no image data")
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_bytes(raw)
