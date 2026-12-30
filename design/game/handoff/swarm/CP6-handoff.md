# CP6: the chest's skeleton and neck, for whoever goes on

## Where it stands
| Branch | What | State |
| --- | --- | --- |
| main | Cockpit mounts, ribs and spine, shoulder beam, top frame, covers and posts (`chest_mounts` to `chest_covers`) | merged |
| `swarm/CP6-s6` | Neck box (`chest_neck`) and both shoulder stages | goes to main first, after a full run |
| `swarm/CP6-s7` | Neck walls (`chest_neck_walls`): cable tray, side plates, underside cover, window | built and reviewed |
| `swarm/CP6-s8`, on top of s7 | Neck on (`chest_neck_on`): foot onto the chest, neck over it, earth strap | built, **faults open** |

**Open on "Neck on".** The review stopped early: it didn't look at the pages "Neck on" and "Earth strap" itself, and no pictures were judged.
1. "Foot on": on the floor with washers or screws in hand, their places glow, but nothing can be aimed at from there and nothing leads back up. Light the teleporter
   meanwhile, and let the prompt say where from (`tools/chest_neck.py`, `manual_placement_guidance.gd`). The cue walk doesn't see this.
2. The chest lift goes up while the crane still holds the unfastened foot, and the foot leaves its straps. `chest_lift.gd` `start_error` has to ask the crane
   (`keeps(build)` in `floor_hoist.gd` is the pattern). Try the same with the neck.
3. Saved half turned over, the foot loads half turned and seems stuck so: `crane_ride.gd` keeps no `lift_through` progress. Seen in the load and in the code, not played to the end.
4. Smaller: C and W do nothing and say nothing while it turns; the refusal says "neck box" where the page says "Neck".

**Not run on GitHub:** all of both. They passed here once each, before the hoist's last fix was merged in. Run first: `chest_walls_hoist_`, `chest_second_wall_hoist_`, `chest_wall_aside_hoist_`,
`chest_neck_cover_`, `chest_walls_hand_`, `chest_window_hand_`, `chest_foot_crane_`, `chest_neck_on_crane_`, `chest_foot_hand_`, `chest_beam_crane_input_test` (shares `beam_sling.gd`),
both `cue_chest_neck_walls_1` and `cue_chest_neck_on_1`, `axle_ride_test`, `crane_neck_controls_test`, `crane_ride_clearance_test`. Then the full run and the pictures `neck-side`, `neck-cover`, `neck-done`, `neck-foot`, `neck-foot-on`, `neck-on`.

## What comes next
Pages 1 to 8 of the core dock (`design/torso/chest/parts/dock.md`, the "Neck cable" first), while the chest is still low. 22 of its kinds have no shelf yet: get places first; the
models are in `assets/chest/rest`. Then, by `design/torso/chest/direction.md`: core frame, shoulders, back plates, cockpit, front. The last step flies the finished chest onto the waist
and takes the place of today's block (`chest`, "Chest delivery"), never before the chest is complete. Its "Cable line (test)" pages are left out on purpose, and the neck's order
was changed on purpose: foot first, finished neck last.

## How a page is made
1. **Recipe** in `game/workshop/tools/`: `chest_neck.py` (neck), `chest_frame.py` (everything on the chest itself). Pages go into `PAGES`, a stage into `STAGES` (title, last page,
   milestone), crane loads into `CRANES` and `POINTS`, a hoist load into `floor_hoist()` of `author_workshop_blockout.py`. Pieces, order and weights come from `design/torso/chest/parts/`.
2. **Generate** in this order: `author_chest_parts.py` (writes `assets/chest/chest-parts.json`), `author_chest_build.py` (`chest-build.json`, stages, chapters), `author_workshop_blockout.py`
   (`workshop-layout.json`), and `author_lettering.py` if a lettered part changed. Never edit those files. In a conflict take the other side's and generate again.
3. `_pass_base_over` in `build_stages.gd` ends the newest chest stage: move it on.
4. **Tests:** copy the nearest one, list it in `test_inventory.py`, `case_seconds.json` and `run_review.py`, commit its `.uid`. At most 110 s on GitHub. Hoist: `chest_walls_hoist_`.
   Crane: `chest_neck_crane_`. Trolley: `chest_neck_trolley_`. By hand: `chest_walls_hand_`. Wound or turned: `chest_ring_nut_`, `chest_neck_cover_input_test`. Every stage has a cue walk, split by pages if long.
5. Before a push: import, `tests/test_chest_parts.py`, `review_rules.py`, `render_part_images.py --check`, `run_review.py`.

The design's words do some of it: "until two of its screws are in" makes the hoist hold the part (`hoist_hold.py`). In a slot, `wind` makes a part that is screwed or turned home, `stood` says
from which side the hoist brings it. `secured` in a crane route is what has to be fastened before the magnets let go.

## Where things may stand
- **Trestles** (place Q): the nest at (-8.2, 19.6), the neck box at (-5.5, 19.6). They end at x -4.88, where the crane's platform comes down for the booster's axles; further north they are in
  the way of the first axle's pickup. Q is free only once the legs are finished.
- **Riders' platforms** (`beside` in `author_workshop_blockout.py`): south of the trestles, for the spoke north. Check rack, landing and waiting place (`wait`): the spoke's spreader must stay off the teleporter's pad.
- **Floor hoist:** never in the chest's pit. West of it posts of the walkway's stair stand at x -11.94, z 8.90 and 10.66, a metre behind the hoist. At the southern rib foot and knee the post is
  2 cm in the way straight back: come in about 6° aside (4 to 8 is free, the trolley blocks the other side). The rear track beams come in at 18°.
- **The chest is worked on low.** Reach is 2.35 m: the foot's four screws go in from the crane's platform, pins and strap from the floor. No new platform, no exception to the reach.

## Traps
- **A way in may lean** (the four rib knees): the hook hangs over the part's line at that height, not over its seat (`_centre_for_descent` in `floor_hoist.gd`).
- Nothing that plans a trip may run in `manual_state()` or a `controls()` row: they are asked on every manual check.
- A crane that lets go stays where it is. Work under its hook needs a `ride_clear` row on the page (`CLEARED`).
- An aim point inside a bore or a pin is hidden from almost everywhere: put it in the mouth (`AIMS`).
- `Staging.fill` with an empty list fills the whole build.
- Two paints on one plane fail `workshop_paint_test`: 2 mm apart is enough.
- The runner also fails a case for an `ERROR:` in its log: judge with `run_regressions.py --only NAME`. Without the stage's saved start, `axle_ride_test` fails its first check.
- Look who inherits a test before you change it. A move of the trestles needs `axle_ride_`, `crane_teleporter_`, `crane_ride_clearance_`, `chest_turn_brake_input_` and `workshop_smoke_test`.
- `swarm/R1` is never merged: copy the file.
