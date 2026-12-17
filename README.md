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
  text, cover and key frames are in [\`examples/suzy-tutor/\`](examples/suzy-tutor/), and its project
  settings (prompts, timeline, overlays) are in [\`examples/suzy-tutor/project/\`](examples/suzy-tutor/project/).
  The finished MP4 is not included to keep the repo small.
- **Bob the plumber**, the first reel in this style. A still from it is included as the style
  reference (\`assets/style/bob-style.jpg\`).

## What's inside
| Path | Contents |
|---|---|
| \`SKILL.md\` | The full workflow, written for any AI agent, with the brand rules and QA checklist. |
| \`prompts/\` | Script template, image prompt template, style block, character line, video prompt template, and the Suzy worked example. |
| \`scripts/\` | Pipeline scripts: generation (ElevenLabs API), narration clean-up, word alignment, phrase splicing, background, overlays, rendering, receipt, cover, mix, assembly, loudness, QA contact sheet, shake check. |
| \`scripts/kitlib/\` | Vendored HTML/CSS overlay library (WhatsApp chat UI, captions). |
| \`assets/\` | Brand fonts, logo and avatar, receipt base image, style reference, extra fonts. |
| \`examples/suzy-tutor/\` | Final script, caption, cover, key frames and project JSON files. |
| \`reference/whatsapp/\` | Real screenshots of the Vcents WhatsApp chat (light and dark), to match the real WhatsApp UI in overlays. |

## Requirements
- **Python 3.10+** and the packages in \`scripts/requirements.txt\`:
  \`pip install -r scripts/requirements.txt\`, then \`playwright install chromium\` if you don't have
  Chrome or Chromium installed (or set \`CHROME_PATH\`).
- **ffmpeg** and **ffprobe** on your PATH (macOS: \`brew install ffmpeg\`; Debian/Ubuntu: \`sudo apt install ffmpeg\`).
- **An ElevenLabs account and API key** for images, image-to-video clips and narration. Other image or
  video tools work too, as long as they accept reference images / a start frame; save their output as
  \`img/<name>.png\` and \`vid/<name>.mp4\`.
- Fonts for emoji in notifications (e.g. Noto Color Emoji) are optional; without them emoji may show as boxes.
- Disk: a full render writes about 1,300 overlay PNGs (a few hundred MB) into the project's \`build/\` folder.

## Setup
1. Clone or copy this folder.
2. Install the requirements above.
3. Copy \`.env.example\` to \`.env\` and fill in your own key:
   \`\`\`
   ELEVENLABS_API_KEY=...
   \`\`\`
   The scripts read \`.env\` from the kit folder; a real environment variable takes priority.
   Never commit \`.env\`.
4. Optional: \`WHISPER_MODEL\` (default \`small.en\`), \`CHROME_PATH\`.

## Quick start
\`\`\`bash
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
\`\`\`
To try the pipeline without spending credits, copy the Suzy JSON files into a project folder and put
your own generated stills, clips and narration at the paths they reference.

Generated media, \`build/\`, \`out/\` and \`.env\` are ignored by git.

## Using it with an AI agent
- **Claude Code:** copy or symlink this folder to \`.claude/skills/paper-cutout-story-reel/\` in your
  project (or \`~/.claude/skills/\`), keeping \`SKILL.md\` at its top. Claude Code picks it up from the
  description, or ask: "Use the paper-cutout-story-reel skill to make a reel about <trade>."
- **Cursor:** keep the folder in your repo and add a rule (e.g. \`.cursor/rules/paper-cutout-reel.mdc\`)
  that says: "When making a Vcents paper-cutout reel, read and follow \`paper-cutout-reel-kit/SKILL.md\`."
  Or just tell the agent to read \`SKILL.md\` first.
- **Other agents (including another Grok Bot):** give the agent this folder and ask it to read
  \`SKILL.md\` and follow it. Everything is plain files, shell commands and HTTPS calls.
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
  not covered by MIT. Font licence texts are in \`assets/fonts/\`.
