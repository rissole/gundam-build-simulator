# WS3 • Floor for mast and hand bench at x 23.29, head stand placed

Branch `swarm/WS1`, not pushed. Nothing is in the game. Pages: [mast and bench](../../workshop-upper-body/hand-bench-floor.md), [head stand](../../workshop-upper-body/head-stand-floor.md). Both patches carry the new numbers.

## Open, in this order

1. **Islands: 68 to 69 with the mast, limit 67** with the chest lift. Join or remove two, or ask; the limit does not go up. Not started.
2. **The west glove stand's view.** The place is free on the floor; the mast's lead, `ade8a4e49b046b768`, checks the view from mast (1.72, 5.25). If it fails, move the pallet's rest (x 19.3–20.7, z −3.25 to −0.55); west of it the arm cart's place ends at x 18.40.
3. **Narrow gaps:** 10 with the bench waiting. Run once more pushed in, with the west stand at f 4.11.
4. **A finger in hand in the game:** only searched on paper (`WS3/east_walk.py`, from the bench lead's `hand_way.py`).
5. The arm cart's way and the crane for both arms with the post and glove stands at their last places: checked only with the older ones.
6. Fingers' stock: aisle 7's mouth, not laid out by shelf.
7. Item 3 of the packet waits for the coordinator: `BPI4` and `L8` on main.

## Tools

In the session's scratchpad, `WS3/`: `queue.sh` runs the game tests, `draw.py` both pictures, `kit/ws3_glove.gd` the last glove and post run; `post.py` is wrong, it doesn't know the right foot's pallet. The test kit is `WS2/kit/` with this packet's changes in `WS3/kit/`: copy into `game/workshop/tests/kit/`, apply both patches, run the three generators, never commit `harness.gd`.
