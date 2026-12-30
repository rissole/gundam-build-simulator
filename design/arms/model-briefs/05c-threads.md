# Run 5c: the frame's two threads

The check allows a groove where the thread lies and nowhere else, at most 1.5 deep on 338 and 1.4 on 340, and 1,500 triangles for each. Self-contained with the two shared pages that [README](README.md#what-every-run-shares) names. RUN is `arms_frame`. **Change only `fitting`, `pilot` and `union_body`** in `models/arms/src/arms_frame.py`. The other seven parts are accepted.

**What is wrong.** The player holds both parts in the hand before he screws them in. Neither shows a thread: 338's is 0.25 deep and 340's 0.15, on rings of 12 and 15 corners, so each reads as a plain peg. 340's mouth and bore read as a polygon.

**What right looks like,** all along Y, mm:

| | 338, tray pilot | 340, oil socket |
| --- | --- | --- |
| Thread | Y 179 to 204, crests on radius 10, six turns, **1.2 deep** | Y 193 to 204, crests on radius 21, four turns, **1.0 deep** |
| Its free end | A lead-in of 1.5 at 45° | The same |
| Behind it | A runout groove 2 wide, as deep as the thread, before the hexagon | None: the packing's seat, Y 206 to 209, stays plain |
| Colour | Thread and runout in bare `K.Steel`, the rest ochre as now: so he sees which end screws in | Steel as now |

- Grooves are plain V rings, not a helix: flanks alike, sharp crests, no flat floor. Shade them flat, so that every flank catches the light.
- At least 20 corners round every thread, 24 round 340's mouth, bore and collar, 20 round 338's post and bore.
- Hexagons, collar, post, nose and seats keep their size and place.
- 338 keeps a wall of 2 between groove and bore.

**Rounds:** `python3 models/arms/src/run.py arms_frame only 338 340`, up to five times, then one full round, a second only for a failed hard check. At the end `python3 models/arms/src/run.py arms_frame look 338 340`: the turns can be counted in that picture.

**Pass:** the runner prints PASS for all nine, and `python3 models/arms/src/accept.py arms_frame 2300` prints PASS. If the check refuses the depth, [make it the deepest that passes](README.md#when-the-check-refuses-what-a-brief-asks-for) and say how deep. Commit nothing. End in at most six lines.
