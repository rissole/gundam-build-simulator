# Head: where it stands and how to pick it up

**Resumed after batch 70.** User, 31 December 2026: "i still want the chest and power core prioritised on the robot before the head", and "make sure checkpointing is clear and another agent can pick up the head later". Start here; you need no other history.
The chest and power core are on the robot. The backpack and both arms are still blocks. HC1 leaves the neck empty.

## State (1 January 2027, evening AEDT)

Pages 70 to 98 landed on main in batch 71. Preserve `swarm/head-bowl` at `db94dc047` for history.

113 pages in all: `design/head/parts/build.csv`. One row, one page.

| Pages | Stage in the picker | State |
| --- | --- | --- |
| 1 to 9 | Head frame | In main |
| 10 to 22 | Head signal box | In main |
| 23 to 38 | Robot's eye | In main |
| 39 to 49 | Head arms, first part | In main |
| 50 to 58 | Head arms, top | In main (merge 68) |
| 59 to 69 | Range finder | In main |
| 70 to 79 | Head skull | In main; look accepted by the lead from four pictures of the running game; RVH5's findings fixed |
| 80 to 85 | Second eye | In main, reviewed 1 January, camera test inspected |
| 86 to 98 | Sensor bridge | In main, the way in is clear of the guards, reviewed 1 January, three views inspected |
| 99 to 101 | Head power | In main (HS12) |
| 102 to 109 | Faceplate and mask | In main (HS12) |
| 110 to 113 | Roof and crest | In main (HS12) |
| after 113 | none yet | **Onto the robot: the user designs it. Don't build it** |

**User decision, 1 January evening.** Leave the neck bare. [HC1](board.md#1-remove-the-old-head) retires the placeholder, its two stages, three chapters, stores and ten crane trips. After both pauldron closures the stand and hoist are available. Releasing the restraints advances the manual to Head frame. The chamber ring has its own level and turnover checks. Keep the fixed stand, its equipment and all 113 pages.

## Build and review

1. Pages 70 to 98 are in main. Four running-game views inspected on `dd60d62c1`. Run 53106979215 returned pages 93, 97 and 98 before timeout. Run 53111709820 returned page 85. The iris and lamp ring read clearly, as do the lock, push handle and seated green latches. The folded finder blends into the dark housing from the front. The arrow points left. Sight from that spot and the final click remain unjudged. Both logs reported seven texture RIDs leaked at renderer shutdown. Evidence including original views, hashes and judgement in `game/workshop/verification/HS11-look-53106979215/`.
2. **Pages 99 to 101, power:** coupling ring, neck plug, "Power": three lamps, the fan starts, both eyes turn to the player.
3. **Pages 102 to 109, the face:** mask, cheeks, faceplate, strap, both hung on their hinges, stop rod, "Shut the face": the eyes become slits, the mask snaps shut.
4. **Pages 110 to 113, roof and crest:** roof with its two lids, blade cores, skins, yoke.
5. **Onto the robot.** The robot will put on its own head. The user will design that sequence. Stop at page 113 with the crest on the bench and HD-413 parked. No temporary lift.

## HS12 handoff

HS12 is on main at `7e21bfeb7`. The [playtest checklist](../../robot-workshop-playtest-checklist.md#head-power-face-and-crest-2027-01-01) gives the three stage commands and final steps. The head uses the stand cable and a retracting plug cradle. Hang and close the faceplate before bringing the mask across. Swing the pair open for the stop rod. The crest bed tips to expose the four front screws.

In `game/workshop/tools`, `author_head_finish.py` calls `author_head_power.py`, `author_head_face.py` and `author_head_crest.py`. From `game/workshop`, regenerate the stand manual with `python3 tools/author_eye.py`. Run the stock and layout generators in the [HS11 order](HS11-handoff.md) if stock changes. In `scripts`, `head_hoist.gd` calls the corresponding three motion scripts. `eye_drive.gd` turns both cameras once the plug locks. The pilot end of the cable stays at the hub. A coil is a separate task.

The chapter ranges are in `build_stages.gd` and the cases in `tools/cases_head.py`. A supplied bridge save is sufficient to build the 15 page starts. Page 103 needs access to the low screw and nut on each side. Page 113 needs a grip on the lower rim when the yoke is flat. See [checkpoint](CHECKPOINT.md) for evidence.

## What to read

- Design: `design/head/parts/README.md` (interfaces, exterior datums, "Fitting the head"), then `wiring.md`, `latch.md`, `face.py`, `crest.py`, `bowl.py` for these pages.
- How the head's pages are made, step by step with commands: [HS11-handoff.md](HS11-handoff.md) (its links into `game/` work on `swarm/head-bowl`). Before it: `HS9-handoff.md`, `HS10-handoff.md` on that branch; older: `HS6`, `HS7`, `HS8`.
- Models are accepted. HS12 moves the remaining build pieces into `game/workshop/assets/head`. Only the parked nut remains under `rest`.
- Generators: `tools/author_head_parts.py`, `author_head_stand.py` and `author_eye.py`. Regenerate the workshop from the live tools. HC1 retired the old fitting generator.

## Settled by the user

Head A, on a stand. Look and outline of the whole head are final. No player undo, no save migrations, saves are never refused, no text a light already says.

## Known traps

- The finished frame catches the empty floor hoist near x -7, z 4: keep x -7.5 clear (tested from z 1 to 8).
- HS9 moved the head's stand 350 mm toward the front aisle to keep the gap beside the chest lift. The user has been told, and hasn't objected or agreed.
- The 26 large skull pieces wait on the stand's shelf; the hoist is seen fetching them since HS11. The shelf stays still until the piece has arrived.
- Small overlaps left alone on purpose: guards on their own hoops near the stop, the crest thread in HD-581, studs in their catches.
- `swarm/head-full` and versions of `swarm/head-stand` from before 31 December hold private paths in `models/rigs/head-bench`. They are rewritten; never merge or push an old hash (`39ae66cd9`, `57628b3bf`, `ca5acdbb9`, `12e691e57`). Run `game/workshop/verification/tools/swarm-check-private.py origin/main..HEAD` before every push.
