# Brief: two stands for a long steel beam, and a test stud

> **Not ready, don't launch.** Section 1 still describes fixed stands; they are to sink into the floor (`design/game/handoff/swarm/CS1-handoff.md`). Section 2, the stud, is final.

This brief is self-contained. Don't open AGENTS.md, skills, workshop state or other documents unless named here.

**You write one file:** `models/rigs/chest-stands/build.py`, which makes two models: `chest_stands` and `test_stud`. Change nothing else. Test with

    python3 models/rigs/chest-stands/dry_run.py [model]

It takes a second, needs no Blender and measures your shapes against `spec.json` (all its numbers are below). When it prints `ALL PASS`, build and check for real, in the foreground, one command:

    blender -b --factory-startup --python-exit-code 1 -P models/rigs/chest-stands/build.py > /tmp/cs.txt 2>&1; tail -3 /tmp/cs.txt; blender -b --factory-startup --python-exit-code 1 -P models/rigs/chest-stands/check.py > /tmp/cc.txt 2>&1; grep -E "PASS|FAIL|NO |wrote|Error" /tmp/cc.txt

That writes the two GLBs and `models/rigs/chest-stands/output/contact-sheet.jpg`. Blender waits for a shared slot, so a pause before it starts is normal.

**Look once at** `models/rigs/chest-lift/output/contact-sheet.jpg`: the machine these stands are bolted to. Same maker, same paint, same bolts; match its level of detail or better it.

## What they are
A robot's 1.3-tonne shoulder beam, 3.4 m long, is built lying across two waist-high stands behind a lift, then a crane takes it. The player works right beside them. They never move or fold. A low rail joins them, and two flat strips let the lift's own floor frame hold them. They must look able to carry two tonnes: thick bent plate, real feet, gussets, welds. The user has turned down equipment that looks like "scripted block models": **it must read as pressed and welded plate, not as boxes.**

Metres. **x right, y up, z away from the lift.** `±` means mirrored. Every point is measured from the model's own origin.

## Rules for both
- **Room:** every point stays inside the listed room (1.5 mm allowed), and every line of the room gets something in it. **Fit** is held to 1 mm.
- **Materials, by name:** `slate` structure; `deep_slate` foot plates; `deck` grout; `rubber` pads; `steel` bolts, pins, rubbed faces; `yellow` only the stud's grip, because yellow means "moves, or take hold here"; `graphite` as listed. No textures: the game adds paint grain and chips.
- **Bent plate** shows its bend: outside corners of radius 20–24 mm in four facets, the plate's thickness open to view at every edge. Cut edges get bevels of 2–3 mm.
- **Welds** are beads you can see: `sweep` in `slate`, radius 4 mm, 6 sides, along the joints listed.
- **No plain boxes:** any box wider than 60 mm two ways and thicker than 21 mm needs a bevel.
- Each solid is closed and touches or enters another solid of its node. Solids may run into each other. Faces of different colour must not lie in the same plane: keep them 1 mm apart, unless told otherwise.
- No lettering, no hazard stripes, no lamp. Undersides nobody can see stay plain.

## The kit
Start the file so, then one function a model:

```python
import sys
from importlib.util import module_from_spec, spec_from_file_location
from math import cos, pi, sin
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.dont_write_bytecode = True
s = spec_from_file_location("rig_kit", HERE.parents[1]/"rig-kit/build.py"); kit = module_from_spec(s); s.loader.exec_module(kit)
kit.OUT = HERE/"output"; Part, obj, move, rot = kit.Part, kit.obj, kit.move, kit.rot
# ... at the end:
for name, make in {"chest_stands": chest_stands, "test_stud": test_stud}.items(): kit.reset(); make(); kit.export(name)
```

`p = Part()` collects solids of one node, in that node's own coordinates. **Fill it first,** then `obj("Name", p, at=(x, y, z), parent=other)` makes the node and returns it; `at` counts from the parent. An empty node is `obj("Name", None, at=…, parent=…)`. On `p`:

