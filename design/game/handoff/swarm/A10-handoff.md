# A10 • Open questions of the left arm

Recover from [Current shift](board.md#current-shift) and [Dispatch and recovery](../../christmas-swarm-plan.md#dispatch-and-recovery) in main. Branch `swarm/A10`, worktree `.claude/worktrees/A10`, from `swarm/AM1` at `c52d0528`. Not pushed. Design only. Bone, elbow, `design/arms/model-briefs/` and `models/` are untouched.

**Settled: five of seven.** No number, piece or page added or dropped.

| Question | Decision | Where |
| --- | --- | --- |
| Roll ring, wiring in the motor | The six coils stand post to post in a ring. The lead has three plugs with a Ø4 pin each, on every second joint. Iron teeth through the coils | [ring.md](../../../arms/parts/ring.md#wiring-in-the-motor), `check_wiring` |
| Wrist rams, jaw lip | Lip 9.5 past the middle of the ball, seat Ø100.1, stud neck Ø20, both rows of screws nearer the ball. The ball is held by 0.85 mm instead of 0.15 | [wram.md](../../../arms/parts/wram.md#the-jaw-on-the-ball), `check_grip` |
| Shoulder motors, eyes | Round seat, and two notches 62.4 wide across the shaft, from the open face to the middle | [motor.md](../../../arms/parts/motor.md#the-eyes), `check_eyes` |
| Wrist boot AR-480 | One model, at rest: 270 high, 279.1 along its folds. Pulled out it is no longer | [wrist.md](../../../arms/parts/wrist.md#the-boot-ar-480), `check_boot` |
| Lip AR-747 | One model, at rest. Its folds stay 1.9 to 96 deep at every bend | [shells.md](../../../arms/parts/shells.md), `check_gaiter` |

**Next, by a fresh lead on this branch**

1. **Hand cart.** Not started. Read [hand_cart.md](../../rig-redesign/hand_cart.md) and `hand_cart.py`, then only the digit covers, thumb flange and palm feet they touch. Prefer changing the cart. The workshop's storage for it is not part of this.
2. **Lines.** Not started. Read [lines.md, Elbow travel](../../../arms/parts/lines.md#elbow-travel), `lines.py` (AR-372) and `lines_fit.py`. Open: bend radius, slack and the cuts of 4553, 4593 and 4604 over 0 to 140°.
3. Rerun `whole.py` and `whole_fit.py`, then ask for a fresh review of the branch.

**What I ran into**

- Coil ends that lap over the next coil block the last coil on its way in. Posts within each coil's own width don't.
- The drive lead can rise 34 mm at most before it meets the bone's gland.
- Ears for the jaw's screws (commit `c27591e2`, put right in the next one on the ram) hit AR-747. Between a rolling Ø120 jaw and the folds of AR-480 there is 0.4 mm. `wram.py` leaves the boot out of its own check: always run `armour_fit.py` too.
- `services_fit.py` failed on this branch before I began, on the arm's own ledgers in the same folder. Fixed.
- To see a check refuse the old state, load the unit from `c52d0528` and pass its pieces to the check.

**Not proven:** strength of the jaw and its screws beyond hand sums, the motor's pull (half of what a separate connecting ring would give), the rubber's real folding.
