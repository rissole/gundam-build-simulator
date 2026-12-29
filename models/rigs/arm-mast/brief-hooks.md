# Brief: the arm mast's hooks, ram collar and draw screw

This brief is self-contained. Don't open AGENTS.md, skills, workshop state or other documents unless named here.

**You write one file,** `models/rigs/arm-mast/build_hooks.py`, and by running it three models in `models/rigs/arm-mast/output/` (`mast_hooks`, `ram_collar`, `draw_screw`), plus pictures in `models/rigs/arm-mast/work/hooks/`. Change nothing else. Don't commit.

**Look at once each:** `models/rigs/arm-mast/look.jpg` (the target for finish), `models/rigs/arm-mast/output/machine-sheet.jpg` (the finished mast they belong to).

**Rooms, nodes and limits are in `models/rigs/arm-mast/hooks_spec.json`.** Print it once and take those numbers from it; type only those that stand here.

## What they are
A robot's 1.8 t arm is built hanging on this mast. The player lifts three long steel tools off a rack on its right upright, uses them, and hangs them back: a **tie bar** Ø160 and 2.28 long that the robot's fist will hold, a **turning bar** Ø60, and a **draw screw** that pulls an axle home. Later he takes a 16 kg yellow **ram collar** off a rest on each upright and pushes it round a ram's bare rod: if the oil goes, that collar alone holds the arm up. **Shop-made, heavy, worn bright where steel touches steel. Every piece bolted, welded or pinned to the next; no plain boxes.** He stands 0.6 m away.

## Coordinates
Metres, **(x, f, h)**: x right, f forward, h up; the GLB's own axes are (x, h, −f). `mast_hooks` stands on the mast's own origin, on the floor under the robot's shoulder. `ram_collar` and `draw_screw` stand on origins of their own.

```python
import json, sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.dont_write_bytecode = True
s = spec_from_file_location("rig_kit", HERE.parents[1]/"rig-kit/build.py"); kit = module_from_spec(s); s.loader.exec_module(kit)
kit.OUT = HERE/"output"; MAST = kit.rot((1, 0, 0), -90); at = lambda x, f, h: (x, h, -f)
SPEC = json.loads((HERE/"hooks_spec.json").read_text())
def collar():
    p = kit.Part()
    with p.frame(MAST): p.span("yellow", (0, 0, 0), (.1, .1, .1), .002)        # inside the frame you write (x, f, h); axis names are 'x', 'y' = f, 'z' = h
    top = kit.obj("Ram_Collar", p); kit.obj("Hand", at=at(.105, 0, .275), parent=top)
for name, make in (("ram_collar", collar),): kit.reset(); make(); kit.export(name)
```

Calls on a Part: `span(mat, lo, hi, bevel)`, `box(mat, centre, size, bevel)`; `prism(mat, outline, axis, lo, hi, bevel)` with the outline as (h, f) for `'x'`, (x, h) for `'y'`, (x, f) for `'z'`; `rod(mat, a, b, r, n)`; from here on `axis` is a vector: `lathe(mat, base, axis, [(t, r), …], n)`, r never 0; `ring_solid(mat, base, axis, [(t, r), …], inner_r, n)`, a round piece with a hole; `sweep(mat, path, r, n)` with `kit.fillet(points, radius, 4)`; `bolt(base, axis, r, h)`; `hexa(mat, base, axis, r, h)`. Read `models/rig-kit/build.py` lines 126–300 only if a call is unclear.

## 1. `mast_hooks`, one mesh node `Hooks` and five empties
Bolted to the outer faces of the mast's uprights, |x| 0.70. The held things stand upright in it. The player lifts each off its seat, then draws it out straight along +x.

| Holds | Axis (x, f) | Its foot at h | Lift | At the fork it is |
| --- | --- | --- | --- | --- |
| Tie bar, Ø160, to h 2.58 | (.97, −1.43) | .30 | .04 | Ø160 at h 1.48 |
| Turning bar, `output/capstan_bar.glb`, its own +x up | (1.12, −1.62) | .40 | .04 | Ø60 at h 1.04 |
| Draw screw, model 3, its own +x up | (.95, −1.72) | .33, its nose hangs to .274 | .07 | Ø60 at h 1.48 |

- **Two plates,** `slate`, x .700 to .725, f −1.78 to −1.42, h .97 to 1.17 and 1.44 to 1.61: chamfered corners, six bolts each. **Nothing at h 1.17 to 1.44:** a beam runs out there.
- **Shelf,** `slate`, 20 mm, top at h .28, under all three, with a turned-down edge or ribs below. Two flat hangers carry it from the lower plate, at f −1.55 and −1.785, cranked outward, welded with gussets at both ends. The mast's own foot ribs stand at f −1.50 and −1.70 and slope from (x .95, h .08) to (.70, .80): stay 8 mm clear of them. So the shelf is notched back to x .91 round the ribs, and at h .28 a cup reaches at most .091 from the tie bar's axis and .056 from the screw's.
- **Cups,** `steel` or `deep_slate`, lined with `graphite`: the tie bar's and the turning bar's have a rim 30 mm above their seats, 2 mm wider than what they hold; the turning bar's stands on a short turned and ribbed pedestal. The draw screw stands on a flat `graphite` ring at h .33 with a hole Ø40 through ring, seat and shelf for its nose; no rim.
- **Three open forks,** mouth to +x, flared at the lips, 2 mm wider than what they hold: folded `steel` cheeks with a `yellow` lining, each on its own arm from a plate. The turning bar's is on the lower plate, the other two on the upper one.
- **A rest for a ram collar on each side,** axis (±.85, −1.17): a welded arm |x| .725 to .755, f −1.50 to −1.14, h 1.56 to 1.61, with a foot out to |x| .88; on it a round shelf Ø120, top at h 1.63; on that a `steel` bar Ø66, 0.50 tall, bevelled top. The right arm is bolted to the upper plate. The left one has a plate of its own, x −.725 to −.700, f −1.78 to −1.42, h 1.50 to 1.61, four bolts. `Rest_Collar_L` is turned 180° about h: `m=kit.rot((0, 1, 0), 180)`.

