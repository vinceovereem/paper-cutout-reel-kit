---
name: paper-cutout-story-reel
description: >-
  Use when making a Vcents "One day in <Name>'s life" paper-cutout storybook
  reel (9:16, 1080x1920, 30 fps, 35-45 s) about a UK tradesperson or service
  professional whose admin Vcents sorts out on WhatsApp.
---
# Vcents paper-cutout story reel

Make a 35-45 s vertical story reel for Instagram Reels, TikTok or YouTube Shorts. Each reel follows
one UK tradesperson or service professional through a busy day; in the evening Vcents sorts out
their admin on WhatsApp. Examples: **Suzy the tutor** (approved, see `examples/suzy-tutor/`) and
**Bob the plumber**.

This skill works with any AI coding agent (Claude Code, Cursor, another agent) that can run shell
commands and read files. Generation is optional and pluggable: ElevenLabs is the default, OpenAI
is built in for images and speech, and any other tool works if you drop the files in. The local
build scripts never need an API key. Paths below are relative to the kit folder (the folder that
holds this file).

**Never post or upload anything.** Deliver the files and get a human's approval before anything is posted.

## Brand rules (check every deliverable against these)
- Colours: cream **#F6F5F1**, forest **#1E3A32**, emerald **#10B981**.
- Captions: word by word, **bold uppercase**, the word being spoken in **emerald**, white with a forest
  stroke. Keep them out of the Instagram UI zones: nothing in the top ~250 px or the bottom ~400 px.
- Call to action: **"Try it now for free"**.
- No pricing and no QR codes anywhere.
- English names only. Phone numbers only from the Ofcom drama range (07700 900xxx).
- Reminders are **never sent automatically**: Vcents asks before anything goes out.
- Payments are **account-to-account via Open Banking**, from the customer's own banking app. Never cards.
- No unconfirmed feature claims. Say **"a few taps"**, never an exact number of taps.
- The brand is pronounced **"Vee-cents"**: spell it "Vee-cents" in text sent to TTS. On screen it is "Vcents".
- Output: **1080x1920, 30 fps**, H.264 + AAC, about **-14 LUFS** integrated (true peak at or below -1.5 dBTP).
- **No music baked in.** The trending sound is added in the app. If a music bed is ever added, also deliver a voice-only version.
- **No shaking stills.** A still scene is either animated with image-to-video or moves only with a smooth slow push-in.
- **Overlays never cover faces.** Move cards to a calm area instead.
- **Every scene fills the frame** edge to edge: no borders or empty margins.
- **Alerts match the job on screen**: notification text, time chips and sticky notes must fit the trade and the scene.
- **Get human approval before posting.**

## Choose your tools
**Ask the user which tools they have before generating anything.** Do not assume ElevenLabs or Runway.
Images, video and voice can each come from a different tool. If they have no API key, use the
bring-your-own route and do not spend credits.

| Step | Default | Also in this kit | Any other tool |
|---|---|---|---|
| Scene images | ElevenLabs `gemini-3-pro-image` | `--provider openai` (GPT Image, portrait `1024x1536`. `gpt-image-1` was retired in Oct 2026; the default is `gpt-image-2.6-sunburst`) | ChatGPT, Midjourney, Gemini, Ideogram, Flux, or any image tool. Save `img/<name>.png`. |
| Animated clips | ElevenLabs image-to-video | not called for OpenAI | Kling, Runway, Pika, Sora, Veo, CapCut, or any video tool. Save `vid/<name>.mp4`. |
| Voice | ElevenLabs TTS, Archer | `--provider openai` (`gpt-4o-mini-tts`, voice `onyx`) | Any TTS, a free voice, or a recording. Save `vo/take.wav` or `vo/take.mp3`. |
| Caption timing | local faster-whisper | — | `--words vo/words.json`, or `--even-text` for a rough even split. No API. |

Copy-paste prompts for any image or video tool are in `prompts/`: `style-block.md` (append to every
image prompt), `image-prompts-template.md`, `character-consistency.md`, `video-prompts-template.md`,
`script-template.md`, and the worked example `suzy-tutor-example.md`.

File specs the build expects:
- Images: PNG or JPG, vertical 9:16, ideally 1080x1920 or larger. No text in the picture. The build cover-scales to 1080x1920.
- Clips: MP4 or MOV, vertical 9:16, about 5 seconds, 24 fps is fine. Audio is ignored. A shorter clip holds its last frame.
- Voice: WAV or MP3, speech only, no music.
- Words, if you time them by hand: JSON `[{"w": "This", "s": 0.10, "e": 0.42}]` or lines `0.10 0.42 This`, matching the final wav.

