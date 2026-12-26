# Brief: a hand-worked floor hoist

This brief is self-contained. Don't open AGENTS.md, skills, workshop state or other documents unless named here.

**You write one file:** `models/rigs/chest-hoist/build.py`, which makes eight models: five that together are one machine, and three pieces of lifting gear. Change nothing else. You can't start Blender; test with

    python3 models/rigs/dry_run.py chest-hoist [model]

It runs in a second, needs no Blender and measures your shapes against `models/rigs/chest-hoist/spec.json` (all its numbers are below). Finish when it prints `ALL PASS`. We then run Blender, look at the pictures and may send you one list of corrections.

**Look at once each:** `models/rigs/chest-lift/output/contact-sheet.jpg` (the chest lift this hoist works beside: same make, same paint, same bolts; reach this level with more detail), `design/game/rig-redesign/concepts/hero-leg.jpg` (the mood).

## The machine
A counterbalanced stacker, as in an old engine shop, pushed and pumped by hand. It weighs a tonne itself and is rated for 350 kg. It fetches steel parts and holds them over a robot's chest until their screws are in. There is no motor, no cable and no button on it.

- **Front to back:** a hook on a short arm; a two-stage mast of steel channels; two wheels under the mast; a low welded chassis with **no legs in front of the wheels**, so it can stand close to the work; a stack of ballast slabs over two swivel casters; a push bar. You stand behind the bar.
- **Pump:** you swing a long handle, and a cast hand pump on the ballast, its fast plunger 44 mm thick, presses oil into two cylinders behind the outer columns; each stroke lifts the hook .12. Their thin rods lift the inner mast; two belts over sheaves in its head lift the carriage twice as fast.
- **Valve:** a black knob on the left, turned by hand, lets the load down. **Bar:** while you hold it a bail under it is squeezed and the wheels are free; let go and they lock.
- **In the machine** pump and valve stand on the ballast at (.20, .48, .46) and (−.21, .48, .48); the carriage goes from .40 to 2.75 above the floor, the mast up to 1.175 above where it is drawn.
- **Eyes** (for whoever builds the steps): the player screws both eyes in and out by hand once, on the first CH-101. From then on a part comes off its shelf with its eyes in, `eye_bolt` at each place in `design/torso/chest/parts/eyes.csv`; aiming at an eye with the hook near takes the chain on, and letting go takes chain and eyes off together: one action each. On the pages in that table where they stay in, only the chain goes. A plug (`plugs_by_hand` in `lift-actions.csv`) is offered once the eyes are gone.
- **Straps:** CH-251 hangs in two loops of 50 mm webbing on the chain's ends, CH-243 in one on the hook. A loop goes round 0.16 x 0.16 (CH-243: 0.18 x 0.14) and meets 0.15 above it. It comes and goes with the hook like the eyes. One small model, still to be made: `strap_loop`; the crane can use it too.
- **You look through it.** From behind the bar you see hook and load between the masts, over the ballast and through the carriage, which is an open frame. Those windows must stay open.

The user has turned down machines that look like "scripted block models": **it must read as rolled channel, cut plate, castings and forgings, not as boxes.** The player stands within half a metre of pump, valve and bar all through the build.

Metres. **x right, y up, z towards the player;** the hook points to −z. `±` means mirrored: `x ±.72….88` is two places. All positions are from the model's own origin.

## Rules for every model
- **Room:** every point stays inside the listed room (1.5 mm allowed), and every line of the room gets something in it. **Fit** lines are held to 1 mm.
- **Materials, by name:** `slate` chassis, columns, cylinders; `deep_slate` ballast, valve block; `yellow` everything that rises: inner mast, carriage, arm; `steel` rods, pins, axles, bolts, rollers, hook, chain, rubbed faces; `graphite` knob, handle grip; `rubber` tyres, bar grips, hoses; `bronze` bushes, thrust rings, fittings; `lamp` none. No textures: the game adds paint grain and chips. Show wear as bare metal: thin `steel` strips or faces where things rub, as listed.
- **Make:** beams are channels or flanges with webs; joints have gussets and weld beads (`sweep` radius 3 mm, at the eight places you see best); plates are bolted with washers. Plate edges get bevels of 2–4 mm, castings 8–12 mm. Cylinders have 24–32 sides when wider than 0.1, 12–16 below that, 8 for screws and thin pipes. Hoses are swept curves with steel ferrules and clamps.
- **No plain boxes:** any box wider than 60 mm two ways and thicker than 21 mm needs a bevel.
- Each solid is closed and touches or enters another solid of its node. Solids may run into each other. Faces of different colour must not lie in the same plane: keep them 1 mm apart.
- No lettering. Undersides nobody can see stay plain.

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