| Call | Makes |
| --- | --- |
| `span(mat, lo, hi, bevel)`, `box(mat, centre, size, bevel)` | box |
| `prism(mat, outline, axis, lo, hi, bevel)` | outline pushed along an axis; it is given as (z, y) for `'x'`, (x, z) for `'y'`, (x, y) for `'z'`. Bent channels, gussets |
| `loft(rings, mat, smooth, closed, bevel)` | skin over rings of equally many points: a channel that leans or tapers. `bevel` breaks every edge, the bends' facets too: .0015 at most on bent channels |
| `rod(mat, a, b, r, n)` | cylinder from a to b |
| `lathe(mat, base, axis, [(t, r), …], n)` | turned solid: radius r at distance t. Never r = 0 |
| `ring_solid(mat, base, axis, [(t, r), …], inner_r, n)` | turned solid with a through hole |
| `sweep(mat, path, r, n)` with `kit.fillet(points, radius, 4)` as path | weld bead, bent rod |
| `bolt(base, axis, r, h)`, `hexa(mat, base, axis, r, h)` | hexagon head standing on `base` |
| `kit.base_plate(p, w, d, at=(x, z))` | foot plate, its top at y .04, on grout 0.01 wider all round, with 4 anchor bolts 0.04 in from its edges |
| `with p.frame(move(x, y, z) @ rot((0, 1, 0), 90)):` | everything inside is moved and turned |

Call nothing of `bpy` or `bmesh`: the dry run stops there. Write small helpers (U outline with bent corners, gusset, weld bead) and use them at both stands.

## 1. `chest_stands`, at most 8,000 triangles
Origin: on the floor, in the middle between the stands. The stands' middles are at x ±.787; **in the table and the list x counts from a stand's middle,** unless it says "from the origin".

| Node | At, from the origin |
| --- | --- |
| `Stands` | (0, 0, 0), all that isn't a pad |
| `Pad_L`, `Pad_R` | (∓.787, .825, 0), children of `Stands`, a mesh each |
| `Seat_L`, `Seat_R` | (∓.787, .85, 0), empty, children of `Stands` |

| Room | x | y | z |
| --- | --- | --- | --- |
| Foot: grout and plate; anchors | ±.18; ±.17 | 0….04; .04….085 | ±.38; ±.37 |
| Foot gussets | ±.17 | .04….30 | ±.37 |
| Legs, tie | ±.10 | .04….80 | ±.35 |
| Saddle | ±.10 | .70….826 | ±.35 |
| Pad | ±.10 | .824….85 | ±.35 |
| Floor strips | ±.07 | 0….035 | −3.50…−.36 |
| Low rail, one for both, from the origin | −.64….64 | 0….115 | ±.07 |

