# CP1: the chest's base becomes playable

Branch `swarm/CP1`, with `swarm/FH1` (the chest racks and the floor hoist) merged. **State (CP4): both side beams lie on the chest's own rack from a new game on and fly from there onto the chest lift by real input (`chest_base_input_test`); every row of both pages has its cue (`cue_chest_base`); pictures inspected. Not played by a person.** The next pages go on in `swarm/CP5`.

## Next, in this order
1. **`keys`:** add it to `PAGES` in `tools/author_chest_build.py` (one manual page, four CH-103, by hand). The mallet only as a last slice.
2. The next crane pages take their magnets from the table below, and their places from the rack.

## A piece the crane takes from the chest rack
- `tools/chest_racks.py`: `TRIPS` names its trips in the order the pieces lie; `lies(number)` gives `author_chest_build.py` their middles and turns. The rack then draws no stock of that number: the crane's own bodies lie there. `chest_racks.gd` `loads()` keeps the number's card and prompt on them ("Lift the side beam with the crane.").
- **Two pieces one on the other don't work:** what keeps them apart lies in the crane's way once the upper one is gone. `BESIDE` lays them one behind the other on long bearers (CH-101). CH-102 and CH-107 are still piles (`PAIRS`); behind the side beams CH-102 has 0.40 m of free bed.
- `about` lies the second one half a turn round, as it goes on the lift, so it needn't turn on the crane.
- Each piece a trip puts into a slot has a milestone `<task>_set`, the trip's `secured`. Without it saves fail and the leg rig refuses to move ("Secure the Second side beam before moving the rig.").

## How the base goes
- A stage that starts after `chest_base` passes it over: `build_stages.gd` `_pass_base_over` completes it and puts it in the unseen support `chest_passed`. Its `kept_out` ("passed_over") is all the manual (`manual_progress.gd`) and the crane's save (`crane_save.gd`) ask, through `AssemblyModel.kept_out`.

## Crane magnets of the base
From R1 3093e74a, `CH10-handoff.md`, "Base: final crane lifts". **Own frame** is the part's node in its GLB: x, y up, z, the same for every copy. A magnet may bridge a bolt hole, with 75 % of its face or more on steel.

| Part | kg | Magnets, own frame | On the robot, X Y Z | Borne | Off the middle |
| --- | --- | --- | --- | --- | --- |
| CH-101 | 327 | 0 0.050 ±0.680 | 0.830 ±0.680 11.400 | 87 % | 1 mm |
| CH-102 | 383 | ±0.400 0.050 0 | ±0.400 0.570 11.400 | 95 % | 0 |
| CH-127 | 189 | 0 0.020 ±0.215 | 0 0.770 12.400; 0 1.200 12.400 | 79 % | 2 mm |
| CH-131 | 182 | 0 0.165 ±0.080 | 1.200 -1.040 11.740; 1.200 -0.880 11.740 | 98 % | 5 mm |
| CH-132 | 286 | 0 0.300 0, one | 1.200 -0.960 12.700 | 97 % | 1 mm |

- CH-127's stand in line with the robot's front, not across it, 10 mm over the plate's edge.
- CH-131: the tie rod comes up between the magnets, 2 mm a side. The crane's beam hangs 0.75 over the face or higher; at 0.65 it meets the leg heads.
- First eye by hand: CH-107 on `feet`. Its first foot's two eyes go in and out by hand, the second's come fitted.
- Actions: `first` 4, `cross` 4, `feet` 8, `posts` 8, `spine` 12, `beams` 8, `front` 2; the base 46.

