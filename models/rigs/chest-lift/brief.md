# Brief: the build lift for a robot's chest

This brief is self-contained. Don't open AGENTS.md, skills, workshop state or other documents unless named here.

**You write one file:** `models/rigs/chest-lift/build.py`, which makes seven models of one workshop machine. Change nothing else. You can't start Blender; test with

    python3 models/rigs/dry_run.py chest-lift [model]

It runs in a second, needs no Blender and measures your shapes against `models/rigs/chest-lift/spec.json` (all its numbers are below). Finish when it prints `ALL PASS`. We then run Blender, look at the pictures and may send you one list of corrections.

**Look at once each:** `models/rigs/chest-lift/start-sheet.jpg` (plain boxes: the room each model has and how the machine moves, not its look), `models/rigs/core/output/contact-sheet.jpg` (an accepted machine of the same workshop: reach at least this level, with more detail), `design/game/rig-redesign/concepts/hero-leg.jpg` (the mood).

## The machine
A 50-tonne hydraulic lift in the floor of a robot workshop. A yellow steel frame on four thick rods carries the robot's chest. At the top the frame is 1.00 above the floor and a steel floor plate closes the pit flush. Going down, the frame meets rubber rings on the plate and pushes it down with it, to 1.10 below the floor. The player walks on the plate and round the pit, stands within a metre of everything here, and works the lift with a two-button box on a cable. The user has turned down machines that look like "scripted block models": **it must read as heavy fabricated steel, not as boxes.**

Metres. **x right, y up, z towards the back of the hall.** `±` means mirrored: `x ±.72….88` is two places. All positions are from the model's own origin.