```bash
python scripts/generate.py projects/<name> images --dry-run
python scripts/generate.py projects/<name> images --provider openai --dry-run
python scripts/generate.py projects/<name> images --provider manual
python scripts/check_assets.py projects/<name>
```

`--dry-run` does not call the network and does not need a key. After the files are in place, the rest
of this skill (background, overlays, mix, loudness, QA) is local.

To add another provider, subclass `Provider` in `scripts/providers.py`, register it, and add the key
name to `.env.example`. Keep `--dry-run` free of network calls.

## 0. Before you start
- **Ask which tools the user has** (images, video, voice), using the table above, and wait for the answer
  before generating. Then pick `elevenlabs` (default), `openai`, or `manual`.
- Pick the character: an English first name, a trade, and one oddly specific, funny skill for the hook.
- Create a project folder, e.g. `projects/<name>/`, and copy the JSON files from
  `examples/suzy-tutor/project/` (`project.json`, `prompts.json`, `timeline.json`, `overlays.json`) as a starting point.
- If they use ElevenLabs, check the credit balance (read-only): `python scripts/generate.py projects/<name> credits`.
  Prices seen in Dec 2026: gemini-3-pro-image 9:16 2K about 1,218 credits per image; image-to-video
  (kling-2.5-turbo, 5 s) about 1,060 per clip; eleven_v4 narration about 381 per call (a call returns 2 takes).
  A whole reel is about 15k credits (8 images, 4-5 clips, 2 narration calls). Get a quote in the provider's
  UI if your account uses different models. Skip this when they are bringing their own files.
- Use `--dry-run` on `generate.py` to see what would be generated before spending credits. Set
  `"provider": "openai"` in prompts.json, or pass `--provider`, when that is the tool they chose.
  Optional OpenAI block: `"providers": {"openai": {"image_model": "gpt-image-2.6-sunburst", "image_size": "1024x1536", "voice": "onyx", "tts_model": "gpt-4o-mini-tts"}}`.

## 1. Story arc (about 140 words of narration, ~42 s after tightening)
Template: `prompts/script-template.md`.
1. **Hook (0-2 s):** "This is <Name>. <He/She> can <oddly specific, funny skill from the trade>."
   The first frame already shows the character mid-action.
2. **Bookings flood in (~6 s):** booking apps plus WhatsApp messages from customers, with one funny line.
3. **Time-lapse of jobs (~5 s):** three named jobs with clock chips, then "and another, and another" quick flicks.
4. **Evening dread (~6 s):** exhausted, "who's paid, and who owes what?"
5. **Vcents (~8 s):** "So <Name> sends Vcents one message on WhatsApp. Vcents tells <him/her> who to charge,
   how much, and who's already paid. A few taps, and the pay links are out."
6. **Customer side (~3 s):** the WhatsApp pay link arrives, then a "Your bank app" Confirm card, then Paid.
   Back in <Name>'s chat: "<Customer> paid £N" and the receipt.
7. **Relaxed ending (~4 s):** feet up with family, partner or friends, and a closing quip.
8. **End card (~4 s):** logo and wordmark, "Vcents on WhatsApp.", a "Try it now for free" button, v-cents.com.
   Everything centred with generous spacing.

## 2. Images (character anchor first)
Templates: `prompts/image-prompts-template.md`, `prompts/style-block.md`, `prompts/character-consistency.md`.
Worked example: `prompts/suzy-tutor-example.md`.

- Put the prompts in `prompts.json`. The same prompt text is what you paste into any image tool
  (`prompts/image-prompts-template.md` plus `prompts/style-block.md`).
- **ElevenLabs (default):** `python scripts/generate.py projects/<name> images --dry-run`, then without
  `--dry-run`. The script calls `POST https://api.elevenlabs.io/v1/flows/image` with header
  `xi-api-key: $ELEVENLABS_API_KEY` and body
  `{"model_id": "gemini-3-pro-image", "prompt": "...", "aspect_ratio": "9:16", "resolution": "2K", "images": [references]}`.
  Each reference is `{"type": "inline_base64", "content_base64": "...", "mime_type": "image/jpeg"}`.
  It polls `GET /v1/flows/image/{id}` until `status` is `completed` and downloads `content_url`
  (a signed link that expires after about an hour).
- **OpenAI:** `python scripts/generate.py projects/<name> images --provider openai`. Portrait size
  `1024x1536`. Reference images go to `POST /v1/images/edits`; a prompt with no references uses
  `POST /v1/images/generations`. The build still cover-scales to 1080x1920.
- **Any other tool:** save each still as `img/<name>.png` (JPG is fine if `timeline.json` points at it).
  `python scripts/generate.py projects/<name> images --provider manual` lists what is missing and does not ask for a key.
