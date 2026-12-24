# L1b handoff: slice 1 built, its storage settled

Branch `swarm/L1b`. **Slice 1 plays:** both side stays (A13, A14), inner shell (A17, A18), inner hatch (A20). Left-leg construction
STEP 23 to 26 of 27, before the kneecap bracket. Proof: `calf_armour_input_test` (real input), `leg_armour_test` (paths, each node drawn once per leg).

**Slice 2:** outer shell LG-410-L (A15, A16), outer hatch LG-460-A with the second hinge pin (A19). Read `L1b.md`, `L1b-access.md` ("Build order" 2),
this page, then `author_leg_armour.py`.

## Facts
- LG-512 is clear: the inner stay crosses no triangle of the harness (parked or run), its clamps or the socket, seated or 0.5 m out.
- Every bolt shows from 26 or more standing places on the leg rig's table and walkways. No calf page asks for the walkways.
- The front stays were never drawn before (no attachment for `shin-left`). They now appear at docking, with both side stays on the right leg.
- The inner stay needs all four harness clamp bolts; the inner shell needs all four latches shut and then holds them.
- All calf parts also wait for the bolted upper-leg beam, so none stands in the fork's or beam's crane way.
- An aimed harness latch that shows and is ready to work beats a connection the hand holds nothing for (`targeting.gd`): the new calf connections hid latch 3. One hidden or still unbolted leaves the bolt holes alone.
- Open behind the bolted stays, latches 3 and 4 answer from 8 of 69 and 14 of 72 places; about 30 really see them. The inner stay's collision boxes are coarser than the stay as drawn.

## Storage now
- LG-155 is in the Legs cabinet; LG-330 leans on the top shelf over LG-125. LG-460-B stands over LG-140, LG-461 under LG-320-L (both pins, so slice 2 needs no place for its own).
- **Stays:** upright on the hall's front, on the ends of the shelving either side of the legs aisle: LG-482-L on `divider_1` (x -8.05), LG-483-L on `divider_2`
  (x -4.0), z -1.05 to -0.6. `END_BAYS` in `author_leg_armour.py`, `end_bays` in `author_workshop_blockout.py`, column type `F` in `part_storage.gd`.
- **Inner shell:** on top of `divider_2`, over its stay, at (-4.0, 2.9, -2.75); its bottom edge is 2.17 m up, its top 3.63. `on` in `STANDS` puts the posts on the
  shelving (`rack_base`). Platform +x 3.15, deck 2.5 m up over the hip aisle. The crossing is at 7.1 m so the platform clears the foot clamp's portal (6.4 m). Keep `up_y` at 6.88: it is
  the parked height, and higher the platform stops the lower gantry closing.
- Nothing of the calf stands in the module stores any more: the floor there is as on main. Every ridden stop was swept with all stock in place; the blocked ends left are
  the ones the test already listed. 85 islands, 25 narrow gaps, the limits.
- **Why not the floor:** beside the heads' stops there is room for one shell (x -7.2 to -6.8, z 12.8 to 14.3), or for two only by closing the way past the head stores
  (0.46 m left). The front plate would not fit either way.

## Places kept for slice 2 and later (measured on the running game's solids; not built)
| Part | Place | Platform |
| --- | --- | --- |
| LG-410-L outer shell, 0.74 × 2.94 × 1.45 | On top of `divider_1`, (-8.05, 2.9, -2.75), over its stay | -x, 3.15 out; x -12.2 to -10.6, deck 2.5. Clear there, at the leg (x 9.4 to 10.9) and on a straight crossing at 7.1 |
| LG-460-A outer hatch, 0.68 × 1.06 × 0.10 | End bay on `divider_3`, 0.76 wide, x -0.55 to 0.21 | by hand |
| LG-480 front stays, two, 0.21 × 2.08 × 0.19 | Same end, 0.44 wide, x 0.21 to 0.65; 2.24 m high, under the signs' 2.4 | by hand |
| LG-400 front plate, 1.67 × 2.95 × 0.40 | On top of `divider_2` behind the inner shell, (-4.0, 2.4, -6.0); 0.24 m over each edge | +x, 3.6 out, `clearance` 1.3, `deck_y` -1.35; clear at the shelf only, its seat isn't settled |

A third deck on top of `divider_1` or `divider_2` (`F5-now.md`) would now share the top with these. The end bays make it unnecessary for LG-480.

## How to add it
- `PLATES`: the second pin is `node="LG-461__001", turned=[0, 0, 0]`. A shell on the shelving takes `on`, `clearance`, `side`, `offset` (see `inner_shell`). A second part on one end goes in the same `END_BAYS` list.
- `build_stages.gd` `leg_trips` and `_leg_build` need the outer shell's trip with the hip clamp closed and the leg clamps open; `leg_rig_input_test` lists the trips too.
- `receiving_error` is in `indexed_leg_rail.gd` 1355.
- Order to regenerate: `author_leg_armour.py`, `author_workshop_blockout.py`, `author_visual_models.py` (runs Godot).
- `leg_armour_test` `PATHS` and `calf_armour_input_test` `CALF` take the new parts; `robot_content_test` counts itself.

## Not proven
Look and feel (nothing rendered or played), above all the shell on top of the shelves; holding a 2.1 m stay; the coordinator's `stage_sequence_test`.
