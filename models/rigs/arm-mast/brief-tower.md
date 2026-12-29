# Brief: the arm mast's tower, its weight and its lifting chain

This brief is self-contained. Don't open AGENTS.md, skills, workshop state or other documents unless named here.

**You write one file,** `models/rigs/arm-mast/build_tower.py`, and by running it `models/rigs/arm-mast/output/mast_tower.glb`, `mast_weight.glb`, `leaf_link.glb`, plus pictures in `models/rigs/arm-mast/work/tower/`. Change nothing else. Don't commit.

**Look at once each:** `models/rigs/arm-mast/look.jpg` (the target: this tower, at this level of finish or better), `design/game/rig-redesign/mast-machine.jpg` (its proportions, drawn as plain blocks), `models/rigs/chest-lift/output/contact-sheet.jpg` (a finished machine of the same workshop).

## The machine
An 8.9 m mast in a robot workshop. A yellow carriage climbs its two rails and holds a robot's arm by the shoulder ball; two flat lifting chains run from the carriage over two wheels on the crown down to a counterweight that travels between the uprights. The player works within a metre of its feet and rides past its crown on a crane. This run makes everything that stands still, the two chain wheels, the weight and one chain link. **It must read as heavy fabricated steel, not as boxes.** Two earlier machines were turned down as "scripted block models".

## Coordinates
Metres, **(x, f, h)**: x right, f forward (the arm hangs in front), h up from the floor. `±` means mirrored in x. The kit writes `(x, y up, z)`, so give the kit's points through the frame in the snippet: inside it you write (x, f, h) and axis names `'x'`, `'y'` = f, `'z'` = h. Node positions go through `at()`.

```python
import sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.dont_write_bytecode = True
s = spec_from_file_location("rig_kit", HERE.parents[1]/"rig-kit/build.py"); kit = module_from_spec(s); s.loader.exec_module(kit)
kit.OUT = HERE/"output"; MAST = kit.rot((1, 0, 0), -90); at = lambda x, f, h: (x, h, -f)
def tower():
    p = kit.Part()
    with p.frame(MAST):
        p.span("slate", (.34, -1.80, .06), (.70, -1.40, 8.50), .02)   # (x, f, h) both corners, bevel
    top = kit.obj("Tower", p, at=(0, 0, 0))
    # each wheel: a new Part drawn round its own axis, then kit.obj("Sheave_L", q, at=at(-.12, -1.52, 8.66), parent=top)
MODELS = {"mast_tower": tower}
names = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else list(MODELS)
for n in names: kit.reset(); MODELS[n](); kit.export(n)
```

Calls on a Part: `span(mat, lo, hi, bevel)`, `box(mat, centre, size, bevel)`; `prism(mat, outline, axis, lo, hi, bevel)` with the outline as (h, f) for `'x'`, (x, h) for `'y'`, (x, f) for `'z'`; `rod(mat, a, b, r, n)`; `lathe(mat, base, axis, [(t, r), …], n)`, r never 0; `ring_solid(mat, base, axis, [(t, r), …], inner_r, n)`; `torus(mat, centre, axis, R, r, nu, nv)`; `sweep(mat, path, r, n)` with `kit.fillet(points, radius, 4)`; `bolt(base, axis, r, h)`, a hexagon head standing on `base`; `hexa(mat, base, axis, r, h)`. Read `models/rig-kit/build.py` lines 126–300 only if a call is unclear. Write small helpers of your own (bolted end plate, gusset, anchor with washer) and use them everywhere.

## 1. `mast_tower`: node `Tower` at the origin, children `Sheave_L`, `Sheave_R`; 9,000 to 16,000 triangles

| Room | x | f | h |
| --- | --- | --- | --- |
| Floor plate | −1.66…1.95 | −1.80…1.20 | 0….02 |
| Its tail | ±1.02 | −2.55…−1.80 | 0….02 |
| Uprights | ±.34….72 | −1.82…−1.40 | .02…8.50 |
| Feet, gussets, anchors | ±.28….98 | −2.06…−1.30 | .02….85 |
| Rails, notch strips | ±.37….58 | −1.40…−1.34 | .06…8.50 |
| Cross beams, five | ±.72 | −1.95…−1.79 | .40…7.50 |
| Rakers with feet | ±.34….72 | −2.55…−1.78 | .02…3.00 |
| Crown, bearings, wheels | ±.80 | −1.98…−1.30 | 8.42…8.86 |
| Oil tank, pump | ±.41 | −2.54…−2.00 | .02…1.02 |