## Rules for every model
- **Room:** every point stays inside the listed room (1.5 mm allowed), and every line of the room gets something in it. **Fit** lines are held to 1 mm.
- **Materials, by name:** `yellow` moves; `slate` fixed structure; `deep_slate` base plates, valve blocks, pit lining; `deck` walked-on plate; `steel` rods, pins, bolts, rubbed faces; `graphite` buttons, knobs, motor ends; `rubber` hoses, rings, feet; `bronze` bushes; `lamp` lenses only. No textures. **The game itself adds paint grain, chips and the chequer pattern on upward `deck` faces,** so model no lugs. Show wear as bare metal: thin `steel` strips or faces where things rub, as listed.
- **Fabricated steel:** beams are flanges, webs and stiffeners, or boxes with end plates; joints have gussets; plates are bolted with washers; feet stand on grout with anchors. Plate edges get bevels of 2–4 mm, castings 8–12 mm. Cylinders have 24–32 sides when wider than 0.1, 12–16 below that, 8 for screws and thin pipes. Hoses are swept curves with steel ferrules and clamps.
- **No plain boxes:** any box wider than 60 mm two ways and thicker than 21 mm needs a bevel.
- Each solid is closed and touches or enters another solid of its node. Solids may run into each other. Faces of different colour must not lie in the same plane: keep them 1 mm apart.
- Keep joints and screws at least 40 mm away from every Fit point, so also off the middle lines through it.
- No lettering. No parts nobody could see: undersides of the plate and backs of the pit walls stay plain.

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
for name, make in MODELS.items(): kit.reset(); make(); kit.export(name)
```

`p = Part()` collects solids of one node, in that node's own coordinates; `obj("Name", p, at=(x, y, z), parent=other)` makes the node and returns it. Give the main node `at=(0, 0, 0)` and make the others its children. On `p`:

| Call | Makes |
| --- | --- |
| `span(mat, lo, hi, bevel)`, `box(mat, centre, size, bevel)` | box |
| `prism(mat, outline, axis, lo, hi, bevel)` | outline pushed along an axis; it is given as (z, y) for `'x'`, (x, z) for `'y'`, (x, y) for `'z'`. Gussets, tapered webs |
| `rod(mat, a, b, r, n)` | cylinder from a to b |
| `lathe(mat, base, axis, [(t, r), …], n)` | turned solid: radius r at distance t. Never r = 0 |
| `ring_solid(mat, base, axis, [(t, r), …], inner_r, n)`, `torus(mat, centre, axis, R, r, nu, nv)` | turned solid with a through hole; ring |
| `sweep(mat, path, r, n)` with `kit.fillet(points, radius, 4)` as path | hose, bent pipe |
| `bolt(base, axis, r, h)`, `hexa(mat, base, axis, r, h)` | hexagon head standing on `base` |
| `anchor(x, y, z)`, `kit.base_plate(p, w, d)` | anchor nut on a plate; foot plate 0.04 high on grout 0.01 wider all round, with 4 anchors |
| `with p.frame(move(x, y, z) @ rot((0, 1, 0), 90)):` | everything inside is moved and turned |

`kit.lens_part((0, 0, 0), direction, r)` gives the part for a `Lamp` node; `p.lens(centre, direction, r)` its bezel. Call nothing of `bpy` or `bmesh`: the dry run stops there. Write your own small helpers (flanged beam, bolt circle, gusset, hose with ferrules) and use them everywhere.

## 1. `lift_head`, node `Head`, at most 9,000 triangles
Origin: middle of the pads' tops. Moves straight up and down.

| Room | x | y | z |
| --- | --- | --- | --- |
| Corners | ±.72…1.00 | −.28…0 | ±.44….72 |
| Keys | ±.881….959 | −.10…+.12 | ±.191….309 |
| Side beams | ±.865…1.00 | −.28…−.10 | −.44….44 |
| Cross beams | −.72….72 | −.28…−.10 | ±.44….72 |
| Inner gussets | ±.60….866 | −.28…−.16 | ±.28….44 |
| Rod flanges | ±.69…1.03 | −.32…−.28 | ±.41….75 |
| Rods | ±.75….97 | −1.30…−.28 | ±.47….69 |

- **Corners:** a fabricated post, y −.28…−.10, with 12 mm chamfers up its edges; on it a neck .20 square with four upright gussets; on that a machined `steel` pad .28 × .28 × .03, 3 mm bevel, with four screw heads sunk at its corners (dark `graphite` discs, 1 mm proud at most, 35 mm in from both edges).
- **Cross beams:** open girders: top and bottom flange 20 mm, two webs 15 mm set 30 mm back from the flanges' edges, stiffeners between the flanges outside the webs at x 0, ±.24, ±.48, an end plate 20 mm at x ±.72 with six M16 heads on its inner side.
- **Side beams:** same make, .135 wide, one web 30 mm thick at |x| .93, stiffeners at z 0 and ±.10, end plates at |z| .44 with four heads.
- **Keys:** `yellow`, .078 × .118 below y 0, then tapering to .058 × .098 at y .12; the top 15 mm a bare `steel` cap with 4 mm chamfer. Its foot goes on through the flange as a thicker block.
- **Inner gussets:** two triangular plates 20 mm thick, (.60, .44) (.866, .44) (.866, .28) in x, z, at y −.28 and −.18, with an upright rib between.
- **Rods:** `steel`, radius .110 exactly at (±.86, ±.58), 32 sides or more. Flange plate y −.305…−.28; eight M20 heads hang under it to −.32, clear of the rod.
- **Fit:** pad tops y 0 at (±.86, ±.70) in x, z; key tops y .12 at (±.92, ±.25). **Keep open:** Ø.10 at (±.80, 0), y −.15….20.

## 2. `lift_plate`, node `Plate`, at most 6,000
Origin: middle of its top. Pushed down by the head; flush with the floor at the top.

| Room | x | y | z |
| --- | --- | --- | --- |
| Plate | −1.635…1.635 | −.12…0 | −1.285…1.435 |
| Collars | ±.69…1.03 | 0….12 | ±.41….75 |
| Shoes | ±1.52…1.71 | −.22…−.10 | ±.85….95 |

- **Plate:** a `deep_slate` frame below y −.012, and on it `deck` panels 12 mm thick with 6 mm gaps, 3 mm bevel, laid so that each collar sits on a joint of its own small square panels; leave a square hole .236 wide at each rod, down through the frame too. Round the edge a `steel` strip 25 mm wide, rubbed bright. Flush screws: `steel` discs Ø.03, 1 mm proud, about every .35 along the panels' edges. Two Ø.11 `steel` lids over lifting points at (0, ±.62), 1 mm proud.
- **Collars** round each rod, inner radius .113, 48 sides: `steel` flange radius .17, y 0….03, eight M16 heads on radius .150; body `yellow`, radius .142, to y .085; `rubber` ring, radius .165 with rounded edges, y .085….12; a `bronze` bush 2 mm proud inside its top edge is welcome but must keep the hole.
- **Shoes:** `steel` blocks under the edge with a `bronze` wear plate on both z sides and two bolts below.
- **Fit:** top y 0 at (0, 0), (1.3, 1.2), (−1.3, −1.1); collar tops y .12; shoe tops y −.10 outside |x| 1.635. **Keep open:** radius .112 at (±.86, ±.58), y −.20….20.

## 3. `lift_pit`, node `Pit`, at most 6,000
Origin: floor level, middle of the lift. Fixed. Seen from above and, with the plate down, from inside.

| Room (y −1.80….003) | x | z |
| --- | --- | --- |
| Side walls | ±1.65…1.77 | −1.42…1.57 |
| Front, rear wall | −1.77…1.77 | −1.42…−1.30, 1.45…1.57 |

- **Walls:** `deep_slate` steel sheets 20 mm thick on a plain backing, 6 mm joints upright about every .8 and level at y −.60 and −1.20, a row of rivet-like screw heads sunk along each joint. The inner faces lie at x ±1.65, z −1.30 and 1.45 and nothing stands out of them.
- **Four channels** for the shoes, open at z ±(.84….96) from y −1.80 up to −.101, back at |x| 1.715: leave the wall out from |z| .80 to 1.00, line the channel with `steel` cheeks 40 mm thick and a `steel` back. A `steel` stop block with two bolts closes each from y −.10 to −.02.
- **Hose niche** in the right wall (+x), z −.41…−.19: back at x 1.735; two `rubber` hoses Ø.04 upright in it, `steel` clamps every .45.
- **Edge all round:** `yellow` band .08 wide from .02 outside the opening, top at y .003, mitred corners, joints every .9, flush screws; a bare `steel` nosing .02 wide between band and opening; a `deep_slate` rim outside the band.
- **Fit:** y .003 at (±1.70, .3), (0, −1.36), (0, 1.50). **Keep free:** x ±1.645, z −1.295…1.445, all heights to .01; and in the channels |x| 1.60…1.715, y −1.80…−.101, |z| .84….96.

## 4. `lift_ground`, node `Ground`, at most 1,500
Origin as the pit's. Fixed, flush with the floor. Pieces needn't touch each other.

| Room | x | y | z |
| --- | --- | --- | --- |
| Track, two strips | ±.58….69 | −.04….002 | −4.90…−1.42 |
| Its end stops | ±.56….71 | 0….10 | −4.90…−4.80 |
| Hose cover, long and short | 3.52…3.72; 1.77…3.72 | −.03….004 | −2.75…−.19; −.41…−.19 |

- **Track:** `steel` strips in lengths of 1.16, 3 mm bevel, 3 mm joints, flush screws in pairs. **Stops:** `slate` angle brackets with a gusset and a round `rubber` buffer facing +z.
- **Hose cover:** `deck` lids about .65 long, 4 mm joints, two finger slots (dark `graphite`, 1 mm proud) and four screws each, a `steel` angle along both sides. The two runs meet in a mitred or square corner lid.
- **Fit:** y .002 at (.605, −3), (−.665, −3); y .004 at (3.62, −1.5), (2.5, −.3).

## 5. `lift_power`, nodes `Power`, `Lamp` at (−.16, 1.56, 0), at most 9,000
Origin: the post's foot on the floor. Fixed. The post carries the turning arm of model 6; the lift stands towards −x and +z, the player towards −z.

| Room | x | y | z |
| --- | --- | --- | --- |
| Post | −.05….05 | 0…2.50 | −.05….05 |
| Its foot, its head | ±.16; ±.08 | 0….20; 2.40…2.50 | ±.16; ±.08 |
| Lamp hood | −.175…−.05 | 1.48…1.64 | −.07….07 |
| Conduit | −.03….03 | 0…2.48 | −.10…−.05 |
| Power pack | −.30….30 | 0….76 | −.66…−.20 |
| Valves, hoses | −.36….02 | 0….50 | −.30….20 |
| Hose hood | −.38…−.18 | 0….10 | .12….28 |

- **Post:** `slate` square tube .10, 6 mm bevel, `kit.base_plate(p, .30, .30)`, four gussets to y .19; at the top a flange and a bright `steel` turning ring whose upper face is y 2.50.
- **Lamp hood:** `deep_slate` box with a sloping roof on a bracket, bezel and lens radius .02 facing −x. **Conduit:** two `steel` pipes radius .010 with clips every .5, into the hood and the head.
- **Power pack:** skid of two channels on four `rubber` feet; oil tank `slate`, y .07….42, 10 mm bevel, round clean-out lid with eight bolts on its −z side, `steel` sight glass, filler cap, drain plug; on the tank an electric motor lying along x (`slate`, radius .10, 16 cooling fins, `graphite` fan cowl, terminal box), a bell housing and a pump on its −x end, a return filter and a pressure gauge facing −z.
- **Valves:** `deep_slate` block on the tank's +z side with two solenoid valves and brass-coloured (`bronze`) fittings. **Four hoses** radius .015 leave it at x −.34, −.30, −.26, −.22, bend down in easy curves and enter the `deep_slate` hood, whose +z side meets the floor cover.

## 6. `lift_boom`, nodes `Boom`, `Cable_Out` (empty) at (0, −.17, −.84), at most 3,000
Origin: the post's axis, on the turning ring (2.50 above the floor). Turns about y. Drawn pointing to −z.

| Room | x | y | z |
| --- | --- | --- | --- |
| Hub | ±.09 | 0….22 | ±.09 |
| Arm | ±.045 | −.02….20 | −.90….09 |
| Mast and tie | ±.035 | .15….42 | −.62….06 |
| Cable reel | ±.11 | −.17….12 | −.95…−.72 |

- **Hub:** `steel` ring, `yellow` turned housing radius .085, cap with six bolts. **Arm:** `yellow` tapered box, .12 deep at the hub, .06 at the reel, end plates, gusset under the hub end. **Mast** radius .03 to y .42 with a `steel` tie rod radius .008 from its top to a lug at z −.58, forks and pins at both ends.
- **Reel:** axis along x at (y −.03, z −.835): two `yellow` cheeks radius .11, `graphite` drum with five turns of `rubber` cable radius .008, spring housing on one side; a `steel` guide mouth whose lower end is at `Cable_Out`. The cable runs from the hub along the arm in three clips.

## 7. `lift_pendant`, nodes `Pendant`, `Up` (0, .055, .045), `Down` (0, −.045, .045), `Lamp` (0, .112, .045), `Cable` (0, .24, 0), `Hand` (0, 0, 0), at most 2,500
Origin: middle of the hand box. Held in the hand, 0.4 m from the eye: the finest of the seven. Buttons face +z. `Cable` and `Hand` are empty.

| Room | x | y | z |
| --- | --- | --- | --- |
| Box | ±.055 | −.14….14 | −.045….055 |
| Cable neck | ±.022 | .13….24 | ±.022 |

- **Box:** `yellow` shell, z −.036….036, waisted in the middle to fit a hand, 8 mm bevels, a seam all round with four small screws at the back, `rubber` bumpers at top and bottom, three grip ribs on each side; `graphite` face plate to z .043; a `steel` hook loop in the last 9 mm at the back.
- **`Up`, `Down`:** each its own mesh: `graphite` cap radius .021, sides reaching 8 mm behind the node, front domed 8 mm before it, with a `steel` arrow 1 mm proud pointing up or down. They travel 4 mm towards −z. A raised ring of the box round each, 1.5 mm clear. **`Lamp`:** lens radius .009 facing +z, bezel on the box.
- **Neck:** `steel` nut, then a ribbed `rubber` sleeve narrowing to radius .009 at y .24.

## What is refused
The dry run and our check in Blender refuse: a missing or misplaced node (1.5 mm); points outside the room, or a line of the room left empty; a Fit height out by more than 1.2 mm; anything in a place kept open or free; too many triangles; unknown materials; open or inside-out solids; a solid touching nothing; a plain box; `Up`, `Down` or `Lamp` without a mesh of their own. Our eyes refuse: bare boxes joined without plates or gussets, bolts that float or repeat without reason, fewer than half the triangles used on models 1, 2, 5 and 7.

## Ways of working
At most two rounds of your own after the first `ALL PASS`, to add what the lists above ask for. Don't print whole files; read the kit only at lines 126–300 if a call is unclear. End with ten lines at most: triangles per model, what of the lists you left out and why.
