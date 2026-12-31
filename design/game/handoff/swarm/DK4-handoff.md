# DK4 handoff

## Done
- 4952ecc0d is the first cage merge point in `$SWARM_SCRATCH/DK4/cage.txt`.
  Restore and staged fills draw the ring even without a nut mesh. The fork blocks sight.
  The stands raise the bearer, the short tube takes 110 pixels and a clear climb can cue over the hoist.
- c780a345b adds the oblique floor route and checks both upper nuts. Include this follow-up.
  The 81 draw checks cover partial and tight save loads before release and E through the fork.
  Staging checked the mounted pose at Core dock rails, Shoulder motor and Core delivery.
- f09f92851 and 20120fea6 split the free long bay, keep the head part in its column
  and separate the upright lips. Both shelf checks and storage passed. Core shell had
  664 right and 13 wrong of 756 looks. Fresh and rails had 61 islands and 8 and 7 gaps.
- Pages 18–21 landed in 49d97188d, 046ee5f8e, 4017b4772 and fbde24381.
  One bench step per width. The wide rail fits stocked screws in pairs.
- Pages 22–25 landed in 5419e6f12, a33b9fbfe, 720927486 and 5e8de9569.
  The shutter turns 22.5 degrees, travels 65 mm and presses the contacts 20 mm.
- Pages 26–28 landed in 61af9f833, 47ec43669 and 6b7b794a2. Backing off the bind
  centres each rail by 2 mm. Tighten the nose and withdraw past three frames.
- a562ad9a2, 6ac76a298 and 064f8db09 opened the picker, fixed bench rolling and arm order,
  updated cards and added checks. The eleven steps have 17 passing input cases and
  14 passing cue walks covering 99 objectives and 34 loads. Earlier pages were supplied.
- Passed review rules, chest and core parts, smoke, save roundtrip, picker, contract,
  objectives, completion, manual order 2 and 3, racks, model location writes, cable
  and neck input and cues, and dock.motion(). No new cable pages or accepted model changes.

## Pictures
Offline projections beside dock-together.jpg in `$SWARM_SCRATCH/DK4/`.
- cage.jpg shows the hoops and rods. The rods separate less clearly than in the reference.
- rails.jpg shows 18, 21, 23 and 28. Chairs blend into hoops and the strips are faint.
- motion.jpg uses runtime poses. Four tips appear through the turned shutter. The tool
  rests under the rim on a rear ring bracket. The side view obscures key contact.
  The 2 mm shift is hard to see. The gauge is omitted from the shutter close-ups.

## Open findings and limits
- The mesh audit of 93 seats, ways and carries is red on two causes. Four CH-162 chairs
  overlap CH-152 by up to 2.1 mm, also 1.9 mm on design solids. A flat seat meets a curved bore.
  Four upper H-12080 heads fail the seated sight sample. The actual placement and winding
  inputs passed with the screws started proud and the player crouching. No limits changed.
- No GPU look, exhaustive gauge collision sweep, full player journey, CI or player verdict.
  The hoist climb and automatic bearer were not replayed separately. See the
  [playtest checklist](../../robot-workshop-playtest-checklist.md) for wording and player questions.

## Next in order
1. Resolve the chair fit with the model owner and compare seated sight samples with crouched grip rays.
2. Replay the review findings and rail steps from the checklist. Continue at dock page 29.
3. Keep pages 32–34 waiting for the coil and two-click cable work.

## Questions
- Should the chair have a curved underside or should the cradle have a machined flat?
- Is the sight of the partly inserted screw sufficient if its seated head is hidden?
