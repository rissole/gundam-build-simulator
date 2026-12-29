# The floor for the hand bench

Settled on 29 December 2026, not in the game yet. Apply it after `BPI4` and `L8` are on main, with the arm mast or later. Hall metres, x east, z towards the gantry. [Bench](../rig-redesign/hand_cart.md), [mast](../rig-redesign/mast_cart.md).

![The hall's east end before and after](hand-bench-floor.jpg)

## Settled

| What | Now | Settled |
| --- | --- | --- |
| Workbench 3 | x 18.0–20.6 | **x 17.3–19.9** |
| Workbench 4 | x 20.6–23.2 | **x 19.9–22.5** |
| Stands E, F, G, H | x 18.65, 19.95, 21.25, 22.55 | x 17.95, 19.25, 20.55, 21.85 |
| Hand bench, waiting | – | x 22.73–24.67 over its push handles, z 0.48–2.82 |
| Hand bench, pushed in | – | same x, z −1.82–0.52; travel 2.30 |
| Its rails | – | middles at x 22.895 and 24.505, z −1.78–2.57 |
| Its lane, kept clear | – | x 22.58–24.82, z −1.82–3.5 |

Workbenches 3 and 4 go **0.7 m** west, z unchanged. Workbenches 1 and 2 stay.

## Why 0.7

- **The waiting bench stands in the middle of its slot:** 0.23 m from its handles to workbench 4, and 0.23 m to the crane column's foot. At 0.5 the handles are 0.03 m from workbench 4, which is as good as jammed. At 0.6 they are 0.13.
- **Work on stand H has room.** The chamber ring on it is 1.0 m across; turned, it ends about 0.30 m from the bench's handles. At 0.5 that is 0.10.
- **The walk past workbench 3 costs nothing.** The 0.93 m was measured to the foot jig's old panel (x 16.5), which is no longer in the game. Only the zone check still has it. The real walk, to the jig, is 2.18 m (2.88 today).
- **Moving only workbench 4** can't work: it touches workbench 3. **A real walkway** beside the waiting bench takes 1.2 m, past the metre allowed, and puts the two rows far out of line.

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

- Behind the waiting bench: 1.18 m to workbench 1, 1.15 m to the engine stand. The player leaves either way: west between the workbenches, or south round the engine stand (1.78 m).
- **What it costs:** while the bench waits, nobody passes workbench 4's east end. From the mast's buttons to the bar is 17.4 m instead of 9. With the bench pushed in, that way is open.
- Loads from aisle 8 come out to z −7.6, then go down x 16.0–16.4, because the arm cart's home (x 17.08–18.40) lies across the old path at x 17.40. Then along z 0.5, or on to z 3.2 between the rows.
- The chamber ring turns east at z 0.35 or further south, past the cart. For stand G it turns south at z −0.20, not −0.35: the empty pallet's rest is behind the player there.

## Order

The workbenches can move first. The rule needs the arm mast's packet, because the right arm's store stands on the lane until then (`right_arm_store`: the only thing it refuses).

## The rule

The front aisle is a walk between places. East of x 22.55 it leads only to the mast, so it ends there, and the mast gets a zone of its own.

- **Zone `arm_mast`,** rank 2: x 21.7–25.85, z −8.85–0.2, and x 22.55–25.85, z 0.2–3.5. Staging ends at x 21.7. The Foot Bay gives up the second piece.
- **A lane for a machine on floor rails.** Nothing else stands in it. It is 0.15 m wider than the machine on each side.
- **A gap beside a lane may be 0.15–0.35 m.** Such a machine can't close up to its neighbours or drift into them. The player is 0.52 m wide and rests on the edges of a slot that narrow. Everywhere else the rule stays: under 0.05 or at least 0.75.
- This refuses 0.5 and 0.6, and today's layout.
- **The limit of 10 narrow gaps stays.** The bench's two are counted apart, by name, as the chest lift's islands are. This changes a rule the user recorded ("clutter limits never go up"), so tell the user.

## What moves with the workbenches

By itself, once the generators run in this order: `author_workshop_blockout.py`, `author_foot_build.py`, then the first again, which reads the second's output:

- `workshop-layout.json`: both benches, their stands and long holds; crane trips `wedge_1` and `wedge_2`, their landing lamps and the ride beside them.
- `foot-build-content.json`: where the roll actuator, forefoot actuator and junction box lie.

By hand, all in [hand-bench-floor.patch](hand-bench-floor.patch) except the last three:

- `author_workshop_blockout.py` `BENCHES`: 3 at 3.2, 4 at 5.8.
- `workshop_zones.py`: the rule above; the old `foot_jig_panel` goes.
- `tests/kit/layout_limits.gd`, `tests/layout_limits.json`: `lanes`.
- `hangar_dressing.gd` `_floor`: the openings.
- Walked paths in `chamber_carry_test`, `chamber_haul_test`, `pump_carry_test`, `band_carry_test`, `pitch_build_test`, `parts_trolley_floor_test`, `parts_trolley_input_test`.
- The Foot Bay's corner mark `foot_mark_1_0` (x 24.5, z 1.3) lies under a rail: leave it out.
- The Foot Bay's border, as above.
- Camera places in `look_places.json`: `workbench-close`, `bench-stand`, `wall-foot-bay-east`. `wall-pv-shelves-front` stands where the player pushes the bench.

Nothing else is tied to them: the low bed, engine stand, teleporter, shelf aisles, signs, stage list and the other crane trips stay.

## For the mast and the bench

- The two glove posts leave 0.46 m to the bench's handles as it passes: too wide for a slot, too narrow to walk. Set the west one 0.29 m further out. Stand the east one against the wall, which also closes its 0.48 m gap there.
- The buttons' post stands 0.67 m from the mast. That is a new narrow gap too, for the mast's own packet to close or widen.

## Proof

In a scratch copy with the workbenches moved, the arm stores out, and the mast, cart and bench as plain boxes. The bench's box is 1.94 m wide at every height.

- **Hall check** with the new rule: nothing new with the bench waiting, the cart home or at the mast. Half way and pushed in, only the two glove posts.
- **Player's body,** 36 tries, none stuck: walked, crouched, jumped and dropped into both slots from every side, and walking backwards with the bar from pushed in to waiting, leaning left and right, then out through the row.
- **Real carries,** bench waiting and cart home, all pass: both chamber rings to G and H, the pump frame to F, the clamp band to workbench 1, the two widest rings (1.0 m) to the low bed, the parts trolley to the workbenches.
- **Crane:** the wedge rings' ridden trips to G and H, and every trip's ends in the foot stage, pass with the bench waiting. By `mast_place.py`, both arms fly out over it and the arm cart rolls to the mast behind it, 7.3 m.
- **Floor openings:** no drawn floor over any of the four. `parts_hall_test`, `hangar_shell_clear_test` and `workshop_smoke_test` pass.

Not proven: the bench's own shape and controls, the lane count in `layout_limits.gd` with a real machine, `pitch_build_test` (a diagnostic, its path is only edited), whole stages, and how it looks in the game.
