# F6b: aisles 1 and 5 go deep

**Owner:** Workshop lead. **Branch:** `swarm/F6b`, started from `swarm/L3` (it holds the cradle's and front stays' places, not yet on main).

Build slice 1 of [F6-storage.md](F6-storage.md), section 5: it gives L4 to L9 their room. Playable, plain shapes, no Astra.

- The reviewer's traps: pin the other 68 bins, because `_fill` lays aisles 1 and 2 as one run; the 2.4 m bay is a new type; the interior stops being a rectangle for
  `layout_limits.gd`, and the old wall behind staging must still count.
- Write it so slice 2 only adds aisles to a list. No layout limit goes up. No sign beyond one aisle header per new half.
- The new halves must feel like the same hall: same floor, shelving, light level, and a clean opening edge. The player and a carried two-handed part must pass, turn and come back. Empty bays
  show today's empty shelving, not blank walls.
- **Checks:** `parts_hall_test` and the storage tests extended to the new halves (walk in, take a part, carry it out); every stage still starts; the crane's trips over the hall unchanged;
  a frame check in headless numbers only if a tool for it exists, otherwise say not checked.
- **Also:** LG-440's ride platform passes the crane column at (-12.5, -7) by 0.05 m, and its rails may touch. Measure it with rails; if they touch, fix the route within this branch.
- Old saves may break freely; write no migration. Player text old → new goes in your report.

**Finish:** `run_review.py`, push, green GitHub run, your own `swarm-reviewer`, then report in at most 25 lines, with before and after plan pictures for the user's digest if
the plan script can draw them cheaply. Under 200k tokens; at 150k commit, write `F6b-handoff.md` and stop.
