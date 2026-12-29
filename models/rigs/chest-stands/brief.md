# Brief: two sinking stands for a long steel beam, and a test stud

This brief is self-contained. Don't open AGENTS.md, skills, workshop state or other documents unless named here.

**You write one file:** `models/rigs/chest-stands/build.py`, which makes two models: `chest_stands` and `test_stud`. Change nothing else. Test with

    python3 models/rigs/chest-stands/dry_run.py [model]

It takes a second, needs no Blender and measures your shapes against `spec.json` (all its numbers are below). When it prints `ALL PASS`, build and check for real, in the foreground, one command:

    blender -b --factory-startup --python-exit-code 1 -P models/rigs/chest-stands/build.py > /tmp/cs.txt 2>&1; tail -3 /tmp/cs.txt; blender -b --factory-startup --python-exit-code 1 -P models/rigs/chest-stands/check.py > /tmp/cc.txt 2>&1; grep -E "PASS|FAIL|NO |wrote|Error" /tmp/cc.txt

That writes the two GLBs and `models/rigs/chest-stands/output/contact-sheet.jpg`. Blender waits for a shared slot, so a pause before it starts is normal.

**Look once at** `models/rigs/chest-lift/output/contact-sheet.jpg`: the machine these stands are bolted to. Same maker, same paint, same bolts; match its level of detail or better it.

## What they are
A robot's 1.3-tonne shoulder beam, 3.4 m long, is built lying across two waist-high stands behind a lift, then a crane takes it. **Each stand rises out of the floor on two hydraulic rams,** as the lift's own frame does, and sinks again until its pad lies flush: then people walk over it. Oil comes from the lift, under a flush cover; one foot pedal works both. The player kneels right beside the raised stands and looks down into their shafts, so the shaft is a real one: lined, closed at the bottom, lit steel in it. The rams must look able to lift two tonnes. Down, a pad must read as part of the lift: its yellow, its rubber, a clear edge all round. The user has turned down equipment that looks like "scripted block models": **it must read as welded plate, turned steel and bolts, not as boxes.**

Metres. **x right, y up, z away from the lift.** `±` means mirrored. Every point is measured from the model's own origin.

## Rules for both
- **Room:** every point stays inside the listed room (1.5 mm allowed), and every line of the room gets something in it. **Fit** is held to 1 mm.
- **Materials, by name:** `yellow` what moves or is held, and the curbs; `slate` liner, cheeks; `deep_slate` plates in the floor; `deck` cover; `rubber` pads, wipers; `steel` rams, screws, pins, rubbed faces; `graphite` as listed. No textures: the game adds paint grain and chips.
- **Plate** shows its thickness at every edge. Bevels of 2–3 mm on the saddle's flanges, webs and end plates, the tray, the cover's plates and the curb's yellow band; none on stiffeners, liner, guide plate, steel lip and strips. Flush screws are a `rod` with 6 sides, as on the lift.
- **Welds** are beads you can see: `sweep` in the colour of the plates, radius 4 mm, 6 sides, along the joints listed.
- **No plain boxes:** any box wider than 60 mm two ways and thicker than 21 mm needs a bevel.
- Each solid is closed and touches or enters another solid of its node. Solids may run into each other. Faces of different colour must not lie in the same plane: keep them 1 mm apart, unless told otherwise.
- No lettering, no hazard stripes, no lamp. What nobody can see stays plain.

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
| `prism(mat, outline, axis, lo, hi, bevel)` | outline pushed along an axis; it is given as (z, y) for `'x'`, (x, z) for `'y'`, (x, y) for `'z'`. Ribs, cheeks |
| `loft(rings, mat, smooth, closed, bevel)` | skin over rings of equally many points |
| `rod(mat, a, b, r, n)` | cylinder from a to b |
| `lathe(mat, base, axis, [(t, r), …], n)` | turned solid: radius r at distance t. Never r = 0 |
| `ring_solid(mat, base, axis, [(t, r), …], inner_r, n)` | turned solid with a through hole |
| `sweep(mat, path, r, n)` with `kit.fillet(points, radius, 4)` as path | weld bead, bent rod |
| `bolt(base, axis, r, h)`, `hexa(mat, base, axis, r, h)` | hexagon head standing on `base` |
| `with p.frame(move(x, y, z) @ rot((0, 1, 0), 90)):` | everything inside is moved and turned |

