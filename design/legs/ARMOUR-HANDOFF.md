# Left leg armour: handoff

Thigh: on `main`. Knee: branch `worktree-agent-a03c131b4dc5208d6`, not merged.

**Next:** the kneecap shield LG-300 (see Measured), then the rest of the calf.

**Plate stands:** the four share one low floor frame (0.12 m high), so they count as one obstacle with the right pauldron's stand. Layout: 89 islands and 29 narrow gaps, exactly the limits; any new free-standing stand goes over. `author_workshop_blockout.py` `_plate_stand_frame` makes the frame from the posts (`rack_ties` on `outer_cheek`). The stands themselves didn't move: at x −7.93 instead of −7.83 the inner plate's spreader can't come down.

## Fitted by the player
| Plate | Where | How |
|---|---|---|
| LG-265-L, LG-266-L stays | leg rig | hand, 2 bolts each |
| LG-215-L inner | leg rig | ridden crane, 4 screws |
| LG-155 ×2 knee stops | leg rig, page "Retain the knee axle": after the axle cap, before the knee braces | hand, 2 M24 each |
| LG-330 ×2 bearing covers | leg rig table | hand, 4 M12 each |
| LG-320-L, LG-325-L knee guards | leg rig table | hand, 2 M24 screws each |
| LG-310 kneecap bracket | leg rig, walkways LOW, all braces home | hand, 4 M24; bolts 2 and 4 crouched |
| LG-270-L, LG-271-L rear stays | gantry rear deck | hand, 2 bolts each; lower bolts easiest crouched |
| LG-210-L outer | gantry | ridden crane, 8 screws (4 M36, 4 M24) |
| LG-225-L, LG-220-L rear | gantry | ridden crane, M36 screws |
| LG-260-A, LG-260-B front brackets | gantry front deck | hand, 4 bolts each; the lower ones crouched |
| LG-200 front | gantry, both fronts open | ridden crane; then the lower front shut, 8 screws from its deck (4 M36, 4 M24) |
| LG-125 ×2 neck collar | leg rig table | hand, 4 M24; every half before any bolt |
| LG-240-L, LG-242-L hip lugs | leg rig table | hand, 2 M24 each; before the stays, which cover their bolts |
| LG-482-L, LG-483-L calf stays | leg rig table | hand, 2 M24 each; the inner one after the harness clamps it covers |
| LG-415-L inner calf shell | leg rig table | ridden crane, 4 M36 screws; needs all four harness latches shut and then holds them |
| LG-460-B inner calf hatch, LG-461 hinge pin | leg rig table | hand, one M12 screw in the pin |
| LG-410-L outer calf shell | leg rig table | ridden crane, 4 M36 screws; the hip and foot clamps hold the leg with its leg clamps open |
| LG-460-A outer calf hatch, LG-461 hinge pin | leg rig table | hand, one M12 screw in the pin; then the leg clamps close and the hip clamp opens |

## Still pops on at docking
- Knee: LG-300 (below).
- Calf: front stays LG-480, front plate LG-400, grab rails LG-470, rear LG-420 and LG-430. Where each goes on: [L1b-access](../game/handoff/swarm/L1b-access.md).
- Whole right leg: waits until the left is settled.

## Measured
- LG-210: not at the rig. With the leg clamps released only the foot clamp holds the leg; the hip clamp in note H4 is parked with no player control. Clear at the gantry.
- LG-270/271 and LG-220/225: reach, path and crane clear at the gantry.
- LG-260: a leg travels, rises and hangs with every brace locked. The old beam brace ran through both brackets there: 88 mm of its 56 mm bar in each, 377 cm³ in all. The slimmer one (29 Dec) shares nothing with them. From the gantry's front deck the lower bolts are reached crouched.
- LG-200: 0.99 m deep against a slot of about 0.5 m between the hip and the gantry's lower leaf. With that leaf open it comes down 1.1 m in front of its seat and straight back, clear of the hip, the leg and both brackets. At the rig it covers hip and lower cylinder pins needed for docking.

