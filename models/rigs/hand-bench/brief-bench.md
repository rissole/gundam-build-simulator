# Brief: the hand bench's structure, covers, floor rails and mat

This brief is self-contained. Don't open AGENTS.md, skills, workshop state or other documents unless named here.

**You write one file,** `models/rigs/hand-bench/build_bench.py`, and by running it four models in `models/rigs/hand-bench/output/`, plus pictures in `models/rigs/hand-bench/work/bench/`. Change nothing else. Don't commit.

**Look at once each:** `models/rigs/hand-bench/look.jpg` (the target for finish: the mast this bench works at), `models/rigs/hand-bench/blocks.jpg` (plain blocks of this bench: size and pose only; the floor is drawn too low there).

## The machine
A robot's hand, 1.2 m long, is built on this bench while it hangs on the arm's wrist. The bench is a portal on four steel wheels in two floor rails, 1.7 m wide, 2.2 m long, 2.75 m high. The player takes the amber bar at its back; a thin bail under it closes against it, lifts a pin out of the floor and frees the brakes; he walks the bench 2.3 m straight in under the wrist, lets go, and the pin drops. An amber bridge runs on rollers in the two tracks on top. He pushes it by a handle that hangs outside the frame, squeezing a trigger that pulls its track pin. Everything that holds the hand (shoes, posts, arms, lifting head) is made later as separate parts and bolts on at the places kept free below. The player stands within a metre of all of it: **cast tables with ribs and rounded edges, welded box frames with visible welds and gussets, flanges with bolts that hold something. Not boxes.**

## Coordinates
Metres, **(x, s, z)**: x right, s away from the mast, z up from the floor. All models use the mast's own metres, so every place here is where the piece stands with the bench under the wrist: the bench reaches from s 2.96 to 5.30. `kneeling_mat` alone has its own middle at (0, 0). `±` means mirrored in x; everything is, but for the cables. The kit writes `(x, y up, z)`: inside the frame below you write (x, s, z) and axis names `'x'`, `'y'` = s, `'z'` = up. Node places go through `at()`.

```python
import json, sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.dont_write_bytecode = True
s = spec_from_file_location("rig_kit", HERE.parents[1]/"rig-kit/build.py"); kit = module_from_spec(s); s.loader.exec_module(kit)
kit.OUT = HERE/"output"; MAST = kit.rot((1, 0, 0), -90); at = lambda x, y, z: (x, z, -y)
SPEC = json.loads((HERE/"spec.json").read_text())     # SPEC["away"] is the bench's travel, 2.30: take it from here, it may change
def mat():
    p = kit.Part()
    with p.frame(MAST): p.span("rubber", (-.25, -.3, 0), (.25, .3, .012), .004)
    kit.obj("Mat", p, at=at(0, 0, 0))
    # a child: draw its solids about its own place; kit.obj("Bail", part, at=at(its place minus the parent's place), parent=bench)
    # an empty: kit.obj("Mount_Arm_R", at=at(place minus the parent's place), parent=bench)
MODELS = {"kneeling_mat": mat}
names = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else list(MODELS)
for n in names: kit.reset(); MODELS[n](); kit.export(n)
```

Calls on a Part: `span(mat, lo, hi, bevel)`, `box(mat, centre, size, bevel)`; `prism(mat, outline, axis, lo, hi, bevel)` with the outline as (z, s) for `'x'`, (x, z) for `'y'`, (x, s) for `'z'`; `rod(mat, a, b, r, n)`; from here on `axis` is a vector: `lathe(mat, base, axis, [(t, r), …], n)`, r never 0; `ring_solid(mat, base, axis, [(t, r), …], inner_r, n)`; `torus(mat, centre, axis, R, r, nu, nv)`; `sweep(mat, path, r, n)` with `kit.fillet(points, radius, 4)`; `bolt(base, axis, r, h)`. Read `models/rig-kit/build.py` lines 126–300 only if a call is unclear. There is no cutting: build round a hole or a slot from closed pieces that touch.

## Places, rooms and free ways: `models/rigs/hand-bench/spec.json`
For each model: triangles from and to, KB at most, empties (parent, place), and for each node its parent, its place `at` and its `rooms`, boxes [lo, hi] in the mast's metres at rest. **Every triangle lies whole inside one room (so a piece never runs on from one room into the next), and every room is filled to 70 % or more each way.** Bolts, welds and nipples fit in them too. `spare` boxes are room for cables, welds, flanges and gussets: use what you need. `void` boxes stay empty: later parts slide there. At rest nothing is turned: bar let go, pin down, brakes on, bridge at the back, track pins in.

