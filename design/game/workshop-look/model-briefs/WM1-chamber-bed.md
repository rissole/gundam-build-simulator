# Run WM1-b: the low bed and its ring stools

This brief is self-contained: open no AGENTS.md skills, workshop state, README or other documents. Work from the repository root. Your script is `models/workshop/chamber_bed.py`; your outputs are `chamber_bed.glb`, `bed_stool.glb` and `chamber_bed.jpg` in `models/workshop/output/`. **Change no other file**, commit nothing, start no Godot. Another run may be building `ring_stand.py` beside you: leave it alone. About 40 steps, at most 2 rounds of render, compare, fix.

A low steel bed, 4.73 × 1.12 m and 0.30 high, on the floor of a dark blue hangar. Two aluminium rings, 1 m across and 75 kg each, wait on it for the crane, each on three stools; heavier engine parts join them later. Today it is a flat slab on plain webs. It must look like the bed plate of a real machine shop: a welded frame, a machined top, anchored to the floor. The player walks past it and looks down at it from 1 to 3 m, and the crane rider from above.

View once: `design/game/rig-redesign/concepts/t1-style.jpg`, approved by the user: thick plate, base plates, gussets, real bolts with washers, chamfered edges, chipped paint. Match that weight and finish. **Sizes only from here.**

## Frame and nodes

Metres, +Y up. Origin of every node: its model's own, unturned. Exactly these meshes, no parents, no empties:

| File | Node | Origin |
| --- | --- | --- |
| `chamber_bed.glb` | `Bed` | on the floor under the bed's middle. X along it |
| `chamber_bed.glb` | `Tie` | the same |
| `bed_stool.glb` | `Stool` | on the bed's top, under the middle of its pad. **+X points away from the ring's axis** |

Paints allowed: `slate` `deep_slate` `yellow` `steel` `bronze` `rubber` `graphite` `worn` (dull bare steel) `marking` (dull worn yellow) `stripe` (hazard black).

## Sizes

**`Bed`** fills x ±2.365, y 0 to 0.300, z ±0.560 exactly and nothing outside it.

- **Foot frame,** y 0 to 0.100: a perimeter of 100 mm channel or box section reaching x ±2.365 and z ±0.560, with a plate over it at y 0.100 (its face from 0.090 to 0.100, whole along the middle: loose bolts roll onto it). Floor anchors in pockets or on lugs inside the outline.
- **Five cross beams** between y 0.100 and 0.260, middles at x **−2.265, −1.195, −0.015, 1.190, 2.265**, 80 mm wide, from z −0.520 to 0.520. Between them the player looks right through under the top. Gussets, bolts and end plates may stand between the beams within z ±0.555, but each of the four openings stays clear over at least half its length, seen from the side.
- **Top,** y 0.260 to 0.300: true and at y 0.300, nothing above it. Joints, slots and flush plugs may take up to 14 % of it, each at most 20 mm wide and 25 mm deep.
- **Stools' ground:** a stool's foot, 0.150 × 0.110, stands with its middle 0.450 from each ring's axis, at 45°, 165° and 285°, counted from +X towards −Z: (x + 0.450 cos a, 0.300, −0.450 sin a). The axes are at x **−1.785** and **−0.605**, z 0. Six of nine points spread over each foot must lie on the true top.

**`Tie`** is the floor beam that joins the bed to the next stand: x 0.735 to 0.915, y 0 to 0.100, from z 0.560 to 1.850, cut square there. It may run 20 mm into the bed.

**`Stool`** carries the ring's flat underside at y **0.140** over the bed.

- Foot: x ±0.075, z ±0.055, up to y 0.022 with its bolts.
- Body above the foot: x ±0.062, z ±0.040, up to y 0.140.
- Pad's face: true at y 0.140 over at least x ±0.020, z ±0.024.
- **Stop:** a tongue inside the ring's bore that keeps the ring from sliding: x −0.074 to −0.060, 34 to 60 mm wide (z within ±0.030), top between y 0.149 and 0.154. The ring's wall is at x −0.044 to −0.054, so nothing else may rise over y 0.140.

## Form

