# HP4 · Eye and range finder

## Done on swarm/head-range

- 13467e840 credits successful Place on the deck, never load recovery. Rehanging restores the eye's tracking, lens and light and the finder's powered prism. With either trip pending, a held part cues only its return.
- 250aec898 tests the supplied Robot's eye start. One set of rings stands on the floor and HD-601 goes from its drawer to G.
- Playing through leaves all eight stands occupied. In the first ten seconds the foot goal is already on page 1, but the marker leads to Chamber rings on G, 27.3 m from the boundary spawn. E Carry and Click Place free G and reveal the foot cue. No extra wording.
- b8caca31a moves the upper cable with the saddle and twists the coil inside the fixed socket. Source models unchanged.
- f1dc895b3 updates arrows in idle physics and draw frames. Hidden grips remain turn targets. Small grips keep the amber edge without the fill. On aim, drag arrows replace the pointer.
- bb5448c88 updates shared aisle stock to 246. No misses, no change to aim limits.
- 9e45f74c5 stands the illuminated target behind the swing. The 900p check gives a 19.1 px spot from range-aim and all six mesh bounds clear the stand radius.
- eec5ffec6 records the review and separates both starts in the playtest checklist.

## Pictures

- $SWARM_SCRATCH/HP3look/sheet.jpg and $SWARM_SCRATCH/HP3look/coordinator.md show the incoming game and verdict. Upright finder, housing, filter, prism ring, drawer start and swing accepted. The screw, catch and target were hard to read.
- $SWARM_SCRATCH/HP4/review.jpg compares both approved pictures with headless game geometry rendered in software. The yellow knob and three cyan arrows separate. The red spot reaches a green centre without the stand crossing the ring. The screw still looks tiny. The bores show more, the fasteners less, and the hot eye rim dominates the darker glass.
- The montage approximates glass, lighting, shaders and outlines and omits HUD. It cannot prove the final in-game contrast.

## Evidence and limits

- $SWARM_SCRATCH/HP4/eye.log and range.log. One continuous input run per stage, 426 and 524 checks. Started at the crown boundary, then from the played eye save. No supplied parts within either stage, no pinned pages, no undo. Posed between floor locations. E, clicks, R and mouse drags went through input.
- Saved and loaded partway through all 19 drags, Test, both carries and after rehanging. Spring returns and gravity still act after loading. Recovery did not finish either trip. The runs preceded final cue and board refinements.
- finalposes.log adds 218 checks with setup between gestures. Both additional R poses advanced each drag from its drawn arrow. All 19 went dark beyond reach. All five reported hidden eye poses showed the turn arc. PC-215 cued only home after both builds.
- Blender triangle checks on exported game meshes with CPU equivalents of the cable shaders. The old HD-602 crossed HD-647/648 at both stops and 47% of Test. Neither they nor HD-601 hit the revised lead at 91 evenly spaced yaw samples plus the 47% yaw. Checked the finder at every degree through 90.
- Persistent contacts already in the drawn meshes include HD-602 with HD-650, HD-659 and OR-169, and HD-663 with HD-662, HD-694 and HD-659. These are at the connections, seal and housing entry. This does not prove continuous clearance or rubber compression.
- wires.log also checks all three HD-693 leads. Only the HD-679 and HD-684 end contacts were found, at every sample. No new contact pair appeared through either sweep.
- Named headless cases passed individually. eye_{start,bench,storage,first_look,worm,focus,iris}_test, range_{aim,hinge,mast,prism,swing}_test, manual_control_guidance_test, manual_placement_guidance_test and shelf_aim_test. The swing case exceeded the routine warning threshold. No full local run.
- Human comprehension, continuous walking with the load, actual post-change GPU rendering and the whole branch on GitHub remain unproven.

## Next in order

1. Capture range-pull, range-aim, range-centred, range-down and eye-lift in game with HUD. Check that the screw and the spot remain visible during the same drag.
2. Run GitHub checks on the combined branch and review the swing warning. Keep the eye and finder together for merge.
3. Play the checklist from both starts. Revisit the drawn socket and seal contacts with the model owner if a rigid clearance is required there.

## Questions

- Does the ring marker alone explain the detour after the crown? Kept it for continuous play and parked the ring only at the supplied start.
- Does the target remain readable when turning to spin the prism? Kept the board fixed to the bench so R cannot swing it across the screw.
