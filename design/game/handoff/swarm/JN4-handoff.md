# JN4 joined chest

## Done
- 95c7e4f8f joined e8a43505e for sticks, screens and door. 471be7333 joined 76f18c156 for front, roof, back and belly.
- 54559fe5c and 918a873d3 joined the clean frame and shoulder snapshots. When ready, 84f2a1c94 took DK8 764fdc12b and a9bde7cbf took SK4 78e98a77e. Shoulder waiting wins for the ball.
- 4879c36ce puts the sill stroke before the wedges. 22bbefdbf connects the armour sling to the floor hoist.
- f47f45442, 3cb96e786 and 985a7b156 cover stock roots, handed pieces and both forks' proof trips.
- 79 chest stages and 714 existing steps. Both shoulder trials precede the armour. Belly rails precede roof and belly covers precede core shell. Chest and core mount before the head.
- Preserved earlier bin positions. New numbers share spare places in cockpit, chest, core works and shell, leg drives, Legs, Foot 2 and booster engines. Added upright slots at the back of 3W.
- Front clears C1, webs stand west, roof and backs return south. fb4142037 splits CH-605/606/622 onto covers and CH-686/687 onto backs to clear the booster pickup.
- 04c6331fa moved the thin strip rack east along the south wall beside backs, freeing the backpack gap. CH-601-R and CH-924 use long shelves in Legs. Cards regenerated. 60 islands including lift and 8 gaps, 62 islands and 9 gaps with inserts. The smoke ratchet required lowering the base from 59 to 58. No limit raised.
- The branch started at fecf11e8f on the JN3 join. No unfinished tip checkpoint was present. No new pages, accepted model edits or workflow changes.

## Pictures
Compare the drawing above each projection of the game meshes.
- `$SWARM_SCRATCH/JN4/bench.jpg` shows legible grips and latch. Screens hide one another at this angle and the door grooves read more strongly.
- `$SWARM_SCRATCH/JN4/armour.jpg` shows raised rectangular cheeks and stronger nose seams. The roof collar reads as a dark opening. The separated belly gives a poor view of the installed join.
- `$SWARM_SCRATCH/JN4/frame.jpg` shows the clamps on a darker reverse and a clear pinion in shadow. Socket recesses stand out and screws appear detached in the design poses.
- These comparisons leave lighting, assembled appearance, prompts and player reach open.

## Evidence and limits
- The initial make-saves run stopped. After fixes and late merges the same headless stage writer ran in segments from fresh boot, resuming at saved boundaries. The booster pickup first blocked on door stock. After relocation the sequence reached Complete, 133 of 133 saves.
- Chest parts 20, storage 886, racks 9, layout 10, chest pages 10, smoke 110 and stage contract 13 passed. No misses in 1,736 aisle views or the long-part samples. Six pre-existing zone exceptions remain.
- 50add8fc7 releases the assembly check's mesh trees before shutdown. It had been killed after printing OK. The rerun exited cleanly. Routine checks still warned above 60 seconds.
- After the final rack move, replay from booster frame through Complete passed 76 checks. This proves staged progression, including later crane availability. Player input, recipe saves and general save compatibility remain unproven.

## Next
1. Use the final hash in `$SWARM_SCRATCH/JN4/join.txt` for the GitHub batch in `$SWARM_SCRATCH/JN4/ask.txt`. Include picker, sequence, manual order, saves, shelf aim, cues and input. These were deferred locally.
2. Check installed views and real handling at the door, shoulder trials, core lifts and armour returns before treating the join as player approved.

## Questions
- Keep the existing whole-stage boundaries where whole.py interleaves individual operations? The picker and chapters keep the pilot door together before screen 3. No pages were split.
- Are the overlapping screen silhouettes and dark socket details still readable in play? Kept the accepted geometry.
