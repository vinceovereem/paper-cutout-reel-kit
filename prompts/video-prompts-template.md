# Image-to-video prompt template

Paste this into any image-to-video tool (Kling, Runway, Pika, Sora, Veo, CapCut, ElevenLabs).
Use the chosen still as the start frame. Save `vid/<name>.mp4`, vertical 9:16, about 5 seconds.
Audio is ignored by the build.

Used for 2-5 key shots only (hook, bookings/morning, one job, evening slump, relaxed ending).
Original settings: ElevenLabs `kling-2.5-turbo`, image-to-video, 5 s, 9:16, with the negative prompt below.
Output was 1072x1928 at 24 fps. About 1,060 ElevenLabs credits per clip (Dec 2026).

## Prompt
> Handmade paper-cutout stop-motion animation. <ONE SMALL ACTION, e.g. "<NAME> glances at her phone, smiles, then lifts her mug and takes a sip">. Small, slightly jerky stop-motion movements, paper layers shifting gently, soft shadows. Static camera.

## Negative prompt
> morphing faces, extra limbs, distorted hands, text, letters, logos, photorealism, camera shake, zoom

## Rules
- Use the chosen still as the start frame.
- Keep the action small; big movements make faces and hands morph.
- Faces can drift after about 3.5 s. Check a 1 fps strip of every clip and use only the clean part. If the scene is longer than the clean part, hold the last good frame with a gentle push-in (`"use_until"` and `"hold_zoom"` in timeline.json). Never add shake.
- After animating a still, re-check that overlays (notification cards, chips) still clear the face, because the character may move. On the tutor reel the notification stack had to move down from y 805 to y 915.
- No shaking stills: a still that is not animated gets only a smooth slow push-in, never frame-to-frame jitter.