- **Floor plate** (`deep_slate`): four or more plates with 4 mm joints and 3 mm edges, countersunk screws as flush `steel` discs 1 mm proud. It is walked on: nothing stands above .024 except at the feet listed here.
- **Uprights** (`slate`): box columns .36 × .40 with their four corners cut 20 mm, built from two lengths with a bolted splice band near h 5.25 and a hand-sized bolted cover plate low down, both 15 mm proud on the outer and rear faces only; the front and inner faces stay flat at f −1.40 and |x| .34. Closed top under the crown. Feet .70 × .76 × .04 (x ±.28….98) on 20 mm of grout, stood on the floor plate, six anchors (none inside x ±.34: the weight comes down there) with washers and nuts, two tapered gussets 40 mm thick outside each upright at f −1.70 and −1.50, outer edge a straight line from (|x| .95, h .10) up to (.70, .80).
- **Rails:** `steel` T-section, h .45…8.36: foot x ±.495….545, f −1.40…−1.374; head x ±.47….57, f −1.374…−1.34, front face exactly at f −1.34. In lengths with fine joints, screws sunk along the face, a `rubber` buffer on a bracket below each, its top at h .33. The carriage's shoes reach behind the head.
- **Notch strips:** `ochre`, x ±.38….43, f −1.40…−1.37, h .45…8.36, with a notch .040 high and .015 deep in the front face every .25: middles at h .67, .92, … 8.17. Really cut, seen from the front; long edges bevelled 1.5 mm.
- **Cross beams,** middles at h .55, 3.15, 4.55, 5.95, 7.35 (the rakers meet the uprights between the first two): flanged beams .26 deep behind the uprights, with stiffeners, end plates and eight bolts into each upright. Make the mesh once and use it for five nodes `Beam_1`…`Beam_5` sharing the data (`bpy.data.objects.new(name, mesh)` through `kit.obj`'s result).
- **Rakers:** .20 × .18 box struts from (±.52, −1.84, 2.85) down to (±.52, −2.36, .10), a bolted shoe on the upright, a foot .36 × .38 with four anchors, a gusset at each end.
- **Crown:** a fabricated cap .18 deep (h 8.50…8.68) on both uprights, bolted down through flanges, with two slots x ±(.07….22), f −1.76…−1.30 for the chains and a web x ±.06 between them, joined to the crown behind f −1.76. Four bearing blocks, two of them on the web, beside the wheels carry their axles at (f −1.52, h 8.66). On the right a closed `slate` drive case, x .24….46, joins the wheels' shaft to the upright.
- **Wheels** `Sheave_L`, `Sheave_R`: axis along x through (∓.12, −1.52, 8.66), `steel`, flanges to radius .20, .064 between them; the chain lies in the groove at radius .184, .08 wide in all, spoked or with lightening holes, hub and keyed shaft. One mesh, two nodes.
- **Oil tank and pump** between the rakers: `slate` tank with welded-lid flange, sight glass, filler, drain, on a skid; electric motor with fins and cowl along x on top, pump, filter, gauge, two capped ports on the front side, a cable gland at the foot. The two legs of the skid keep inside x ±.32.
- **Leave bare:** both uprights' outer faces at h .95…1.55 and the right one's at h 1.88…2.70 (brackets come there).

## 2. `mast_weight`: node `Weight`; 1,000 to 2,500 triangles
Origin: its middle. It hangs between the uprights and slides past them. Room x ±.338, f −.158….145 (own origin at f −1.59), h −.76….78. Body x ±.26, f ±.13, h ±.75: a `slate` frame with eight cast `deep_slate` slabs stacked in it, finger gaps between them, two through rods with nuts. Four shoes with `bronze` faces reach x ±.336 at h ±.62. In two notches of the top rear edge, .07 wide and .06 deep, forks with pins carry the chains at (∓.12, −.13), the `steel` pin, radius .008….016, along x at h .748. Below own h −.69 nothing is wider than x ±.27: there it comes down between the feet.

## 3. `leaf_link`: node `Link`; 120 to 260 triangles
Origin: its middle. One pitch of a flat lifting chain, `steel`: length .10 along h, .06 wide along x, .018 thick along f, plates side by side in a leaf pattern and one pin with visible heads. Stacked every .10 it must read as one unbroken chain, with no gap or overlap of the plates' ends beyond 1 mm. Its thickness stays within f ±.010.

## Rules for every model
- Every point inside the listed room (1.5 mm allowed), and every line of the room gets something in it.
- **Keep empty:** x ±.336, f −1.75…−1.445, h .10…8.39 and x ±.275, same f, h .04….10 (the weight's way); x ±1.02, f −1.33…1.20, h .10…8.40 and f −1.29…1.20, h .03….10 (the carriage and the arm); the chains' ways x ±(.085….155), f −1.335…−1.305 and −1.735…−1.705, h .1…8.42 (they go on up through the crown's slot); the shoes' ways x ±(.440….493) and ±(.547….62), f −1.399…−1.376, h .34…8.36.
- **Materials by name:** `yellow` moves; `slate` structure; `deep_slate` plates, blocks; `steel` rails, rods, bolts, rubbed faces; `ochre` strips; `graphite`, `rubber`, `bronze`, `lamp` (lenses only). No textures: the game adds paint grain.
- Beams end in bolted plates; plates over 25 mm get bevels of 2–4 mm, cast blocks 8–12 mm. Cylinders have 24–32 sides when wider than .1, 12–16 below, 8 for screws. No bolts under M12. **No square outer edges:** any edge 60 mm or longer between two faces both wider than 25 mm needs its bevel; the checker counts the square ones.
- Each solid is closed, faces outward, and touches or enters another solid of its node. Faces of different colour never lie in the same plane: keep them 1 mm apart.
- No lettering. Leave out what nobody can see (undersides, insides).
- GLB sizes: tower under 700 KB, weight under 110 KB, link under 14 KB.

## Check and pictures
`blender -b --factory-startup --python-exit-code 1 --python models/rigs/arm-mast/build_tower.py [-- model]`, then
`blender -b --factory-startup --python-exit-code 1 --python models/rigs/arm-mast/check.py -- mast_tower mast_weight leaf_link` must print `ALL PASS`, then
`blender -b --factory-startup --python models/rigs/arm-mast/render.py -- tower` writes `work/tower/sheet.jpg`. Run them; don't read or change them.

## Ways of working
Run Blender in the foreground with a long yield, build and check in one command, output through `| tail -30`. No whole files printed. At most two rounds of render, look and correct after the first `ALL PASS`: compare the sheet with `look.jpg` for weight, joints, bolts that sit where they hold something. Then stop. End with ten lines at most: triangles and KB per model, what of the lists you left out and why.
