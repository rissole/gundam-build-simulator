# From the hand bench to the shoulders

Main `7e21bfeb7`, 1 January. [Current shift](board.md#current-shift) · [Dispatch and recovery](../../christmas-swarm-plan.md#dispatch-and-recovery) · [BP1](BP1-handoff.md). Source inventory and proposed checks only. No game changes, test runs, rendered review or player verdict.

## Where the playable arm ends

The [stage picker](../../../../game/workshop/assets/build-stages.json) and [manual](../../../../game/workshop/assets/manual-chapters.json) have 18 standalone entries. All 584 keys in `assets/arms/rest/arm-rest.json` match [whole.csv](../../../arms/parts/whole.csv) in order. The [left arm](../../../arms/parts/whole.md) has 2,447 pieces. Rows 1–434 account for 2,052 including supplied parts. Use row keys for progress. Page numbers diverge at the cart and fingers.

| Stage | Manual pages | Design rows |
| --- | ---: | --- |
| `arm_mast` Arm mast | 17 | Separate handling trial through Hold return. Overlaps the cart, jaws, lifts, elbow and hold. No extra stock or progress |
| `arm_bone` Arm bone | 63 | 1–62. Empty cart and Trestles split the return at 20 |
| `arm_ring` Roll ring | 28 | 63–90 |
| `arm_elbow` Elbow | 8 | 91–98 |
| `arm_frame` Forearm frame | 26 | 99–124 |
| `arm_joint` Elbow joint | 13 | 125–137 |
| `arm_rams` Elbow rams | 36 | 138–173 |
| `arm_lines` Elbow lines | 26 | 174–199 |
| `arm_shells` Forearm shells | 11 | 200–210 |
| `arm_tray` Valve tray | 21 | 211–231 |
| `arm_cooler` Oil cooler | 41 | 232–272 |
| `arm_wrist` Wrist | 19 | 273–291 |
| `arm_ball` Wrist ball | 8 | 292–299 |
| `arm_wrist_rams` Wrist rams | 41 | 300–340 |
| `arm_wrist_power` Wrist power | 16 | 341–356 |
| `arm_palm` Palm | 12 | 357–368 |
| `arm_fingers` Fingers | 37 | 369–379 supplied curled at the post. Play 380–416, starting at `finger+140.12` |
| `arm_grip` Thumb and first grip | 18 | 417–434. Hand bench ends 2.30 m out |

Preserve the independent Robot finger (`arm_finger`), the first supplied digit, three repeat builds with Swap, four separate mounts and the east glove. See [AL9](AL9-handoff.md), [AL15](AL15-handoff.md) and [AL17](AL17-handoff.md).

## First work that can proceed before the backpack flies

1. Continue from `clearHand` to [Hinge outriggers](../../../arms/parts/shells.md), rows 435–438. On both drums and the split form, sling AR-728-R and AR-728-L, feed four H-10515 through the guides with 5 mm showing, lift together and seat all four. Preserve the same screws through `shells.14a`, `hoistPair` and `shells.14b`. Continue through row 489 for 203 pieces total, then restrain the digits, load the rams, haul to 7.80 m, straighten, pin, vent and disconnect through 499. Follow [Cables](CABLES-task.md) before new cable pages.
2. Reconcile the real room before connecting progress. In [build_stages.gd](../../../../game/workshop/scripts/build_stages.gd), `SEQUENCE` excludes all 18. `run_to` installs a mast after orientation and supplies a prefix. [arm_mast.gd](../../../../game/workshop/scripts/arm_mast.gd) hides the cockpit door rack and right arm store and load. Reclaim those spaces only when clear. Preserve the right placeholder's support while needed. Check Workbench 4, hand rails, floor hoist, cart and rider against the occupied hall.
3. Join the existing jobs by completed cue and actual supports. Carry side, kit and slot identity, Swap, tool custody and stopped strokes through `workshop_save.gd`, chapter changes and fresh Continue. Keep standalone starts usable. Audit `tools/author_arm_*.py`, `author_shoulder_motor.py`, the rest ledger, stock and manual generators together. Never consume a supplied digit twice.

## Delivery gate and check order

Keep the compact backpack until both real engines reach Left-arm delivery and reload. Replace the `backpack_hinge` angle and cover checks with the [fitted pack](../../../torso/backpack/direction.md) on the real chest pads, hooked, bolted, plugged, both tops fitted, shut and neutral after the full opening cycle. Keep each old eight-step arm delivery and the eight pauldron steps until its successor works. Trace `_arm`, `_pauldrons`, `author_arms.py`, `author_shoulders.py`, `author_crane_ride.py`, cassette and receiver gates together.

1. **Left socket, 500–501.** [SEATS1](SEATS1-handoff.md) shortened the block's ball under CH-825. Remove and park that cap, three CH-837 pins and their clips. Retain OR-754. Load four W-24 and H-24200 pairs into the carriers. Check the complete AR-164 ball against CH-821. [Socket trial](SK2-handoff.md) already parked the CH-841 halves and R-40 on locked saddles. Follow [A7](../../rig-redesign/mast_rack.md) and `socket_trial.gd` from those exact loads. CH-845 stays empty. Brake the loaded truck low before boarding.
2. **Flight, 502–510.** Follow [mast pickup](../../rig-redesign/mast.md) and [A5](../../rig-redesign/mast_flight.md). Prove both toes under AR-169 and both live stays before freeing the jaws. Clear both gantries. Brake at (14.10, 15, 9.90), extend rider and beam, yaw 180°, lock pitch 15° out. Via Z 19.50 approach (10.257534, 14.708504, 26), then hold the 1.13 m guide stroke to (10.55, 15.80, 26). Keep motor eyes 20 mm short. **The rear stay has only 10 mm to the planning envelope.** Sweep actual boosters, tops, bands, beam and hoses against the restrained arm, yoke, cable, moving deck and rider throughout arrival, retention and empty withdrawal.
3. **Retention, 511–526.** Brake travel, pitch and yaw. Lock cams and heels before releasing magnets. Keep both tongs loaded. Follow [A6](../../rig-redesign/mast_retention.md) for near half to rear first, deep half to front, both pilots before each saddle opens. Slide 590 mm, raise 12 mm, drive four bolts individually from the rope. Check the hidden rear tool and the installed washer and bolt faces 6 mm below parked positions. Latch CH-849 and three leads to CH-839. Prove both AR-264 open before pump start. Raise and pin each eye separately with both clips.
4. **Return, 527–540.** Clamp the tie, support holders, remove restraints, open the hand and draw the bar onto the lift. Restore sleeves, retract toes, reverse the guide and return the crane and truck. Support the straight arm at 18.5° with centred roll. Fit 11 [elbow cover](../../../arms/parts/elbow_covers.md) pieces.
5. **Right, then armour.** Check the right trip independently with the fitted left arm. Lock all four new tongues before withdrawing any old one. The deck turns east. Use X 15.742466 into 15.45. For each [pauldron](../../../arms/parts/pauldron.md), 541–582, balance four stems, lower 300 mm outboard, move inward, retain with four new W-24 and H-24080 pairs before withdrawing stems and fitting noses. Finish the five cover pieces at 583–584. Preserve the head stand and empty neck.

For review, walk changed cues and stock in sequence. Use aimed inputs for each transfer, the rear drive, a missing lock or washer, early release, a blocked return and reboarding. Stop and reload either side of each support change and mid-stroke. Require one owner per part, brakes held, the unfinished action available and no duplicate loads. Prove left through right start first, then both through pauldrons and Head frame. Supplied starts alone establish staging.
