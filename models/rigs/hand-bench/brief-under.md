# Brief: the hand bench's shoes, lift and slotted plates

This brief is self-contained. Don't open AGENTS.md, skills, workshop state or other documents unless named here.

**You write one file,** `models/rigs/hand-bench/build_under.py`, and by running it two models, `hand_bench_under.glb` and `hand_bench_slots.glb`, in `models/rigs/hand-bench/output/`, plus pictures in `models/rigs/hand-bench/work/under/`. Change nothing else. Don't commit.

**Look once at** `models/rigs/hand-bench/look.jpg`: the target for finish.

## The machine
A robot's hand hangs on the arm's wrist over a steel bench. Its palm plates, up to 49 kg, are carried home by soft holders: slotted shoes, pins and blocks on air cylinders that rise through slots in the table and a square air mast with a spider on top. (An arm on each front leg, with clamps, is a separate job: leave it out.) One bench serves the left hand and the mirrored right hand, so everything stands on both sides and what a hand doesn't need stays drawn back. What is under the table shows only between the legs. **Spend the triangles on what touches the hand. Cast blocks with rounded edges, collars, flanges, bolts that hold something. Not boxes.**

## Coordinates
Metres, **(x, s, z)**: x right, s away from the mast, z up from the floor. All models stand in the bench's own metres. The kit writes `(x, y up, z)`: inside the frame below write (x, s, z), axis names `'x'`, `'y'` = s, `'z'` = up. Node places go through `at()`.

```python
import json, sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.dont_write_bytecode = True
s = spec_from_file_location("rig_kit", HERE.parents[1]/"rig-kit/build.py"); kit = module_from_spec(s); s.loader.exec_module(kit)
kit.PALETTE["nylon"] = ("e6e2d6", 0, .55, 0)
kit.OUT = HERE/"output"; MAST = kit.rot((1, 0, 0), -90); at = lambda x, y, z: (x, z, -y)
SPEC = json.loads((HERE/"spec_palm.json").read_text())
# a node: p = kit.Part(); with p.frame(MAST): draw about the node's own place `at`
#         kit.obj(name, p, at=at(*(its at minus its parent's at)), parent=the parent's object or None)
# a model: kit.reset(); all its nodes, parents first; kit.export("hand_bench_under")
```

Calls: `span(mat, lo, hi, bevel)`, `box(mat, centre, size, bevel)`; `prism(mat, outline, axis, lo, hi, bevel)`, outline (z, s) for `'x'`, (x, z) for `'y'`, (x, s) for `'z'`; `rod(mat, a, b, r, n)`; from here on `axis` is a vector: `lathe(mat, base, axis, [(t, r), …], n)`, r never 0; `ring_solid(mat, base, axis, [(t, r), …], inner_r, n)`; `sweep(mat, path, r, n)` with `kit.fillet(points, radius, 4)`; `bolt(base, axis, r, h)`. There is no cutting: build round a hole from closed pieces that touch.

## Places, rooms and moves: `models/rigs/hand-bench/spec_palm.json`
Build only the nodes of `hand_bench_under` and `hand_bench_slots`; skip `hand_bench_side_arm`, `paths` and the pads named `side`. For each model `limits` (triangles from, to, KB at most); for each node `parent`, `at`, `rooms`, `spare`, `most` (triangles) and `move`. **Take every place and size from there: loop over the nodes.** Rooms are boxes [lo, hi] at rest. Every triangle lies whole inside one room, and every room is filled to 70 % or more each way. `spare` boxes are for hoses, bolts, welds, flanges and lugs: use what you need. `void` boxes stay empty.

**At rest** all waits: shoes sunk, slides at the mast's end, lift down. The game moves nodes by `move`, always on top of the parent's:

| `move` | Means |
| --- | --- |
| `x`, `s`, `z` | Metres along that axis from rest to work |
| `lift` | Its share of the lift's way: 0.93 to work, 1.17 at most. Each of the four tubes adds a quarter on the one before |
| `soft` | The hand may push it down this much |

**Pads.** `pads` lists where the hand is touched, on the left hand, with every holder home; the right hand is the mirror image. The faces there are flat, or round for pins, within 0.5 mm, and are `nylon` or `bronze`. These are the inner faces of shoes, the tops of pins and blocks, the blocks' sides and ends, the pegs' sides and the lip's front: **the nylon ends exactly at the room's face.** A nylon pad 3 to 4 thick stands on the steel or amber behind it.

**What slides needs air.** Rods, tubes and bores that slide in each other have 16 sides (pegs Ø33 and their pads 24), are drawn along the same axis in the same direction, so that their corners line up, and keep 0.2 mm or more all round. They fill their rooms to 98 % of the length (`full` lists those rooms).

**What fits the triangles.** A closed tube of n sides costs 8n, a rod 4n − 4, a bevelled box about 44. Hoses 8 sides, `kit.fillet(points, radius, 2)`. The nodes' `most` add up to more than the model's limit, so not every node can use its own up. `bolt()` draws a hexagon for 20; there are no socket heads, use it for all.

