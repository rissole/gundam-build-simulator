# BP7 · Lower bell ring, cooling loop, shield and lip

2 January 2027. [Current shift](board.md#current-shift) · [Dispatch and recovery](../../christmas-swarm-plan.md#dispatch-and-recovery) · [Interface](BP5-interface.md) · [Rig](../../rig-redesign/bell.md#rim-work).

Worktree `.claude/worktrees/BProute` on `swarm/BP7`, from `108e4df6d`. Stop before b12. Both engines remain on their carts. The first bell stays on the turntable. Compact Backpack delivery remains next.

- b7 adds the lower seal, ring on a skid, four lift points and twelve separate wedges. The table, crane routes and other two landings share one datum at (7, .075, 2.10). Turn from the floor or the seated ring. The mallet drives each wedge outwards in three taps.
- Evidence under `game/workshop/verification/BP7/`. Local staging uses an isolated copy of BP4’s supplied Booster bell fixture with only the added unfitted stock and empty slots from bell.json (`setup.py`). The previous legs, chest and engines are supplied. No player save, rendered inspection or player feedback. Re-run the verified local branch via the coordinator’s CI and fresh review before merging.
- B7 is checked. Both earlier rides passed again at the relocated table (52 checks in 60.4 s in `ride1.log`, timing warning open). The six ring flights passed the load and interference study in `interference.log`. Next b8, b9 and b10–11. Work from `game/workshop/tools/{author_bell,bell_mouth,bell_crane}.py` and `scripts/bell_table.gd`. Regenerate the bell and layout, inventory images and lettering together.

## Lower bell ring

New stage 148 and chapter **Lower bell ring** (`./play.command -- --stage=booster_bell_mouth`). “Seal the tube ends, land the lower ring and drive the wedges.” Opens at STEP 1 OF 2 “Lower ring”. “Lower the seal over the tube ends from the mobile platform. Take the crane and land the ring.” STEP 2 OF 2 “Wedges”. “Turn the rim to bring each tongue close. Tap a wedge out through each slot.” New labels “BP-266 · Lower tube seal”, “BP-267 · Lower ring”, “BP-268 · Wedge”, “Wedge”, “Tap the wedges through”. New refusals “Fit BP-266”, “Return the lower ring to the rack.” and “Tap the wedges through.” Platform question for step 1 — can you see the seal and guide it over the tubes while raising the deck?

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

`make8b.log` passed 19 setup checks from the supplied mouth boundary. `pages8.log` passed 12 data checks. `fill2.log` passed 42 input checks. `cue8a.log` covered three objectives and two restores. The first setup caught early access to the mobile deck before registration, fixed by resolving at use. The rig still uses normal sight and reach. Next b9–11 and the held trolley stop.
