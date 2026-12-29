# WS3 • Floor for mast and hand bench at x 23.29, head stand placed

Branch `swarm/WS1`, not pushed. Nothing is in the game. Pages: [mast and bench](../../workshop-upper-body/hand-bench-floor.md), [head stand](../../workshop-upper-body/head-stand-floor.md). Both patches carry the new numbers.

## Open, in this order

1. **Islands.** With the mast the hall has more islands than the limit (67 with the chest lift): see the page's proof. Join or remove some, or ask; the limit does not go up.
2. **The mast's button post has no place.** Two were tried in the game and fail against the right foot's pallet (the page has the numbers). The mast's lead, `ade8a4e49b046b768`, was asked to fix it to the mast; the other way is moving the right foot's store west.
3. **Nowhere to stand to wear the east glove.** (−1.85, 5.25) is inside the crane column's foot, at the old middle too. `WS3/view.py` tried mast x −1.15 to −1.80, f 4.75 to 5.60, every 0.05, with the stand at −1.7075: no place has 0.05 m to spare, the glove within 1.05 m and the view under 99°. The mast's lead has to choose: the glove on an arm from the wall, another reach, or another view.
4. **A finger in hand in the game:** only searched on paper (`WS3/east_walk.py`, from the bench lead's `hand_way.py`).
5. The arm cart's way and the crane for both arms with the post and glove stands at their last places: checked only with the older ones.
6. Fingers' stock: aisle 7's mouth, not laid out by shelf.
7. Item 3 of the packet waits for the coordinator: `BPI4` and `L8` on main.

## Tools

In the session's scratchpad, `WS3/`: `queue.sh` runs the game tests, `draw.py` both pictures, `post.py` the post's window (wrong: it doesn't know the right foot's pallet, which reaches x 21.05). The test kit is `WS2/kit/` with this packet's changes in `WS3/kit/`: copy into `game/workshop/tests/kit/`, apply both patches, run the three generators, never commit `harness.gd`.
