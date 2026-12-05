# STRATEGY.md — Golden Puppy Close-Up

## Goal
Win a pairwise AI-judge comparison on cuteness at first glance. The judge
weighs, in order: (1) cuteness at first glance, (2) craft, (3) originality,
(4) theme fit. Every choice below serves that order.

## Design choices
- **Close-up face filling the frame.** No body, no scenery competing for
  attention — the puppy IS the image, readable as "aww" in under a second.
- **Oversized glossy amber eyes** (the single biggest cuteness lever):
  large dark outline, amber iris with a radial gradient, big white
  highlight + secondary sparkle, tiny lashes at the outer corners.
  Revision 1 enlarged the eyes ~10% and removed the heavy "eyelid" shading
  that made the puppy look sleepy instead of alert and adorable.
- **Warm golden palette** on a soft cream background with a peach glow and
  a gentle vignette, so the puppy pops without harsh contrast.
- **Pink nose + smile + peeking tongue.** Revision 1 fixed the mouth: the
  first version's arcs sagged into a frown; the smile now dips and rises
  into a proper happy "w" shape with the tongue below it.
- **Originality accents:** a coral bow on the right ear (reworked in
  revision 1 from a red blob into two separated loops + knot + tails) and
  a small paw-print trail in the bottom-left corner.
- **Craft details:** forehead tuft, raised eyebrows, blush, muzzle
  freckles, faint whiskers, layered gradients for soft fur shading.

## Mock-judge (self-review, v1 -> v2)
- v1 weaknesses found by looking at the render: sleepy half-closed eyes,
  frown-like mouth, bow reading as a blob, pale cheek blobs floating at
  the head's sides.
- v2 fixes: eyelid removed, lashes added, eyes enlarged, eyebrows raised
  and shrunk, mouth redrawn as a true smile, tongue lowered, bow rebuilt
  with separated loops, cheek fluff removed, blush strengthened.
- v2 verdict against the four criteria: strong first-glance cuteness
  (big glossy eyes, pink nose, smile + tongue), clean composition and warm
  colours, distinctive bow + paw-trail accents, clearly on-theme.

## Engineering
- Python 3 stdlib only (`math`, `struct`, `zlib`); hand-rolled PNG
  encoder; 2048x2048 render downsampled 2x2 to 1024x1024.
- Deterministic: no randomness, no time, no network — two runs produce
  byte-identical output (verified by sha256).
- Runs in ~1.2 s, output ~60 KB (gate: <= 1 MiB, 1024x1024).
