# Style block (append to every image prompt)

This is the style block used for the Suzy tutor reel, unchanged. It asks the model to match the
style reference images (see `assets/style/`).

> Art style: exactly the same handmade layered cut-paper storybook diorama style as the reference images. Every element is cut from thick matte coloured card and stacked in visible layers with soft drop shadows between them. Visible paper grain and fibre texture, slightly rough hand-cut edges, warm cosy light, a palette of cream, warm wood, mustard, forest green and soft emerald. No text, no letters, no numbers, no logos, no watermark anywhere (any screens or papers are blank or show simple shapes only). Vertical 9:16; the scene fills the whole frame edge to edge with no border or empty margins.

## Composition rules for every scene prompt
- Put faces in the middle third of the frame, so labels, notification cards and captions never cover them.
- Leave a calm area (wall, window, counter) where overlay cards will sit. For the bookings scene, keep the space below the face calm: the notification stack sits at about y 915-1320 px.
- Say "medium shot" (or name the framing) so the character is not tiny or cropped.
- Screens and phone displays are blank glowing rectangles. The phone UI is added later in code.
- Papers are blank. Image models still sometimes write words such as "Maths"; check and crop or regenerate.
- Every scene must fill the frame edge to edge: no borders, no empty margins.
