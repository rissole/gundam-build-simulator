# Fix brief: the spider on the hand bench's lift, and round rods

This brief is self-contained. Don't open AGENTS.md, skills, workshop state or other documents unless named here.

**You change one file,** `models/rigs/hand-bench/build_under.py`, in the functions named below, and run it. It writes `hand_bench_under.glb` and `hand_bench_slots.glb` in `models/rigs/hand-bench/output/`. Pictures go to `models/rigs/hand-bench/work/spider/`. Change nothing else. Don't commit.

**Look once at** `models/rigs/hand-bench/look.jpg` (the target for finish) and `models/rigs/hand-bench/output/under-sheet.jpg` (what you are correcting, bottom left). Shoes, slides, hoses, frame and plates are accepted: **they stay as they are.**

## What is wrong
The spider carries a 44 kg part of a robot's hand up through the palm, right in front of the player. Its arms are thin bars that leave black gaps where they meet the hub, one ends in a sharp point under its post, and posts and rods show their corners.

## 1. `spider(a)`: one heavy casting
Draw it new. Places come from `spec_palm.json`, node `Spider`, whose `rooms` have changed. In order: [0] the square tube, as now, with its `yellow` plug; [1] hub; [2] cover; [3] to [10] eight arm pieces, left side then right, each side: hub to eye, eye to front pin, hub to back pin, back pin to lip post; [11], [12] the two eyes; [13] to [18] six bosses, each side: front pin, back pin, lip post; [19] to [24] the six posts in the same order; [25] the lip. All `yellow` unless said otherwise. Metres, (x, s, z), s away from the mast, z up.

- **Hub:** a round casting, radius 50, with 32 sides or more, its top edge rounded over 4. **Cover:** a round `slate` plate, radius 36, 5 thick, sunk 1 into the hub, with six bolts on a circle of radius 27.
- **Arms:** thick tapered castings, not bars. Plan widths: hub to eye 34 → 26, eye to front pin 24 → 18, hub to back pin 34 → 20, back pin to lip post 18. 18 deep all the way. Long edges rounded 2 to 3, with smooth shading. Every arm starts well inside the hub and ends inside a boss. Where an arm leaves the hub it flares out, so that hub, arms and bosses read as one casting with no gap and no black slot from any side.
- **Eyes:** round bosses, radius 14.5, with an open bore of radius 7 straight through. Two pegs slide in them, so no arm may enter the bore: the arm from the hub ends in the eye's wall, 10 from its axis, and the one to the front pin starts there.
- **Bosses:** round, radius 12, 24 sides, top edge rounded over 2. No lower and no further out than their rooms: a block passes 3 mm beside them.
- **Posts:** `steel`, radius 8, 24 sides. On the four pins a black `rubber` cap, radius 9.5, 9 high, its top edge rounded over 1.5 and its flat top exactly at the room's upper face. The two lip posts carry the lip on a round `yellow` foot, radius 9.5, 4 high.
- **Lip:** as now, bevel 2, with its `nylon` face towards the mast exactly at the room's face.

One spare room covers the whole casting: use it for flares, webs and fillets, above the arms' underside and no higher than its top.

## 2. Round things look round
- `peg(a)`: 32 sides, top edge of the nylon rounded over 2. The flat faces that the check touches stay within 0.5 mm of the room's sides.
- `ram(room)` and `cylinder(room)`: keep 16 sides and every size, but shade them smooth round the side and sharp at the ends and along the flat. Now they are flat shaded and show 16 stripes.

## Rules
- Only `kit` calls as the file uses them now, and closed solids that face outward. Each solid touches or enters another of its node: a node is exactly one group. Faces of different colour lie 1 mm apart.
- Every triangle lies whole inside one room or the spare one. Every room is filled to 70 % or more each way.
- Triangles: `Spider` up to 5,000, each peg up to 450. The whole model has gone from 28,180 to a limit of 36,000. **Spend them here.**

## Check and pictures
`blender -b --factory-startup --python-exit-code 1 --python models/rigs/hand-bench/build_under.py`, then
`blender -b --factory-startup --python-exit-code 1 --python models/rigs/hand-bench/check_palm.py -- --only under` must print `ALL PASS`. Run it; don't read or change it.

Then one sheet, `work/spider/sheet.jpg`, 1800 × 1200, plain grey floor, one sun and a soft sky: the spider with its pegs from (.31, 2.91, 1.81) as before; the same from below and in front, (.45, 2.95, 1.10), with the lift up; the hub and its cover close up; a shoe on its rod run out.

Blender slots are scarce: build and check in one start where you can, in the foreground with a long yield, output through `| tail -30`. **At most two rounds of look and correct** after the first `ALL PASS`. End with six lines at most: triangles and KB, and what you left out and why.
