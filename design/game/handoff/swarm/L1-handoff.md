# L1 handoff: calf stays, shells, hatches and front plate

Branch `swarm/L1`. **Done:** the leg rig names the missing part instead of "Finish the leg first."
(`finish_first` in `assembly_model.gd`). **No calf part is built yet:** the calf still pops on whole at docking.

## Measured (2026-12-24, headless; eyes 1.63 and 0.93 m above the floor, reach 2.35 m)

| Step | Result |
| --- | --- |
| A13, A14 side stays | Go. Rig, roll 0: bolts seen from the table floor and the LOW walkways. Outer stay's way out clear for 0.5 m. Inner stay's coarse boxes touch harness clamp LG-512__001 at the seat: check on triangles |
| A17, A18 inner shell | Go. Rig: 0.35 m straight out is clear, walkways LOW or stowed; all four screws seen from the table floor and walkway. Way up to the crane not checked |
| A20 inner hatch | Go. Rig: hinge pin's bolt seen; 0.3 m out is clear. Latch not checked |
| A15, A16 outer shell | **Blocked.** Rig: the leg clamp's nose stands in the shell's window. The clamps open only with hip and foot clamps gripping (`_clamp_error`), and the hip clamp has no player control. Gantry: crane way in is clear 1.0 m out with the fronts open, but three screws can't be seen from anywhere in reach and the fourth only from the top of a bay tower |
| A19 outer hatch | **Blocked** with A15. Gantry: its bolt can't be seen |
| A21 front stays | **Blocked at roll 0.** 0 of about 1,690 eye positions per bolt on table, walkways and floor see any of the four: the shin and the stay's own post hide them. Only standing on the leg does. HIGH walkways are refused at roll 0 |
| A22, A23 front plate | **Blocked** by A16 and A21. Rig: upper screws seen from 19 of about 1,340 places, lower from 46 of about 1,160, the first found on the table floor below the leg: treat as unseen. Gantry: only from on top of the foot |

Not measured: braces against the calf parts (the probe's brace check has a bug: `BoxShape3D.collide`
needs `Shape3D.collide(xform, shape, xform)` order checked), docking and tower moves with the inner shell on,
anything at roll 180.

## Next

1. Build A13, A14, then A17, A18, A20 in `author_leg_armour.py`. Add `shin-left` and `calf-armour-left` to
   `MODELS`; merge groups are `shin_frame` and `calf_armour_shell`; hatches have none. Pages before "Kneecap bracket".
   Side stay `cells`: along the leg 2.367, 2.487, 3.16, 3.24, 3.34, 3.66, 4.01, 4.226; front to back −.339, −.095, .13, .205, .30, .87.
2. The rest waits for the coordinator's ruling. A15, A16 and A19 need the hip clamp wheel, which `build-steps.csv` puts in L2 (T01).
   A21 needs a place to stand, a roll or a model change. If it is ever built, LG-480__001 is __002 turned −/+5.49° about the front axis.

## Storage (coordinator, 2026-12-24)

- Leave aisle 5's empty back-wall column and the west-side back columns (CH and BP pin, key and washer drawers) alone.
- H-24090, S-36140, S-24090 move to the 3 empty drawers in the Legs cabinet, off the single-drawer column at the
  aisle's east mouth (`HALL[0]`), if the steps still work from there. That column goes to the core later.
- Shells and front plate join the plate stands' floor frame. Don't raise a layout limit: stop and report the shortfall in slots and metres.
- Side stays are 1.86 × 1.21 × 0.40 m, 1.21 m the awkward way. No shelf tried yet.

## Files

`author_leg_armour.py`; `author_workshop_blockout.py` 1699–1760 and 214–256; `workshop_zones.py` 305–320;
`author_visual_models.py` 86–123 and 440–500; `tests/kit/gantry_plates.gd`; `leg_armour_input_test.gd`.
Probes, if still there: `/private/tmp/claude-501/s/676055554323/scratchpad/L1/` (`dump.py`, `probe.gd`, `probe2.gd`).
In them, walking places named `AnimatableBody3D` are the leg itself, not floors.