## The four models
**1. `hand_bench`.** `slate` frames, `deep_slate` castings, gussets and brackets, `yellow` push bar, bridge and handles, `steel` wheels, rollers, pins, machined faces and bolts, `bronze` bushes, `rubber` cables, buffers and grips, `graphite` bail and triggers.
- `Bench`, one node:
  - *Side frames:* sills 80 × 120, front legs s 2.98 to 3.08, back legs s 5.02 to 5.12, track on top: a channel, web outside 8 thick, flanges 8 thick, open towards x 0, clear inside from z 2.638 to 2.742. Two plate ribs 8 thick at each leg's foot and head, on the side towards the other leg. Under the track a 12 plate with four M12 beside those ribs. Rubber stops in each track at s 4.505 to 4.55 and 3.09 to 3.128, between the flanges. Bronze-bushed holes Ø23 in each web at z 2.689, s 4.33 and 3.3036, for the track pins.
  - *Slot in each front leg:* in its face towards the back, x ±.798 to .812, z .50 to 2.44, open into the leg to s 3.045: a chain will run there, with a weight behind it that nobody sees. A round cap with a nut on the leg's outer face at z 2.52: the chain wheel's axle.
  - *Two table castings,* 40 deep: near one s 3.00 to 4.00, far one s 4.05 to 5.10, x ±.44. The near one has an opening (x ±.400, s 3.08 to 3.92) with a rebate round it, 25 wide, its floor at z .353, for a cover. The far one is closed. Rounded outer corners (radius 20 or more), ribs within the 40 of depth: under the near one's borders, and right across under the far one. The whole top is bare `steel`: a plate 3 thick on the dark casting, its edge set back 2 mm.
  - *Three T-slots,* straight across the far casting and on over the steps, x −.765 to .765: at s 4.262, 4.96 and 5.04. 14 wide at the top, 24 wide from z .341 to .353. Their lips are bright `steel`.
  - *Steps,* four cast blocks between casting and sill that carry the slots on, bolted to both.
  - *Ledges* z .335 to .353 on the casting's and the sill's side, s 3.28 to 3.76, for a shelf each side.
  - *Under it:* two cross rails 72 × 90 with end plates and four bolts into each sill; two keels 60 × 90 welded between them, a cap plate at each end. Holes and bolts for the later parts are not drawn: they come with those parts.
  - *Four forks:* two plates each, 10 thick, bolted or welded to the sill, axle with bearing cap, nut and split pin outside. The back ones reach to s 5.09 and carry the brake's pin right across at s 5.07, z .19, Ø16.
  - *Push bar:* two arms on flanges with four bolts to the back legs, a tube Ø40 across at s 5.28, z 1.02, end caps, two rubber grips Ø41 each 300 long at x ±.35. Under each grip the tube is Ø38 or less.
  - *Latch housing* under the back cross rail, bored Ø32 from below up to z .232, a flange with four bolts; the cable ends in its side.
  - *Cables* Ø8: from the bail's left hinge down the left back leg's inner face, under the step, along the back of the cross rail to the latch, with a branch to each back wheel's brake. A clip every 300 mm. A ferrule at every end.