## 2. `ram_collar`, one mesh node and `Hand`
Origin in the middle of its foot, h along it, +x towards the player, **mouth to −x**. It has been tried against the finished arm in every state: stay within 0.6 mm of these solids; only weld seams of up to 4 mm in the corners between ribs, tube and head may stand out.

- **Tube** h 0 to .556: outer radius .046, bore .036, but .0345 over the lowest 24 mm. **Mouth** 69 wide, f ±.0345, through tube and head from the axis to −x, all the way up. No bridges across it: nothing but the spring tips stands in it.
- **Head** h .540 to .556, radius .128, bored and slotted like the tube. Its top is bare `steel`: a facing plate 4 mm thick of the 16, set in, so that no two colours share a plane.
- **Eight ribs** under the head, from h .480 to .540: six radial ones 12 thick, from the tube out to radius .118, at ±22.5°, ±67.5°, ±112.5° from +x; two straight ones beside the mouth, along −x from the tube to x −.118, f ±.036 to ±.050. Taper their lower outer corners; weld seams where they meet tube and head.
- **Grip:** `graphite`, ribbed, Ø26, at x .105, h .20 to .35, on two Ø20 `steel` stubs at h .205 and .345, each with a collar of radius .018 at the tube, out to x .060.
- **Two pairs of spring leaves,** `steel`, 1.5 thick, at h .12 and .44: each is riveted outside the tube with two rivets, lies along it and turns in through a slot in the wall; its tip stands at |f| .0265 to .040, x −.0225 to −.021, 20 high. Leaves and rivets keep within radius .050.

## 3. `draw_screw`, nodes `Draw_Screw`, `Nut_Plate`, `Mount_Wheel`
Lies along +x. Origin in the middle of its shoulder, wheel end at x 1.29.

- **Screw,** `steel`, Ø60: a plain journal from x 0 to .15 with a bevelled shoulder, then a **left-hand thread with four starts, .2525 of way per turn,** to x 1.24, then a turned neck with a flat for the wheel, a washer and a hexagon nut. Thread: a core of radius .026 with four raised, flat-topped ribs out to .030.
- **Nose,** x −.056 to 0, radius .0125, at least 18 sides, 3 mm bevel. **Two lugs** on it, along ±h, 7 wide in f, x −.039 to −.027, out to radius .0175. They lock like a key in the rod that they pull: keep 0.2 mm.
- **`Nut_Plate`** (own origin in its pushing face): a disc x 0 to .020, radius .085, hole radius .0305, `yellow` with a bare `steel` pushing face; behind it a `bronze` flanged nut, radius .050 at most, to x .050, held by six screws. It slides along x, 1.01 towards the shoulder, while the screw turns.
- **`Mount_Wheel`:** an empty, `m=kit.rot((0, 1, 0), 90)`. The game puts the `Wheel` node of the kit's `hand_wheel` there. Don't model the wheel.

## Rules
- **Materials by name:** `yellow`, `slate`, `deep_slate`, `steel`, `graphite`, `bronze`. No others, no textures, no lettering.
- Triangles and KB: in the JSON. Round pieces 12 to 24 sides, the collar's tube 32. Any edge 60 mm or longer between two faces both wider than 25 mm needs a bevel of 2 to 4 mm.
- Each solid is closed, faces outward, and touches or enters another solid of its node. Faces of different colour never lie in one plane: keep them 1 mm apart.

## Check and pictures
`blender -b --factory-startup --python-exit-code 1 --python models/rigs/arm-mast/build_hooks.py`, then
`blender -b --factory-startup --python-exit-code 1 --python models/rigs/arm-mast/check_hooks.py` must print `ALL PASS`: it measures every model, stands the three tools in the rack and lifts them out past the mast, takes the collars off their rests and pushes one round the rod. Run it; don't read or change it.

Then render one sheet, `work/hooks/sheet.jpg`, 1800 × 1200, plain grey floor below everything in the picture, one sun and a soft sky, `output/mast_tower.glb` and `mast_hoist.glb` at the origin: 1 the full rack from the player's eye, (2.3, −1.2, 1.6), tools and both collars in place, the kit's wheel on the draw screw, a plain rod for the tie bar; 2 the rack empty, from (1.9, −.5, 1.3); 3 cups and shelf close; 4 the collar from its mouth side, whole; 5 its head, ribs and spring tips close; 6 the draw screw, with nose and lugs large.

## Ways of working
Run Blender in the foreground with a long yield, build and check in one command, output through `| tail -30`. No whole files printed but the JSON. At most four rounds of render, look and correct after the first `ALL PASS`: every view must show its subject, and weight, seams and bolts should match `look.jpg`. Then stop. End with ten lines at most: triangles and KB per model, what you left out and why.