- LG-155: the beam brace's fixed bar and arm start at Y 5.598, drawn and solid, 21 mm over the stop (2 mm until 29 Dec). The contact pad is unchanged. Its shoe parks at 5.696 and locks at 5.94 (were 5.66 and 6.30 until 29 Dec).
- LG-155 and the knee brace: its drawn sliding pad went through the stop and its bolts over the last 17% of the stroke. It is now smaller (73 × 80 mm, was 130 × 110, no lip), rides 15 mm further back and comes in over the last 12 mm. Drawing only: solids, handle, stroke, lock and refusals are the same.
- Done 2026-12-24 (the real fork is in, `fork_fit_test`): the stops' plates touch its cheeks and their bolts end in its holes. The knee brace's pad now presses on the cheek's front end (Z +0.413 forward, height 5.49–5.55).
- LG-300 stays attached: no gantry or rig place sees its screws. Rig: from a LOW walkway the eye is at 3.11 m; the upper screws show from 3.31 m, the lower ones from 3.76 m; HIGH walkways need the leg rolled to 180. Gantry, with the front thigh armour drawn: 5 places in reach on the 7.0 m deck and 5 on the 3.0 m deck, none sees them standing; one crouched place sees one screw. The aim check ignores the leg's own body, so the game would let it be screwed on unseen from the floor: not used.
- LG-310: clear of both knee braces. The beam braces' shoes, slid back, are drawn 5 mm clear of it since they park at 5.696, but their solids still meet it, so its slot needs them home (`requires_state`) and they then can't be pulled back. With every brace home and the walkways LOW, bolts 1 and 3 show standing, 2 and 4 crouched. The prompt says "Crouch" there, as at the rear stays' lower bolts.
- Knee ram: its beam passes through the thin rods of the parked outer beam brace for a moment as it hoists away, on both legs. On `main` too; not touched.

- Hip end: LG-120's collision solids still include the collar and front lugs (both legs share them), so every beam clearance is checked as if they were on.

## Decisions
- Needs the user's yes: the slimmer beam brace (29 Dec) in place of the accepted one. If it's a no, the old brace needs a way to be parked on the hanging leg before the brackets go on, which breaks today's rule that every brace stays home there.
- Hip pins can't be undone while a gantry plate is on. Landed crane plates can't be undone, like every crane load.
- Outer plate's platform rides on the rear side, the rear plates' on the outer side: other sides hit the orientation stair or the gantry.
- Saves work within this version only. Loading older saves was dropped on the lead's instruction.
- `build-design.md` puts LG-210/220/225/270/271 at the gantry. `build-steps.csv` still has them at the rig: it is generated on another branch.

- Knee cylinders (K06, K07, K09, K10) go in before the guards: put their pages before "Knee guards" (`pages` in `author_leg_armour.py`) and turn the guards' `waits_on` into `requires`.
- Shoulder stock moved to the head aisle so the knee kit fits beside the stays. No new stand.

- The stops belong to `fork_secured` (`KNEE_PAGE` in `author_leg_armour.py`, which replaces that page of the left leg only): the crane holds the fork and the knee braces stay back until all four bolts are in, and the braces go back before a bolt comes out.
- LG-155 is stored on the empty deck above the knee axle LG-140, beside the other knee parts.

## Dead ends
Stands west of the plate stand (platform hits the wall). A diagonal loaded crossing (hits the work lift): follow the lane at z 13. Path sweeps by collision box against a plate's own mates (false hits): `leg_armour_test` uses triangles.

## Tests
- `leg_armour_test` (order, paths, models), `leg_armour_input_test` (stops, stays, inner plate and knee pieces by real aim, crouching with C; knee bolts only from places that really see them; the drawn knee and beam braces past the stops along their strokes), `leg_armour_gantry_test`, `leg_armour_ride_test`.
- On the knee branch `run_review.py`, every author `--check`, and the leg, manual, hall, gantry, crane-ride and smoke cases pass.
- Unproven: `stage_sequence_test`, renders, frame rate, pickup and walk from the real shelf, a real-input ride of LG-220/225 (swept only).

## Read
- `game/workshop/tools/author_leg_armour.py`: `PLATES`, `STANDS`, `document()`
- `game/workshop/tools/author_workshop_blockout.py` `armour_tasks` and `_plate_stand_frame`; `workshop_zones.py`, the `thigh_plate_stand` lines
- `game/workshop/scripts/build_stages.gd` 557-640; `indexed_leg_rail.gd` 435-450, 1299-1365; `leg_rig_interlocks.gd` 30-45; `passive_joint_restraints.gd` 250-265
- `game/workshop/tests/kit/gantry_plates.gd`, `kit/stage_recipes.gd` 1-50, `leg_armour_gantry_test.gd`, `leg_armour_ride_test.gd`
- `design/game/robot-workshop-playtest-checklist.md` from line 95 (open items, new text)
- Regenerate: `author_leg_armour`, `author_workshop_blockout`, `author_orientation`, `author_visual_models`, then import and every author's `--check`.
