# Vcents paper-cutout reel kit

A portable kit for making Vcents **"One day in <Name>'s life"** paper-cutout story reels:
vertical 9:16 videos (1080x1920, 30 fps, 35-45 s) in a handmade layered cut-paper style.
Each reel follows a UK tradesperson or service professional through a busy day until, in the
evening, Vcents sorts out who to charge, how much, and who has already paid, all on WhatsApp.

The full workflow and all brand rules are in [SKILL.md](SKILL.md).

## Examples
- **Suzy the tutor** (approved, December 2026). "This is Suzy. She can explain long division to a
  nine-year-old who'd rather be a dinosaur." Bookings and parent messages pile up, lessons run back
  to back, and in the evening Suzy asks Vcents on WhatsApp who to charge. The final script, caption
  text, cover and key frames are in [`examples/suzy-tutor/`](examples/suzy-tutor/), and its project
  settings (prompts, timeline, overlays) are in [`examples/suzy-tutor/project/`](examples/suzy-tutor/project/).
  The finished MP4 is not included to keep the repo small.
- **Bob the plumber**, the first reel in this style. A still from it is included as the style
  reference (`assets/style/bob-style.jpg`).

## What's inside
| Path | Contents |
|---|---|
| `SKILL.md` | The full workflow, written for any AI agent, with the brand rules and QA checklist. |
| `prompts/` | Script template, image prompt template, style block, character line, video prompt template, and the Suzy worked example. |
| `scripts/` | Pipeline scripts: generation (ElevenLabs by default, optional OpenAI, or bring-your-own files), narration clean-up, word alignment, phrase splicing, background, overlays, rendering, receipt, cover, mix, assembly, loudness, QA contact sheet, shake check. |
| `scripts/kitlib/` | Vendored HTML/CSS overlay library (WhatsApp chat UI, captions). |
| `assets/` | Brand fonts, logo and avatar, receipt base image, style reference, extra fonts. |
| `examples/suzy-tutor/` | Final script, caption, cover, key frames and project JSON files. |
| `reference/whatsapp/` | Real screenshots of the Vcents WhatsApp chat (light and dark), to match the real WhatsApp UI in overlays. |

## Requirements
- **Python 3.10+** and the packages in `scripts/requirements.txt`:
  `pip install -r scripts/requirements.txt`, then `playwright install chromium` if you don't have
  Chrome or Chromium installed (or set `CHROME_PATH`).
