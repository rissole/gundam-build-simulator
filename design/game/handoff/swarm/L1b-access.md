# L1b: reaching the last calf parts of the left leg

Measured 2026-12-25, headless, stage `left_leg_dock`, on swarm/L2 at 42021903. Nothing built, nothing played.
Places are a 0.1 m grid of real floors and walkway decks (eyes 1.63 and 0.93 m up, reach 2.35 m). "Seen" means at least
two thirds of the bolt head in plain sight, leg and calf parts counted as blocking. The game's own rule ignores the leg
(`service_access: assisted`): it accepts nearly every place in reach, in every state, so it can't decide this.

| State | Stay bolts (4), places seen each | Plate screws (4), lower / upper pair | Crane's way to the plate |
| --- | --- | --- | --- |
| (a) lowered, roll 0, LOW | **0** of about 1,930 in reach | **0 / 0** of about 1,370 / 1,680; the edge shows from 2 / 47 on the walkway | Rig clear 3 m up. **Braces block it** |
| (b) raised, roll 0, LOW | **0** of about 160 | **0 / 0** of 30 / 154 | As (a) |
| (b) raised, roll 0, HIGH (forced) | **0** of about 180 | **25 / 128** of 59 / 285, standing, 1.7–2.0 m, all of the head, 69–72° off straight-on | As (a) |
| (c) raised, roll 180, table floor | **About 255 standing, 157 crouched**, 1.5–2.2 m | Seen straight-on from below, about 1,300 (one point each) | None: the plate would hang |

- **Stay bolts** sit in a channel of the stay itself, seen only within 18° sideways of straight-on (up to 62° along the leg). No
  walkway gets above the leg, so no roll 0 state works (HIGH while lowered also gives 0). At 180 both stays also have 1 m clear below them, walkways at any height.
- **Braces:** on the real triangles the plate crosses the ankle brace's fixed arm (Y 1.80) at its seat and both knee braces from
  0.04 to 0.28 m out. Sliding them back doesn't help (F2 in `design/legs/build-audit.md`). They must come off the leg (A00), and
  then the lift needs another answer to "braced" (F15): the pinned knee cylinders, which are not built.
- **HIGH at roll 0** is refused only by rule (`_gallery_error`, and `validate` for saves): it was meant for rear-up work. The leg passes
  HIGH walkways through the whole lift without contact; the calf is 1.00 m wide each side and the walkway edge is at 1.65 m.

## Recommendation

**No one state does both.** Split them.

1. **Front stays (A21): state (c), from the table floor under the leg.** This works today: hand fitting has no posture rule; only the
   crane and the braces need the leg lowered and front up. Give the slots `requires_state` (raised, roll 180), or the game
   accepts the bolts through the leg at roll 0. A turnover for two stays alone is a lot of handling, and only the plate needs them, so
   put them in the first rear-up trip (T01, packet L3).
2. **Front plate (A22, A23): raised, roll 0; crane lands it with walkways LOW, then HIGH to screw it.** Not before A00. It is on the way
   to the next rear-up trip (T03), so it costs no extra lift. What must change, all shared with the right leg:
   - Walkways HIGH also at roll 0, fully raised: `_gallery_error`, `validate`, and the refusal checked in `leg_turnover_input_test`.
   - Lowering waits for the walkways ("Lower the walkways from HIGH first."). Today it would run, and the save would then be refused.
   - Walkway levers work while the plate is landed but not screwed. By the code, the crane's "Secure the … before moving the rig." stops
     them now; keep it for lift, roll and clamps.
   - `receiving_error` takes this one load at the raised leg, on a route authored at that height (crane poses are fixed at 2.35 m). Shin, fork and beam
     keep today's rule, or the crane could take the beam out of the closed hip clamp.
   - Keep the platform to the leg's left or right, 1.2 m or more of hook height: clear with LOW; with HIGH only from 4.15 m out.
   - `requires_state` on the screws: both walkways HIGH.

Cheapest alternative, not recommended: screw the plate lowered from LOW. The game would accept it, but no head can be seen, and the braces still block the plate.

## Build order for the rest of the calf

1. **Now, leg clamps closed, walkways LOW:** A13, A14 side stays; A17, A18 inner shell (0.6 m out, then up: clear); A20 inner hatch.
2. **Now, hip clamp closed, leg clamps open, walkways LOW before the shell lands:** A15, A16 outer shell; A19 outer hatch. No longer blocked: 0.6 m out and
   then up is clear, each screw is seen from 181 or more walkway places, the hatch bolt from 370. One change: `receiving_error` takes the shells with the leg
   clamps open while the hip and foot clamps grip. Then the leg clamps close (their nose passes the shell's window with 20 mm to spare) and the hip clamp opens.
3. **L3, first rear-up trip:** A21 front stays, with the rear work (which goes in before the shells, as `build-steps.csv` has it).
4. **After A00:** raise, A22, walkways HIGH, A23, walkways LOW, roll on to the rear closures (A26–A29).

Until 3 and 4 exist, the front stays and front plate keep appearing at docking; the parts in 1 and 2 leave that set.

**Not proven:** play feel; holding a 2.1 m stay overhead; the crane platform beside the side shells; the inner side stay against harness clamp LG-512; the lift
and roll with the new calf parts on (they reach 1.56 m from the roll axis, the walkway edge 1.65 m); anything on the right leg.
Probes: `/private/tmp/claude-501/s/676055554323/scratchpad/L1b/` (`probe.gd`, `brace.py`, `nose.py`, `run.sh STATE`).
