# BP7 · Lower bell ring, cooling loop, shield and lip

2 January 2027. [Current shift](board.md#current-shift) · [Dispatch and recovery](../../christmas-swarm-plan.md#dispatch-and-recovery) · [Interface](BP5-interface.md) · [Rig](../../rig-redesign/bell.md#rim-work).

Worktree `.claude/worktrees/BProute` on `swarm/BP7`, from `108e4df6d`. Stop before b12. Both engines remain on their carts. The first bell stays on the turntable. Compact Backpack delivery remains next.

- b7 adds the lower seal, ring on a skid, four lift points and twelve separate wedges. The table, crane routes and other two landings share one datum at (7, .075, 2.10). Turn from the floor or the seated ring. The mallet drives each wedge outwards in three taps.
- Evidence under `game/workshop/verification/BP7/`. Local staging uses an isolated copy of BP4’s supplied Booster bell fixture with only the added unfitted stock and empty slots from bell.json (`setup.py`). The previous legs, chest and engines are supplied. No player save, rendered inspection or player feedback. Re-run the verified local branch via the coordinator’s CI and fresh review before merging.
- B7 is checked. Both earlier rides passed again at the relocated table (52 checks in 60.4 s in `ride1.log`, timing warning open). The six ring flights passed the load and interference study in `interference.log`. Work from `game/workshop/tools/{author_bell,bell_mouth,bell_crane}.py` and `scripts/bell_table.gd`. Regenerate the bell and layout, inventory images and lettering together.

## Lower bell ring

New stage 148 and chapter **Lower bell ring** (`./play.command -- --stage=booster_bell_mouth`). Picker change “Seal the tube ends, land the lower ring and drive the wedges.” → “Fit the seal over the tubes, land the lower ring and drive the wedges.” Opens at STEP 1 OF 2 “Lower ring”. “Lower the seal over the tube ends from the mobile platform. Take the crane and land the ring.” STEP 2 OF 2 “Wedges”. “Turn the rim to bring each tongue close. Tap a wedge out through each slot.” New labels “BP-266 · Lower tube seal”, “BP-267 · Lower ring”, “BP-268 · Wedge”, “Wedge”, “Tap the wedges through”. New refusals “Fit BP-266”, “Return the lower ring to the rack.” and “Tap the wedges through.” Platform question for step 1 — can you see the seal and guide it over the tubes while raising the deck?

Local evidence under `verification/BP7` in `make1.log` (38 stage checks), `pages.log` (11 data checks), `mouth3.log` (30 input checks), `lower1.log` (26 crane checks) and `cue7a.log` (10 objectives with 8 reloads). Timing warnings remain open for the 68 s input and 72 s cue runs. At 1 m I couldn't fit BP-266 from mid-deck. The .8 m deck near the rail worked. Vehicle positions supplied, E and Space for rise while carrying the seal. The cue walk's two candidate platform placements differ from the live deck input. Machine cues use the normal lamps and controls.

| Objective | Fetch and target | Ready or proved by |
| --- | --- | --- |
| 1.1 seal | BP-266 lit, one target | 1 green, actual click |
| 1.2 home | Already aligned | Seal stroke blocked landing until settled |
| 1.3 call | Crane teleport | Rider boarded |
| 1.4 pickup | Operate and ghost | Dock at BP-267 |
| 1.5 engage | Magnets | E secured four |
| 1.6 carry | Operate and ghost | Space, return, lift again |
| 1.7 land | Operate and ghost | C then supported return and reseat |
| 1.8 release | Magnets | Premature lift refused, release, empty rise |
| 2.1 wedges | BP-268 lit, targets | 2 green, north-deck click with rotated rim |
| 2.2 tap | Supplied in walk, real mallet grip and seated ghost in input case | Three strokes measured, state retained on reload |

## Bell coolant

First playable ring checkpoint `063f74ecb`. The previous STEP 1 OF 2 goal above is now “Move the parts trolley clear. Fit the seal from the mobile platform, then land the ring.” The trolley blocks the approach by 379 mm. A selected plug could steal aim from the rim, fixed using the same control priority as the mallet.

New stage 149 and chapter **Bell coolant** (`./play.command -- --stage=booster_bell_fill`). “Fill the cooling tubes and plug both ports.” Opens at STEP 1 OF 1 “Coolant”. “Fit the relief valve. Hold the flask until the return runs clear, then fit both plugs.” New “BP-269 · Filler plug”, “BP-270 · Relief valve”, “Filling flask”, “Tip”, “Tip the flask”, “Relief valve first”, “Finish the wedges”, “Finish filling the bell”, “Turn the bell”, “Move the mobile platform closer”, “Get on the platform”, “Invalid coolant fill.” and “Fill the bell and close both ports.” Can you tell when both plugs are ready to go in?

| Objective | Fetch and target | Ready or proved by |
| --- | --- | --- |
| 1.1 valve | BP-270 lit | 1 green, flask refused before valve, valve wound in |
| 1.2 fill | Rim grip then flask, amber port | Green from the north deck, tip 60°, stop and restore both heads, clear return after 4 s, release |
| 1.3 plugs | BP-269 lit | 2 green, both threads driven at opposite stops |

`make8b.log` passed 19 setup checks from the supplied mouth boundary. `pages8.log` passed 12 data checks. `fill2.log` passed 42 input checks. `cue8a.log` covered three objectives and two restores. The first setup caught early access to the mobile deck before registration, fixed by resolving at use. The rig still uses normal sight and reach.

## Bell heat shield

At `84d67bfd3` the loop was playable. The held trolley stop then passed 33 checks in `cart1.log` (65.2 s warning). Only driving into the cart showed “Move the parts trolley”. A supplied relocation to the waiting position let the same held drive resume.

New stage 150 and chapter **Bell heat shield** (`./play.command -- --stage=booster_bell_shield`). “Line the bell with overlapping petals and turn their studs.” Opens at STEP 1 OF 2 “Outer petals”. “Lower each outer petal. Feed a stud into the driver and turn the black grip.” STEP 2 OF 2 “Inner petals”. “Overlap each pair of outer petals. Fit and turn the studs.” New “BP-271 · Outer petal”, “BP-272 · Inner petal”, “BP-273 · Quarter-turn stud”, “BP-273”, “Stud driver”, “Turn”, “Feed the stud”, “Turn the stud”, “Invalid petal stud.” and “Lock the petal studs.” Can you find the black grip once the stud enters the socket?

North deck at .75 m, copper raised past the rail before aiming down. A 1 m deck could refuse an upright carry. Missing stud refused on click. Ears travelled upright to the boss. A partial drag saved the fitted stud by UID. The grip completed the turn after reload. The 11/0 seam waited on both neighbours. The chapter uses an optional priority condition on the grip row while the tool holds a stud. The manual’s second view shows both positions of the same stud in section.

## Bell lip

New stage 151 and chapter **Bell lip** (`./play.command -- --stage=booster_bell_lip`). “Hook the ribs onto the bell and screw down the lip.” Opens at STEP 1 OF 3 “Ribs”. “Hook each rib under the large hoop and rock the foot over the ring.” STEP 2 OF 3 “Lip segments”. “Lower each segment over two ribs. Drive three screws through the access holes.” STEP 3 OF 3 “Finish the lip”. “Fit the remaining segments and tighten each screw.” New “BP-274 · Rib”, “BP-275 · Lip segment”, “H-08025” and “Screw down the bell lip.” Can you identify all three openings on a segment after driving the middle screw?

The lip section shows the access hole and its buried seat. On the 1 m deck the last rib maintained 1 mm relief. A two-hand segment dropped onto the ribs, the three screws seated individually and the finished bell could still turn. Stage 152 **Backpack delivery** follows. Its loads remain compact.


B9–11 checks use the same isolated setup through Lower bell ring with added unopened stock (`append.py`, `stage9`). `make9a.log` passed 33 checks including Backpack delivery access. `pages9c.log` passed 14 page checks. In `pages9b.log` 13 layout and 3 text checks passed. The generator passed `python3 game/workshop/tools/author_bell.py --check`. The pre-fix grip in `skin3.log` stayed amber after aim. Refreshing the target during tool use gave green on aim and passed 37 shield input checks in `skin4.log`.

Before `fasten_first` accepted arrays, starting BP-275__006 lit segment 004 and screws BP094–96 (`lip_before.log`). Now only BP100–102 light, then BP100 and BP102 after fitting the middle screw. `skin4.log` passed 35 lip checks including winding three screws on the final segment. Combined timing warning open (82.46 s).

## Cues through b11

Local proof against `c201e49d5` in `cue9a.log` (66.3 s) and `cue11a.log` (80.6 s). Timing warnings open. Both walks loaded two saves. The first also touched the opening rib objective. Position counts are green samples against the lit target. The walk supplied the two lock rows after each run of six pairs. The input case used the grip on the first outer and final inner studs.

| Chapter and objective | Fetch or machine | Result |
| --- | --- | --- |
| Shield 1.1 | BP-271, BP-273 | 2/2, live outer |
| Shield 1.2 | BP-271, BP-273 | 2/2 |
| Shield 1.3 | BP-271, BP-273 | 2/2 |
| Shield 1.4 | BP-271, BP-273 | 2/2 |
| Shield 1.5 | BP-271, BP-273 | 2/2 |
| Shield 1.6 | BP-271, BP-273 | 2/2 |
| Shield 1.7 | Stud driver | Amber → green, detent, reload |
| Shield 2.1 | BP-272, BP-273 | 2/2 |
| Shield 2.2 | BP-272, BP-273 | 2/2 |
| Shield 2.3 | BP-272, BP-273 | 2/2 |
| Shield 2.4 | BP-272, BP-273 | 2/2 |
| Shield 2.5 | BP-272, BP-273 | 2/2 |
| Shield 2.6 | BP-272, BP-273 | 2/2, live inner |
| Shield 2.7 | Stud driver | Closed the seam, released ribs |
| Lip 1.1 | BP-274 | 2/2, actual hook drop |
| Lip 2.1 | BP-275, H-08025 | 3/3, segment and all three threads clicked |
| Lip 2.2 | BP-275, H-08025 | 3/3 |
| Lip 2.3 | BP-275, H-08025 | 3/3 |
| Lip 3.1 | BP-275, H-08025 | 3/3 |
| Lip 3.2 | BP-275, H-08025 | 3/3 |
| Lip 3.3 | BP-275, H-08025 | 3/3, separate early choice verified |

## Review fixes

`67da61e62` names the single lower seal in the picker. A stable routine run passed 107 placement guidance, 616 objective, 1,652 walk and 79 completion assertions in `verification/regressions-20270101T223417.392756Z`. The earlier run had changed page test inputs and was discarded.

The first review caught a strike accepted after letting go of the rim but before reaching the detent. Bell hand tools now refuse while the table turns, including a roller halted by a physical stop. `reverse1.log` passed 36 checks with a 79.7 s warning. A real short drag and a temporary roller stop each refused the mallet request. Clearing the roller let the table return. Three strikes with E drove the wedge and the complete stop reloaded.

## Geometry and handoff

Game revision `6b573a437`. All six geometry reports passed in `game/workshop/verification/BP7/geometry9/*-geometry.json`. The five bell snapshots used `geo9.py`, the review’s eleven selected pages and supplied `stage9` saves. Their game fingerprints match the reverse interlock test. Foot used the normal stage runner and all twelve pages. Its sixteen structural checks passed.

- Only the mobile deck gave sampled access for all twelve wedges and ten lip screws. Keep the indexing and north-deck input evidence above with these findings.
- Ten walk warnings recurred at each stage. Seven core rack shelves and two gallery arms lacked standing space or access. One sample exceeded 41° near (7.58, 1.27, 24.12). Foot F15 accepted the toe crossmember from 16 of 18 approaches.
- No pending local jobs. Pass the combined checks and merge decision to the coordinator. Keep the BP4 shared drawer correction when joining. Stop here before turnover and BP-276. Both engine carts and compact Backpack delivery remain in service.
