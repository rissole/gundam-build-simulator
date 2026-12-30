# AL1 · Arm bone

## Done on swarm/arm-bone

- cc26e37ff took arm-base by path including AM32 and kept the newer finger deliveries. No checkpoint was present. Two AR-557 and two AR-569 now come directly from stock. 68c55e350 and 61cb37ccc updated the summaries.
- 1f6f6821c added standalone Arm bone before Arm mast. Load with `./play.command -- --stage=arm_bone`. Rows 1–6 build the box including AR-351. The eight edge screws go in face order at four locked quarter turns.
- 29161ff01 added rows 7–11 including both hoisted halves. 65e3394a1 added rows 12–16 through the parked plug. The cart carries 164 bone pieces plus AR-351. Six lid pieces and seven cap pieces come later.
- 9aaf284d9 added rows 17–19 with the existing cart, hooks, jaws and chain. The same bone hangs upright at 3 m over the docked cart. The chapter ends there. Arm mast and the old delivery arms remain separate.
- 1ec0d95e1 corrected stock separation, cradle clearance and direction cues. fc0e35b88 added moving cable, stage checks and five camera positions. 6f71ac23c grouped identical aisle pickups by face. db9830dd1 recorded player checks and text in the [checklist](../../robot-workshop-playtest-checklist.md#al1--arm-bone).

## Pictures

- `$SWARM_SCRATCH/AL1/compare.jpg` pairs bone-together.jpg with the first load. The cap in the drawing comes later. The ball and steel look darker, small screws lose contrast and the wall relief is stronger than the drawing. Kept the supplied meshes.
- `$SWARM_SCRATCH/AL1/cart.jpg` shows stock and jib, open ribs, parked cable on the cart and the loaded mast. The bracket partly hides the open tub. The thin cable is hard to see against the plate.
- Blender studio views use headless game mesh data, approximate finishes and isolated equipment. No native lighting, HUD or player verdict.

## Evidence

- whole.py, design.py, groups, accept.py solids (874 entries), author_arm_parts.py --complete --check and both finger ledger tests passed. Whole arm totals 2,447 pieces, 527 numbers and 502 component pages. No new shape acceptance for the provisional motor core in AM32.
- Headless keyboard and mouse cases below covered 61 pickups, 165 individual seats, manual cues, arrows and reloads. Logs under `$SWARM_SCRATCH/AL1/` use the case names. Each section supplied its prefix and staged feet for parts. The cart test walked from the bay.
- arm_bone_input_test passed 760 checks including stock separation, partial neck lift, screw stack, plate, wheel and edge screw.
- arm_bone_lugs_test passed 716 including the foot and both suspended bowls. arm_bone_cable_test passed 686 including the ring and interrupted feed.
- arm_bone_lift_test passed 260 including halfway, dock, moving jaws, midair, upright and all 165 restored seats. Layout measured 63 islands and 8 narrow gaps.
- Stage contract, picker, shelf aim, original mast cues, inventory and review data rules passed. No limits changed. Cases ran directly with scratch logs. No full suite, hosted CI, web export or continuous walk from aisle to mast.

## Next in order

1. Inspect bone-rack, bone-ribs, bone-edges, bone-wired and bone-lifted in the native game. Verify aisle walks, close sight lines and a cold start from a suspended load.
2. Check physical support and sweeps of the guided jib, cradle and cable. The jib uses a single fall and guided strokes. Cable slack and hardware engagement are visual approximations. The mast retains its coarse load hulls and temporary castings.
3. Continue at whole.csv row 20, parkCart, returning the cart and stowing the trestles. Row 21 is motor100.1, Bearing block. Retain the lifted bone and defer robot replacement until the whole arm is ready.

## Questions

- Do the grouped pickups keep the remaining aisle walks reasonable?
- Is the compact bay jib clear to operate when the bowl covers the neck, and is the last wheel lock apparent before the flange?
