# Brief: the hand bench's side arms

This brief is self-contained. Don't open AGENTS.md, skills, workshop state or other documents unless named here.

**You write one file,** `models/rigs/hand-bench/build_side_arm.py`, and by running it one model, `hand_bench_side_arm.glb`, in `models/rigs/hand-bench/output/`, plus pictures in `models/rigs/hand-bench/work/side_arm/`. Change nothing else. Don't commit.

**Look once at** `models/rigs/hand-bench/look.jpg` (the target for finish: the amber carriage and half ring on the mast) and `models/rigs/hand-bench/output/spider-sheet.jpg` (a part of this bench, done as we want it: one casting, round posts, bolts that hold something). `models/rigs/hand-bench/blocks-arm.jpg` shows the rooms as plain blocks: right in place and size, wrong in look.

## The machine
A robot's hand hangs over a steel bench. Its palm plates, up to 49 kg, are carried home by soft holders. Two amber arms do the work from the sides: each rides up and down one front leg of the bench on a chain, runs along the outside of the bench, and carries seven clamps. A clamp sits on a bright three-stage air cylinder, 32 thick, that waits drawn back in a steel sleeve and pushes the clamp in through the bench's side to the hand. The sleeves stand out on the arm's far side, where the player works half a metre away. One bench serves a left and a mirrored right hand, so both arms carry all seven.

**It must read as heavy cast and welded machinery: thick plates with round corners, castings that flare into what carries them, round bosses, bolts at every joint, air lines that lead somewhere. Not a stack of boxes. The limit is generous: spend it.**