## A crane trip onto the lift, what CP3 learned
- `rig_clearance` 1.5: with less the platform would hang in the floor. The deck stands .07 over the floor at the rack, so the player steps on and off; at the lift .70 to .84, off only, and the crane teleporter brings the player back.
- The platform stands north-east of the load (`side`; the second beam's farther round, it lies deeper in the rack), clear of the rack beside it, of the pendant's post and, at the boarding place, of the upper gantry's band (z 22.8 to 24).
- The way for the rider: in front of the gantry (z 20), west of the left lift, then north to the rack. Straight there, the ride says "Steer the crane round the left lift." (`crane_ride.gd` `_way_round`: a place behind the gantry's line but beside its opening).
- Before the crane comes down, at the rack and at the lift, `_way_down_error` looks for what rolls or lies loose where the platform or load lands, and names it. Fixed things are `ways_clear`'s business.
- While the lift is down the first page's hidden row asks for it (`hide_when_met`), and its Up glows. The teleporter still works: nothing keeps the player from the crane.
- `crane.aside` (all of `author_chest_build.py` `CRANES`): with the manual turned to another trip whose load waits, the crane passes these over, so the core never waits for the base.
- The load keeps the turn it lay in all the way; what lies turned turns evenly while C lands it.
- A part's solid must be open where the lift's keys come up through it (`SOLIDS`), or the landing is refused.

## What CP2 built
- `tools/author_chest_build.py` writes `chest-build.json` and the chapter; `chest_base_tasks` in `author_workshop_blockout.py` writes the trips `side_beam_1` and `side_beam_2` from its `cranes`. Order: chest build, then blockout.
- The base is a **parent** (`content.parents`), not a build: the crane carries only those whole. The manual allows **one trip a page**, so the plan's page `first` is two manual pages, "First beam" and "Second beam".
- A support holds one load: `chest_beam_rack_1`, `chest_beam_rack_2`, `chest_lift_bed`.
- `chest_lift.gd` is now a `CraneParticipant`: it stands the base (`_sync_base`), holds back the trips until it is raised and the first beam is on, and refuses Down while the base lies on it.
- A probe that loads the stage takes about 2 minutes on this Mac.

## Slice A: data
- `base.py`, `base.csv`, `base.md`, `kit.py`, `eyes.csv`, `lift-actions.csv` are taken unchanged from R1's 2ea1c560, so a later merge of R1 meets the same text. The skeleton's and neck's own files are not taken.
- `chest-parts.json` is regenerated: 695 pieces, 169 numbers as before. Changed: CH-129, 133, 134, 136, 137 go to two hands, CH-135 to one, with aluminium's weights; page `strips` has its new control. `kit.py` holds the carry table for the whole chest, so ten skeleton and neck numbers changed their machine (`carry` only). No piece moved.
- Eyes (E-12020) are gear, not pieces: they are in `eyes.csv`, not in `chest-parts.json`.

## How a page gets into the game
1. **Build:** new `tools/author_chest_build.py` after `author_core_build.py`, writing `assets/chest/chest-build.json`: one build `chest_base`, root CH-101__001, pages from `order` where `sub` is `base`, only as far as playable. Load it in `workshop_content.gd` beside `_apply_core`; it also writes chapter `chest_base` in `manual-chapters.json`.
2. **Place:** support `chest_lift_bed`, carried by the lift's `head` body. With the lift raised, a piece at (x, y, z) in `chest-parts.json` stands in the hall at (x - 7.4, y - 10.3, z + 10.4). CH-101__001 is at (-6.57, 1.05, 10.40). An eye at design (X, Y, Z) is (X, Z, -Y) in that file.
3. **Crane:** one entry a piece in the layout's `crane.tasks` and `crane.ride.routes`. Pattern for a single part into a slot: `inner_cheek` in `author_leg_armour.py`. The first beam is the build's root, so its trip is an assembly's (`payload: assembly`, `receiver_support: chest_lift_bed`), like `pelvis`.
4. **Stage:** `chest_base`, "Chest base", group `torso`, in `build-stages.json` and `build_stages.gd` (`core_shell` shows every place). It starts with the lift raised and the plate closed. Tests to extend with it: the files `git diff --stat c7c1be05^ 327a97cd` lists.

**Where the pieces wait:** `python3 tools/chest_racks.py` prints every place (in its rack's own axes), the rest is on the shelves.

## Pages
"Place" is E or click with the part in hand, one piece at a time, as everywhere. All with the lift up.

| Page | From | Moved by | The player | Control that varies | Missing |
|---|---|---|---|---|---|
| first | row A | crane, 2 | flies both beams on with the magnets, nothing else | crane | trips flown |
| keys | aisle 6 | hands | CH-103 x4 over the lift's keys | **mallet**: three blows, the block sinks a step each | the mallet |
| cross | row A, B1 | crane 2, then trolley 3 | lays both cross beams into the dovetails; slides keel and floor plates off the trolley | crane; trolley push | trips; trolley to slot |
| flange | drawers | hands | 8 H-12090, 6 H-20060 | place | - |
| shear | drawers | hands | 4 CH-108 | mallet, one blow | - |
| feet | B1, aisle 6 | hoist 2, trolley 2 | sets the rear feet on their shear keys, slides the front feet's tongues in, taps 2 pins | hoist: pump and valve | FH1 |
| footbolts | drawers | hands | 8 H-20160, sideways | place | - |
| shoes | aisle 6 | two hands | 4 shoes, 4 screws | place | - |
| posts | aisle 6 | hoist 4 | lowers each tube over its blade | hoist's valve, slowly | FH1, its lift pin |
| wedges | drawers | hands | 4 CH-112 | mallet, three blows | - |
| heads, headbolts | aisle 6 | hands | heads, tenons, 4 washers, 4 bolts | place | - |
| rods | aisle 6 | two hands | 2 CH-130, 2 pins | turn in with the mouse, like the eye | - |
| spine | row A | crane 6 | threads blocks and heads on the rods | crane, straight down | trips |
| spinenut | drawers | hands | 2 washers, 2 nuts | turn with the mouse, then it stops hard | - |
| brackets to arms | aisle 6 | hands | brackets, rails, 6 T-nuts, 4 pins, arms | T-nut: a drag of a quarter turn, as the core's lock knob (`coil_winder.gd`, `lock_lead`); pins: mallet | the clamp for an arm |
| beams | aisle 6 | hoist 4 | lays the track beams on the arms' toes | hoist | FH1 |
| gauge to rearfloor | aisle 6, B1 | hands | as `base.md` 22 to 28 | place; cable rings press in | - |
| front | B2 | crane 1, hands | the floor on the gauge bars, step edge, 4 screws from below | crane | trip |

- **Three new hand motions in one script** (mallet, turn in, quarter turn) instead of buttons; the rest exists. The mallet and the turn are this plan's proposal: nobody has played them.
- **Order of work:** first; keys, flange, shear with plain placing; cross; then the hand motions; feet, posts, beams once FH1 is merged. In `order` cross waits for keys, feet for shear.
- **Counts to keep** (`lift-actions.csv`): first 4, cross 4, feet 8, posts 8, spine 12, beams 8, front 2.

## Changes in the base (R1 10c1b9d5, `CH8-handoff.md`)
- **Crane parts get no eyes and no threads: CH-101, 102, 127, 132.** Magnets on, magnets off. `eyes.csv` and `base.csv` still show eyes there: ignore them.
- **The first eye by hand** moves to the hoist's first part, the first CH-107 (`feet`). Actions: first 4, feet 8, the rest as above, 46 in all.
- **CH-134, rear plank,** slides in from behind on the rear floors, way `[[0, 0, 0.6]]`; control "push in, set down".
- **Cockpit mounts (`mounts/deck`) take C-12040,** two a mount, 8 in all; C-12030 stays in `hubmotor` and `sockets`.

Take the files that section names from R1 and run `author_chest_parts.py` before the pages they touch.

## Look at first
- **Reach.** The frame stands .72 m off the plate, so nobody works from inside it: every place must be seen and reached from the floor round it. Not measured.

## Checks
CP2, on this Mac: `robot_content`, `stage_picker`, `chest_lift_ground`, `manual_objectives`, `manual_completion`, `manual_placement_guidance` and `core_parts` tests pass, and the three generators' `--check`. `stage_fixtures_late` failed once because two of the lead's own runs wrote one fixture file at the same time; the other run passed. No `run_review.py` yet. GitHub's run follows the push.

On 3e0eafc2, slice A: `base.py` passes; `author_chest_parts.py --check` and `author_workshop_blockout.py --check` pass; `chest_assembly_check.py` over all 107 pages exits 0, with only the two causes already known (`neck/cover`, `skeleton/ribcovers`). GitHub's run 51891731200 on 3e0eafc2 failed `test_chest_parts`: it counted the 14 lifting eyes in `base.csv` as pieces. It now leaves `E-` rows out and passes here. Everything else in that run passed; the run of the branch's head follows the push. Not run on this Mac: anything in Godot (both slots were taken) and `author_lettering.py --check`, which stopped for want of its catalogue in this fresh worktree.

## New texts
In the [playtest checklist](../../robot-workshop-playtest-checklist.md#chest-base--2026-12-26).
