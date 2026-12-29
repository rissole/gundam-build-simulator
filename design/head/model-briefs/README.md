# The head's armour and face: what the runs share

Runs [crest](4-crest.md), [brow](3-brow.md), [rings](7-rings.md), [faceplate](5-face.md), [mask](6-mask.md), [guards](1-guards.md) and [bowl](2-bowl.md) touch different files and may go side by side.

Read, in this order, and nothing else: [the arm's README](../../arms/model-briefs/README.md) from "What every run shares" to "Size", with the two pages it names there; this page; your brief. Where they differ, your brief rules, then this page.

- **Paths.** For `models/arms/` read `models/head/`: `import sys; sys.path.insert(0, 'models/head/src')`, then `from head import *`. Your script is `models/head/src/RUN.py`, the runner `python3 models/head/src/run.py RUN`, the count `python3 models/head/src/accept.py RUN KB`. Write only that script and what the runner writes in `models/head/`.
- **Numbers** begin with `HD-`: `r['HD-102']` or `r['102']`. A part with -R and -L is one drawing: shape the right one, at +X, the tool mirrors it.
- **Robot axes, metres:** X out to the robot's right, Y forward, Z up from the soles. `facts.txt` gives millimetres, and so do the briefs unless they write a point.
- `facts.txt` and `start.jpg` lie in `models/head/work/RUN/`. If they are missing: `python3 models/head/src/run.py RUN start`, once.
- **When check and brief disagree:** the arm's README, "When the check refuses what a brief asks for". The check wins, change the shape by the smallest amount that passes, and only then `r.leave`.

## What makes this head look right

It is the most looked-at thing on the robot, and the user chose it from a picture: **`design/head/images/sheet-a.jpg`. Your parts must look as if cut out of it.** View it first, then once each: `design/head/parts/form-compare.jpg` (above the picture, below the design you start from), `design/head/parts/whole-quarter.jpg`, `design/head/images/rear.jpg`. The design has the right shape and size, but flat: thin edges, no bevels, no small screws. What it lacks is your work.

1. **Large calm faces.** One face, one plane. No panel lines, vents, greebles or lettering beyond what your brief names. Where the check calls a calm face bare, use `r.plain(number, 'calm outer face', '+X +Y')` with every way it names.
2. **A bevel that catches the light.** Every outer edge that shows is one flat facet at about 45 degrees, one width along its whole length, meeting its neighbours in clean mitres. Never a rounding, never a bead of thin strips. A bevel or break of 6 takes 6 off each of the two faces. A fold between two faces is one narrow facet.
3. **Thick plates.** Edges are turned in or have a rim, so nobody ever sees a thin sheet's edge. Between plates lies a dark, even gap, and it runs on from plate to plate in one line.
4. **Rows of small sunk screws along the edges,** as in the picture. They belong to the plate; all runs make them with the same tool, last of all, after `r.holes(o)`:
   `r.row(o, (x, y, z), (x, y, z), step=.14)` sets them evenly from place to place, square to the face. Give places within 10 of the finished outside. It skips any too near a drawn hole. A row runs parallel to its edge, clear of the bevel by at least 8, and stops 40 short of a corner. One costs about 100 triangles. Rows go only where your brief names them; the larger drawn holes get real screws.
5. **From below.** The player stands under it, or hangs level with the face: lower edges, their bevels and the first 60 behind them are seen more than any top. Finish them as outer faces. What only the frame sees stays simple.

**Fixed numbers.** 2.400 wide at the lower guards' foot, roof at Z 17.400, crest tips at Z 18.000 and X 1.300. Nothing stands out past these. Inside, ribs and rims reach in only where your brief says so: the frame, the cameras and their wiring fit the design as it is drawn.

**Walls.** The least wall is a quarter of the drawn one and never under 4. Plates are 7 to 14, so relief comes from added metal, not from pockets. Metal may stand 10 past the drawing where your brief allows any; where it names more, pass it as its `grow`. A step under 2.5 doesn't count as shape.

**Finish.** Keep the one each object starts in: it is the robot's finished armour. Wear and dirt come from the finish; add none.

**Rounds.** Single parts first with `only`. At most three full rounds. **At most five pictures a run that you look at closely,** the run's sheet and `look` counted together, `sheet-a.jpg` and the three others above not, one of them from below. Judge by eye first: would the user say "that's my picture"? Finish with `accept.py`. End as the chest's page says, in at most ten lines, with every change and every part left plain. Commit nothing.