- **Style references:** `assets/style/bob-style.jpg` (a still from the Bob the plumber reel). Add your own
  approved paper-cutout still if you have one.
- **Anchor:** generate the hook scene first, 2 variants if your tool allows, and pick the better one.
  Mark it `"anchor": true`.
- **Scenes:** one image each, with the anchor plus the style reference, plus the character consistency line.
- Append the style block to every prompt and follow the composition rules in `prompts/style-block.md`.
- Scene list: hook, morning with phone, 2-3 job shots, evening slump, customer at home with phone, relaxed ending.
  The phone-scene backgrounds reuse the evening image, blurred and tinted forest (`"type": "blur"` in timeline.json).
- Check every image: same character, no text, frame filled, faces in the middle third, calm areas for cards.

## 3. Video (2-5 key shots)
Template: `prompts/video-prompts-template.md`.
- **ElevenLabs (default):** `python scripts/generate.py projects/<name> videos` calls `POST /v1/flows/video` with
  `{"model_id": <video_model>, "prompt": ..., "start_frame": <inline image>, "aspect_ratio": "9:16", "duration_secs": 5, "generate_audio": false}`
  and polls `GET /v1/flows/video/{id}`. Set `"video_model"` in prompts.json to an image-to-video model on
  your account. The Suzy clips were made with `kling-2.5-turbo` through ElevenLabs.
- **Any other tool, including when the provider is OpenAI:** this kit does not call a video API except
  ElevenLabs. Paste the prompt from `prompts/video-prompts-template.md` into Kling, Runway, Pika, Sora,
  Veo, CapCut, or the provider's own web app. Save `vid/<name>.mp4` (vertical 9:16, about 5 seconds).
  `--provider openai` and `--provider manual` only check that those files exist.
- Best shots to animate: hook, morning bookings, one job, evening slump, ending. Every still that stays on
  screen for more than about 2 s should be animated if possible.
- Faces can drift after about 3.5 s. Check a 1 fps strip (`python scripts/contact_sheet.py vid/<name>.mp4 strip.png --fps 2`)
  and use only the clean part.

## 4. Narration
- **ElevenLabs (default):** `python scripts/generate.py projects/<name> voices Archer` lists matching voices and ids.
  The voice used for Suzy is "Archer - Conversational" (British male), id `Fahco4VZzobUeiPqni1S`, model `eleven_v4`.
  The script calls `POST /v1/text-to-speech/{voice_id}`.
  `python scripts/generate.py projects/<name> tts --out vo/take1.mp3`
- **OpenAI:** `python scripts/generate.py projects/<name> tts --provider openai --out vo/take1.mp3`
  (voice `onyx`, model `gpt-4o-mini-tts`, unless prompts.json overrides it).
- **Any other voice:** read `prompts/script-template.md` into any TTS or record it yourself. Save
  `vo/take.wav` or `vo/take.mp3`. Speech only, no music.
- Write the brand as "Vee-cents" in the TTS text.
- Tighten and speed up: `python scripts/prepare_vo.py projects/<name> vo/take1.mp3 --name vo`.
  Pauses longer than 0.45 s are cut to 0.38 s, then the audio is sped up 1.08x, then faster-whisper aligns
  the words on this machine. That aligner is not ElevenLabs. Output: `build/vo/vo.wav` and `build/vo/vo_words.json`.
  Listen and read the transcript.
- **No faster-whisper:** `python scripts/prepare_vo.py projects/<name> vo/take1.mp3 --name vo --no-align`,
  then either `python scripts/align_words.py build/vo/vo.wav build/vo/vo_words.json --words vo/words.json`
  or `--even-text` with the narration (rough, even spacing). Caption timing never needs an API key.
- Check the word JSON: fix punctuation Whisper got wrong (e.g. a statement that should end in "?"), and add
  `display_map` entries in overlays.json for words Whisper spells differently (e.g. "vsense" -> "Vcents",
  "susie" -> "Suzy"). The apostrophe is stripped before matching, so "Suzy's" needs the key "susies".
- **Renaming after the edit is locked:** don't swap in a fully regenerated take; its timing drifts (about
  0.6 s on the tutor reel). Generate the new take, run prepare_vo on it, then splice only the changed phrases
  with `scripts/splice_phrases.py` (6 ms crossfades, length difference absorbed from neighbouring pauses).

## 5. Background
- Describe the edit in `timeline.json` (segment types are documented at the top of `scripts/build_background.py`).
- `python scripts/build_background.py projects/<name>` writes `build/bg.mp4`.
- Clips play stepped to 12 fps for a stop-motion feel. Stills get a smooth slow push-in (about 1.02 to 1.08)
  and no jitter. Montage flicks cut every ~0.42 s, still without shake.
