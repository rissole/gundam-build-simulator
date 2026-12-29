# The floor for the hand bench

Settled on 29 December 2026, not in the game yet. Apply it after `BPI4` and `L8` are on main, with the arm mast or later. Hall metres, x east, z towards the gantry. [Bench](../rig-redesign/hand_cart.md), [mast](../rig-redesign/mast_cart.md).

**About to change: 0.91 m, not 0.5.** With the bench pushed in, nobody reaches its east side, where fingers are hung and the right hand is worked on. The mast, its rails and the bench go 0.41 m further west with the workbenches. The hall's rules pass; the game run is still to do ([handoff](../handoff/swarm/WS2-handoff.md)). Don't apply the patches as they are.

![The hall's east end before and after](hand-bench-floor.jpg)

## Settled

| What | Now | Settled |
| --- | --- | --- |
| Workbench 3 | x 18.0–20.6 | **x 17.5–20.1** |
| Workbench 4 | x 20.6–23.2 | **x 20.1–22.7** |
| Stands E, F, G, H | x 18.65, 19.95, 21.25, 22.55 | x 18.15, 19.45, 20.75, 22.05 |
| Hand bench, waiting | – | Frame x 22.845–24.555, z 0.48–2.82 |
| Hand bench, pushed in | – | Same x, z −1.82–0.52; travel 2.30 |
| Its two handles | – | Out to x 22.73 and 24.67, only above 1.45 m |
| Guard on workbench 4's end | – | x 22.70–22.815, z 1.35–2.15, 0.80 high |
| Guard at the crane column's foot | – | x 24.585–24.90, z 0.32–1.40, 0.80 high |
| Its lane, kept clear | – | x 22.815–24.585, z −1.82–3.5 |

Workbenches 3 and 4 go **0.5 m** west, z unchanged. Workbenches 1 and 2 stay. The outline is the [bench brief's](../../../models/rigs/hand-bench/brief-bench.md).

## No rule changes

A gap is under 0.05 m or at least 0.75. The bench's frame is narrower than its handles, so 0.5 m alone leaves 0.145 m to workbench 4 at floor height. **So there are two guards, not one,** each 0.03 m from the frame. The handles pass over both.

- **Guards:** plain slate box steel, two posts and two rails, bolted to workbench 4's end and to the column's foot. No stripes, no text.
- The column's guard starts at z 0.32, so it closes the gap with the bench pushed in too.
- Without a guard on workbench 4 the move would have to be 0.4 m. Then the handles pass 0.07 m over the worktop and touch the chamber ring on stand H.

**Turning work.** A whole finger is 1.35 m long and turns within 0.71 m; the thumb, 1.11 long, within 0.64. Both go in the workbench's long hold, which has 0.80. That ends 0.53 m short of the handles. On stand H, 0.55 round it ends 0.13 m short.

## Openings in the floor

`hangar_dressing.gd` `_floor` draws the floor: 4 m slabs 80 mm thick, over one dark base from 20 to 180 mm down. The hall layout's own slab, `floor`, is hidden and only holds feet up. **It stays whole:** nobody trips in a groove, and the bench's ribs and latch need no collision below the floor.

| Opening | x | z |
| --- | --- | --- |
| West rail | 22.865–22.925 | −1.78–2.57 |
| East rail | 24.475–24.535 | −1.78–2.57 |
| Latch socket, pushed in | 23.64–23.76 | 0.01–0.13 |
| Latch socket, waiting | 23.64–23.76 | 2.31–2.43 |

- They go in the layout as `floor_openings`. `_round_holes` cuts each slab and the base round all of them, as `_round_hole` does for the chest lift's pit. All four lie in the two slabs between x 22 and 26, z −5 and 3.
- The openings go right through both layers, so the bench's model brings the rails and the lined sockets.
- The Foot Bay's painted border (`BayLines`) crosses both rails at z 1.2. Stop it at the lane's edges.

## Walks

- Behind the waiting bench: 1.18 m to workbench 1, 1.15 m to the engine stand. The player leaves west between the workbenches, or south round the engine stand (1.78 m).
- **What it costs:** while the bench waits, nobody passes workbench 4's east end. With it pushed in, that way is 1.77 m wide.
- Loads from aisle 8 come out to z −7.6, then go down x 16.0–16.4, because the arm cart's home (x 17.08–18.40) lies across the old path at x 17.40.
- The chamber ring turns east at z 0.35 or further south. For stand G it turns south at z −0.20: the empty pallet's rest is behind the player there.

## Order

1. [hand-bench-floor.patch](hand-bench-floor.patch), after `BPI4` and `L8`: the two workbenches, the walked paths in seven tests, and the foot jig's old panel out of the zone check (it is no longer in the game). Then run `author_workshop_blockout.py`, `author_foot_build.py` and the first again.
2. [hand-bench-lane.patch](hand-bench-lane.patch), with the arm mast: the floor openings, the zone `arm_mast`, the lane and its guards. The right arm's store stands on the lane until then.

By hand, with the second: leave out the corner mark `foot_mark_1_0` (x 24.5, z 1.3), stop the Foot Bay's border at the lane, model the guards. With the first: camera places `workbench-close`, `bench-stand`, `wall-foot-bay-east` in `look_places.json`.

## For the mast

- **Glove posts:** with the bench pushed in they leave 0.57 m to its frame. Set the west one 0.18 m further out (x 21.85–22.09) and the east one against the wall (x 25.61–25.85). The second also closes its 0.48 m gap there.
- The buttons' post stands 0.67 m from the mast: the mast's own packet closes or widens that.

## Proof

In a scratch run of the game with the workbenches moved, the arm stores out, the mast and cart as plain boxes, and the bench by all 99 boxes of its brief.

- **Rolling:** 116 places over the 2.30 m. Grown by 0.025 m, the bench touches nothing in the hall; by 0.04, only its guards.
- **Hall check,** no rule changed: nothing new with the bench waiting, half way or pushed in, cart home or at the mast, once the glove posts are moved. The first patch alone passes in today's hall.
- **Counts, workbenches moved:** 67 islands and 10 narrow gaps. The limits stay 65, plus 2 for the chest lift, and 10.
- **Counts with the mast there,** glove posts moved: 69 islands and 11 gaps without the bench, 68 and 11 with it waiting, 69 and 11 pushed in. The bench adds none. The eleventh gap is the mast's.
- **Player's body:** all but four checks pass. One jump through the waiting bench ends inside the engine stand, and walking doesn't get him out; without the bench the same jump clears the stand. Two pushes leaning aside failed because the test let the player walk off the bar.
- **Carries:** the parts trolley's two tests and the crane's clearance test pass with the bench waiting. The chamber rings, pump frame and clamp band were not run at 0.5.

Not proven: the bench's controls, `pitch_build_test` (its path is only edited), whole stages, the guards' model, and the look.
