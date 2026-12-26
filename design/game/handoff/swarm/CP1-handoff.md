# CP1: the chest's base becomes playable

Branch `swarm/CP1`. **State (CP2): the stage `chest_base` loads with both side beams in their rack and the crane offers the first trip. No trip has been flown, so no page counts as playable yet.** `keys` is not begun. Scope now: pages `first` and `keys` only.

## Next, in this order
1. **Magnets.** `POINTS` in `author_chest_build.py` still has the old eye threads, so a magnet sits over a hole. Use R1's scan instead: design X Y 0.77 -0.38 and 0.91 0.40, in the beam's own frame (-.06, .05, .38) and (.08, .05, -.40). Check on the mesh that .12 x .12 lies on flat steel there; a tidier pair is welcome. Then run `author_chest_build.py` and `author_workshop_blockout.py`.
2. **Fly both trips by real input** (`leg_armour_input_test`, `inner_cheek`, is the pattern). Not checked: the 90 degree turn on the way, the platform's side and offset beside the rack and the lift (copied from other trips), the landing 0.5 m straight down, the second beam's seat, save and load with a beam on the magnets, Z.
3. **`keys`:** add it to `PAGES` (one manual page, four pieces, by hand). The mallet only as a last slice.
4. Glow on part, place and control; sight and reach from the floor; a `chest_base_input_test` with its row in `test_inventory.py`; `run_review.py`; two pictures by `look_shots.py photograph`; the playtest checklist's section with the new texts below.

## What CP2 built
- `tools/author_chest_build.py` writes `chest-build.json` and the chapter; `chest_base_tasks` in `author_workshop_blockout.py` writes the trips `side_beam_1` and `side_beam_2` from its `cranes`. Order: chest build, then blockout.
- The base is a **parent** (`content.parents`), not a build: the crane carries only those whole. The manual allows **one trip a page**, so the plan's page `first` is two manual pages, "First beam" and "Second beam".
- A support holds one load: `chest_beam_rack_1`, `chest_beam_rack_2`, `chest_lift_bed`, and `chest_yard`, where a new game keeps the first beam unseen. The second waits in `bin` without a shelf. Only `build_stages.gd` `_stand_beams` puts them in the rack; later stages go on without the base.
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

**Where the pieces wait.** Settled on `swarm/W8` (`workshop.chest_racks.places` in its layout), not merged: read that row when it is there. Until then the stage's fixture stands them at the same places, and a new game must not show them. Middle x, underside y, middle z:

| Piece | Turn | 001, 002 ... |
|---|---|---|
| CH-101 | y 90 | (-6.15, .42, 33.41), (-6.15, .28, 33.41): 001 lies on 002, so it goes first |
| CH-102 | 0 | (-4.50, .42, 33.41), (-4.50, .28, 33.41) |
| CH-131 | 0 | y .28, z 33.875, x -11.22, -10.88, -10.54, -10.20 |
| CH-132 | 0 | y .28, z 33.875, x -9.84, -9.50 |
| CH-127 | 0 | (-11.21, .28, 25.545) |
| CH-107 | y 90 | (-5.295, .40, 24.73), (-5.295, .28, 24.73) |
| CH-105 | z 90 | (-6.4725, .22, 24.87), (-6.6575, .22, 24.87) |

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
- **CH-131, spine block, is open:** no flat .12 x .12 on its top. Build it last.
- **The first eye by hand** moves to the hoist's first part, the first CH-107 (`feet`). Actions: first 4, feet 8, the rest as above, 46 in all.
- **CH-134, rear plank,** slides in from behind on the rear floors, way `[[0, 0, 0.6]]`; control "push in, set down".
- **Cockpit mounts (`mounts/deck`) take C-12040,** two a mount, 8 in all; C-12030 stays in `hubmotor` and `sockets`.

Take the files that section names from R1 and run `author_chest_parts.py` before the pages they touch.

## Look at first
- **CH-101 turns 90 degrees** between row and lift. `inner_cheek` changes its turn on the way too; not checked how a ridden flight shows that.
- **Reach.** The frame stands .72 m off the plate, so nobody works from inside it: every place must be seen and reached from the floor round it. Not measured.

## Checks
CP2, on this Mac: `robot_content`, `stage_picker`, `chest_lift_ground`, `manual_objectives`, `manual_completion`, `manual_placement_guidance` and `core_parts` tests pass, and the three generators' `--check`. `stage_fixtures_late` failed once because two of the lead's own runs wrote one fixture file at the same time; the other run passed. No `run_review.py` yet. GitHub's run follows the push.

On 3e0eafc2, slice A: `base.py` passes; `author_chest_parts.py --check` and `author_workshop_blockout.py --check` pass; `chest_assembly_check.py` over all 107 pages exits 0, with only the two causes already known (`neck/cover`, `skeleton/ribcovers`). GitHub's run 51891731200 on 3e0eafc2 failed `test_chest_parts`: it counted the 14 lifting eyes in `base.csv` as pieces. It now leaves `E-` rows out and passes here. Everything else in that run passed; the run of the branch's head follows the push. Not run on this Mac: anything in Godot (both slots were taken) and `author_lettering.py --check`, which stopped for want of its catalogue in this fresh worktree.

## New texts
Stage: "Chest base", "Crane both side beams onto the chest lift." Pages: "Crane the first side beam from the chest beam rack onto the chest lift.", and the same for the second. Refusals: "Raise the chest lift first."; "Set the first side beam on the chest lift first."; "Finish the chest base before you lower the lift." None seen in play yet.
