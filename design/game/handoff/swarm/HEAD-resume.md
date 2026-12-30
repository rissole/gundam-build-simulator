# Head: where it stands and how to pick it up

**Paused on purpose.** User, 31 December 2026: "i still want the chest and power core prioritised on the robot before the head", and "make sure checkpointing is clear and another agent can pick up the head later". Start here; you need no other history.
Free lanes go to the chest until the chest is on the robot. Then this page is the next work.

## State (31 December, 8:50 AEDT)

113 pages in all: `design/head/parts/build.csv`. One row, one page.

| Pages | Stage in the picker | State |
| --- | --- | --- |
| 1 to 9 | Head frame | In main |
| 10 to 22 | Head signal box | In main |
| 23 to 38 | Robot's eye | In main |
| 39 to 49 | Head arms, first part | In main |
| 50 to 58 | Head arms, top | Reviewed "merge"; joined on `swarm/chest-sockets`, waits for that branch's red tests (JN2) |
| 59 to 69 | Range finder | In main |
| 70 to 79 | Head skull | Built, commit `e1d165557` on `swarm/head-bowl`; review: merge after two fixes, see [RVH5-handoff.md](RVH5-handoff.md); look accepted by the lead from four pictures of the running game |
| 80 to 85 | Second eye | Built, `d0fc345f7` on `swarm/head-bowl`; not reviewed |
| 86 to 98 | Sensor bridge | Built, the same commit. **Hold:** the bridge hits a guard on its way in, four checks red ([HS10-handoff.md](HS10-handoff.md)) |
| **99 to 113** | none yet | **Not started: the next work** |
| after 113 | none yet | **Onto the robot: the user designs it. Don't build it** |

On the robot the head is still a block.

## Next, in order

1. **Finish what is built** (packet HS11 is doing it; its handoff explains how to work on the head): the two blocking findings of RVH5 (the jaws hold the brow in thin air; stock jumps across the head between two pieces), its two small ones, and those of a review of pages 80 to 98 (none has been ordered yet), then both into main. Until they are, `swarm/head-bowl` is the only place they exist: never delete that branch.
2. **Pages 99 to 101, power:** coupling ring, neck plug, "Power": three lamps, the fan starts, both eyes turn to the player.
3. **Pages 102 to 109, the face:** mask, cheeks, faceplate, strap, both hung on their hinges, stop rod, "Shut the face": the eyes become slits, the mask snaps shut.
4. **Pages 110 to 113, roof and crest:** roof with its two lids, blade cores, skins, yoke.
5. **Onto the robot.** Parked by the user on 29 December: "can you de-prioritise the robot putting on its own head sequence - just finish the head build and model, ill give it a proper design think and get back to you". On 31 December the lead asked whether a plain crane lift should stand in until then; **not answered**. Ask again before building anything there.

## What to read

- Design: `design/head/parts/README.md` (interfaces, exterior datums, "Fitting the head"), then `wiring.md`, `latch.md`, `face.py`, `crest.py`, `bowl.py` for these pages.
- How the head's pages are made: `HS9-handoff.md` and `HS10-handoff.md` on `swarm/head-bowl`; older: `HS6`, `HS7`, `HS8`.
- Models: all accepted, in `game/workshop/assets/head/rest` (`face`, `mask`, `crest`, `loom`, `rings`). A page moves its pieces from there into stock; shapes stay.
- Generators: `tools/author_head_parts.py`, `author_head_stand.py`, `author_head.py`; then the workshop's, as `HS9-handoff.md` says.

## Settled by the user

Head A, on a stand. Look and outline of the whole head are final. No player undo, no save migrations, saves are never refused, no text a light already says.

## Known traps

- The finished frame catches the empty floor hoist near x -7, z 4: keep x -7.5 clear (tested from z 1 to 8).
- HS9 moved the head's stand 350 mm toward the front aisle to keep the gap beside the chest lift. The user has been told, and hasn't objected or agreed.
- The 26 large skull pieces wait on the stand's shelf and go to the hook by themselves. RVH5: they jump; the hoist has to be seen fetching them.
- Small overlaps left alone on purpose: guards on their own hoops near the stop, the crest thread in HD-581, studs in their catches.
- `swarm/head-full` and versions of `swarm/head-stand` from before 31 December hold private paths in `models/rigs/head-bench`. They are rewritten; never merge or push an old hash (`39ae66cd9`, `57628b3bf`, `ca5acdbb9`, `12e691e57`). Run `game/workshop/verification/tools/swarm-check-private.py origin/main..HEAD` before every push.
