# Image prompt template

Paste these prompts into any image tool (ChatGPT, Midjourney, Gemini, Flux, Ideogram, OpenAI, ElevenLabs).
Append `style-block.md` to every one. Save each result as `img/<file name>.png`, vertical 9:16.

The original Suzy stills used ElevenLabs `gemini-3-pro-image` (Nano Banana Pro), 9:16, 2K, with reference images.
About 1,218 ElevenLabs credits per image (Dec 2026). Generate 2 variants of the anchor and keep the better one.

Fill in the placeholders, then append the style block from `style-block.md` to every prompt.
Pass references as described in SKILL.md, section 2.

| Scene | File name | References | Prompt (before the style block) |
|---|---|---|---|
| Anchor / hook | `s1_anchor` | style refs | Handmade paper-cutout scene: <NAME>, a <AGE>-ish UK <TRADE>, <APPEARANCE: hair, glasses, outfit, props of the trade>, <HOOK ACTION, mid-action> <WITH WHOM, e.g. a customer or child>, in <WORKPLACE SETTING WITH TRADE PROPS>. <LIGHT: warm morning / daytime light>. Medium shot, face in the middle third. |
| Morning bookings | `s2_morning` | anchor + style | <CHARACTER LINE>. <NAME> stands in <SETTING>, holding <his/her> phone in one hand and looking at it with a <smile / raised eyebrow>, <OTHER HAND: holding a mug / tool>. <Calm wall or window behind and below the face for notification cards.> Medium shot. |
| Job 1 | `s3_job1` | anchor + style | <CHARACTER LINE>. <NAME> <DOES JOB 1> <with customer>, <SETTING>. |
| Job 2 | `s4_job2` (or reuse the other anchor variant) | anchor + style | <CHARACTER LINE>. <NAME> <DOES JOB 2>. |
| Job 3 | `s5_job3` | anchor + style | <CHARACTER LINE>. <NAME> <DOES JOB 3, e.g. an online / remote job>. |
| Evening slump | `s6_evening` | anchor + style | <CHARACTER LINE>. Evening: <NAME> sits slumped and exhausted on <a sofa / chair> in <LIVING ROOM>, <papers / invoices / receipts> spread over the table, phone face down, <warm lamp light, dark window>. Calm wall space to one side for sticky notes. |
| Customer at home | `s7_customer` | style (a different person) | A <CUSTOMER, English name> at home, sitting at <a kitchen table>, holding a phone and smiling, <family detail>. Medium shot, face in the middle third, calm space above the head for cards. |
| Relaxed ending | `s8_relax` | anchor + style | <CHARACTER LINE>. Evening: <NAME> relaxes on the sofa with <PARTNER / FAMILY / FRIENDS>, feet up, a cup of tea, <cosy details: popcorn, a cat, fairy lights>, smiling. |

Notes
- The phone-scene background (the Vcents WhatsApp chat) reuses the evening image, blurred and tinted forest green, so no extra image is needed.
- Scenes that stay on screen for more than about 2 seconds should be animated with image-to-video (see `video-prompts-template.md`). Plan which stills need a clip.