- `Bail`: two flat levers, x ±.771 to .787, no deeper than 14 at the rod's end, on pins Ø20 at s 5.18, z 1.02 that the bar's arms hold, and a rod Ø16 across, its axis at s 5.2521, z .9449. Held it turns 30° up about its place and lies 1 mm under the bar.
- `Latch`: a pin Ø30, tapered over its last 12 mm; tip at z −.040, top at z .180, rises 45 mm in its bore without touching it.
- `Brake_R`, `Brake_L`: a cast lever hanging from its pin Ø16, with a `rubber` shoe, z .072 to .145, hollowed to the wheel's tread. The tread's axis is at s 4.95, z .10, radius .098; at rest the shoe is 0.5 to 2 mm off it over at least 60 mm of its height, and has a notch 16 wide in its middle for the wheel's rib. Held, it turns 4° about its pin and clears the wheel by more than 2 mm.
- `Wheel_FR, FL, BR, BL`: steel, tread radius .098, 40 wide, one rib 10 wide in its middle out to radius .113, spoked or with four round windows, hub on a bronze bush, axle hole. Rolls about x.
- `Bridge`: a box beam 90 × 110 with end plates, and a truck plate each end, 7 thick with four bolt heads 5 high on it. In its front and its back face a T-slot, x ±.45, at z 2.575: 12 wide to 9 deep, then 20 wide to 17 deep, lined in `steel`. On top at each end a cast housing for the track pin; housing and truck are bored Ø23 right through. **Handle,** each side: a box tube 45 × 70 that goes out under the track, turns back along s, and drops as a tube Ø40 at s 4.90 to z 1.45, a gusset inside the first turn only, a rubber grip at z 1.48 to 1.76 no thicker than Ø41, the tube under it Ø38 or less. Two lugs hold the trigger on a pin Ø12, x ±.9475, s 4.94, z 1.80. No cable outside: it runs in the tube.
- `Roller_FR, FL, BR, BL`: Ø101 × 80 with its own axle Ø30, which turns in a bushed hole in the truck and ends at x ±.728. `Track_Pin_R, L`: Ø20, from x ±.70 to ±.85, plain, a ring pull not wanted; pulled 45 mm towards x 0. `Trigger_R, L`: a flat lever on its pin, hanging at rest 9° away from the handle; squeezed it turns 9° to it and doesn't touch.
- Empties: `Mount_…`, for the parts that come later. Leave those places as free as `void` says.

**2. `hand_bench_covers`.** `Cover_Near`, `Shelf_R`, `Shelf_L`: `steel` plates 12 thick, their undersides at z .353, edges broken, countersunk screws every 200 mm round them, each lying in its rebate with 1 mm all round. Later ones will have slots; these are plain.

**3. `hand_bench_rails`.** One node `Rails`. Two `steel` strips x ±.775 to .835 from s 3.00 to 5.05 + away, top at z .0015, bottom at z −.030, each with a groove x ±.798 to .812, bottom at z −.017, **closed at both ends**: free from s 3.080 to 5.01 + away. The rib of a wheel runs there and stops against the ends. Countersunk bolts in pairs every 300 mm, joints between lengths where the travel needs them. Two `steel` floor sockets at (0, 4.85) and (0, 4.85 + away): a plate 120 × 120 with four countersunk bolts, a hole Ø38 with a hardened ring, its floor at z −.045 or lower.

**4. `kneeling_mat`.** `Mat`: `rubber`, 500 × 600 × 15, rounded corners radius 30, a bevelled rim, low ribs across it, 2 high, no text.

## Rules for every model
- **Materials by name:** `yellow` moves; `slate`, `deep_slate`, `steel`, `graphite`, `rubber`, `bronze`. No textures: the game adds grain. No lettering, no stripes.
- Round pieces 12–24 sides, wheels and rollers 24. Any edge 60 mm or longer between two faces both wider than 25 mm needs a bevel of 2–8 mm.
- Each solid is closed, faces outward, and touches or enters another solid of its node, so that the node is one group; on `Rails` each strip and socket may stand alone. Faces of different colour never lie in one plane: keep them 1 mm apart.
- Parts of different nodes never cut into each other through any motion above, except round the pin they share.

## Check and pictures
`blender -b --factory-startup --python-exit-code 1 --python models/rigs/hand-bench/build_bench.py`, then
`blender -b --factory-startup --python-exit-code 1 --python models/rigs/hand-bench/check_bench.py` must print `ALL PASS`: it reads the finished models, rolls the bench out and in, drops the latch at both ends, runs the bridge and works bail, brakes, triggers and pins. Run it; don't read or change it. It passes a bench without cables, clips and bolts: those are judged on the pictures. Then render one sheet, `work/bench/sheet.jpg`, 1800 × 1200, plain grey floor at z 0, one sun and a soft sky: the whole bench from the pusher's eye (0.9, 6.6, 1.65) and from the front left; a back wheel in its rail with brake and fork; the push bar with bail and cable; a track with roller, truck and pin; a handle with its trigger; the far table with its T-slots. For the pictures lift the rails 3 mm, or the floor hides them.

## Ways of working
Blender slots are scarce: build and check in one Blender start where you can, in the foreground with a long yield, output through `| tail -30`. No whole files printed. Build all four, save, check, then go straight on to the pictures, all in one start. **At most two rounds and four renders** of look and correct after the first `ALL PASS`: compare with `look.jpg` for weight, joints and bolts that hold something. Then stop. End with ten lines at most: triangles and KB per model, what of the lists you left out and why.
