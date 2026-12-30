# CS4 handoff

## Done

- ccf1c3470 merged 6d071be04 and kept its motor and joint. The packet followed da278a646 and c9cdfe600. I reviewed the cup diff. The similarly named old checkpoint concerned chamber frames.
- Neck on leaves the neck on the chest. Seat, pedals, motor and joint precede Shoulder cup in the merged order. The right joint stays locked on S. The bare trestles at x −5.5, z 19.685 are free. The western supports keep their shoes. No new pair.
- 5ff8f6e58 moved the spare rim 24 mm and corrected magnet height after finding 13 mm of interference. Updated the old neck location check.
- 6a571460f and 2ee3b7058 added pages 5–6, the box and four screws including two from below.
- b28b53f9b, 339d84f1b and d50e7a60f added pages 7–9, arm cable, junction, hub lead, brake cycle and fourth wall. The junction shares the M8 bank.
- 05f3f8285 added page 10. The crane holds the saddle through all four screws.
- e0663a0f4 added page 11. Turn the wheel 1¾ turns for 105°, lower by the crown eye and approach sideways.
- 6526e772a added page 12 and opened the picker. The hook holds through the fourth M20. Crouching by the mounted cup lowers the eye to 45 cm. Body collision stays unchanged.
- b50279247 fixed saddle tracking, prevented turning while hooked and used the controller crouch in sight checks.
- fd850abd3 separated the plates and brought both forward under the rings. 72cbd3a6c added review positions for pages 5–12. Wording and player questions are in the playtest checklist.

## Pictures

- `$SWARM_SCRATCH/CS4/travel.jpg` shows the magnets, trestles and first and last petal trips. The thin slings are hard to see.
- `$SWARM_SCRATCH/CS4/cup.jpg` shows the bowl, junction, saddle, mounted side and underside beside the approved complete socket. The dome reads well but the accepted recesses are busier and rim screws are small. The saddle looks tight. All four inside heads show from low down. Later socket work is absent by design.
- Both are software projections of loaded meshes with illustrative colours and selected surroundings. In-game appearance and player response remain unverified.

## Checks and limits

- All 14 cup input cases passed across page commits and reruns. Fresh stage saves through Power core shell passed. Final cue walk reached 36 objectives and loaded 19 saves. Picker passed 276 checks and chest parts passed 19 tests.
- Smoke measured 61 islands and 8 gaps, 63 and 9 with inserts and clamps. Storage and racks passed. Both shelf suites passed with zero card misses, 3 wrong core-shell picks in 504 views and 24 wrong booster picks in 924.
- Full meshes in scratch. Flew the rim and resumed aloft in a new process. Pushed each loaded hoist from C2 through the turn at z 22.05, saved near x −3.4, resumed in a new process, turned, pumped, seated and released. Earlier fits and positions between controls were supplied.
- Sampled mesh intersections at physics frames against nearby visible geometry and sampled the player capsule. After the rim correction I found support and seating contacts, wheels on the floor and guidance geometry. Crossings between frames, internal rig contacts and unsampled player collisions remain possible.
- Travel samples preceded later box stock and inside-access collision changes. Rechecked rim, petal and crown inputs with fresh saves. No uninterrupted player playthrough or full suite.

## Next in order

1. Use the saved look positions and checklist for player review of the low screw sightlines and sideways landing.
2. For continuous clearance evidence include the walks between controls and the final collision profiles.
3. Resume after page 12 under the next socket brief. The right cup is bolted on S and the crane is released.

## Questions

- Does “after Neck on” require immediate adjacency? I retained the intervening work because the locked joint is needed on S.
- Is the deeper local crouch comfortable in play? The normal 93 cm eye sits above the 82 cm lip.