`p = Part()` collects solids of one node, in that node's own coordinates; `obj("Name", p, at=(x, y, z), parent=other)` makes the node and returns it; `at` counts from the parent. Give the main node `at=(0, 0, 0)` and make the others its children. A node called "empty" is `obj("Name", None, at=…, parent=…)`. On `p`:

| Call | Makes |
| --- | --- |
| `span(mat, lo, hi, bevel)`, `box(mat, centre, size, bevel)` | box |
| `prism(mat, outline, axis, lo, hi, bevel)` | outline pushed along an axis; it is given as (z, y) for `'x'`, (x, z) for `'y'`, (x, y) for `'z'`. Channels, gussets, tapered webs |
| `rod(mat, a, b, r, n)` | cylinder from a to b |
| `lathe(mat, base, axis, [(t, r), …], n)` | turned solid: radius r at distance t. Never r = 0 |
| `ring_solid(mat, base, axis, [(t, r), …], inner_r, n)`, `torus(mat, centre, axis, R, r, nu, nv)` | turned solid with a through hole; ring |
| `loft(rings, mat, smooth, closed)` | skin over rings of equally many points; `closed` joins the last to the first |
| `sweep(mat, path, r, n)` with `kit.fillet(points, radius, 4)` as path | hose, bent pipe, chain link, weld bead |
| `bolt(base, axis, r, h)`, `hexa(mat, base, axis, r, h)` | hexagon head standing on `base` |
| `with p.frame(move(x, y, z) @ rot((0, 1, 0), 90)):` | everything inside is moved and turned |

Call nothing of `bpy` or `bmesh`: the dry run stops there. Write your own small helpers (channel, bolt circle, gusset, weld bead, hose with ferrules, guide roller, chain link) and use them everywhere.

## 1. `hoist_base`, at most 11,000 triangles
Origin: on the floor, middle of the machine. Fixed parts are node `Base`.

| Node | At | Moves in the game |
| --- | --- | --- |
| `Base` | (0, 0, 0) | rolls over the floor |
| `Bar` | (0, 1.03, .59) | – (it glows by itself) |
| `Brake` | (0, .975, .545) | about x, −30°: its rod comes up to the grips |
| `Wheel_L`, `Wheel_R` | (∓.395, .095, −.50) | roll about x |
| `Caster_L`, `Caster_R` | (∓.33, .18, .45) | swivel about y |
| `Roller_L`, `Roller_R`, children of the casters | (∓.33, .06, .49) | roll about x |
| `Anchor_L`, `Anchor_R`, empty | (∓.125, .60, −.514) | the belts end here |

| Room | x | y | z |
| --- | --- | --- | --- |
| Side rails | ±.34….45 | .06….20 | −.65….30 |
| Front member | −.34….34 | .06….20 | −.65…−.45 |
| Front wheels | ±.37….42 | 0….08 (above it: in the rails) | −.59…−.41 |
| Ballast | −.40….40 | .18….48 | .20….58 |
| Casters | ±.22….44 | 0….18 | .34….56 |
| Columns | ±.22….32 | .10…1.95 | −.62…−.48 |
| Column gussets | ±.32….345 | .10….75 | −.60…−.10 |
| Cylinders | ±.23….31 | .15…1.80 | −.48…−.40 |
| Lower, upper tie | −.23….23 | .52….62; 1.74…1.80 | −.48…−.44; −.48…−.45 |
| Belt brackets | ±.11….14 | .55….62 | −.525…−.47 |
| Hoses, over the ballast's edge | ±.24….345 | .20….56 | .13….42 |
| Hoses, along the chassis | ±.24….345 | .20….27 | −.44….20 |
| Oil pipe, pump to valve | −.14….12 | .48….54 | .40….52 |
| Bar posts | ±.33….37 | .48…1.06 | .54….61 |
| Bar; bail | −.37….37; −.33….33 | 1.006…1.054; .95….99 | .566….614; .535….615 |

