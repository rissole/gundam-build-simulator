# JN3 · Joined chest

## Done
- 8cd06c5ae supplied the cockpit. The old stopped checkpoint changed chamber frames, superseded before this join.
- 6807d034c merged c150fdac5 through shoulder socket page 37. 00c778467 merged a4ef983e9 through the dock power and frame sides.
- af4589c9c merged 3ceb2a372 for both intakes and the hatch. 7f1ece883 merged 7aa8f59f4 for shared hand movements and page checks.
- 418229ace combined stock, chapter generation and picker order. 638ea8085 merged bb1e7a935 from DK7 when its fixes arrived.
- 07eea7236 reserved intake decks and finished the stock changes. Its full hash is in $SWARM_SCRATCH/JN3/join.txt. No new pages or workflow changes.
- Wheels precede the covers, floor precedes dock power, frame sides precede shoulder work and the cage precedes pedals, seat and installation. Intakes and hatch follow. The core follows the hatch and precedes the head. The prepared chest still goes onto the pelvis at Chest delivery.

## Places
- All 1,203 main column positions, 121 cockpit additions and 28 further shoulder positions stayed. Of the later distinct numbers, 94 dock/frame and 115 intake/hatch positions changed. No extra aisle.
- Aisle 1 back holds the two intake box tops and wires. Aisle 2 west takes the hatch panels and seal. East takes the frame plates, hatch parts, dock and intake fittings.
- Aisle 3 west takes the posts, intake frames, skins and nose. East keeps the shoulder, with rails and rods in place of two cabinets. The rear double bay takes both completed intakes, 4.05 m across from the cockpit post rack. The remaining rear slots take strips and frame parts.
- Aisle 4 west shares cockpit drawers and slots with the frame, intake and hatch. Aisle 6 east takes dock stock and five hatch fasteners. The booster aisle's spare east end holds thin intake and hatch pieces.
- The top covers lean 30 degrees. The hatch seal stands 105 mm farther forward, clear of the aisle end. Storage still samples the original long-part rays and also aims at the rubber around each open centre.

## Evidence
- $SWARM_SCRATCH/JN3/joined.jpg shows the reference over two game mesh projections for the cage, socket, dock, intake and hatch. The socket recesses look busy, the dock cables are thin and the hatch seams lose contrast. The socket shows loose hardware in design positions. These views omit workshop lighting, staging and the HUD.
- Passed chest parts (20), layout (10), racks (9), chest pages (10), stage contract (13), smoke (105) and storage (677). The last stock check included 123 intake seal and 72 hatch seal looks. All 2,937 shelf pieces and 79 rack pieces are accounted for.
- Smoke reported 61 islands and eight gaps, 63 and nine with inserts. Six known zone findings remain. Some batches exceeded the routine 60-second warning.
- One supplied run reached Hatch mechanisms with no boundary errors before DK7 and the intake deck move. The final shelf swap was checked by storage. No final staged save reload, player test, route sweep or full equipment clearance proof.
- Runner contracts passed 27 of 28. The cold job forecast reached 923 against 780. No limit changed. Added 32 missing observations from GitHub runs 52875063549 and 52872532521. The 32 newer dock power and frame cases have no GitHub observations yet.

## Next in order
1. Use the single GitHub batch for 07eea7236. See $SWARM_SCRATCH/JN3/ask.txt for deferred checks, especially stage sequence, saves, shelf aim, manual order and individual inputs.
2. Verify the intake send and reload on both decks, dock and socket crane paths, and the shared benches. Retain the branch playtest questions in the checklist.
3. Feed actual batch observations into tools/ci_seconds.py and review job allocation on main. Check runner contracts again before integration.

## Questions
- The privacy scan through 566e01c8d flagged 0. No decision blocks the join. Player visibility of the seals, controls and socket details remains open.
