# Brief: make the head look like the picture

The user chose head A from `design/head/images/sheet-a.jpg`. The parts in `design/head/parts/` fit together, but they no longer look like it. Reshape them until they do. This is the most visible thing on the whole robot, so the look decides, and the fit has to follow.

Look at `sheet-a.jpg` (quarter, front, side), `images/robot-a.jpg` and the rear of A in `images/rear.jpg`, then at today's `parts/whole-front.jpg`, `whole-quarter.jpg` and `whole-rear.jpg`. Read `parts/README.md`, then `kit.py`, `shell.py`, `guards.py`, `bowl.py`, `crest.py`, `face.py` and `whole.py`. The parts are short scripts driven by corner tables. Change the tables and, where needed, the shapes they describe.

## What is wrong today, against the sheet

1. **Brow.** Today it is crumpled into triangles, and it bulges. On the sheet it is one calm, straight band that wraps the front: upright faces that lean back a little, one shallow fold in the middle under the crest, one crisp corner at each side, level top and bottom edges, the bottom one rising slightly to the middle. It has a narrow dark slot in the middle and one small red marker on the robot's left. Every face is flat.
2. **Crest.** Today each blade is a wide plank chopped by crosswise seams. On the sheet it is a long, slim, clean blade with one fold or seam along its whole length, bevelled edges, a slanted cut at the tip, and it is thick enough to read from the side. It rises steeper and stays narrow. If a blade must be made of several pieces, split it along its length. The six-sided boss is smaller than the brow is high.
3. **Mask.** Today it is wide and flat. On the sheet the middle is a tall, narrow snout, proud of the face, that runs from between the eyes down to the chin, with three upright dark slots in its lower half. The faces beside it fall back steeply. The cheek plates are clean five-sided shields, leaning in at the bottom, clear of the guards.
4. **Eyes.** On the sheet, dark sockets under a lowered lid, with a thin bright slit each. The lids angle down to the nose, so the face looks stern and calm.
5. **Guards.** "Close guard": three separate, thick, stepped tiers, close to the head and nearly upright. Only the lowest flares, and only a little. Today the lower two flare far too much and stand open at the front. The top tier is a tall, almost square side plate with a recessed panel held by six bolts. Each tier overlaps the one below with a clear shadow step.
6. **Bowl.** Calm large facets, a flat roof plate, and seams that run front to back. Close to right today.

## Keep

- Width 2.40 at the lowest guard, roof at Z 17.40, crest tips at Z 18.00. The sheet was drawn 0.2 to 0.3 m too tall for its width, so match its shapes and proportions side to side, not its height.
- Everything `parts/README.md` fixes for the inside, the neck, the hinges, the player's place and the lifting plates. If the look can't be had without moving one of these, choose the smallest move, and list it.
- Separate pieces, real walls, real screws, the build order and the player's reach. Part numbers stay unless a part goes or comes. Every file's own check still passes: `python3 -B design/head/parts/NAME.py`. Never loosen a check.

## Also fix

- The front returns of guards 101 and 102 and the front ends of hoops 111 and 112 run through the brow's rear ends (x .90 to .93, y .41 to .47), and 101's return crosses side plate 203.
- The bowl's rear corner stands 24 mm outside guard 101 at (.905, -.645, Z 16.84).
- No file is checked against the others, which is how those got through. Add that check to `whole.py`: every solid of one file against every solid of the others, closed and with the face open, and name each pair that cuts.

## How

Work by eye, in rounds: change, draw, put your front, quarter and side views next to the sheet's in one picture, and name what still differs. Do at least four rounds, and stop when a stranger would say both show the same head. Draw from the sheet's viewpoints and with plain light, so that flat faces read as flat, and don't draw triangle edges. For Blender use only the command `blender` from PATH.

Leave `parts/form-compare.jpg`, with the sheet's three views above and yours below at the same size, and draw `whole-front.jpg`, `whole-quarter.jpg`, `whole-rear.jpg` and `whole-open.jpg` again. Bring the CSV files and the README's numbers up to date.

## Limits

Change only files in `design/head/parts/`. No commit, push or branch, and no Godot. No names, home paths or personal details in files. End with `parts/form-notes.md`, at most 30 lines: what you changed, what still differs from the sheet and why, every interface you moved, and each check's result.
