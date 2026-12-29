# WS2 • Hand bench floor moves again, head stand not placed yet

Branch `swarm/WS1`, not pushed. Nothing is in the game; the worktree is clean. [The page](../../workshop-upper-body/hand-bench-floor.md), its two patches and picture still say 0.5 m.

## Item 1: everything 0.41 m further west

Asked for by the coordinator and the bench's lead: the bench's east side must be reached while it is pushed in.

**By the hall check and `mast_place.py`, yes, at 0.41.** 0.40 leaves 0.747 m between the wheels' nuts and the crane column's foot, and the rule wants 0.75.

| | 0.5 floor | New |
| --- | --- | --- |
| Mast, rails, bench: middle | x 23.70 | x 23.29 |
| Workbenches 3 and 4 start at | x 17.5, 20.1 | x 17.09, 19.69 (0.91 in all) |
| Bench to the column's foot | Guard | 0.755, no guard |
| Workbench 3 to the foot jig | 2.38 | 1.97 |
| Ways out of aisles 7, 8, 9 | 2.73, 2.72, 1.39 | 2.63, 2.63, 1.35 |
| Arm cart to the mast | 7.3 m rolled | 6.9 m, straight run 54 steps instead of 58 |
| Arm to the east wall on the crane | 0.40 | 0.81 |

The crane's check passes for the mast at both places, the hand 0.32 above the floor as before. Workbench 4 keeps its guard, 0.41 further west. Half way, a handle passes the column's foot at 0.64 in plan, but above 1.45 m, where only the column's shaft is, at 0.84.

**Still to prove or do:**
1. In the game: a player with a finger in hand walks round the back to the east side and back, and stands at every place both hands need (`stands` in `mast_place.py` lists the mast's; the bench's lead has the bench's, about 0.41 west of x 24.9–25.1, z −1.1–0.1).
2. Glove posts, button post (now x 21.34–21.64) and the robot's own room at the new place.
3. The four carries: chamber rings, pump frame, clamp band. `band_carry_test` walks at x 16.65, 0.44 from the bench now: move it to about 16.3.
4. **The engine stand:** a jump through the waiting bench landed inside it and walking didn't get out. Try jumping out; else close the stand.
5. The bar, leaning aside, with the hands kept on it: the fix is in `ws2_body.gd`, not run.
6. Page, picture and both patches in one go; `mast.md` and `mast_place.py` (`EAST`) belong to the mast's lead.

**Tools,** in the session's scratchpad: `WS2/east.py` (the table above), `WS2/kit/` (the bench by its brief's outline, body tests; copy into `tests/kit/` and never commit), `WS2/queue.sh` and `queue2.sh` (how to run them). Apply both patches first. Delete `WS2/` and the older `WS1/` there when done.

**Item 3** waits for the coordinator: `BPI4` and `L8` on main.

## Item 2: where the head's stand can go. Not decided, nothing drawn

The designer's numbers are in `design/head/parts/stand.py` on `swarm/HD1`: about 4.6 × 3.6 m to work, 4.9 × 5.2 with a walkway in front of the open face, 1.8 behind or left once for the mobile platform. No crane trip to the robot.

- **Shelves:** the head's own aisle is 6, the parts hall's west end, x −12.1 to −8.05, mouth at z −0.6. `workshop-upper-body/plan.md` counts 29 columns needed and 40 free there once the ready-made parts go.
- **(0.6, 33.5) is about 36 m from that mouth.** By the same plan it lies on the boosters' rows B0 and B1 (x −11.3 to 4.2, z 31.45 to 36.15).
- **Look here first: the chest lift's ground,** x −11.6 to −3.2, z 1.2 to 13.0, 3 to 13 m from the mouth. The head is last in the build, so the chest has left it. In front of the lift, x −8.7 to −3.2 and z 1.2 to 5.3 are free today, and the front aisle can be the walkway.
- **Check:** does the lift leave (frame x −8.43 to −3.2, z 5.5 to 11.15; pit x −9.15 to −5.65, z 9.0 to 11.95)? The plan puts the right thigh's plate stand at (−8.0, 3.15), the chest's trestles at x −4.62 to −3.62, z 1.5 to 4.1: are both empty by then? The orientation balcony hangs over x −13.85 to −10.95, z 1.45 to 5.0. `plan.py` no longer runs against today's layout (`KeyError: 'where'`).
- **Then:** one page and one plan picture.