`rod`, `lathe` and `ring_solid` shade smooth over every edge of the profile. Where an edge must look sharp, as on the stud's head and collar, add a ring .3 mm either side of it. t may run back: a pot, a groove.

Call nothing of `bpy` or `bmesh`: the dry run stops there. Write small helpers (ram, gland, girder, flush screw, weld bead) and use them at both stands.

## 1. `chest_stands`, at most 15,000 triangles
Origin: on the floor, in the middle between the stands. **Drawn up.** The stands' middles are at x ±.787; **below, x counts from a stand's middle,** unless it says "from the origin". The rams stand at z ±.24.

| Node | At, from the origin | |
| --- | --- | --- |
| `Ground` | (0, 0, 0) | all that is let into the floor |
| `Stand_L`, `Stand_R` | (∓.787, 0, 0) | rams and saddle, a mesh each. Without a parent: they sink .844 |
| `Pad_L`, `Pad_R` | (∓.787, .825, 0) | a mesh each, children of their stand |
| `Seat_L`, `Seat_R` | (∓.787, .85, 0) | empty, children of their stand |
| `Pedal` | (0, .020, −.925) | own mesh, no parent, turns about x |

| Room | x | y | z |
| --- | --- | --- | --- |
| Curb | ±.15 | −.02….004 | ±.40 |
| Liner, guide plate, pipe | ±.123 | −.30….−.015 | ±.373 |
| Glands, about each ram | ±.087 | −.281….−.230 | ±.087 |
| Rams | ±.0505 | −.33….68 | ±.0505 |
| Ram flanges, about each ram | ±.081 | .631….666 | ±.081 |
| Saddle | ±.0995 | .663….8425 | ±.3505 |
| Pad | ±.0865 | .8245….8505 | ±.3365 |
| Cover, from the origin: stem; bar | ±.10; ±.637 | −.03….005 | −3.43…−.10; ±.10 |
| Pedal and what holds it, from the origin | ±.12 | 0….049 | −.95…−.65 |

**Each stand**
- **Rams:** two bare `steel` tubes, radius .050, 32 sides, smooth, y −.32….67, nothing on them.
- **Ram flanges,** `yellow`, turned, 24 sides: radius .060 at y .632….650, .080 above that up to .665, edges broken 2 mm. Under the wide part, on radius .070, six bolts pointing down, r .008, h .009.
- **Saddle:** a `yellow` welded girder like the lift's own frame. Two flanges, |x| .098, z ±.348, y .664….684 and .806….826; between them two webs, |x| .058….070, z ±.34; so each long side is a row of open pockets. In them stiffeners 10 mm thick, outside the webs, at z 0, ±.095, ±.19, ±.29, from |x| .069 out to .094, their two outer corners cut 10 mm. End plates 12 mm thick, |x| .094, z .330….342, y .683….807, each with four bolts at |x| .070, y .705 and .785, r .011, h .008. A bead where each web meets the lower flange, on the outside, between the stiffeners.
- **Tray:** a `yellow` frame of flat bar standing on the top flange, y .825….842, |x| .088….098, |z| .338….348, corners mitred: the edge that shows round the pad when the stand is down.
- **Rubbed edges:** straps rub the top flange: a bare `steel` strip on each long edge, y .810….822, z ±.30, 1 mm proud.
- **`Pad_…`:** `rubber`, |x| .086, z ±.336, from its node up to .025: a slab with seven flat ribs across it, .090 wide, middles at z 0, ±.096, ±.192, ±.288, the grooves 6 mm wide and 5 deep, the ribs' edges bevelled 2–3 mm.

**In the floor, `Ground`, at each stand.** The opening is |x| .11, |z| .36.
- **Curb,** as round the lift's pit: a bare `steel` lip, |x| .109….120, |z| .359….370, y −.020….001, then a `yellow` band on out to |x| .15, |z| .40, y −.020….003. Corners mitred at 45°, outer edges bevelled 2 mm. Flush `steel` screws, radius .008, .8 mm proud, in the band at its corners and at z ±.13 on the long sides.
- **Liner:** four `slate` plates 12 mm thick behind the opening's faces, y −.30….−.016. On each long one two bare `steel` wear strips, .030 wide, 1.5 mm proud, middles at z ±.24, y −.275….−.03. Flush screws, radius .006, 1 mm proud, at y −.05 and −.25, z ±.08 and ±.32; at x 0 on the short ones. A bead of radius 3.5 mm up each corner, its centre on the corner's line.
- **Guide plate:** `deep_slate`, y −.299….−.28, |x| .115, |z| .365: the shaft's floor. A bead round its edge.
- **Glands,** one a ram, `ring_solid` with inner radius .0505, the wiper 32 sides, the rest 24: a `steel` flange, radius .086, y −.281….−.266; a `yellow` neck, .064, up to −.248; a `rubber` wiper, .068, up to −.232, its edges broken 2 mm. Six bolts on the flange on radius .0755, r .0075, h .006, the first on the x axis, so that none lies in the pipe's way.
- **Oil:** a `steel` pipe, radius .007, along z at x 0, y −.262, between the two glands' necks, z ±.178, passing over the flanges; in its middle a `graphite` block, .03 × .034 high × .03, y −.281….−.247, from which a pipe goes to the long wall on the origin's side; a hexagon nut, r .012, h .010, on each pipe just before the flange or the wall.