- **Columns:** rolled channels standing upright, open towards the middle: web 14 mm at |x| .306….32, flanges 13 mm at z −.62…−.607 and −.493…−.48, their inner edges rounded. A narrow bare `steel` strip, 1 mm proud, on the inside of each flange where rollers run. Head: a closing plate 10 mm thick across the channel's end, y 1.94….95, with two bolts; its inner edge, at |x| .22, is rubbed bare. Foot: welded into the front member.
- **Front member and side rails:** the chassis in one weld: channels .14 high with 10 mm flanges, toes inward; behind each front wheel the rail is two cheeks, 10 mm thick, with the axle's bolt head and washer on both. The front member leaves the space between the columns free above y .20. Rail ends closed with plates; a triangular **column gusset**, 16 mm thick, slopes from (z −.60, y .75) down to (z −.10, y .20) outside each column, with a cut-off tip and a weld bead.
- **Ballast:** not a block: a `slate` tray 8 mm thick, carried by the rails and the casters' plates, and on it five `deep_slate` steel slabs lying on each other, 56 mm thick with 3 mm joints (dark strips set back 10 mm), 6 mm bevels, each slab 0 to 4 mm shorter than its room on every side. Four `steel` tie rods at the corners, their nuts sunk in round holes of the top slab. Its top is y .48; pump and valve stand on it.
- **Cylinders:** `slate` barrels radius .032 at (±.27, −.44), y .16 to 1.77, gland nut and `bronze` wiper ring on top with an open hole of radius .013 (the rod belongs to the inner mast), welded foot with a clevis pin, port and `bronze` elbow 60 mm above it, two straps to the column. **Hoses** radius .010, at y .54 above the ballast: the right one starts at the pump's elbow (.255, .54, .40), the left one at the valve's front union (−.26, .54, .42), each with its ferrule run 10 mm in. They go over the ballast's front edge, down to y .225 and forward beside the rails to the cylinders' elbows; every .25 a clamp on a `steel` tab welded to the rail's inner top edge, |x| .34; the oil pipe is `steel`, radius .006, with nuts.
- **Ties:** plates bent to an angle, welded to the columns' rear flanges (10 mm of overlap, a bead along each end, no bolts); the lower one carries two `steel` brackets that hold the belts' ends by a pin.
- **`Wheel_…`:** radius .095, tyre `rubber` 45 mm wide with a rounded tread, `slate` cast hub with six webs, `bronze` bush. **`Caster_…`:** `steel` plate with four bolts, ball race, pressed fork; it must stay in its room while it turns. **`Roller_…`:** the wheel in it, radius .06, 36 wide, made like the big ones.
- **Bar posts:** `slate` tubes radius .016 in bolted sockets on the top slab, with a collar at the top. **`Bar`:** `steel` tube radius .019 along x, rounded ends, two `rubber` grips radius .024 at |x| .08….30 with four grooves each, 5 wide and 2 deep, at |x| .115, .155, .225, .265 (nothing stands out over the grip). **`Brake`:** `steel` bail: two arms from pivots at |x| .32 to a rod radius .007 at y −.010, z +.055 from the node; let go it hangs 34 mm under the grips.
- **Fit:** y 1.054 at (±.19, .59) in x, z; y .20 at (±.38, −.20); y .48 at (.20, .46), (−.21, .48). **Keep free:** the mast's ways, |x| .15….304, y .205…1.90, z −.606…−.494, and above y 1.90, to 1.96, only |x| .15….218 of them (the closing plates stand beside that); the window between the masts, |x| to .215, y .64…1.73, z −.66….12; the carriage's way, |x| to .105, y .205…1.96, z −.66…−.49.

## 2. `hoist_mast`, nodes `Mast`; `Sheave_L`, `Sheave_R`, empty, at (∓.125, 1.885, −.55), at most 4,000
Origin as the base's. Rises 1.175 straight up, inside the columns.

| Room | x | y | z |
| --- | --- | --- | --- |
| Legs | ±.155….215 | .21…1.93 | −.61…−.49 |
| Head | −.215….215 | 1.85…1.93 | −.61…−.49 |
| Foot tie | −.215….215 | .21….27 | −.61…−.56 |
| Foot rollers | ±.21….302 | .21….32 | −.605…−.495 |
| Ears, inner; outer | ±.15….215; ±.215….31 | 1.85…1.93 | −.49…−.40; −.47…−.40 |
| Rods | ±.258….282 | .25…1.85 | −.452…−.428 |

- **Legs:** `yellow` channels, open towards the middle: web 9 mm at |x| .206….215, flanges 12 mm, at z −.609…−.597 and −.503…−.491. Bare `steel` strips on the flanges, outside and inside, where rollers run, 1 mm proud.
- **Head:** two `yellow` plates 12 mm thick, front and rear, with rounded lower corners, joined by four spacer bolts; between them on `steel` axles two `steel` **sheaves**, radius .034, 30 mm wide, with raised rims, middles at the two empties. Nothing else between the plates within 15 mm of the sheaves: the belts run down in front and behind them.
- **Ears:** cast `yellow` brackets that reach back and outwards over the cylinders, ribbed underneath. **Rods:** bright `steel`, radius .012, at (±.27, −.44), from y .25 up, screwed into the ears with a nut. At rest they stand almost wholly in the barrels; with the mast right up .35 of them is still inside.
- **Foot rollers:** `steel`, radius .055, middles at y .265, z −.55, so that they run on the strips in the outer columns; on stub axles from the legs' webs, two bolts beside each. **Foot tie:** plate with rounded corners.
- **Keep free:** the carriage's way, |x| to .203, y .275…1.845, z −.596…−.504.

