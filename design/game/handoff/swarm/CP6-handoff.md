# CP6: the chest after its base

Branch `swarm/CP6`, from main `1c620b21`. Goes on from [CP1](CP1-handoff.md) (how the base's pages are written) and [CM1](CM1-handoff.md) (how a kind gets its shelf).

## The pages up to the end of the skeleton
484 pieces. All of them are stocked, on shelves or racks, already: no shelf is missing. H hand, T parts trolley, F floor hoist, C crane. A number is pieces.

| Slice, stage | Pages, in order | Missing |
| --- | --- | --- |
| **1 Cockpit mounts** `chest_mounts`, 132 | On the workbench, one mount: base 3, rubber 4, latch body 4, slide and jaws 5, flag and cap 6, pull ring 2 and its first pull, cone 5 and the test stud. The other three the same, or by Swap. Then on the lowered base: 4 mounts, 16 deck screws. All H | Test stud, a small tool |
| **2 Ribs and spine** `chest_ribs`, 80 | Rib feet 8 (F 4, H), spine header 14 (C 2, H), leaning ribs 8 (T 4, H), knees 12 (F 4, H), rear forks 4 (C 2, H), spine foot 17 (C 1, H), column 17 (T 2, F 1, H) | |
| **3 Shoulder beam** `chest_beam`, 66 | On two floor stands: beam 14 (C 1, F 3, H). Over to the ribs by crane, wedges 2, rib caps 8, front ribs 10 (C 2, H), beam back 14 (F 2, H), backpack rails 18 (F 2, H) | **Floor stands, no model**; lifting bar and straps |
| **4 Top frame** `chest_frame`, 42 | Band floors 2 (C), top bands 14 on the stands (C 2, H), bands on 2 (C 2 units, H), cable line (pull), brackets 12 (F 4, H), front rail 10 on the stands (F 2, H), rail on 2 (C 1 unit, H) | The hoist's strap |
| **5 Skeleton closed** `chest_covers`, 72 | Rib covers 12, rail blocks 12, backpack pads 20 (T 2, F 2, H), lifting posts 16 (C 4, then wound), spine covers 12 (T 2, H) | |
| **6 Neck box** `chest_neck`, 36 | On the trestles: nest 9 (F 5, H), top and flange 4 (C 2, H), flange screws 4, spoke 2 (C 1), ring nut 2 (wind), foot and key 4 (T 1, H), walls 11 (C the nest, F 1, T 2, H) | Trestles and shoes as something to build on; lifting bar |
| **7 Neck on** `chest_neck_on`, 56 | Tray 3, side plates 22 (F 2, H), foot up 8 (C, twice), cover 3 (turn), strap 3, front key 3, cable line (pull), window 6, over to the lift (C 1 unit), neck screws 8 | |

- **Neck last, not first** (agreed). Nothing waits for it until the spine covers are on, so the chest grows on the lift first.
- The front ties (14 pieces) wait for the cockpit's ride in, as designed: not in this packet.
- **Models:** the lifting bar is finished on `swarm/R1` (never merge that branch: copy the file). Every magnet and eye place holds on main's final models (`eyes_on_models.py`).

## Slice 1, Cockpit mounts: how it is made
- `tools/chest_mounts.py` is the recipe, `author_chest_build.py` calls it: one definition `chest_mount`, four builds of it, and the base's own pages with the mounts and their screws. Milestone `ready` of the base stays its 215 pieces; `mounted` is what the mounts add.
- `scripts/mount_latch.gd` works the latch and shows the test stud and the finished mount for Swap. All places are seen from straight in front of stand C without a turn (`mount_bench_test`, `mount_latch_test`).
- CH-301 lies in a closed drawer, so a build's first piece can now start in a drawer (`drawer_of`, `target_object`, the cue on the drawer's front).
- The pass-over of the base to `chest_passed` moved from `chest_base_floor` to the last chest stage (`build_stages.gd` `_pass_base_over`). Each further slice moves it to its own stage.
- `assets/rig-kit/test_stud.glb` is copied from `models/rigs/chest-stands/output/`.
- `manual_progress.gd`: of two builds alike in pieces, the one already in its place counts as further on. Without it a load took the manual back to the mount before.

## Slice 2, Ribs and spine: how it is made
- `tools/chest_frame.py` holds the skeleton's pages, crane loads, magnets, solids and stages; `author_chest_build.py` grows them onto `chest_base` after the mounts (`grow`, the same for the base). **The next slices go in there:** add the pages to `PAGES`, a row to `STAGES` (title, last page, milestone), the loads to `CRANES` and `POINTS`, a hoist load to `floor_hoist()` in `author_workshop_blockout.py`, then run `author_chest_build.py` and `author_workshop_blockout.py`.
- A page takes one crane load at most, so header and forks are two pages each, split by side (`SIDED`).
- 201, 204 and 214 stand in aisle 6, where the hoist can't get them by the top: `RELAYED`, by trolley to the hoist.
- The hoist and trolley reach every place from beside the pit. Pushed over its edge with the base down they say "Go round the pit" (`chest_lift.gd` `pit_error`), so nothing on wheels ever stands on the chest's floor.
- `chest_lift.gd` `start_error` asks for the height the load's own place needs, once the player tries that load. Up is held while the magnets still stand on a load (`chest_ribs_crane_input_test`).
- **The hook is flown off after the spine foot.** The empty crane stays where it let go, and the spine goes up right under it. New manual command `ride_clear` (`service_crane.gd`, `crane_ride.gd` `clear_beam()`, `clear()`; phase `cleared`), given to a trip by a place in `chest_frame.CLEARED`. Any later trip with work under its hook gets one too.
- `manual_objectives.gd` `evaluate`: a row proven by its `completed_by` also ends the page's crane scope. Without it a page with a trip and hand pieces went back to "Teleport to crane" once the crane had its next load to fetch (`manual_completion_test`).
- `manual_placement_guidance.gd`: with a part in the hands that can't go in yet, the machine the page waits for stays lit.
- `floor_hoist.gd`: a part pumped up to 0.30 m too high still goes down onto its place; a part whose drawing is larger than its solid counts as lying on the trolley. `parts_trolley.gd`: what the hoist takes on from the trolley rides upright, eyes up.
- The stage passes the chest over (`_chest_grown(..., true)`); the next slice takes that `true`.
- Tests: `chest_ribs_crane_`, `_hoist_`, `_trolley_`, `_hand_input_test`, `chest_spine_hand_input_test`, `cue_chest_ribs`.
- To try one on this Mac without the runner's limit: make the saves once with `tests/kit/stage_fixtures.gd` (its two environment variables) and start the test by itself.

## Slice 3, Shoulder beam: the floor stands
Merged with their finished model (`output/chest_stands.glb`). `models/rigs/chest-stands/spec.json`: `place`, `rise`, `solids`, `holes` (cut the floor's picture there, leave its collision whole), `pedal` (hinge node, +4 degrees), nodes Ground, Stand_L, Stand_R, Pedal. They lie flush at rest and rise 0.844 on one press. No rising with the player on a pad ("Step off the pad.") or under the hoist or trolley; no sinking under a part. Solids go on `ChestLiftFixed` or a body of the lift, so the island count stays.
