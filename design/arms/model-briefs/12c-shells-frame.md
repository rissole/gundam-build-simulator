# Run 12c: what carries the shells

This brief is self-contained with the two shared pages that [README](README.md#what-every-run-shares) names. Don't open AGENTS.md skills, workshop state or other documents. RUN is `arms_shells_frame`.

**What it is.** The dark metal under the armour: the saddle on the upper bone, the rails on it, the hooks round the forearm, their tie plates and outriggers, the door hinge feet and the latch cases. Eight numbers. Each is handled alone before the armour covers it, so **it must read as a forging or a machined part from every side.**

**Look.** View once each: `design/arms/images/arm-mix.jpg` (the approved arm) and `models/boosters/output/boosters_thrust_forged.jpg` (accepted: this depth, these edges and wear).

All numbers are mm in arm axes: X out, Y forward, Z up. A pocket's depth is from the face named. Shape the copy `facts.txt` draws; the tool places the others.

| AR- | Part, copies | Finish, size, holes | Triangles | Shape it as |
| --- | --- | --- | --- | --- |
| 721 | Saddle jaw, 2 | Frame, 424 × 414 × 290, 16 | 3400 | Forged jaw. Face X 424: under the cheek, pocket 18 deep, Y 70 to 195, Z −1950 to −2100; above it, 12 deep, Y 20 to 270, Z −1855 to −1915. Face X 360: 14 deep, Y 0 to 260, Z −1860 to −2040. Face Y 384: 20 deep, X 30 to 195, and 16 deep, X 325 to 400, both Z −1860 to −2010. Face Y 300: 12 deep, X 30 to 330, same Z. Side plate's top face, and bottom face: pocket 10 deep, X 372 to 412, Y 20 to 260. Toe: draft its underside up from Z −2125 at X 330 to −2095 at X 256 |
| 722 | Shield rail, 2 | Frame, 425 × 166 × 76, 6 | 2200 | Forged I-beam, **both X faces alike.** In each, pockets 18 deep, Y 405 to 525, in bays Z −1945 to −1995, −2030 to −2072, −2108 to −2242, −2276 to −2302: ribs stay at the screws. Face Y 550 (shield): between the screws, sunk 10, X 244 to 284, Z −1945 to −1995, −2030 to −2070, −2110 to −2240. Face Y 384 below the jaw: 16 deep, X 242 to 286, Z −2060 to −2300. Ends: the facet only |
| 725 | Rail hook, 2 | Frame, 527 × 515 × 52, 8 | 2560 | Long arm (X 304 to 695): I-section, pockets 10 deep in its Z faces (Y −340 to −313) and 8 in its Y faces (Z −3768 to −3792), X 325 to 465 and 495 to 640. Boss whole beyond X 650. Main bar: in face X 304, 10 deep, Z −3766 to −3786; in face Z −3802, 12 deep, X 262 to 292; both in bays Y −270 to −150, −110 to 10, 50 to 120. Rail face X 250: *relieve*, 8 deep. The 5 thick stop plate stays |
| 726 | Rear draw plate, 1 | Frame, 610 × 44 × 34, 4 | 1580 | Waisted bar, ends full for the screws. X −170 to 170: pockets 9 deep in both Z faces (rim 8), and in both Y faces, Z −3770 to −3790, rib 30 at X 0. Cut the outer ends' corners 8 |
| 727 | Front draw plate, 1 | Frame, 610 × 44 × 34, 4 | 1580 | As 726, mirrored in Y. One helper |
| 728 | Hinge outrigger, 2 | Frame, 525 × 132 × 84, 8 | 2200 | Bar: in its −X face (X 666) only, pockets 7 deep, Z −3768 to −3792, Y −790 to −600 and −560 to −380. Head block (X 626 to 709, Y −875 to −824): face Y −824 above the knuckle, 8 deep, X 640 to 695, Z −3718 to −3752; top 10 deep and bottom 8 deep, X 638 to 697, Y −866 to −834; face X 626 12 deep and face X 709 10 deep, Y −866 to −834, Z −3745 to −3805. Face Y −875 (spine): *relieve*, 10 deep, X 650 to 670, Z −3740 to −3810 |
| 734 | Hinge foot, 4 | Frame, 200 × 155 × 84, 7 | 1600 | **Alike above and below Z −3980** (the pin bores stay as drawn). Face Y −840: pocket 12 deep, X 528 to 590, Z −3925 to −4035. Face Y −875: *relieve*, 10 deep, same outline. Base's top and bottom: 8 deep, X 525 to 590, Y −868 to −848. Face X 513: groove 6 deep, Y −868 to −850, Z −3925 to −4035 |
| 743 | Slide case, 4 | Frame, 186 × 186 × 108, 7 | 1600 | It sits at 45°. u along the bolt, n out from the leaf, h up from Z −4087: X = 905 + 0.707(u + n − 125), Y = 755 + 0.707(n − u − 125). Base u −204 to −14, n 0 to 18, h ±54; body n 18 to 73, h ±29. Face n 0: *relieve*, 8 deep, u −165 to −55, h ±30. Body's sides: pocket 6 deep, u −165 to −55, n 28 to 62. Body's two top long edges: facet 8. Base: cut corners 12, notch its long edges 8 deep, u −150 to −70 |

## Datums and faces that must not move

- Every hole, bore, slot and screw seat. Keep a flat land of radius 22 round the M16 heads on 721 (X 424, Y 342, Z −1885, −1980).
- **721:** on the bone at X 360, at Y 300 and on the toe's top Z −2060; on the other jaw at X 0; cheek on X 424 (Y 8 to 270, Z −1930 to −2120); rail on Y 384 (X 226 to 302, Z −1895 to −2036). M16 bores run along X at Y 342; M12 taps run from X 424 in to 388.5.
- **722:** jaw on Y 384 (Z −1895 to −2036), shield on Y 550.
- **725:** rail on X 250, on the lugs' Y 135 and −300 and under the plate Z −3755. Draw plates on Y 177 and −350, outrigger on Y −350.
- **726:** something stands within 2 above it: nothing out upward.
- **734:** a door's knuckle turns between the lugs, its bush lips 3 from the faces Z −3916 and −4044. The pin's head bears under Z −4080. The spine sits against Y −875 and X 610. The M10 taps end 5 under Y −840: no pocket over them.
- **743:** bolt bore radius 12.25 at n 45; crosshead slot u −150 to −56; screws at u −183 and −36, h ±41. The crosshead's head travels from 16 above face n 73; the keeper starts 29 past end u −14.
- **Nothing stands proud of the drawing on any part.** All form is cut in. Walls 6 at least.

## Edges

One 45° facet each, on the solid before `r.holes(o)`. The check refuses a part with more than 35% of its outer edge square, and counts covered edges too.

| AR- | Break | Leave square |
| --- | --- | --- |
| 721, 722, 725 | 5 all round | 725's 5 thick stop plate |
| 726, 727, 728 | 4 all round | None |
| 734 | 2.5 all round, lugs included | None |
| 743 | 2 all round | None |

Where an edge borders a seat and the check says a kept point moved, make that one edge smaller. Don't drop the rest.

## In this run

- **Relieve:** `r.relieve(721, 722, 725, 728, 734, 743)`: sink seats' middles, keep lands 10 wide. 721's seats are all the faces listed above but X 0.
- **Paint `K.Steel`,** machined where metal lands: 721's three bone faces, 725's rail and lug faces, 728's face Y −875, 734's lug faces at Z −3916, −4044 and −4080, 743's slot. No `r.plain`, no `r.as_drawn`.
- **Form:** every part gains real form on every side. The check refuses under 5% changed surface, and any flat with an empty circle wider than 45% of the part's second longest side, never under 70: 721 186, 722 75, 725 232, 743 84, the rest 70.
- **Order:** 721, look at it; then 725, 728, 722, 726 and 727, 734, 743.
- **Budget:** triangles as listed, use 50 to 90%. **Export at most 1500 KB** (721, 725 and 728 are stored twice; 60 bytes a triangle).

## Rounds and evidence

`start.jpg` and `facts.txt` are in `models/arms/work/arms_shells_frame/`. Each round: `python3 models/arms/src/run.py arms_shells_frame`. At most two full rounds, a third only for a failed hard check. View `output/arms_shells_frame.jpg` once a round, and at the end `python3 models/arms/src/run.py arms_shells_frame look 721 725 728 734`.

**Pass:** the runner prints PASS for all eight, and `python3 models/arms/src/accept.py arms_shells_frame 1500` prints PASS.

**Stop and report** when two numbers here or in `facts.txt` contradict each other, a check still fails after round three, the context passes 180k, or a fix needs a file other than `models/arms/src/arms_shells_frame.py`. Save and write `CHECKPOINT.md` first. End as the chest's page says, in at most ten lines. Commit nothing.

## Installed coordinates after the form change

Use the jaws, hooks and outriggers in [shells.py](../parts/shells.py). AR-734 repeats at t 3980 and 4480 on both sides, pivot centre at |X| 642, Y −898. AR-743 now lies 125 under the seam along its outward normal. Repeat at t 4087, 4219, 4351 and 4483. Leave AR-759's two tongues and M8 lock clear. Retain the original budgets and check both the closed and service positions.