## 3. `hoist_carriage`, nodes `Carriage`; `Hook` at (0, 0, −1.55); `Belt_L`, `Belt_R`, empty, at (∓.125, .25, −.586), at most 5,000
Origin: on the base's middle axis, at the height of the hook's seat. Moves straight up and down; `Hook` turns freely about y.

| Room | x | y | z |
| --- | --- | --- | --- |
| Cheeks | ±.10….15 | −.10….26 | −.68…−.53 |
| Guide rollers | ±.15….20 | −.10….26 | −.595…−.505 |
| Crosshead | −.15….15 | .16….26 | −.68…−.53 |
| Lower tie | −.15….15 | −.10…−.06 | −.68…−.60 |
| Arm gussets | ±.04….15 | .17….20 | −.92…−.67 |
| Arm | −.05….05 | .16….30 | −1.61…−.625 |
| Hook | ±.035 | −.035….17 | −1.60…−1.50 |

- **An open frame:** two `yellow` cheek plates 20 mm thick with a rolled edge and rounded corners, the crosshead across their tops, a flat tie at the bottom. **Guide rollers:** `steel`, radius .045, two on each side, middles at y −.055 and .215, z −.55, on stub axles bolted through the cheeks. On the cheeks' tops two `steel` belt clamps, two screws each, at the empties.
- **Arm:** `yellow`, a fabricated box beam: root .14 deep, tapering in a straight line to .075 at the tip, its **lower** edge level at y .16; two side webs 8 mm standing 4 mm inside top and bottom plate; root welded through the crosshead between two flat triangular **gussets** 14 mm thick. At the tip a turned `steel` boss radius .042, `bronze` thrust ring and castle nut with split pin over the hook's shank. Three empty holes with `bronze` bushes along the arm, Ø.02.
- **`Hook`:** a forged hook for half a tonne: in the plane x = 0, mouth towards the player (+z). The seat is y 0, inside radius .018, oval stock .022 thick at the seat and thinner to the tip, which ends at y .038, z +.026; the back of the bow curves over into a shank radius .010 on the hook's axis, up through a collar into the boss. Sprung `steel` latch from shank to tip on a pin with two ears. Make the bow with `loft(rings, "steel", smooth=True)`: rings of 10 points each, square to the curve, thicker at the seat than at the tip.
- **Keep free:** the window in the carriage, |x| to .095, y −.055….155, z −.70…−.50.

## 4. `hoist_pump`, nodes `Pump`; `Handle` at (0, .24, .04); `Plunger` at (0, .24, −.01), at most 4,000
Origin: its foot on the ballast. `Handle` turns about x from −8° to −58°, over towards −z; `Plunger` goes straight down with it, .05 × the sine of the angle: .007 to .042 under where it is drawn.

| Room | x | y | z |
| --- | --- | --- | --- |
| Foot | ±.10 | 0….04 | ±.10 |
| Body | ±.07 | .02….30 | ±.08 |
| Handle | ±.028 | .21….79 | .01….07 |

- **Body:** one `slate` casting: an upright barrel radius .040, middle at z −.01, on a foot with four ears and M12 bolts, an oil jar bulging at −z with a filler cap and a `bronze` breather, two ears up to the handle's pivot at |x| .017….028, round about it with radius .014, thick rounded edges, a parting line 1 mm proud. `steel` gland nut radius .032, its top at y .17. Within |x| .03 only gland, plunger and ears stand higher than y .20: the handle comes over the jar. `bronze` elbow at the right corner towards −z, for the hose: its mouth faces −z at x .055, y .06, ends at z −.08 and is at most .014 in radius; a `steel` union on the left for the oil pipe, along x from −.04 to −.085 at y .03, z 0, radius .009; above it a hexagon cap, the change-over valve between the pump's fast and slow stage.
- **`Plunger`:** `steel`, stepped: the fast stage radius .022 from .13 to .030 below the node, the slow one radius .013 on from there; its head a flat lug 12 mm thick across x, y ±.013, z −.012….034 from the node, slotted 26 mm along z: the slot is .009 high and .034 long, z −.005….029 from the node, open right through (build the lug round it, as a closed ring). **`Handle`:** `slate` socket, from .025 above the node, with a fork, two cheeks at |x| .0075….0155, and a `steel` cross pin Ø.008 fixed in the handle's fork, .05 from the pivot towards −z: as drawn it is at the plunger's node, inside the slot, and it slides along the slot as the handle goes over. The cheeks end round, radius .011, about the pin and lie in the body's room. Pivot bolt with nut, clamp screw; in it a `steel` tube radius .013 up to y .55 above the node, its last .14 a ribbed `graphite` grip radius .017 with a round end. Drawn upright.

