# HS1 handoff at the packet context stop

Pages 1–22 are authored. Input coverage reaches page 17 across separate runs.
At that point both sides and the shelf are fitted. The fan has had its first
spin and the box is closed on the bench. Resume at page 18, Box on the shelf.
The old head stays on the robot. No fitting changes.

## Commits

- ce560eb51 and bdbbe8a4e place the complete 40-piece stand after crown retention and move spawn.
- 21a873b48 defines centred lifts, inversion, brace adjustment and spin.
- de3a17ec5 adds 291 pieces, stock locations, seats and manual pages.
- 6a078121e adds both stages before Robot's eye, the travelling hoist, sweeps and ten look places.
- 03a26b407 opens the tub and fan housing, adjusts aim points, clamp, ghost and guard.
- 5f44c785d adds nine input cases and cue walks and updates the eye bench setup.

The floor hook leaves only 115 mm over the gate. Use the local bench hoist.
Tip the inverted base to expose the ring seat before completing the turn.
The fresh floor counted 63 islands and 8 narrow gaps, the supplied frame start 59 and 10.

## Pictures

- $SWARM_SCRATCH/HS1/stand.jpg compares front and rear. The pilot and webs are darker and the stripe brighter.
- $SWARM_SCRATCH/HS1/frame.jpg shows inversion, sides and braces. Holes stand out more and the clamp looks thin.
- $SWARM_SCRATCH/HS1/signals.jpg shows boards, rotor and a supplied finish with cable and keepers. Boards look cooler and the grille hides most blades.

Software projections of imported geometry predate the final clamp and clearance edits.
Colour is approximate with some green artifacts. No in-game lighting, HUD or player verdict.

## Evidence and remaining work in order

1. Fix head_cable_input_test at page 18, STEP 9 OF 13. Aiming at shelf returns “Can't see from here”.
2. Fix head_keepers_input_test at page 21, STEP 12 OF 13. Aiming at draw gives the same refusal.
   Check occlusion and reachable grips from floor positions in tests/kit/head_hands.gd and scripts/head_hoist.gd.
3. Rerun all nine input cases with current prepared starts. Hub, posts, rails, gates, tub, boards and fan
   passed separately during development. Frame passes predate the latest guard and regrip checks.
   Several runs exceeded the routine warning. Keep the 180 s cap. Split if needed.
4. Repeat both frame cue walks and run the three signal walks. Verify look places and continuous access.
   Tests stage feet and catch up held objects. Equipment snapshots alone do not prove full mid-drag saves.
5. Verify full save reloads, shelf aim and stock solids, moving clearances including player and rig,
   cable sweep, and the eye transition. Supplied stage boundaries passed earlier with scratch fixtures.
   Import and five head parts tests passed at the stop. Motion and startup passed on earlier slices.
   The revised eye bench test remains unrun. No full stage sequence or player acceptance.

## Questions

Does the tipped hub expose the ring clearly enough and is free spin legible?
The playtest checklist gives the exact starts. Keep the existing head fitting design untouched.
