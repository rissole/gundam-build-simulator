# BP1 handoff: after the image runs

**Done (turn 1):** three directions, each with a true-scale guide page and a self-contained image task, in
`design/torso/backpack/images/`. Nothing here is approved.

| | Idea | Guide | Task → output |
| --- | --- | --- | --- |
| A | Tall boosters | `guide-boosters.jpg` | `run-boosters.md` → `backpack-boosters.jpg` |
| B | Folding wings | `guide-wings.jpg` | `run-wings.md` → `backpack-wings.jpg` |
| C | One big engine | `guide-engine.jpg` | `run-engine.md` → `backpack-engine.jpg` |

`silhouettes.jpg` compares today's robot with all three in black, front and back. `moves.jpg` shows what moves on each and
how each opens to the core. Both are for the user's page and need no image run. `python3 design/torso/backpack/images/bp1_guides.py`
redraws everything (Pillow only, seconds). BACK, SIDE and FRONT are the approved turnaround's pixels, so the chest is the deep one.

**Sizes drawn** (metres, raised pose; the chest's rear is about Y −1.42, the crest's tip Z 17.97)

| | Half width | Rearmost Y | Height Z | Bells | Biggest reach when moving |
| --- | --- | --- | --- | --- | --- |
| Today | 1.20 | −2.20 | 11.30 to 14.10 | 2 × 0.48 | |
| A | 3.69 | −3.86 | 10.29 to 18.57 | 2 × 1.72 | Y −4.6 swivelled 14°; 4.1 to each side, swung apart 62° |
| B | 5.24; 3.62 hanging | −3.61 | 11.20 to 19.36; 9.42 to 15.75 hanging | 4 × 1.20 | Y −5.1, engine row lifted |
| C | 3.68 | −3.59 | 11.22 to 17.90 | 1 × 3.24 | about 4.8 to each side, shells open |

**Next:** judge each sheet against its guide, list the errors, fit the three to T1's envelope, then build the user's page: three
sheets at one scale, the silhouettes, the moves, tradeoffs and a recommendation. Then delete the three `run-*.md`.

**Known limits**
- All three stick out further than the 2 m depth guide, by 0.17 (C) to 0.44 m (A). Trim the bells first.
- All three cover the approved back vents (|X| 1.36 to 1.64, Z 12.60 to 13.95). The user has to give them up or have them moved.
- C's engine sits above the core's door, so only a cover comes off. A swings apart and B lifts its engine row.
  None of these motions is checked against the gantry, moving arms, the core's carriage or the waist's lean.
- A's tops lean over the resting pauldrons, 0.4 m or more above them, when it swivels or swings apart (to Y −0.30). A raised pauldron
  would hit them. B and C stay behind Y −1.1 in every pose drawn. Checked on corner points only.
- The guides don't show the core's door. P3 is drawing it.

**Rejected:** a ring of six engines behind the head (read as a wheel, with small engines); four or eight petals round one engine (a
flower, and bear's ears from the front); one tall block behind the head (swallows the crest); engines on X arms (a known design).
