#!/usr/bin/env python3
"""Thin client for the ElevenLabs APIs used by this kit. Needs ELEVENLABS_API_KEY.

Images and video use the ElevenLabs "flows" generation API:
  POST /v1/flows/image            {"model_id": "gemini-3-pro-image", "prompt": ..., "aspect_ratio": "9:16",
                                   "resolution": "2K", "images": [<ImageReference>, ...]}
  POST /v1/flows/video            {"model_id": "...", "prompt": ..., "start_frame": <ImageReference>, ...}
  GET  /v1/flows/{image|video}/{generation_id}   -> {"status": "completed", "content_url": ...}
An ImageReference is {"type": "inline_base64", "content_base64": ..., "mime_type": "image/png"}
or {"type": "generation", "generation_id": ...}.
Narration uses the standard text-to-speech endpoint:
  POST /v1/text-to-speech/{voice_id}?output_format=mp3_44100_128
"""
import base64
import mimetypes
import os
import sys
import time
from pathlib import Path

import requests

from common import load_env

API = os.environ.get("ELEVENLABS_API_BASE", "https://api.elevenlabs.io")


def key():
    load_env()
    k = os.environ.get("ELEVENLABS_API_KEY")
    if not k:
        sys.exit("ELEVENLABS_API_KEY is not set (export it or put it in the kit's .env).")
    return k


def headers():
    return {"xi-api-key": key()}


def inline_image(path):
    path = Path(path)
    mime = mimetypes.guess_type(path.name)[0] or "image/png"
    return {"type": "inline_base64", "content_base64": base64.b64encode(path.read_bytes()).decode(),
            "mime_type": mime}


def check(r):
    if not r.ok:
        sys.exit(f"ElevenLabs API error {r.status_code}: {r.text[:800]}")
    return r


def start(kind, body):
    r = check(requests.post(f"{API}/v1/flows/{kind}", json=body, headers=headers(), timeout=120))
    return r.json()["id"]


def wait(kind, gen_id, out_path, poll=5, timeout=900):
    t0 = time.time()
    while True:
        r = check(requests.get(f"{API}/v1/flows/{kind}/{gen_id}", headers=headers(), timeout=60))
        j = r.json()
        st = j.get("status")
        if st == "completed":
            # content_url is signed and expires after about an hour: download straight away.
            data = check(requests.get(j["content_url"], timeout=300)).content
            Path(out_path).parent.mkdir(parents=True, exist_ok=True)
            Path(out_path).write_bytes(data)
            return out_path
        if st == "failed":
            sys.exit(f"generation {gen_id} failed: {j.get('failure_reason')}: {j.get('error_message')}")
        if time.time() - t0 > timeout:
            sys.exit(f"generation {gen_id} still {st} after {timeout}s")
        time.sleep(poll)


def subscription():
    r = check(requests.get(f"{API}/v1/user/subscription", headers=headers(), timeout=60))
    j = r.json()
    return j.get("character_count"), j.get("character_limit")


def list_voices(search=None):
    r = check(requests.get(f"{API}/v1/voices", headers=headers(), timeout=60))
    vs = r.json().get("voices", [])
    if search:
        vs = [v for v in vs if search.lower() in (v.get("name") or "").lower()]
    return vs


def tts(text, voice_id, out_path, model_id="eleven_v4", output_format="mp3_44100_128"):
    r = check(requests.post(f"{API}/v1/text-to-speech/{voice_id}", params={"output_format": output_format},
                            json={"text": text, "model_id": model_id}, headers=headers(), timeout=300))
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    Path(out_path).write_bytes(r.content)
    return out_path