- **Foot frame:** real section, not a slab: a channel with flanges showing, a toe recess, or a rounded box beam with a weld line. Corner blocks, and along each long side four or five anchor lugs: a small plate, washer, nut and stud end, in cut-outs of the frame. `deep_slate`.
- **Cross beams:** I-sections or twin webs with top and bottom flanges, a bolted end plate at each side and triangular gussets on both faces near the ends, so that the side view has depth. `slate`.
- **Top:** three machined plates with two fine joints over the beams at x −1.195 and 1.190, bolted through to every beam (rows of flush socket plugs). Three or four T-slots along the whole length, their walls `worn` steel. A chamfer all round. The outer edge is an apron or channel, not a bare slab side: a lip, a shadow groove, bolt heads along it (sunk, or in the groove: nothing stands past z ±0.560).
- **Paint and wear:** `slate` top and beams, `deep_slate` frame. Bare metal (`worn`) in broken lengths along the top's front and back chamfers, longer near the two rings and at the corners, and a worn ring or patches where parts are dragged may be shown by a few flush inlaid facets only if they stay clean. Short hazard marks (`marking` and `stripe` bars, flush) on the two end faces' corners. No lettering, no lamps.
- **Tie:** a flanged channel or box beam with a bolted splice plate at the bed's end, a foot plate with two anchors at the middle and an end plate at the far end.
- **Stool:** a bolted foot with four hex bolts on washers (sink them within y 0.022), a tapered `yellow` cast body with ribs or waisted sides, a `steel` cup and a thick `rubber` pad in it with chamfered edges, and the `steel` tongue bolted to the body's inner face with a lead-in chamfer at its top. It must read as made to hold a ring, not as a block.
- Chamfers 2 to 5 mm on all plate edges. Bolts are hex heads with 6 sides on washers with 10. Parts seat on each other by overlapping about 1 mm; every solid closed; nothing floats.

**At most 5,000 triangles for `Bed`, 600 for `Tie` and 500 for `Stool`** (six stools stand on it, more later). Extrude long profiles rather than cutting many pieces.

## Tools

Begin like this, then build with `Part`:

```python
import importlib.util, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("rig_kit", HERE.parent/"rig-kit"/"build.py")
kit = importlib.util.module_from_spec(spec); spec.loader.exec_module(kit)
Part, obj, V, rot, move = kit.Part, kit.obj, kit.V, kit.rot, kit.move
kit.OUT = HERE/"output"
kit.PALETTE["slate"] = ("5d6a78",) + kit.PALETTE["slate"][1:]
kit.PALETTE.update(worn=("6f777d", .8, .45, 0), marking=("9c701d", .05, .5, 0), stripe=("222526", .05, .5, 0))
```

`Part` methods, all in the frame above: `span(paint, low, high, bevel=0)` box between corners; `prism(paint, outline, axis, lo, hi, bevel=0)` extrudes an outline, axis `'x'` takes (z, y), `'y'` takes (x, z), `'z'` takes (x, y); `lathe(paint, base, axis, [(along, radius), …], n)`; `ring_solid(paint, base, axis, [(along, radius), …], inner_radius, n)` turned with a hole; `loft(rings, paint, smooth=False, closed=False, bevel=0)`; `rod(paint, a, b, r, n)`; `bolt(base, axis, r, h)` hex head; `hexa(paint, base, axis, r, h)`; `anchor(x, y, z)` washer, nut and stud end 22 mm high on a plate at height y; `with p.frame(move(x, y, z) @ rot((0, 1, 0), degrees)):`. A concave outline works in `prism`, flat caps and all. `obj(name, part)` makes the node. For each file: `kit.reset()`, build, `kit.bpy.context.view_layer.update()`, `kit.export("chamber_bed")` or `kit.export("bed_stool")`.

Run, in the foreground with a long yield, one chained command:

```sh
blender -b --factory-startup --python-exit-code 1 --python models/workshop/chamber_bed.py > /tmp/chamber_bed.log 2>&1; tail -3 /tmp/chamber_bed.log
python3 models/workshop/chamber_check.py bed
blender -b --factory-startup --python-exit-code 1 --python models/workshop/chamber_sheet.py -- bed > /tmp/chamber_bed_sheet.log 2>&1; tail -2 /tmp/chamber_bed_sheet.log
```

The check prints PASS, or each fault with its place. Don't edit the check or the sheet. The sheet shows the bed with the real rings on their stools: from the player's eye, along it, a stool under its ring, a bare stool, the tie, and the corner from low down.

Don't poll, don't re-read your own script, trim every output, view the sheet once a round.

## Done when

The check says PASS, and on the sheet the bed reads as a machine-shop bed plate beside `t1-style.jpg`: no plain slab sides, depth under the top, stools that hold a ring. Then stop. Report in ten lines: triangles for each node, what the check said, anything you couldn't do.
