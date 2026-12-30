# SE6 · Seat and pedals on batch 60

## Done
- 43fbbafc0 merged 3b924f2aa into swarm/SE1. Resolved all 24 conflicts. Both layouts had identical restraints.
- Retained both sets of stages, chapters, controls, tests, look places and checklist entries. Main supplies the shared crane and lift behavior.
- Regenerated chest stock and build (828 build pieces), manual chapters, layout, chest catalogue pictures and lettering with two headless imports.
- Order runs Shoulder beam → Top frame → Covers and posts → Pilot’s seat → Pilot’s pedals → Power core shell.
- The finished seat stands on the floor by Workbench 2 after the buckle test. The pedal tray rests in the cockpit rack. This end state carries forward from SE5.

## Checks and limits
- Data and text review against 3b924f2aa passed, including 14 generator checks. Layout reported six known zone violations.
- Inventory validated. All ten serial cases passed covering stage contract, picker, layout, chest storage and parts, parts hall, both shelf aim cases, runner contracts and manual objectives. The routine budget warned.
- A single setup from orientation timed out. Split at `left_leg_dock` and `chest_frame` using the project fixtures. No limits changed.
- From the restored Top frame start, supplied progress reached all four boundaries with no stage errors. The chest stayed on the lift for First band floor (1/11) and Rib covers (1/11), then passed off before Back hoop (1/34) and Pistons (1/15).
- Logs under `$SWARM_SCRATCH/SE6/` include review, cases and pages.log. No new review pictures were requested or made.
- Geometry, fresh real-input playthroughs, visual review and CI remain unverified here. No push.

## Next
1. Check integration CI when available. Existing [playtest questions](../../robot-workshop-playtest-checklist.md#pilots-seat-on-the-workbenches) remain open.
2. After the pedals, load Power core shell (`./play.command -- --stage=core_shell`), STEP 1 OF 30, “Keel rails”.

## Questions
No blocking decisions.
