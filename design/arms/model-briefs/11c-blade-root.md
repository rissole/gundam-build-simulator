# Run 11c: the fan blade's root, the oil header's bosses

Self-contained with the two shared pages that [README](README.md#what-every-run-shares) names. RUN is `arms_cooler_core`. **Change only `blade` and `header`** in `models/arms/src/arms_cooler_core.py`. The other eight numbers are accepted.

**455, what is wrong.** The player holds six of these. From Y 80 to 84 the wing swells to the slab's full rectangle, so nose and tail end in two pointed ears. The root plate stops in a step at Y 95, with a small loose wedge under it. It must look like one forging: a wing that grows out of its root.

- **One wing section from Y 80 to the tip,** the one that now stands at Y 95. No thicker end, no ears. Its end face Y 80 is flat, its two corners in plan rounded by 10 like the tip's, its rim broken by 1.3.
- **The root's front X 861** stays flat from Y 52 to 82. From there it slopes at 45° over its whole width into the wing's front face, and is gone at Y 95: no step, no edge across the wing.
- **Between the root's rear X 854 and the wing's front face** an open wedge gapes, 6 high at Z −4455, Y 80 to 95. Fill it solid, its side at 45°. The old web goes.
- Stay: rear X 854 from Y 52 to 78, both screw holes, the section's thickness, the square trailing edge, the tip. At most 700 triangles.

**443-A and 443-B, what is wrong.** Eight round bosses should show outside where the eight tubes enter. Beside a field only 16 wide they read as a wavy slot.

- Widen the field of the outer face (Y −185 on A, 185 on B): X 664 to **692**, 5 deep as now, Z −4262 to −4604. Cut its two corners at X 692 back 14 at 45°: the tie screws need a flat of radius 12 round X 695, Z −4255 and −4620.
- The bosses keep radius 14 round X 660 and full height. Break their rim and the rib's by 1.3, so that each catches the light as an arc of 24 corners a turn at least.
- All other faces stay. At least 6 to the channel in front, whose floor is X 700. At most 2,400 triangles each.

**Rounds:** `python3 models/arms/src/run.py arms_cooler_core only 455 443-A`, up to five times, then one full round, a second only for a failed hard check. At the end `python3 models/arms/src/run.py arms_cooler_core look 455 443-A`.

**Pass:** the runner prints PASS for all eleven, and `python3 models/arms/src/accept.py arms_cooler_core 1350` prints PASS. If the check refuses a shape, [do what the README says](README.md#when-the-check-refuses-what-a-brief-asks-for). Commit nothing. End in at most six lines.