- **Foot:** `kit.base_plate(p, .34, .74, at=(±.787, 0))`.
- **Two legs** a stand, near and far: channels pressed from 12 mm plate, .19 wide in x, **the web on the inside, the flanges .085 deep with their toes outward,** so that whoever stands beside the beam looks into the channel. They lean in a little: the web's inner face from |z| .26 at y .04 to .215 at y .806, the toes from .345 to .30. Loft each from two U outlines.
- **Foot gussets:** on both flanges of each leg a triangle of 14 mm plate standing across, |z| .283….297 (the anchors' washers begin 9 mm further out), from |x| .093, inside the flange, out to .155 on the plate and up to y .29. Both tips cut square: 15 mm high at the plate, 12 mm wide at the top. Weld beads round the legs' feet and along the gussets' lower edges.
- **Tie:** a channel of 8 mm plate, toes down, y .25….32, |x| to .06, from web to web, |z| to .25, a bead at each end.
- **Saddle:** one 12 mm plate bent to an upside-down U, .196 wide outside, its top at y .816, sides down to .705, z ±.35; both ends closed by 10 mm plates set 6 mm in from the edge, y .71….81; two cross ribs 10 mm thick inside at z ±.08, down to y .71. On it a flat **top plate,** 10 mm, `slate`, |x| .099, z ±.35, y .815….825, which carries the pad over its full width. Four **knee gussets** of 12 mm plate, their middles at |x| .06, from the legs' webs up to the underside of the saddle's top: |z| .145….235, y .58….81, the free edge a slope. A bead where each flange meets the saddle's side, its centre at |x| .095, y .703.
- **Rubbed edges:** straps rub the saddle's long sides: a bare `steel` strip on each, 1 mm proud, y .77….80, z ±.30.
- **`Pad_…`:** `rubber`, |x| .098, z ±.348, from .001 below its node up to .025: a slab with seven flat ribs across it, middles at z 0, ±.10, ±.20, ±.30, the grooves between them 6 wide and 5 deep, ribs' edges bevelled 3 mm.
- **Low rail** (all from the origin): the player steps over it. A channel of 8 mm plate, toes down at y .046, top at y .114, |z| to .05, bent corners, |x| to .64; at each end welded to a clip plate on the foot plate, |x| .62….68, y .039….048, |z| to .10, with two bolts at |x| .65, |z| .075 (clips and bolts count as the foot's room). Under its middle a small foot: a plate y 0….010, |x| .05, |z| .07, and on it two upright 8 mm plates under the toes, |x| .05, y .009….050, |z| .035….043. Where boots land the paint is gone: a `steel` strip on top, |x| to .20, |z| to .02, up to y .115.
- **Two floor strips,** one per stand, to the lift's frame: flat `slate` bars 12 mm thick, bottom ±.07, top ±.058, so both long edges are ramps for wheels. The far end, z −3.50, lies on the lift's curb: a ramp 12 mm long too, corners cut 15 mm, two flush `steel` screws radius .009, .8 mm proud, at z −3.465, x ±.03. Two lengths with a joint 3 mm wide at z −1.55, a `deep_slate` bar under the gap (x ±.05, y .001….008, z −1.58….−1.52), two such screws at x ±.035 on each side of it, z −1.55 ± .03. The near end enters the grout; a `slate` cleat, |x| .05, y .010….034, z −.41….−.366, holds it to the foot plate's edge, with a bead down both its sides.
- **Fit:** pads' tops y .85 at (0, 0), (.055, .30), (−.055, −.30) in x, z; strips' tops y .012 at x 0, z −2.0 and −3.2.
- **Keep free:** the window between the legs, |x| .10, y .36….66, |z| .14; both sides of the upper stand, |x| .1005….18, y .42….90, all of z: lifting straps hang there.

## 2. `test_stud`, at most 3,200 triangles
A hand tool: the player pushes its mushroom head into a clamp, sees the jaws bite, and pulls it out again by the crossbar. It stands beside the clamp and in its socket head down, as drawn. **No thread anywhere.** It is seen from half a metre: 32 sides on the turned parts, 24 on the grip.

| Node | At | |
| --- | --- | --- |
| `Stud` | (0, 0, 0) | origin: middle of the head's lower face |
| `Socket` | (.12, 0, 0), **no parent** | origin: middle of its underside |

| Piece of `Stud` | y | Size |
| --- | --- | --- |
| Head, `steel` | 0….008 | radius .015; lower edge rounded 2 mm in three facets; upper face flat, its edge sharp: jaws hook under it |
| Shank, `steel` | .008….030 | radius .009, smooth, no fillet at the head |
| Collar, `steel` | .030….036 | radius .028, underside flat and level, edges broken by .3 mm at most |
| Stem, `steel` | .036….097 | radius .009, runs on into the grip |
| Grip, `yellow` | middle .110 | crossbar along z, .12 long, radius .013 in the middle and near both ends, waisted to .0115 between, ends rounded; on both sides (x) the end of a `steel` pin, radius .003, .3 mm proud |

- **Rubbed ring:** the clamp's jaws have left a dull ring on the head's upper face. Make the head with a groove in that face, radius .0105….0135, y .0065….008, and fill it with a `graphite` ring that ends level with it at y .008.
- **Keep free:** nothing outside radius .028 from y 0 to .090. Radii are measured every millimetre or so along the shank, and held to .5 mm.
- **`Socket`:** a plain turned pot, `slate`, radius .031, .034 high, its hole radius .019, its floor 3 mm thick, edges broken 1.5 mm outside; in it a bare `steel` sleeve, radius .016 inside and .0192 outside, its top at y .033, 1 mm under the rim. The stud's collar rests on the rim at y .034, its head 1 mm over the floor.
- **Fit:** y .123 at (0, 0) in x, z; y .036 at (.024, 0) and (0, .024); y .034 at (.144, 0) and (.12, .024); y .003 at (.12, 0).

## What is refused
The checks refuse: a missing or misplaced node (1.5 mm); points outside the room, or a line of the room left empty; a Fit height out by more than 1.2 mm; a radius out by .5 mm; anything in a place kept free; too many triangles; unknown materials; open or inside-out solids; a solid touching nothing; a plain box; a pad or the socket without a mesh. Our eyes refuse: legs or saddle that are solid blocks and not bent plate; gussets that hold nothing; bolts that float; both stands lost in one flat colour with no beads, edges or bare steel; a crossbar that doesn't say "pull here"; less than half the triangles used.

## Ways of working
Write the file, dry-run until `ALL PASS`, build, check, look at the sheet once. Then at most two rounds of your own to better the form, each ending in `ALL PASS` from `check.py`. Don't print whole files; read the kit only at lines 86–326 if a call is unclear. End with ten lines at most: triangles per model, the last line of `check.py`, what of the lists you left out and why.