## 5. `hoist_valve`, nodes `Valve`; `Knob` at (0, .48, 0); `Needle` at (0, .285, .05), at most 2,500
Origin: its foot on the ballast. `Knob` turns about y. `Needle` turns in the plane of its dial.

| Room | x | y | z |
| --- | --- | --- | --- |
| Block | ±.07 | 0….12 | ±.07 |
| Stem | ±.03 | .10….46 | ±.03 |
| Gauge | ±.045 | .23….33 | −.002….085 |
| Knob | ±.045 | .455….54 | ±.045 |

- **Block:** `deep_slate`, 10 mm bevels, two plugs, three `bronze` unions: towards −z at (−.05, .06) in x, y for the hose, to the right at y .03 for the oil pipe, on top beside the stem for the gauge; four screws down. **Stem:** `slate` tube radius .017 with a `steel` spindle showing at the top, a clamp and a stub that carry the gauge.
- **Gauge:** `steel` case radius .042, .02 deep, its face turned 45° up towards the player with its middle at the needle's node, dial `graphite` with ten `steel` ticks, no numbers; **`Needle`** a `yellow` pointer 25 mm long on a boss, 1 mm over the dial, drawn at the lowest tick.
- **`Knob`:** `graphite`, radius .045, .04 high, eight finger hollows round the rim, a `yellow` dot at its rear edge, `steel` cap nut.

## 6. `eye_bolt`, nodes `Eye`; `Hang`, empty, at (0, .041, 0), at most 700
An M12 lifting eye, forged `steel`. Origin: the face it is screwed down on. Room: ring x ±.027, y 0….053, z ±.015; thread x, z ±.006, y −.021….001. Ring in the plane z = 0: middle y .026, radius .021, stock .006; flared neck into a collar radius .015, 8 mm high; plain thread cylinder below.

## 7. `chain_sling`, nodes `Ring`; `Leg_L`, `Leg_R` at (∓.012, −.044, 0); `End_L`, `End_R`, empty, at (∓.192, −.3324, 0), at most 5,000
A short chain with two legs, bright `steel`. Origin: the inside top of its ring, where the hook carries it. The legs are **drawn pulled tight**, slanting outwards; the game swings each about z.

| Room | x | y | z |
| --- | --- | --- | --- |
| Ring | ±.034 | −.056….012 | ±.012 |
| Legs | ±0….235 | −.365…−.035 | ±.022 |

- **Ring:** an oval link in the plane z = 0, stock radius .006, inside .044 × .044.
- **Leg:** build it hanging straight down from the node, inside `with p.frame(rot((0, 0, 1), a)):`, turned 32.0° outwards (left leg to −x). On its line: a coupling link with a pin, seven or eight links of round stock radius .0032, .026 long inside, .021 wide outside, each turned 90° to the last and hooked through it, and an end hook with a sprung latch whose seat lies .340 from the node. Its stock is at most .012 thick, so that it goes into an eye.

## 8. `lift_pin`, node `Pin`, at most 500
A `steel` pin put through a cross hole of a part. Origin: its middle, along x. Room: x ±.125, y and z ±.016. Shaft radius .010; at +x a turned head radius .016 with a groove; at −x a chamfer and, .025 from the end, a sprung ring clip through it.

## What is refused
The dry run and our check in Blender refuse: a missing or misplaced node (1.5 mm); points outside the room, or a line of the room left empty; a Fit height out by more than 1.2 mm; anything in a place kept free; too many triangles; unknown materials; open or inside-out solids; a solid touching nothing; a plain box; one of the moving nodes without a mesh of its own (all but `End_…`, `Hang`, `Anchor_…`, `Sheave_…`, `Belt_…`). Our eyes refuse: columns that aren't channels, ballast as one block, a hook bent from square bars, bare boxes joined without plates or gussets, bolts that float or repeat without reason, fewer than half the triangles used on models 1 to 5.

## Ways of working
At most two rounds of your own after the first `ALL PASS`, to add what the lists above ask for. Don't print whole files; read the kit only at lines 126–300 if a call is unclear. End with ten lines at most: triangles per model, what of the lists you left out and why.
