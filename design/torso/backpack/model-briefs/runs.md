# Booster model runs: what every one shares

Read [the chest's shared page](../../chest/model-briefs/README.md) first: same tool, same check, same standard of form, same working rules. Then this page, which says what differs here, and your own brief. Nothing else.

**What it is.** Two rocket boosters on the robot's back, 4.5 m tall, and the frame they hinge on. The player builds them **from single pieces**, 4,243 of them, and most of what you shape is held in the hand or hangs on a crane at eye height before it closes up.

The [shell and nose runs](23-28-shells-and-nose.md) use the two scripts and
commands in their brief in place of the generic runner below.

## What differs from the chest's page

- **Paths.** For `models/chest/` read `models/boosters/`: `import sys; sys.path.insert(0, 'models/boosters/src')`, then `from boosters import *`, and `from curved import *` after it if you want its helpers (`broken`, `inset`, `rings`, `Face`). Your script is `models/boosters/src/RUN.py`, one function a part, called as `r.shape(208, fore_beam)`; the work folder is `models/boosters/work/RUN/`. Don't change anything in `models/chest/`, `models/tools/`, `models/hardware/` or `design/`.
- **You write and you run.** Unlike the chest's page says: `python3 models/boosters/src/run.py RUN`, from the root of this worktree, each round, `run.py RUN only 208 209` for single parts, then `run.py RUN look 208 209` for large pictures. That script is your only way to Blender. If it says another Blender is running, wait and call it again; stop nobody else's. Drawn for you in the work folder: `start.jpg` and `facts.txt` (`grep -A40 '^BP-208'`, long lines: `cut -c1-300`), and `rough.jpg`, plain test shapes that passed the check and the export. Take their numbers, not their look. The code of those shapes is `models/boosters/src/probe.py`, the functions above `SHAPED`.
- **Numbers** begin with `BP-`: `r['BP-231']`, or `r['231']`. `r.plain(231, ...)` and `-- only 231 214` take the bare number.
- **Axes** are those of the brief. *Booster axes*, for the engine: X sideways, Y forward, Z up the booster, zero in the middle of its axles. *Robot axes*, for the spine: X to the robot's right, Y forward, Z up. `r.solid` and `r.paint` take them in metres; tables give millimetres.
- **Copies** stand turned round the booster's axis, or mirrored; the tool places them. Shape the one that is there. Numbers with -R and -L come from one drawing: shape the right one, `finish()` makes the left.
- **Every neighbour counts,** also those of the other booster, whose swivel drive sits turned half round. A part may only gain metal where the check lets it.
- **Finish** follows the approved look: gunmetal structure, machined faces, ochre only on what a hand works. The shell and nose skins use ivory, with dark slots and ochre on the grille and cheek. Keep what the object starts in.
- **Family look:** `models/leg-3d03/output/cradle.jpg` as in the chest, and `models/leg-3d03/output/thruster.jpg`: this robot's own engine, accepted. View each once.

## Plates

Much here is plate, and the check leaves no wall under 6 mm on a part over 0.3 m. So a plate gives 3 a face at 12 thick, 4.5 at 15, 7 at 20, and both faces count together. More depth than that comes from metal that stands out, ribs, rims and pads up to 10 proud where the room is free. Fields under 2.5 deep count as nothing.

## Form is counted

A part fails while less than 5% of its surface lies off the solid you were given; broken edges and paint don't count, nor does anything shallower than about 2 mm on a large part, 0.6 mm on a small one. Where most of a small part must stay, its form belongs on what is pale in the starting sheet. **`r.as_drawn(228, 'why')`** says a part is right as drawn, with broken edges only: just the numbers your brief names, at most three a run.

## Triangles

Each table gives the most for one of each, as the check holds it (a round part whose plain solid alone needs many may take 60% more than that solid). Use 60 to 90% of it on what is carried in two hands or by crane, less on the rest.

If every piece used all it may, a backpack comes to **1.84 million**: 1.57 for our own parts, 0.27 for screws, washers, nuts and dowels whole. No frame rate has been measured. The first row is in the tool, number by number (`copies.FORGED`, filled in `models/boosters/src/design.py`); the last isn't.

| Kind | Limit for one | Why |
| --- | --- | --- |
| Structure that shows (beams, side plates, cross pieces, arms) | about 2.3 times the plain solid, up to 6,000: `202` 5,800, `208` 4,600, `209` 5,600, `212` 6,900, `231` 9,800 (round), `237` 1,500, `322` and `326` 6,000, `327` 3,900, `329` 5,000, `333` 3,200, `339` 3,000, `341` and `347` 6,000 | every rib's foot and top edge is drawn; the other frames get theirs with their depth |
| Ivory armour, large | as today | big smooth faces, few triangles |
| Hidden works (pump, chamber, gears, fan) | as today while it is built | seen close in the hand, gone once closed |
| Small parts, over 12 of a number | as today: 60%, over 40 of them 35% | |
| Screws, washers, nuts, dowels in the hand | 92 to 236 | `models/hardware`, the whole mesh |
| The same, driven home | 24 to 76 | its `__home` mesh: same outline and socket, no shank or underside |

What the game can drop once a sub-assembly is closed: driven screws go to their `__home` mesh (0.27 to 0.09 million), then everything shut in for good: pump (0.07), gears (0.04), and most of chamber (0.09), top frame (0.16) and fan (0.10). With all of that gone a finished backpack is about **1.29 million**; forged depth on the other groups' frames puts roughly 0.15 to 0.25 on top (an estimate). None of this is built.

- **One mesh a number.** Its size on the graphics card doesn't grow with its count, but its triangles are drawn each time.
- **Small pieces spend on outline.** A clip or stud of 30 mm has one bevel, no fillets, 12 to 16 sides.
- Large flats stay one face; a pocket has 1 or 2 segments a corner.

## Runs

| Run | Group | Brief | Types, copies on a backpack |
| --- | --- | --- | --- |
| `boosters_thrust_frame` | 01 | [01](01-thrust-frame.md), run and passed | 11, 28 |
| `boosters_thrust_forged` | its box | [01b](01b-forged-box.md), ready | 3, 8 |
| `boosters_barrel_a` | 02, plate and ring | [02a](02a-base-plate.md) | 6, 26 |
| `boosters_barrel_b` | 02, the barrel | [02b](02b-barrel.md) | 6, 52 |
| `boosters_cross_a` | 11, the four long plates | [11a](11a-cross-piece.md) | 4, 4 |
| `boosters_cross_b` | 11, eyes, diaphragms, floor, tubes | [11a, eyes](11a-cross-eyes.md) | 6, 17 |
| `boosters_spine_a` | 11, webs, sides, front | [11b](11b-spine-box.md) | 3, 5 |
| `boosters_spine_b` | 11, folded corners, shelves, ribs | [11b, corners](11b-spine-corners.md) | 6, 13 |
| `boosters_upper_a` | 12, upper beam: plates, flanges, diaphragms | [12a](12a-upper-beam.md) | 5, 12 |
| `boosters_upper_b` | 12, eyes, bushes, hooks, gussets, back plates | [12b](12b-hooks-eyes.md) | 7, 20 |
| `boosters_upper_c` | 12, top front plate, chin, roof, lid, rear cover | [12c](12c-closing-plates.md) | 6, 7 |
| `boosters_shells_a` | 23–24, upper row of the lower shells | [Pressed skins and tray](23-28-shells-and-nose.md) | 10, 26 |
| `boosters_shells_b` | 23–24, bottom row and lips | [Skirts](23-28-shells-and-nose.md) | 10, 28 |
| `boosters_shells_c` | 25, top front | [Crease and feet](23-28-shells-and-nose.md) | 8, 20 |
| `boosters_shells_d` | 25–26, top rear and four ribs | [Top rear](23-28-shells-and-nose.md) | 7, 14 |
| `boosters_shells_e` | 23–24, lower ribs and middle joint | [Lower ribs](23-28-shells-and-nose.md) | 8, 16 |
| `boosters_nose_a` | 27, floor, cage, elbow | [Intake](23-28-shells-and-nose.md) | 6, 28 |
| `boosters_nose_b` | 27–28, grille, vane, louvre and cheek | [Grille and cheek](23-28-shells-and-nose.md) | 8, 32 |
| `boosters_nose_c` | 28, side and crown skins, lid | [Nose skins](23-28-shells-and-nose.md) | 7, 14 |
| `boosters_thrust_simple` | the rest of 01 and 02 | none: a script | 13, 36 |

Group 11 is four runs, because 19 drawings with plates up to 4.7 m long are more than one run holds; group 02 because its barrel alone fills one.
