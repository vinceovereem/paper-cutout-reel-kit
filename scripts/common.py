"""Shared helpers for the paper-cutout reel scripts.

Every script takes a project directory as its first argument. All paths inside
the project's JSON files are relative to that project directory, so a project
can live anywhere and be moved between machines.
"""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
ASSETS = KIT / "assets"
FPS = 30
W, H = 1080, 1920
SR = 48000


def load_env():
    """Load KEY=VALUE lines from <kit>/.env if it exists (real env vars win)."""
    p = KIT / ".env"
    if not p.exists():
        return
    for line in p.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        k, v = k.strip(), v.strip().strip('"').strip("'")
        if k and v and k not in os.environ:
            os.environ[k] = v


def project_dir(arg=None):
    if arg is None:
        if len(sys.argv) < 2:
            sys.exit(f"usage: python {Path(sys.argv[0]).name} <project_dir> ...")
        arg = sys.argv[1]
    p = Path(arg).resolve()
    if not (p / "project.json").exists():
        sys.exit(f"no project.json in {p}")
    return p


def load_json(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def save_json(p, obj, indent=1):
    Path(p).parent.mkdir(parents=True, exist_ok=True)
    Path(p).write_text(json.dumps(obj, ensure_ascii=False, indent=indent), encoding="utf-8")


def load_project(pdir):
    return load_json(Path(pdir) / "project.json")


def rel(pdir, path):
    """Resolve a project-relative path (absolute paths are returned unchanged)."""
    path = Path(path)
    return path if path.is_absolute() else Path(pdir) / path


def build_dir(pdir, proj=None):
    proj = proj or load_project(pdir)
    d = Path(pdir) / proj.get("build_dir", "build")
    d.mkdir(parents=True, exist_ok=True)
    return d


def out_dir(pdir, proj=None):
    proj = proj or load_project(pdir)
    d = Path(pdir) / proj.get("out_dir", "out")
    d.mkdir(parents=True, exist_ok=True)
    return d


def need(tool):
    if shutil.which(tool) is None:
        sys.exit(f"'{tool}' not found on PATH. Install ffmpeg (it includes ffprobe).")


def run(cmd, **kw):
    return subprocess.run([str(c) for c in cmd], check=True, **kw)


def decode(path, sr=SR, channels=1):
    """Decode any audio/video file to float32 numpy via ffmpeg."""
    import numpy as np
    need("ffmpeg")
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", str(channels),
                          "-ar", str(sr), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.float32)
    return a.reshape(-1, channels) if channels > 1 else a.copy()


def write_wav(path, x, sr=SR):
    import numpy as np
    import wave
    x = np.clip(np.asarray(x), -1, 1)
    ch = 1 if x.ndim == 1 else x.shape[1]
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(ch)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((x * 32767).astype(np.int16).tobytes())


def probe_duration(path):
    need("ffprobe")
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                          "default=nw=1:nk=1", str(path)], capture_output=True, text=True, check=True).stdout
    return float(out.strip())


def find_chrome():
    """Locate a Chrome/Chromium binary: $CHROME_PATH, then common names."""
    cands = [os.environ.get("CHROME_PATH")] + [
        shutil.which(n) for n in ("google-chrome", "google-chrome-stable", "chromium",
                                  "chromium-browser", "chrome", "msedge")]
    cands += ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
              "/Applications/Chromium.app/Contents/MacOS/Chromium"]
    for c in cands:
        if c and Path(c).exists():
            return c
    return None  # fall back to Playwright's bundled Chromium (playwright install chromium)


def stage_assets(bdir):
    """Copy kit brand assets and fonts next to the overlay HTML (build/assets/...)."""
    dst = Path(bdir) / "assets"
    (dst / "brand").mkdir(parents=True, exist_ok=True)
    (dst / "fonts").mkdir(parents=True, exist_ok=True)
    for f in (ASSETS / "brand").iterdir():
        shutil.copy2(f, dst / "brand" / f.name)
    for f in (ASSETS / "fonts").iterdir():
        shutil.copy2(f, dst / "fonts" / f.name)
    return dst
