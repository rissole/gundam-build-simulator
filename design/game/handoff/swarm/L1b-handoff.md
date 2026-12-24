# L1b handoff: slice 1 done, slice 2 next

Branch `swarm/L1b`. **Slice 1 is built:** both side stays (A13, A14), inner shell (A17, A18), inner hatch (A20). Left-leg construction
STEP 23 to 26 of 27, before the kneecap bracket. Proof: `calf_armour_input_test` (real input), `leg_armour_test` (paths, each node drawn once per leg).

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
  both ends, so its stand needs that spot free to the west too. Keep clear: the inner thigh plate's platform (x -9.2 to -7.7, z 12.3 to 13.8) and the inner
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