- Crop or zoom to remove stray artefacts (`"zoom"` above 1 with an `"anchor"` away from the problem corner).

## 6. Overlays, captions and cards
- Make the receipt first:
  `python scripts/make_receipt.py projects/<name>/build/receipt/receipt.png '{"amount": "£35.00", ...}'`
- Describe labels, notifications, chips, sticky notes, the WhatsApp chat, customer cards, end card and caption
  mapping in `overlays.json` (see the Suzy example).
- `python scripts/build_overlay.py projects/<name>` writes `build/overlay.html` and `build/timing.json`.
  Brand fonts, logo and avatar are copied into `build/assets/` and loaded with relative paths; no web server is needed.
- `python scripts/render_overlay.py projects/<name>` screenshots every frame as a transparent PNG in `build/frames/`
  (about 5 minutes for 1,300 frames). Use `--only 7.5,9.6` to check single moments.
- Layout used on the approved reel:
  - Label chip at top 270 px.
  - Notification stack: newest on top, max 3 visible, top at y 915, 136 px apart, below the face.
  - Time chips at top left.
  - Sticky notes in hand-written type.
  - WhatsApp phone: zoom 1.85, x 164, y about 430, "Vcents Pay" header, summary bubble with a "Send pay links"
    button and press ripple, "Paid" bubble, receipt image.
  - Customer cards near the top: WhatsApp pay link, then "Your bank app" Confirm payment, then "✓ Paid".
  - End card.
- **Match the real WhatsApp UI.** Before building or changing the WhatsApp phone, chat bubbles,
  buttons, list messages or customer cards, look at the real Vcents WhatsApp screenshots in
  [`reference/whatsapp/`](reference/whatsapp/) (light and dark mode; its README says what each shows)
  and copy their bubble colours, header with the Vcents avatar, timestamps, ticks, button rows and cards.
- Captions: Bakbak One uppercase, 80 px, white with a 12 px forest stroke, spoken word emerald.
  Default y 1330; during the phone scene y 262 at 64 px. Hidden from the end card on.

## 7. Cover
- `python scripts/make_cover.py projects/<name>` writes `out/cover-<name>.png` (1080x1920):
  "One day in <Name>'s life" with the name in emerald, plus a small trade badge.

## 8. Mix, assemble, loudness
- `python scripts/mix_audio.py projects/<name>`: voice at +0.15 s, synthetic send/receive blips, notification
  dings, taps and soft paper swishes on cuts, then two-pass loudness normalisation to -14 LUFS.
  No music.
- `python scripts/assemble.py projects/<name> --version v1`: overlays the frames on the background and muxes the audio.
- `python scripts/loudness.py out/reel-<name>-v1.mp4`: check about -14 LUFS, 1080x1920, 30 fps, 35-45 s.

## 9. QA checklist
- [ ] `python scripts/contact_sheet.py out/<reel>.mp4 out/qa-contact-sheet.png`: every scene fills the frame,
      no cards, bubbles or captions over faces, alerts match the job on screen.
- [ ] `python scripts/check_motion.py out/<reel>.mp4 morning=4.8-11.4 ...`: no shaking stills.
- [ ] Captions are in sync, inside the safe zones, and never sit on the end card.
- [ ] Transcript of the final audio matches the script; the brand is heard as "Vee-cents" (Whisper writes "vSense").
- [ ] About -14 LUFS, 1080x1920, 30 fps, 35-45 s, no music.
- [ ] Brand rules: no pricing, QR codes, cards, auto-reminders or exact tap counts. English names.
- [ ] Deliver: MP4, cover PNG, caption text (hook line, short body, "Try it now for free: https://v-cents.com",
      3-4 hashtags), and notes with credits used and known flaws.
- [ ] **Stop here and get human approval before anything is posted.**

## Pitfalls hit
- **Strong jitter on stills reads as shaking, not stop-motion.** Feedback on the first tutor cut: "it should be
  a movement". For a still that holds for more than about 2 s, animate it with image-to-video, or use only a
  smooth slow push-in. If a clip is shorter than the scene, play the clean part and hold the last frame with a
  gentle push-in; never add shake. After animating a still, re-check that overlays still clear the face.
- Kling output is 1072x1928 at 24 fps, so it is scaled to cover the frame.
- Image models write words such as "Maths" on paper. Say "papers blank" and expect a few artefacts anyway.
- Notification cards and customer cards drift onto faces when the face sits low or the character moves.
- A regenerated narration take drifts in timing; splice only the changed phrases instead.
- faster-whisper: some `av` builds fail when given a file path, so the scripts decode audio to a numpy array first.
