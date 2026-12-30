# HS3 through build.csv page 49

Context stop on swarm/head-stand. Merge blocked. No push.
Read HS3-packet.md and the updated $SWARM_SCRATCH/reports/RVH3-handoff.md through the GitHub list.
The initial ready.txt points to 785ebd3a1. Do not treat it as clearance. Repair hashes are in fix-commit.txt.

## Done

- 502bcb9d0 merged 3b924f2aa. fb1a25d72 shifted the stand and bench +26 mm in x and −94 mm in z to clear the lift.
- 785ebd3a1 split keepers. 529b861d1 corrected the eye entry check. RVH3 reviewed through that commit.
- 809a2fb4e added pages 42–45, jaw trial with the actual borrowed left HD-303 pin, catches and releases.
- e31824999 added pages 46–49 and adjusted the stand again for the rear arms. Seat x −5.728, z 3.858.
- Head arms stays in the picker with 11 pages. Both catches and releases are in, eight arms hang on the posts and 18 seats are pinched. Range finder follows. The top is still absent.
- 9b78969c4 fixed RVH3 item 1. The lead folds through the opening and the plug seats after the housing.
- aa9ab3c33 keeps the held control's prompt until release across machines.

## Pictures and checks

- $SWARM_SCRATCH/HS3/catches.jpg compares the fitted pair with the latch reference and shows the pin trial. The flange hides much of the hook from above and the yellow reads more orange.
- $SWARM_SCRATCH/HS3/hoops.jpg compares the two banks on the posts with the complete top reference. The pinch screws are harder to read. These are isolated software projections. No in-game visual or player review.
- At the first offset the four walks, 15 standing views and surveys passed with 60 islands and 10 gaps. After moving again only the arms-fitted route and survey were repeated, before refining the rear web collider.
- Headless inputs covered the existing pages and new jaw, catches, releases and both arm banks. Fresh processes resumed 22 original strokes, six catch movements and eight hangs from mid-motion.
- Arm sweeps sampled 101 poses each against the installed assembly. Only the posts touched at seating. Repeat cue walks after the web change.
- Fan motion, input and cold resume passed. No wall or board crossing in the revised 101-pose lead sweep. Hub and seats passed the held prompt check. Other machines remain untested. Five head part tests passed at aa9ab3c33.
- Full GitHub run 52704022511 on 529b861d1 had 20 failures. The updated report lists them. Logs remain in $SWARM_SCRATCH/HS3/red. No claim of a green branch.

## Next in order

1. Diagnose those failures by shared cause before new work. Run every listed case by name before renewing ready.txt. Check the runner log even where manual_order_4_test prints PASS.
2. RVH3 item 2. Fit knees first so the front posts stand. Assemble each capped upper rail on the deck and hoist the unit by its centre onto the posts. A design-only trial in $SWARM_SCRATCH/HS3/knees.patch needs runtime work and regeneration. Rebuild stage saves.
3. Item 3. Support HD-785 on the bench through the 15 mm gap and hang HD-747 on the first frame clip before release.
4. Item 4. Hang each lug and seat with its first screw in the same movement. Sweep the remaining screws. Item 5 is covered by pages 42–49.
5. Commit fixes separately and append hashes to fix-commit.txt. Repeat affected input, cue and cold loads, all stand surveys, walks and 15 views at the final offset. Check lift clearance and the player's path. Keep all limits.
6. Resume at page 50, Two lifting beams. Bolt the blocks between cheeks and try a lid stud. Continue through 58. Solve stock space and check trolley headroom before committing lifting paths.
7. Follow up RVH3's hidden grips on resume, inlet spring deflection and first post arrow after merge.

## Questions

No new decision needed. Keep the lift fixed and use existing equipment. The final offset's minimum clearance still needs verification.