**In the floor, from the origin**
- **Cover:** a T that brings the oil, like the lift's flat hose cover. The stem runs from z −3.43, where it butts against the lift, to −.10; the bar from x −.637 to .637, z ±.10. Bevelled `deck` plates, |x| .088 (in the bar |z|), y −.026….004, with a joint 4 mm wide at z −2.88, −2.33, −1.78, −1.23, −.60, and at x ±.10. The stem's last plate runs on to z −.092, 4 mm short of the bar's middle plate; the bar's outer plates run 1 mm into the curbs, to x ±.638, without a joint; along both edges bare `steel` strips 12 mm wide, y −.030….003, the bar's ending at x ±.637, its near one only at |x| .10….637. On both sides of each joint, .036 from it, two flush screws, radius .009, 1 mm proud, at |x| .068; .107 from it a `deep_slate` slot, .062 across the cover, .016 along it, 1 mm proud (none on the bar's middle plate). Nothing under or beside the pedal's foot plate.
- **Pedal's holder,** `Ground`: a `deep_slate` foot plate, |x| .115, z −.948…−.652, y 0….010; two `slate` cheeks 8 mm thick at |x| .104….112, z −.945…−.655, from y .009 up to .034 at the near end (z −.945) and .048 at the far one, corners rounded; a `steel` pin through both, radius .005, at y .020, z −.925, its ends 1 mm proud; a `rubber` stop, radius .012, y .009….0205, at z −.70, on which the pressed pedal comes to rest.
- **`Pedal`,** all inside `with p.frame(rot((1, 0, 0), -5)):`, so that its far end is raised: a `yellow` plate, |x| .098, y −.003….003, z 0….255, its far edge folded down 8 mm, its near edge rolled round the pin, radius .009; across it five `rubber` bars, .160 × .010, 1.5 mm proud, at z .05, .09, .13, .17, .23. A foot presses the far end down by 4°.

- **Fit,** y at x, z: pads .85 at (0, 0), (.055, .30), (−.055, −.30); curb .003 at (±.135, 0); guide plate −.28 at (±.095, .10), on the side away from the origin. From the origin: cover .004 at (0, −2.6), (±.37, 0); pedal .0405 at (0, −.725).
- **Keep free:** between the rams, |x| .10, y .03….63, |z| .185; both sides of a raised stand, |x| .1005….18, y .01….90, |z| .42: straps hang there. **The way down:** nothing of `Ground` inside |x| .106, |z| .356 above y −.225, nor within .0502 of a ram's middle line above y −.275. Nothing of a stand outside |x| .101, |z| .351.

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
The checks refuse: a missing or misplaced node (1.5 mm); points outside the room, or a line of the room left empty; a Fit height out by more than 1.2 mm; a radius out by .5 mm; anything in a place kept free; too many triangles; unknown materials; open or inside-out solids; a solid touching nothing; a plain box; a pad, stand, pedal or the socket without a mesh; a wrong parent; anything in the stands' way down; anything over .05 high once they are down. Our eyes refuse: a saddle that is a solid block and not a girder; a shaft that looks like a black hole or an empty box; bolts that float; a pad that at rest is a dark patch without its yellow edge; a crossbar that doesn't say "pull here"; less than half the triangles used.

## Ways of working
Write the file, dry-run until `ALL PASS`, build, check, look at the sheet once. Then at most two rounds of your own to better the form, each ending in `ALL PASS` from `check.py`. Don't print whole files; read the kit only at lines 86–326 if a call is unclear. End with ten lines at most: triangles per model, the last line of `check.py`, what of the lists you left out and why.
