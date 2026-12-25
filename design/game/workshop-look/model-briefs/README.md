# Workshop model runs: what every one shares

(For the shelving and holders, S1 and S2. The crane teleporter, [C1](C1-teleporter.md), has everything in its own brief.)

Read this and your own brief, nothing else: no AGENTS.md skills, no workshop state, no other document unless one of the two names it. Work from the repository root. One run is about 40 steps and at most 2 rounds of render, compare, fix.

You shape the furniture and equipment of a hangar where a player builds a giant robot from single nuts and bolts. The sizes are settled and a rough block-out already meets every limit. Your work is what the block-out lacks: **folded, punched, bolted steel that looks made, not drawn.**

## The look

Look once at `design/game/workshop-look/paintings/lettering.jpg` (approved by the user: its drawer, card plate, bar pull, posts with feet and signs are the target), `design/game/workshop-look/paintings/drawers.jpg`, `design/game/rig-redesign/concepts/t1-style.jpg` (paint, joints, bolts) and `models/parts-trolley/output/sheet.jpg`. Take shapes and finish from the paintings, sizes only from the tool. The trolley stands in the same hall and was accepted: its folded decks, slotted posts and small foot plates are the standard, and your work stands beside it on the sheet.

## The tool

`models/workshop/workshop.py` holds every size, checks each model and draws the sheet. `models/workshop/rough.py` builds the block-out of every model: start from its functions, copy what you like. Read both once, `rough.py` whole, of `workshop.py` only the part above "the check".

```python
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))
from workshop import *                  # Part, V, move, rot, MODELS and the sizes by name
def upright():
    p = Part()                          # the rig kit's builder, models/rig-kit/build.py `class Part`: every call adds one closed solid, in a named paint
    p.span("slate", low, high, bevel)   # box between two corners.  p.prism(paint, outline, axis, lo, hi): an outline pushed along an axis
    p.loft([ring, ring, ...], paint)    # rings of points joined, ends closed.  p.lathe, p.rod, p.bolt, p.anchor, p.sweep, p.torus
    return p
sys.exit(not finish("S1", {"upright": upright, ...}))    # exports, checks, draws; prints PASS, or each fault with its place
```

- Write **one script**, named in your brief, that builds every model of the run from nothing and ends with that line. Run it with `blender -b --factory-startup --python-exit-code 1 --python models/workshop/SCRIPT.py 2>&1 | grep -E "^ok|^NO|^ |PASS|FAIL|Error|line|sheet" | tail -40`. It takes about two minutes. **While shaping, add `-- only front_c deck_80`:** it checks just those and draws them large, from in front above and behind below, in `models/workshop/work/only.jpg`.
- It writes `models/workshop/output/NAME.glb` and the sheet `models/workshop/output/RUN.jpg`. Don't write or change anything else: not `workshop.py`, not `rough.py`, nothing in `models/rig-kit/`.
- Metres, +Y up. The player stands on the +Z side. The origin is where the block-out has it. Each model is one mesh; `finish` names it and adds the places for the cards.

## Exact and free

The check knows, for each model: its outer size (1 mm), the room it must stay inside, spaces that must stay empty, faces that must be true, triangles, paints, no gaps or loose pieces, all faces outward. So:

- **Hooks reach into neighbours** only through the boxes called `joint` in `MODELS`: the neighbour keeps a slot free there. A hook, a claw or a lip that reaches anywhere else is refused, so draw it inside those boxes.
- **Neighbours touch it.** Bays repeat side by side and cabinets slide between posts. Whatever the check allows inside a model's room is safe; nothing outside is.
- **Everything else is yours:** folds, steps, returns, ribs, slots, beads, screws, how it is put together.
- **Solids may overlap** within one model and must touch it somewhere. Two faces of different paint must never lie in the same plane where both can be seen: they flicker. Leave 0.5 mm at least.
- If you believe a limit is wrong, keep it, finish, and say so with its line.

## Form

- **Every piece answers "how was it made?"** Folded sheet: one thickness, a rounded fold (one or two facets), a returned edge where a hand or an eye meets it. Never a raw sheet edge or a plain box. Plate: 6 to 20 thick, broken edges, bolted. Section: tube or channel, cut square.
- **Every joint is shown once:** a tab in a slot, two screws, a weld bead, a bolt with a head that stands proud.
- **From 4 m** a row must read as calm, straight lines. **From 1 m** each model needs two or three real features. **From 0.4 m** folds and heads must have thickness.
- Depth counts: a groove under 2 mm can't be seen from 1 m. Spend triangles on outline and depth, not on small rounding.
- Hexagon heads have 6 sides, small round things 8 to 12, large ones 16 to 24. Mark only truly round faces smooth; folds and facets stay flat.
- Quiet, not busy: no vents, badges, arrows, rivet rows or panel lines without a job. No text, no logos. No rust, dirt or scratches: the paint does wear by itself.

## Paint

By name: `slate` (all structure), `deep_slate` (foot plates, plinths, what lies in shadow), `steel` (screws, pins, small fittings), `graphite` (what a hand grips), `rubber` (what a part rests on), `deck` (grout pads). **No yellow or ochre here:** yellow means that something moves or warns, and it is the colour that tells the player what to take. The check refuses other paints.

## Triangles

The table gives the most for one. Use 60 to 95% where the block-out uses less, and only for something seen. Most of these stand in the hall a hundred times over.

## Working rules

- Blender in the foreground: start exec with `// @exec: {"yield_time_ms": 600000}`. One Blender at a time, never a window. Never poll. Trim every output. Don't re-read your own script or the tool.
- Start with the model marked *first* and settle the look on it, then the rest. After each full run view the sheet once; fix; at most 2 rounds. PASS doesn't say that it looks good: a bare slab passes too, and the sheet is judged by eye beside the paintings before anything is accepted. Ask of each model: is any side of it still the block-out?
- Keep `models/workshop/work/RUN/CHECKPOINT.md`, at most 15 lines, rewritten each round. At 180k context write it and finish the round.
- Don't commit. End with at most 10 lines: files, the PASS line, triangles, what you changed against the block-out, anything in the sizes that looks wrong.
