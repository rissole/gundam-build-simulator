# L1b handoff: slice 1 built but red on GitHub, fix that first

Branch `swarm/L1b`. **Slice 1 plays:** both side stays (A13, A14), inner shell (A17, A18), inner hatch (A20). Left-leg construction
STEP 23 to 26 of 27, before the kneecap bracket. Proof: `calf_armour_input_test` (real input), `leg_armour_test` (paths, each node drawn once per leg).

## Red: run 51599993165 on 90fcb8a5 (every other case passes; neither is fixed)
1. `manual_objectives_test`: the shell's `state_refusal` is over six words. In `author_leg_armour.py` line 146 use "Close every harness clamp latch first.",
   regenerate, and change the same text in `calf_armour_input_test.gd` line 45. `shin_latches.gd` line 88 keeps its own longer line.
2. `crane_ride_clearance_test`: slice 1's storage stands where the head's ridden platforms stop for pickup. **The storage has to move; this is a layout job.**
   - The stops are 5.25 m west of the loads, at x -9.85: `head_left_to_fixture` and `head_right_to_fixture` z 11.29, `head_baseplate_to_fixture` z 13.73,
     `head_crown_to_fixture` z 15.79. With a 1.5 m platform that is about x -10.6 to -9.1, z 10.5 to 16.5. `head_top_to_fixture` (z 9.05) is clear.
   - `head_right` hits fixed shelf structure, so it would be blocked in play. The other three hit a stored component, probably LG-415-L on its stand. That
     is fitted long before the head, but the check names only the first hit, so the frame may block them too. Don't just list them in `KNOWN`.
   - East of the plate stand was tried: it leaves a 1.2 m aisle and the player can't take the stays. Changing the head rides' side changes an accepted
     machine, so ask first.

**Slice 2:** outer shell LG-410-L (A15, A16), outer hatch LG-460-A with the second hinge pin (A19). Read `L1b.md`, `L1b-access.md` ("Build order" 2),
this page, then `author_leg_armour.py`.

## Facts
- LG-512 is clear: the inner stay crosses no triangle of the harness (parked or run), its clamps or the socket, seated or 0.5 m out.
- Every bolt shows from 26 or more standing places on the leg rig's table and walkways. No calf page asks for the walkways.
- The front stays were never drawn before (no attachment for `shin-left`). They now appear at docking, with both side stays on the right leg.
- The inner stay needs all four harness clamp bolts; the inner shell needs all four latches shut and then holds them.
- All calf parts also wait for the bolted upper-leg beam, so none stands in the fork's or beam's crane way.
- An aimed harness latch now beats a connection the empty hand can't fill (`targeting.gd`): the new calf connections hid latch 3.

## Storage as it is now
- LG-155 is in the Legs cabinet; LG-330 leans on the top shelf over LG-125. LG-460-B stands over LG-140, LG-461 under LG-320-L (both pins, so slice 2 needs no place for its own).
- Floor bays (`PLATE_BAYS`, column type `F` in `part_storage.gd`) x -9.0 to -6.4, z 10.9 to 11.5, facing south: LG-482-L, LG-483-L.
- Inner shell stand at (-10.1, 13.2), on the same floor frame. Its platform lands at x -7.5 to -6.0, z 12.5 to 14.0, deck 0.66 m up.
- Limits stand exactly at 85 islands and 25 narrow gaps. Join new posts to the frame with `rack_ties` (`_plate_stand_frame`).

## Slice 2's open layout problem
- **LG-410-L** lies 0.75 × 2.95 m, 1.8 m high. At the leg its platform must hang on the leg's left (-x, about 3.15 m out), and a route has one side for
  both ends, so its stand needs that spot free to the west too. Keep clear: the head stops above, the inner thigh plate's platform (x -9.2 to -7.7, z 12.3 to 13.8) and the inner
  shell's (above). One idea, not tried: raise `deck_y` so each platform passes over the other's load. Zone "stores" ends at z 15.8.
- **LG-460-A** has no free large shelf place. Try a 0.8 m floor bay west of the two (upright it is 0.68 × 1.06 m) before a third deck.

## How to add it
- `PLATES`: the second pin is `node="LG-461__001", turned=[0, 0, 0]`. A stand that lies on its posts and hangs its platform to a side takes `clearance`, `side`, `offset` (see `inner_shell`).
- `build_stages.gd` `leg_trips` and `_leg_build` need the outer shell's trip with the hip clamp closed and the leg clamps open; `leg_rig_input_test` lists the trips too.
- `receiving_error` is in `indexed_leg_rail.gd` 1355. swarm/L2's refusal fixes there are on main, not in this branch: merge main first.
- Order to regenerate: `author_leg_armour.py`, `author_workshop_blockout.py`, `author_visual_models.py` (runs Godot).
- `leg_armour_test` `PATHS` and `calf_armour_input_test` `CALF` take the new parts; `robot_content_test` counts itself.

## Not proven
Look and feel (nothing rendered or played); holding a 2.1 m stay; the coordinator's `stage_sequence_test`.
