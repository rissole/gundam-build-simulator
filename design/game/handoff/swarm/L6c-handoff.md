# L6c • Thigh pipe clamps (V08)

Read [Current shift](board.md#current-shift) and [Dispatch and recovery](../../christmas-swarm-plan.md#dispatch-and-recovery) in the main checkout after restart or compaction. Check the weekly probe and sticky PAUSE before new scope, dispatch or merge and at least every 15 minutes. At PAUSE, checkpoint_now or 35% remaining, checkpoint safely and stop until explicitly resumed.

Branch `swarm/L6c` from 0e329806. [V08](../../../legs/build-steps.csv) uses the three LG-520 models from [brief 6a](../../../legs/model-briefs/06a-thigh-services.md), six H-12030 bolts and six W-12 washers. The three blocks have separate drawers beside the hoses in aisle 5. Bolts and washers come from their existing shared bins. Fit the upper and rear blocks over the propellant lines and harness, the lower over the hydraulic pair. All six bolts precede the inner thigh plate. The inner stay also waits for the upper clamp's bolts because the block's insertion path crossed the stay at 269 sampled corners.

## Player text and checks

Load **Left-leg construction** (`./play.command -- --stage=left_leg_build`). In **Left-leg construction**, reach each page below.

- **STEP 52 OF 53** “Inner hoses” → “Inner hoses and rear clamp”. “Carry the inner hoses up on the walkway. Tighten the pipe nuts, then fit the hoses and tighten their nuts.” → “Tighten the pipe nuts, fit the inner hoses, bolt on the rear clamp and tighten the hose nuts.” New part and diagram title “LG-520-C · Rear pipe clamp” and “Rear pipe clamp”. Can you see both bolt holes from the raised walkway?
- **STEP 53 OF 53** new “Thigh pipe clamps” and “Bolt the upper and lower clamps over the pipes and harness.” New part and diagram titles “LG-520-A · Upper pipe clamp”, “LG-520-B · Lower pipe clamp”, “Upper pipe clamp” and “Lower pipe clamp”. Can you tell where each side clamp goes with the walkway lowered?

## Evidence

The first rear washer showed from only 1 of 137 sampled standing places within reach on LOW. From HIGH it showed from 34 of 43 and the other from 65 of 65. The hose ride now carries the rear clamp and its two fastener pairs. The delivery cue waits for all four pocket kinds before asking for the lever. No extra ride. The two side clamps go on back at LOW.

The three generators for leg armour, knee cylinders and engine installation reproduced their files byte for byte. The routine geometry and order test passed 15,924 checks. The hose ride passed 61 checks. The side clamps passed 31, including wrong-variant rejection and a saved pair of distinct W-12 identities. Both side clamps showed from every standing place sampled on LOW, 163 upper and 234 lower. Inventory, parts hall, visual model data and engine source tests passed. The cue walk covered the last three pages and six staged loads. Under concurrent load that case took 71.7 seconds, above the 60-second warning. No rendered review or player verdict.

Independent review passed at cfaf46af. Targeted geometry found zero failures in 141 findings with eight existing walkability warnings. Guidance took 53.2 seconds in isolation. The knee transition, saved coupling and hose access tests passed. Their combined serial run exceeded the 60-second warning. [Playtest checklist](../../robot-workshop-playtest-checklist.md#left-thigh-pipe-clamps-and-knee-feed-hoses-2026-12-27).

## Next

The cable guard and knee crossovers stay in `LATER`. V10 and V12 must precede V09. Check the floor sight lines to the hose ends and leads after the guard. V14 still precedes both engines. E03 and E06 follow their respective engines. Use `author_engine_fit.py`'s chapter split to keep staging in sync.
