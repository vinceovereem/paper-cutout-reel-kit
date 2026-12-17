# Worked example: Suzy the tutor (approved v3, 17 Dec 2026)

The exact prompt wording sent to the image and video models was not saved with the project files,
so the scene prompts below are **reconstructed from the generated images and the pipeline notes**.
They follow the template and keep the style block that was recorded. Expect small differences if you
regenerate. The narration, caption text and on-screen copy are the final approved text.

Generated: 8 images (2 anchor variants + 6 scenes), 5 image-to-video clips (hook, morning, fractions,
evening, ending), 2 narration calls.

## Anchor (s1_b, chosen; s1_a was the other variant and was reused as the "spelling" shot)
References: Bob style frame (`assets/style/bob-style.jpg`).
> Handmade paper-cutout scene: Suzy, a UK private tutor in her thirties, with long wavy brown hair, round glasses, a mustard cardigan over a cream top, sitting at a wooden kitchen table and helping a small boy in a green paper dinosaur hat with his maths worksheet, both smiling. Bright morning light through a window, plants, books and a fruit bowl on the table. Medium shot, faces in the middle third. [+ style block]

## Morning bookings (s2_morning)
> Suzy is the same character as the woman in the first reference image: same face, round glasses, long wavy brown hair, mustard cardigan, same cut-paper style. Suzy stands by a kitchen window in warm morning light, holding her phone in one hand and looking at it with a smile, lifting a mug of tea with the other hand. Plain wall and window around and below her. Medium shot. [+ style block]

## Fractions lesson (s3_fractions)
> [character line] Suzy stands at a kitchen table teaching fractions to a little girl with her hair in buns, pointing at shapes on a worksheet. Bookshelves and a window behind. [+ style block]

## Online lesson (s4_online)
> [character line] Suzy sits at a desk in a cosy study, teaching an online lesson on a laptop whose screen is a blank glowing rectangle, smiling and gesturing. Bookshelves behind. [+ style block]

## Evening slump (s5_evening)
> [character line] Evening: Suzy sits slumped and exhausted on a sofa in a living room, eyes closed, papers and notebooks spread over the coffee table, her phone lying on the table, warm lamp light and a dark rainy window behind. Calm wall space to the right. [+ style block]

## Parent at home (s6_parent)
> A dad in his thirties with short blond hair and a navy jumper stands at home holding his phone and smiling, while his young son does homework at the kitchen table behind him, warm evening light. Medium shot, face in the middle third, calm space above his head. [+ style block]

## Relaxed ending (s7_relax)
> [character line] Evening: Suzy relaxes on the sofa with her partner, feet up, a cup of tea, a bowl of popcorn and a fluffy cat, fairy lights and a Christmas tree, both smiling. [+ style block]

## Image-to-video prompts
Same wording pattern for each clip, only the action changes:
> Handmade paper-cutout stop-motion animation. <ACTION>. Small, slightly jerky stop-motion movements, paper layers shifting gently, soft shadows. Static camera.

- Hook (s1_b): Suzy points at the worksheet and the boy in the dinosaur hat nods and laughs.
- Morning (s2_morning): Suzy glances at her phone, smiles, then lifts her mug and takes a sip.
- Fractions (s3_fractions): Suzy points at the shapes and the girl looks up at her.
- Evening (s5_evening): Suzy sighs and rubs her forehead. (The face drifted after about 3.4 s, so only the first 3.4 s were used and then a frame was held.)
- Ending (s7_relax): Suzy and her partner laugh and clink their mugs.

Negative prompt: `morphing faces, extra limbs, distorted hands, text, letters, logos, photorealism, camera shake, zoom`

## Final narration (v3)
TTS text spells the brand "Vee-cents". Whisper hears it as "vSense" / "VSense", which is fine.

> This is Suzy. She can explain long division to a nine-year-old who'd rather be a dinosaur. By eight, the bookings are rolling in. Two apps, three parents on WhatsApp, and one who just wrote: same time Thursday? Fractions at four. Spelling at five. An online lesson at six. And another, and another. By seven, Suzy's brain is fried. And then comes the lesson nobody teaches: who's paid, and who owes what? So Suzy sends Vee-cents one message on WhatsApp. Vee-cents tells her who to charge, how much, and who's already paid. A few taps, and the pay links are out. The parents pay from their banking app, and the receipt lands right in the chat. And Suzy? Feet up, a cup of tea, and the money's coming in. Lesson learned. Vee-cents on WhatsApp. Try it now for free.

## On-screen copy
- Label: "Meet Suzy" / "Private tutor · maths & English"
- Notifications: booking app "New lesson booked – Maths · today 4:00 pm", "New lesson booked – Online English · today 6:00 pm"; WhatsApp from Sarah (Grace's mum), Tom (Oliver's dad), Priya (Mia's mum), Rachel ("same time Thursday?").
- Time chips: 4:00 PM Fractions, 5:00 PM Spelling, 6:00 PM Online lesson, then 6:20, 6:35, 6:50, 7:00 PM.
- Sticky notes: "Who's paid??", "Oliver £35?", "Grace owes… £40?"
- Vcents chat, customer cards and end card: see `examples/suzy-tutor/project/overlays.json`.
