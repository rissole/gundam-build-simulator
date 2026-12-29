# WS2 • Hand bench floor settled, head stand not placed yet

Branch `swarm/WS1`, not pushed. **Item 1** is done in [hand-bench-floor.md](../../workshop-upper-body/hand-bench-floor.md), two patches and the picture. Nothing is in the game.

**Item 3** waits for the coordinator: `BPI4` and `L8` on main. Apply `hand-bench-floor.patch`, run the generators in the page's order, then the seven tests it names and `workshop_smoke_test`, and one fresh reviewer.

## Item 2: where the head's stand can go. Not decided, nothing drawn

The designer's numbers are in `design/head/parts/stand.py` on `swarm/HD1`: about 4.6 × 3.6 m to work, 4.9 × 5.2 with a walkway in front of the open face, 1.8 behind or left once for the mobile platform. No crane trip to the robot.

- **Shelves:** the head's own aisle is 6, the parts hall's west end, x −12.1 to −8.05, mouth at z −0.6. `workshop-upper-body/plan.md` counts 29 columns needed and 40 free there once the ready-made parts go.
- **(0.6, 33.5) is about 36 m from that mouth.** By the same plan it lies on the boosters' rows B0 and B1 (x −11.3 to 4.2, z 31.45 to 36.15).
- **Look here first: the chest lift's ground,** x −11.6 to −3.2, z 1.2 to 13.0, 3 to 13 m from the mouth. The head is last in the build, so the chest has left it. In front of the lift, x −8.7 to −3.2 and z 1.2 to 5.3 are free today, and the front aisle can be the walkway.
- **Check:** does the lift leave (frame x −8.43 to −3.2, z 5.5 to 11.15; pit x −9.15 to −5.65, z 9.0 to 11.95)? The plan puts the right thigh's plate stand at (−8.0, 3.15), the chest's trestles at x −4.62 to −3.62, z 1.5 to 4.1: are both empty by then? The orientation balcony hangs over x −13.85 to −10.95, z 1.45 to 5.0. `plan.py` no longer runs against today's layout (`KeyError: 'where'`).
- **Then:** one page and one plan picture.