## Coordinates
Metres, **(x, s, z)**: x right, s away from the mast, z up from the floor. The model stands in the bench's own metres. The kit writes `(x, y up, z)`: inside the frame below write (x, s, z), axis names `'x'`, `'y'` = s, `'z'` = up. Node places go through `at()`.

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
# a model: kit.reset(); all its nodes, parents first; kit.export("hand_bench_side_arm")
```

Calls: `span(mat, lo, hi, bevel)`, `box(mat, centre, size, bevel)`; `prism(mat, outline, axis, lo, hi, bevel)`, outline (z, s) for `'x'`, (x, z) for `'y'`, (x, s) for `'z'`, hollows in the outline allowed; `rod(mat, a, b, r, n)`; from here on `axis` is a vector: `lathe(mat, base, axis, [(t, r), …], n)`, r never 0; `ring_solid(mat, base, axis, [(t, r), …], inner_r, n)`; `loft(rings, mat, smooth, closed=False)`, rings of equal length from one end to the other, `closed=True` joins the last to the first, for hollow profiles; `sweep(mat, path, r, n)` with `kit.fillet(points, radius, 2)`; `bolt(base, axis, r, h)`, a hexagon for 20 triangles; there are no socket heads, use it for all. There is no cutting: build round a hole from closed pieces that touch. `prism` is always flat shaded and `ring_solid` smooths its flat ends too: set `face.smooth` yourself on the new faces of `p.bm`, true on round sides and on the strips of a rounded corner, false on flat faces, ends and shoulders.

## Places, rooms and moves: `models/rigs/hand-bench/spec_palm.json`
Build only the nodes of `hand_bench_side_arm`; skip the other two models, they are finished. `limits`: triangles from, to, KB at most. For each node `parent`, `at`, `rooms`, `spare`, `most` (triangles) and `move`. **Take every place and size from there: loop over the nodes.** Rooms are boxes [lo, hi] at rest. Every triangle lies whole inside one room or one spare box, and every room is filled to 70 % or more each way. `spare` boxes are for bolts, caps, webs, welds and hoses. `void` boxes stay empty. `_L` nodes are the mirror image of `_R`: one function with a sign.

**At rest** the arms wait at `arm_waits`, stems drawn back, jaws open, the catch shut. The game moves nodes by `move`, always on top of the parent's: `x`, `s`, `z` metres along that axis from rest to work; `shut` the jaw's way from open to shut; `turn` degrees about the line along s through its `at`; `pitch` the chain's pattern repeats after this much.

**Pads.** `pads` named `… side` list where the hand is touched, on the left hand, with every clamp shut; the right hand is the mirror image. The faces there are flat within 0.5 mm, and `nylon` or `bronze`: **the nylon ends exactly at the room's face.** It is 3 to 4 thick and stands on amber behind it. They are listed at work: for the place at rest take off the x and s moves of the node and all above it and the jaw's `shut`, and add `arm_waits` − `arm_works` to z. 640 and 624 are listed on `Arm_L`.

**What slides needs air.** Sleeves, tubes and stems that slide in each other all have 24 sides, are drawn along the same axis in the same direction, so that their corners line up, and keep 0.2 mm or more all round. They fill their rooms to 98 % of the length (`full` lists those rooms). Rods and stems are solid, not tubes. Rods [8] to [11] of `Arm` and the bushes on them have 16 sides, guide pins and their rings 12.

**What fits the triangles.** A closed tube of n sides costs 8n, a rod 4n − 4, a bevelled box about 44. The nodes' `most` add up to more than the model's limit, so not every node can use its own up.

## The nodes, their rooms in order
`yellow` arm, castings and clamp bodies; `steel` sleeves, tubes, stems, rods; `bronze` bushes; `nylon` faces; `graphite` chain and valve block; `rubber` hoses; `slate` caps.

- **`Arm`**
  - [0] **The box arm,** 58.5 × 100, 6 thick. Two C-shaped prisms along s, its top and its bottom, outer corners rounded over 6 in three steps, legs 14 deep; flat plates between them, flush; a cap 6 thick at each end. Two windows straight through in x: s 3.178 to 3.310, 72 high (here the C's have no legs), and s 3.5096 to 3.5576, 60 high.
  - [3] to [6] **The carriage,** cast in two halves round the leg: inner, outer, mast's and hand's wall. It keeps 1 mm off the leg (x .765 to .845, s 2.98 to 3.08) all round. Outer corners rounded over 5, outer top and bottom edges bevelled 2. Four M8 along x hold the halves: heads of radius 7.5 on the outer wall at s 2.972 and 3.088, z ±.115 from the middle.
  - [7] **The lug** on the hand's wall reaches through the slot in the leg. It holds the ends of the chain: one M5 along z on its top end, one on its bottom end, at x .805, s 3.066. Nothing of it comes nearer to the mast than s 3.0545.
  - [30] to [33] **Ribs,** 10 thick, on the carriage's outer wall: the upper two down onto the arm, the lower two up to its underside. Triangles with a hollow curved long side.
  - [8], [9] two rods across the first window, [1], [2] the plates at their ends. [10], [11] two rods on top of the arm, [12], [13] their plates. The clamps of 629 and 627 slide on them.
  - [14] to [29] **Eight sleeves, each followed by its casting,** in this order: 621, 640 twice, 624 three times, 638, 639. The sleeve is a tube of radius 23, bore 21. The casting is a ring of radius 25 round the sleeve over the full depth, and a foot from the ring to the arm's flat face, x .853 to .8985 (624: from .858), 34 wide in the middle, flaring to 50 at the arm, long edges rounded. Its end follows the sleeve at radius 22.5 and never comes nearer to the axis. The one of 638 is a block round the sleeve in the second window. The one of 639 is short and open behind, a bronze bush of bore 16.5, as its stem comes out there: a `steel` key 14 wide sits in the bush on top, its face 14.3 from the axis. Nothing of 624's castings stands below x .8575.
  - *On all sleeves but 639's* a `slate` end cap, radius 25, 6 thick, starting exactly at the sleeve's end, never inside it, three M5 with heads 3.5 high. On the rings of 621, 640 and 624 a clamp screw across the ring.
  - [34] **The valve block:** a finned body with a row of small caps. From it one hose Ø8 runs along the arm at x .910 in each of the two long narrow spare boxes, clipped every 150 to 200. It leaves the block's top or bottom at x .910 and has a path point at s 3.1453, where the boxes meet. A branch Ø6 at x .910 goes straight up or down to the sleeves of 621, 640, 624 and 638 and ends in an air stub on the side facing the arm, 1 into the sleeve's skin, which is 2 thick. Each hose ends at its last branch: s 3.4746 below, 3.5336 above.
- **`Boss_629`,** in the first window: [0] sleeve with cap, [1] cast block round it, [2], [3] bronze bushes on the rods, bore radius 6.3. Nothing stands outside the room of [1] below x .906. **`Boss_627`,** on top: [0] sleeve with cap, [1] two cheeks, x .8455 to .8655 and .8845 to .905, rounded round the sleeve, [2], [3] bushes, [4], [5] webs between them.
- **`TubeA_…`, `TubeB_…`:** the middle stages, plain tubes, radius 20.75 and 18.25, bore 18.5 and 16.25; the inner edge at the clamp's end chamfered. One group each; 640 two groups, 624 three.
- **`Head_…`:** the stem, radius 16, and the clamp's body with the fixed jaw. Bodies are cast: outer corners rounded over 5, a sloped lead-in at the mouth.
  - 621: [0] back plate, [1] fixed jaw, [2] stem. 629: the same. 638: [1] is the upper jaw.
  - 627: [0] back plate, [1] long fixed jaw, [2] a tab on top, [3] bronze peg Ø10 towards the mast, [4] stem.
  - 640, a tray: [0] floor, with an opening in its outer edge for the catch, x .8295 to .845, s 3.2456 to 3.3966; [1] wall on the hand's side, [2], [3] end walls, [4], [5] stems. A hinge pin Ø6 from ear to ear across the opening. Over each stem a half-round boss on the floor's outer edge, radius 17, x .8335 to .845, up to z 2.362.
  - 624, three groups: [0] bronze peg on [5] its own stem, [1], [2] two crossheads on [3], [4] their stems.
  - 639: [0], [1] lower clamp, [2], [3] upper clamp, [4] an upright bar 25 × 40 that carries both, long edges rounded, [5] the foot on its middle, flaring into the bar, [6] the stem, with a flat along its top over the whole length, 14 from the axis: the key above runs on it.
- **`Jaw_…`:** the jaw that opens. 621 and 639 leave their body then: [1], [2] are two guide pins Ø8 on the jaw, running in rings of bore Ø9 between the back plate's three pieces (plate, ring, plate, ring, plate from bottom to top, rings 12 high at 12.5 above and below the middle). The others slide along their body's face. The two of 624 slide on their crossheads: [0] web, [1] slider, [2] lip.
- A short air cylinder pushes each jaw but 624's: show its cap on the body, a `slate` disc 1.2 high with four small screws 0.8 high, on the outside where nothing touches. For this the body is 2 thinner than its room there.
- **`Catch_640`:** the tray's sprung outer wall, one group: [0] wall, [1] a finger up from it, [2] its nose that leans in over the part, with a sloped lead-in. The inner face of [0] stays flat nylon from s 3.249 to 3.3936. It hangs on the hinge pin by round knuckles, radius 8, bore 3.4, only between s 3.2555 and 3.3865, and turns 90° down and outward. A torsion spring round the pin, if it stays in the spare box.
- **`Chain`:** two side plates and 99 plain square rollers of 12 triangles, 6 × 6, the first at z .5295, 19.05 apart. Seen only through a slot 14 wide.

## Rules
- **Materials by name,** those above and `deep_slate`. No textures, lettering or stripes. Large faces stay calm.
- **Round things are smooth shaded** round the side and sharp at the ends: every rod, tube, ring, rounded corner and every prism with 12 or more sides. Edges between flat faces stay sharp.
- Any edge 60 mm or longer between two faces both wider than 25 mm needs a bevel or rounding of 1.5 to 5 mm. A face counts from its one outer side to the other, hollows included.
- Each solid is closed, faces outward, and touches another solid of its node face to face, or enters it, so that a node is exactly one group, but for those named above. Faces of different colour never lie in one plane: keep them 1 mm apart.
- Parts of different nodes never cut into each other in any place they can reach.

## Check and pictures
`blender -b --factory-startup --python-exit-code 1 --python models/rigs/hand-bench/build_side_arm.py`, then
`blender -b --factory-startup --python-exit-code 1 --python models/rigs/hand-bench/check_palm.py` must print `ALL PASS`: it reads all three finished models, tries every pad for both hands and runs every motion past the rest and past the bench. Run it; don't read or change it. It doesn't miss hoses, caps, bolts and springs: those are judged on the pictures.

Then one sheet, `work/side_arm/sheet.jpg`, 1800 × 1200, plain grey floor at z 0, one sun and a soft sky, six pictures: the right arm at rest from outside, (2.3, 4.5, 2.6) to (.9, 3.45, 2.2); its carriage, ribs and valve block close up from outside; its clamps from the hand's side, (−.1, 3.9, 2.45) to (.85, 3.45, 2.2); 627 and 640 run out to work with jaw and catch shut; the tray's catch close up; the clamps of 621 and 624 close up.

## Ways of working
Blender slots are scarce: build and check in one Blender start where you can, in the foreground with a long yield, output through `| tail -30`. No whole files printed. Build, save, check, then go straight on to the pictures. **At most three rounds** of look and correct after the first `ALL PASS`: compare with the two pictures for weight, round corners, joints and bolts that hold something. Then stop. End with ten lines at most: triangles and KB, what of the lists you left out and why.