## 1. `hand_bench_under`
`slate` frames, `steel` cylinders, rods and tubes, `bronze` glands and bushes, `yellow` shoe bodies, spider and carriages, `rubber` hoses, `graphite` valve block.
- **`Under_Frame`,** one welded frame between the bench's two keels. A lug plate along each keel, bolted from inside with M12 at s 3.15, 3.30, 3.35, 3.55 and 3.60, z .280, heads no thicker than 10. Between the plates the front bar, the bored bar with four bores and the bar behind it, all with weld beads. Four short brackets on the plates, each ending in a split clamp ring round its cylinder with one M8. The last bar, s 3.950, has a lug at each end, M12 at s 4.00 and 4.05; the slide rods join it to the rest.
  - *Fixed cylinders:* tube Ø32, bore 25, closed below, open from z .043 to .312 for the rod; on top a bronze gland, bore Ø17. Those in the bored bar have a collar on top of it and a ring nut below.
  - *Slides:* a tube Ø20 on the side towards the middle, which drives, and a rod Ø12 on the other, both drawn solid with `lathe`, 5 mm into the bar at each end, with a profile point at the bar's face, a set screw below each end.
  - *Lift's foot:* a plate, and on it the widest tube, 136 square, wall 6, both `slate`. Two flat bars from the front bar to the bored bar are welded to its sides and carry it. Nothing stands on the floor.
  - *Air:* a valve block on its strip, with 14 stubs: eight cylinders here, five slide rods, the lift. Hoses Ø8 along the bars, clipped every 200 to 300 mm, to an elbow at each fixed cylinder's foot and to one end of each Ø12 rod. These rods feed the slide from inside: **no hose moves.** The valve block's hoses go down with a path point at z .243. The lift's hose ends at an elbow on the widest tube's side, z .06.
- **`Under_Shelf_…`:** two bars, a lug plate at each end with M12 at s 3.30, 3.40, 3.60 and 3.75. Two cylinders with collar and ring nut. Their hoses start at an elbow on the lug plate next to the keel, s 3.52.
- **`Slide_…`:** a cast carriage, a long bronze bush on each rod, a clamp round its cylinder; on 621 the clamp is open towards the mast. A rubber washer with 8 sides at both ends of a bush, its bore's corners at radius 11.1 on Ø20 and 6.8 on Ø12. At rest the carriage stops 3.5 short of the bar.
- **`Shoe_…`:** a cast foot with two lips, one piece if you like, nylon on all three inner faces. A `yellow` hub Ø24 × 12 under the foot with a cross pin Ø6 × 28; the rod ends inside it, 1 below the foot. The rod has a flat, 6.7 from its axis, on its side away from the mast; a steel key 5 wide in the gland, 7.2 from the axis, faces it. **`Pin_622_…`:** a round rod, bronze cap. **`Block_622_…`:** a nylon block on a steel sole, rod with flat and key like the shoes.
- **`Lift_2` to `_4`:** square tubes, wall 6. **`Spider`:** the last tube, ending at z .459 with a `yellow` plug in its top up to .460, a cast hub, eight arms 16 wide, each drawn to the hub's middle, four pins with bronze caps, a lip with nylon towards the mast, two bossed eyes. **`Peg_623_…`:** a nylon peg Ø33 on a pin Ø13 that slides in its eye and runs on 5 into the nylon, a `lathe` point at the nylon's lower face; the front arms pass it with half a millimetre to spare.

## 2. `hand_bench_slots`
`Cover_Near`, `Shelf_R`, `Shelf_L`: bare `steel` plates with all their slots, the `void` boxes. No other hole. Screws every 200 mm along the edges, clear of the slots: `steel` discs Ø14, 0.5 proud. They replace the plain covers.

## Rules for every model
- **Materials by name:** `yellow` moves; `slate`, `deep_slate`, `steel`, `graphite`, `rubber`, `bronze`, `nylon`. No textures, lettering or stripes.
- Any edge 60 mm or longer between two faces both wider than 25 mm needs a bevel of 1.5 to 5 mm.
- Each solid is closed, faces outward, and touches or enters another solid of its node, so that a node is exactly one group. Faces of different colour never lie in one plane: keep them 1 mm apart.
- Parts of different nodes never cut into each other in any place they can reach.

## Check and pictures
`blender -b --factory-startup --python-exit-code 1 --python models/rigs/hand-bench/build_under.py`, then
`blender -b --factory-startup --python-exit-code 1 --python models/rigs/hand-bench/check_palm.py -- --only under` must print `ALL PASS`: it reads both finished models, tries their pads for both hands and runs every motion past the rest and past the bench. Run it; don't read or change it. It passes models without hoses, bolts and clips: those are judged on the pictures. Then one sheet, `work/under/sheet.jpg`, 1800 × 1200, plain grey floor at z 0, one sun and a soft sky: all shoes up and the lift at work from (1.2, 1.9, 1.4), with the slotted plates; a shoe close up on its slide, run out; the spider with its pegs close up; the under-frame from below the table's edge.

## Ways of working
Blender slots are scarce: build and check in one Blender start where you can, in the foreground with a long yield, output through `| tail -30`. No whole files printed. Build both, save, check, then go straight on to the pictures. **At most two rounds and four renders** of look and correct after the first `ALL PASS`: compare with `look.jpg` for weight, joints and bolts that hold something. Then stop. End with ten lines at most: triangles and KB per model, what of the lists you left out and why.
