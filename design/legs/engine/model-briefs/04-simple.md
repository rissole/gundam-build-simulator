# Run `engine_simple`: four plain rings

**State: made by a script,** `models/leg-engine/src/engine_simple.py`, no modeller needed.

Read [this engine's shared page](README.md) first, of it "What differs" and "You write the script, we run it"; skip the chest's page. Then this brief is complete. Size: about 5 steps, one script of some 40 lines. Four parts, 5 pieces an engine.

**What they are:** three rings that spring into a groove and one that is squeezed. The player bends the first over the plug, snaps the second round twelve carbon bricks and the third into the chamber, and lays the fourth in its socket. Held in the hand at 0.5 m, a ring's joint is what shows how it works, so the joint is in the design, exact.

| LG- | Part | Copies | Finish | Size, mm | Triangles | What it is | What the design already cuts |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 622 | Plug ring | 2 | Rubber | r 186.7 to 196.7, w 24 to 32 | 1100 | A piston ring, turned from carbon plastic, matt black | At 90° a stepped joint: two tongues 17 long and 3.85 thick lie on each other, a gap of 3 at the end of each |
| 626 | Hoop | 1 | Steel | r 277.3 to 283, w −12 to −6 | 1300 | Flat spring steel, rolled into a hoop, its ends hooked into each other | At 105°, over the middle of a brick: two hooks 16 long, necks 2.1 and heads 3.5 thick, a slit of 0.4 between them, a gap of 2 at the end of each |
| 631 | Belt wire | 1 | Ochre | r 310.3 to 313.3, w −40 to −37 | 1200 | Round spring wire of 3, drawn with eight sides, bent to a ring | At 90° its ends stand 12 apart, so that it can close into its groove |
| 645 | Joint ring | 1 | Copper | r 198.5 to 205.5, w 120 to 126 | 1500 | A turned crush ring of soft copper | Round its outside a groove 2 wide and 2 deep, w 122 to 124: there it gives when the clamp pulls the bell home |

## How

- **Every face of all four is a seat or a joint:** no pocket, groove, mark or draft of your own, nothing proud. The parts are right as the design cuts them; your work is their edges.
- **`r.bare = False`** straight after `r = Run('engine_simple')`: the check for form can't judge a ring 6 thick. Then neither `r.as_drawn` nor `r.relieve` is needed.
- **Don't call `r.body` and `r.holes` here:** `r['622']` comes with its joint cut. Break its edges where it stands: `soften(o.data, w)` from `models/chest/src/made.py` (`from made import soften`, after `leg_engine`; w in metres) breaks every outward edge over 30° by w, those of the joint too.

| LG- | Edges | Comes to |
| --- | --- | --- |
| 622 | 0.5 | 1,010 triangles |
| 626 | 0.4 | 1,208 |
| 631 | none: it is round already. Its two ends stay cut square | 1,046 |
| 645 | 0.5: a turned ring's lead-in | 1,456 |

- `models/leg-engine/src/probe.py`, `plain_ring` and the line `'engine_simple'` in `SHAPED`, does just this and passes.
- **Paint:** none.
- End with `r.finish(small=True)`.

## Done

The script compiles, shapes the four parts and ends in `r.finish(small=True)`. Report in at most 4 lines.
