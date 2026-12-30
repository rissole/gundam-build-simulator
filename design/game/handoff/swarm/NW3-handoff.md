# NW3 | Mounted neck regression checks

## Done on swarm/CP6-s8
- 2128c2ba9 merged origin/main at dfbace627. Only the board changed. The old unfinished chamber frame checkpoint is unrelated.
- ad5f4ec99 follows the authored Covers and posts chapter and selects End plates in Neck box. The old tests ran into three mounted neck pages and tried the last wall page instead of delivering the plates. Neither failure came from trolley obstruction.
- Both rail covers and both end plates arrived by trolley. Each chapter still reported 11 of 11 steps done with the trolley parked.
- 9a0485f9b checks whether a pocket part fits from the hall floor before requiring the crane return arrow. It needs a free standing position, the exact target and normal access. The deck check remains for inaccessible work.
- Only tests changed in the workshop. No new pages, player text, models, runtime edits or limit changes.

## Evidence in $SWARM_SCRATCH/NW3/
- evidence.png plots the eight successful right ankle clicks and both chapter totals. It is a test diagram. No appearance change or approved picture to compare.
- floor-probe.log reproduced all four old faults. The button glowed while the arrow pointed to a fitting point. click.log records all four washers and four bolts fitted from the floor at 1.33–1.48 m within 2.35 m reach. No deck trip needed.
- three.log and rest.log passed 40 distinct named cases, excluding fixture jobs. All 11 trolley cases, 14 requested leg walks, four neck walks and seven chest_neck input cases passed. The neck trolley counts in both groups.
- The extra chest_foot_crane_input_test passed 87 checks including the deck return. Smoke passed 100, objectives 647, completion 58 and runner_contracts 19. The serial runs warned about the routine budget. Inputs stayed unchanged.
- Headless scratch copy with the three changed tests compared against the committed files. Detailed logs in results/. The large trial copy was removed.

## Limits and next steps
- The click trial staged floor positions and pocket stock. Trolley tests supplied other work and checked the final parking positions. No exhaustive parking sweep, continuous player route, human playtest, rendered game review or full CI run.
1. Use the commit in ready.txt for the full run.
2. Keep the earlier NW2 backpack clearance question separate from these three failures.

## Questions
None for these fixes.