- **ffmpeg** and **ffprobe** on your PATH (macOS: `brew install ffmpeg`; Debian/Ubuntu: `sudo apt install ffmpeg`).
- **No API key is required to build a reel.** ElevenLabs is the default when you want this kit to
  generate images, clips and narration. OpenAI is optional (`OPENAI_API_KEY`) for images and speech.
  Everything else can be files you made somewhere else. See [Choose your tools](#choose-your-tools).
- `requests` is only imported by the API providers. `faster-whisper` is only imported when you align
  words automatically. `--words` and `--even-text` skip it.
- Fonts for emoji in notifications (e.g. Noto Color Emoji) are optional; without them emoji may show as boxes.
- Disk: a full render writes about 1,300 overlay PNGs (a few hundred MB) into the project's `build/` folder.

## Setup
1. Clone or copy this folder.
2. Install the requirements above.
3. Copy `.env.example` to `.env` only if you want an API provider. Fill in the keys you use
   (names only in the example; never commit `.env`):
   ```
   ELEVENLABS_API_KEY=...
   OPENAI_API_KEY=...
   ```
   The scripts read `.env` from the kit folder; a real environment variable takes priority.
   Skip this step if you are bringing your own images, clips and voice.
4. Optional: `WHISPER_MODEL` (default `small.en`), `OPENAI_IMAGE_MODEL`, `OPENAI_TTS_MODEL`,
   `OPENAI_TTS_VOICE`, `CHROME_PATH`.

## Choose your tools
ElevenLabs is the default and the preferred provider. You do not need it, and you do not need Runway.
Each step can use a different tool. The scripts that build the reel (background, captions, cards, mix,
loudness, QA) never read an API key.

If you are an agent, ask the user which tools they have before generating. See `SKILL.md`.

| Step | Default | Other API in this kit | Free or manual |
|---|---|---|---|
| Scene images | ElevenLabs (`gemini-3-pro-image`) | `--provider openai` | ChatGPT, DALL·E, Midjourney, Gemini, Ideogram, Flux. Save `img/<name>.png`. |
| Animated clips | ElevenLabs image-to-video | none (bring the file) | Kling, Runway, Pika, Sora, Veo, CapCut. Save `vid/<name>.mp4`. |
| Voiceover | ElevenLabs TTS | `--provider openai` | Any TTS, a free voice, or your own recording. Save `vo/take.wav` or `vo/take.mp3`. |
| Caption word timing | faster-whisper, on your machine | — | `--words` or `--even-text`. No ElevenLabs call. |

`gpt-image-1` was shut down on 23 October 2026. The OpenAI image default is `gpt-image-2.6-sunburst`
at portrait `1024x1536` (the build cover-scales to 1080x1920). Override it in prompts.json:

```json
"provider": "openai",
"providers": {
  "openai": {
    "image_model": "gpt-image-2.6-sunburst",
    "image_size": "1024x1536",
    "image_quality": "high",
    "tts_model": "gpt-4o-mini-tts",
    "voice": "onyx"
  }
}
```

Prompts you can paste into any image or video tool, unchanged, live in `prompts/`:
`style-block.md`, `image-prompts-template.md`, `character-consistency.md`,
`video-prompts-template.md`, `script-template.md`, and `suzy-tutor-example.md`.
Append the style block to every image prompt.

### Drop-in files
| Path | Spec |
|---|---|
| `img/<name>.png` | PNG or JPG, vertical 9:16, ideally 1080x1920 or larger. No text in the picture. `<name>` matches `prompts.json` and `timeline.json`. |
| `vid/<name>.mp4` | MP4 or MOV, vertical 9:16, about 5 seconds, 24 fps is fine. Audio is ignored. A shorter clip is held on its last frame. |
| `vo/take.wav` or `vo/take.mp3` | Speech only, no music. Any sample rate. `prepare_vo.py` writes 48 kHz mono. |
| `vo/words.json` | Optional. `[{"w": "This", "s": 0.10, "e": 0.42}]` or lines `0.10 0.42 This`, timed to the final voice wav. |

```bash
python scripts/check_assets.py projects/my-reel
python scripts/generate.py projects/my-reel images --provider manual
python scripts/prepare_vo.py projects/my-reel vo/take.wav --name vo --no-align
python scripts/align_words.py projects/my-reel/build/vo/vo.wav projects/my-reel/build/vo/vo_words.json --words vo/words.json
```

Then run the same background, overlay, mix and QA commands as in the quick start.
`python scripts/test_byo.py` checks `--dry-run` and this file-drop path without a key and without the network.

### OpenAI
```bash
python scripts/generate.py projects/my-reel images --provider openai --dry-run
python scripts/generate.py projects/my-reel images --provider openai
python scripts/generate.py projects/my-reel tts --provider openai --out vo/take.mp3
```
Clips are still files you make elsewhere. `--dry-run` prints the model and the file names and makes no request.

### Adding a provider
Subclass `Provider` in `scripts/providers.py`, add it to `PROVIDERS`, and put the key name in
`.env.example`. `generate.py --provider <name>` selects it. `--dry-run` must not call the network.
The local build does not import `providers.py`.

## Quick start
```bash
# 0. start a project from the Suzy example
mkdir -p projects/my-reel
cp examples/suzy-tutor/project/*.json projects/my-reel/
# edit prompts.json (character, trade, scenes), then:

python scripts/generate.py projects/my-reel credits
python scripts/generate.py projects/my-reel images --dry-run
python scripts/generate.py projects/my-reel images
python scripts/generate.py projects/my-reel videos
python scripts/generate.py projects/my-reel tts --out vo/take1.mp3

python scripts/prepare_vo.py projects/my-reel vo/take1.mp3 --name vo
python scripts/make_receipt.py projects/my-reel/build/receipt/receipt.png '{"amount":"£35.00","date":"17 Dec 2026 · 19:42","note":"Maths lesson","fromname":"Tom Harris","fromdet":"+447700900123","initfrom":"TH","toname":"Suzy Clarke Tutoring","initto":"SC","ref":"3a9e77c1"}'
# edit timeline.json and overlays.json to the new story and word timings, then:

python scripts/build_background.py projects/my-reel
python scripts/build_overlay.py projects/my-reel
python scripts/render_overlay.py projects/my-reel
python scripts/mix_audio.py projects/my-reel
python scripts/assemble.py projects/my-reel --version v1
python scripts/make_cover.py projects/my-reel

python scripts/loudness.py projects/my-reel/out/reel-*-v1.mp4
python scripts/contact_sheet.py projects/my-reel/out/reel-*-v1.mp4 projects/my-reel/out/qa-contact-sheet.png
```
To build without an API key, put your own stills, clips and narration at the paths in
[Choose your tools](#choose-your-tools) and run `python scripts/check_assets.py projects/my-reel`
before `build_background.py`. `--dry-run` on `generate.py` also lists the plan without a key.

Generated media, `build/`, `out/` and `.env` are ignored by git.

## Using it with an AI agent
- **Claude Code:** copy or symlink this folder to `.claude/skills/paper-cutout-story-reel/` in your
  project (or `~/.claude/skills/`), keeping `SKILL.md` at its top. Claude Code picks it up from the
  description, or ask: "Use the paper-cutout-story-reel skill to make a reel about <trade>."
- **Cursor:** keep the folder in your repo and add a rule (e.g. `.cursor/rules/paper-cutout-reel.mdc`)
  that says: "When making a Vcents paper-cutout reel, read and follow `paper-cutout-reel-kit/SKILL.md`."
  Or just tell the agent to read `SKILL.md` first.
- **Other agents:** give the agent this folder and ask it to read `SKILL.md` and follow it.
  The first step in that file is to ask which image, video and voice tools you have.
- Tell the agent the character, the trade and any story ideas, and remind it that **nothing is posted
  or uploaded without human approval**.

## Brand rules in short
Cream #F6F5F1, forest #1E3A32, emerald #10B981. Word-by-word bold uppercase captions with the spoken
word in emerald, kept out of Instagram's UI zones. CTA "Try it now for free". No pricing or QR codes.
English names. Reminders are never auto-sent. Payments are account-to-account via Open Banking, never
cards. No unconfirmed feature claims ("a few taps"). "Vcents" is pronounced "Vee-cents". 1080x1920 at
30 fps, about -14 LUFS, no music baked in. No shaking stills. Overlays never cover faces. Every scene
fills the frame. Alerts match the job on screen. Human approval before posting.

## Licences and assets
- Fonts are redistributed under their own licences: Bakbak One, Roboto, JetBrains Mono, Caveat, Geist
  and Geist Mono (SIL Open Font License 1.1), Inter (SIL OFL 1.1), Permanent Marker (Apache 2.0).
- The Vcents logo, avatar and receipt design are Vcents brand assets, for Vcents work only.
- See [LICENSE](LICENSE): MIT for the code and docs; the Vcents logo and brand assets are © Vcents and
  not covered by MIT. Font licence texts are in `assets/fonts/`.
