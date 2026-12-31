# JF1 · Joined chest repairs

## Done
- Began at 3f9d8a806. The old checkpoint 23d846cf3 split the chamber checks and added a rough rig. Later chamber work superseded it. No pages or merges.
- b49ddffe1 moves the wide rail to bench 2 before D is occupied. Plain wheels stay on G and H.
- 083e91084 guides both cradles in from behind before lowering. d81196706 puts both ring riders 2.6 m east of the hook.
- ac8de4b09 aims at the CH-702-R drawer centre. 76d6b95d7 expects cockpit panels before pedals and Back hoop after them.
- 0b1ba8c70 accepts an identity-specific compatible rest after transfer, excluding active rigging. The owning machine still checks its stroke.
- 899ae94fc separates crane validation failures from route failures. flange_1 is a legitimate next trip after the chamber swap. The old log also showed successful clamp resume despite failed standalone validation.
- b829d30d2 reads the axle refusal from its own visible line or banner. 75e3d0c4b fixes the missing shutter stroke in the game. 7dd26e071 fixes the incomplete thread fixture in the test.
- 65c183ed0 passes the finished cockpit over with the supplied chest on later starts. The cockpit on its track occupied the head hoist lane.
- 12e42a61d recesses the rod 3 mm inside the lower plate. 3d214f225 refreshes its catalogue fingerprint.
- 90eba7666 moves nine stops to the actual mesh, seats two dock parts deeper and swaps C-12030 with H-10020.
- 3a96e8645 gives the two posts and common link pin single suffixes, moves the fan harness to hand carry and refreshes the cards. Drawing numbers stay on the meshes.
- 398004631 supplies the retained hatch strokes in the manual fixture. bd079cc93 exposes each stage to the data reader. c41ff7898 and 14e6142e5 cover stage wording and checklist notes.
- Chest parts, build, layout, lettering and catalogue pictures regenerated. author_booster_parts.py ran last with no diff. Six known zone findings remain.

## Picture and evidence
- $SWARM_SCRATCH/JF1/ball.png compares front projections of the original and revised game meshes. No visible loss of shape or colour. The lower edge is too thin to judge paint from here. No separate approved ball picture was named.
- Passed the two staged fixtures, wide rail, front and rear cradle, shutter, deep aisle west and hand motion. Cues passed for rails 3 and 6 and both halves of cage 2. Smoke passed 105. No player test.
- The wording scan had zero new or stale hits. Every nonterminal stage had a scripted action.
- RED parts_hall_test, one assertion in 1,626. The two sections now have 6 dividers, 3 bars and 30 lights vs 2, 2 and 46 expected. The five-slot intake bay accounts for four extra dividers and one bar. No limit changed. All 112 rail contacts, depth, drawers and stock fit passed.

## Next in order
1. Run $SWARM_SCRATCH/JF1/ask.txt on GitHub. Check both ring rides at pickup and seat before accepting the east offset. Leave hatch_over and side access to the other lane.
2. Verify pedal reload, loaded crane saves, chamber swap, axle refusal and closing clamps. Check range_foot_test and later stage reloads for the passed cockpit. These are unproved locally.
3. Verify paint, manual completion, content, chest parts, data rules, shelf aim and runner contracts there. Reconcile the fixture count with the actual shelf plan. No local full run.
4. Check older saves that still refer to CH-337-B-L/R and CH-879-L. The new stock uses CH-337-L/R and CH-879-F. No migration was added.

## Questions
- Should the tall-bay check count the five-slot intake separately and derive lights from upper decks? The old fixed counts remain red pending that decision.
- The head lane fix assumes later supplied starts take the completed cockpit away with the chest. Revisit when cockpit delivery becomes playable.
