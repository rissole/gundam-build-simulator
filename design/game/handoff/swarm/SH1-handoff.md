# SH1 · Shoulder motor and joint
## Done
- a914514ba merged bfa2f4578 and regenerated the shared assets. The agent settings already matched. 227f00de6 merged the SE7 ready commit cbc99d306.
- Covers and posts → Pilot’s seat → Pilot’s pedals → Shoulder motor → Shoulder joint → Power core shell. Five eye positions per shoulder stage. The cup stays out.
- 010375c8c and 3de192af5 put the sweep before the ring during setup and checked that CH-485 still refuses early placement.
- f1500a5c4 and f58f9ab10 corrected shared counts, controls, picker and coverage. H-08025 has one drawer.
- fc314f1a7, 9a2d02526 and 8edcbd63c split setup, cue walks, manual order and input cases. Split cases divide the old scheduling estimates until CI refreshes them.
- 55e4bbd26 and fec2f3e32 spaced three rings across the same two upper shelves and kept them inside the lip. The island limit fell by one.
- 24a530588 keeps the pauldron rider inside C1 and the head baseplate rider outside. The low crown route meets the shelf before the lift.
- At Shoulder joint, STEP 17 OF 17, “The brake holds”, the pinned right joint stays bolted to S with the fork folded clear.
## Picture
- Existing comparison at `$SWARM_SCRATCH/CS3/shoulders.jpg`. The hollow shaft and gear match. The plate looks busier and the release button is harder to see.
## Verification and limits
- Final data and text review passed with 14 generator checks. Both geometry reviews passed across 27 pages. Each reported ten rack deck warnings. The layout retains six known zone violations.
- Contract, picker, layout, smoke, chest parts, racks, storage, core inventory, parts hall, both aim cases, runner inventory and contracts, and manual objectives passed.
- Shelf centre results in core_shell were 414 correct and three wrong from 448 looks. No card misses.
- Pilot opening inputs, pedal handoff and all 16 shoulder input cases passed before SE7. All six shoulder cue ranges passed after SE7.
- Both crane rides, pauldron and head cue walks, and split manual order and input cases passed. Serial regression batches warned above the routine budget.
- Logs are in `$SWARM_SCRATCH/SH1/`. No full CI rerun, continuous playthrough or in-game visual verdict. Split cue ranges outside the shoulders passed inventory checks only.
## Next
1. Integrate the hash in `$SWARM_SCRATCH/SH1/ready.txt` and check CI, including the split cases. No push here.
2. Power core shell (`./play.command -- --stage=core_shell`), STEP 1 OF 30, “Keel rails”.
## Questions
- No blocking decision. Existing player questions remain in the [playtest checklist](../../robot-workshop-playtest-checklist.md).
