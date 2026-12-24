# L2 handoff: the turnover works by hand; the calf is not measured

Branch `swarm/L2`. **Done:** the player closes the hip clamp, opens the leg clamps, raises the left leg,
rolls it rear up, sets the walkways HIGH, and brings it all back, by real input
(`leg_turnover_input_test`). **Not started:** the calf measurements ("Also measure" in `L2.md`).

**Reach it quickly:** `./play.command -- --stage=left_leg_dock` ("Left-leg docking"). The leg lies built at the
rig, foot clamp in, braces on, leg clamps closed: the turnover can start at once.

## As built, and where it differs from `design/legs/turnover.md`

| Control | Place | Note |
| --- | --- | --- |
| Hip clamp wheel | rim (17.25, 1.2, 21.21), stand (17.6, 22.0) | Four turns, clockwise closes. Moved 0.24 m toward the rig: the old place was in the assembly aisle. It stands on a drive housing (`HeadstockDrive`) closed up to the parked clamp, because the layout limits had no room for a post of its own. Let go half way, the clamp stays; it saves at the nearer end, like the foot clamp |
| Foot clamp lift chain | unchanged | Held at both ends, W raises and S lowers the leg (5.3 s, 3.5 m of chain a metre). Otherwise it moves the foot clamp as before; W is up in both |
| Leg roll ring | hip clamp column, axis 1.30 m up | Stand on its **left**, 1.15 m back, not the right: there the near pins come down as the leg goes rear up. A whole ring with six pins, so one is always at hand height. The kit's arc three times over broke the 1,500-triangle handle budget, so `full_ring` in `rig_ring.gd` draws it plainly in code: Modelling could make the final one |

Leg in the frame with a hand on the control: chain 96%; ring 83–88%
either way. The hip clamp's cup shows from 60% of the way until the leg's ball hides it; before that its column
hides it. On LOW walkways nobody in the 22 places tried stops the roll or is touched (the test keeps six).

## Not proven

- Feel, look and wording in play. Whether pushing the ring up over the top reads as natural on the way back.
- The right leg by real input. Its refusals and motions run by script (`foot_rig_refusals_test`).
- With the hip clamp open the leg clamps' handle still sends the player to the dock, its present job. When the
  manual teaches the turnover (L3), decide whether it should ask for the hip clamp instead.
- The manual rows and cues are ready (`headstock:grip`, `lift:up`, `roll:180`, `gallery_l:high` and back), but no page uses them.
- `supports_construction` in `indexed_leg_rail.gd` still allows building only at roll 0, lowered: rear work (L3) needs that opened.

## Next: the calf measurements

- Start from the stage above. States by script, as `stages` in the tests does: (a) `stages.head_stroke(rail,"grip")`, then
  `rail.request("clamps")` and settle; (b) `stages.jog(rail,"lift+")`; walkways `stages.gallery_to(rail,side,1)`; (c) `stages.jog(rail,"roll+")`.
- HIGH at roll 0 is refused by `_gallery_error` ("Raise the leg and roll it rear up first.") and by `validate`. The reason in
  geometry was not measured.
- L1's probe does sight and reach: `/private/tmp/claude-501/s/676055554323/scratchpad/L1/probe.gd` (`sight()`, `path()`),
  `calf.json`, `dump.py`. Places named `AnimatableBody3D` are the leg itself, not floors. Its `path()` answers the crane's way in.
- `/private/tmp/claude-501/s/676055554323/scratchpad/L2/run.sh NAME...` runs cases and prints failures. Assets are imported.
