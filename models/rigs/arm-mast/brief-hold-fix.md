# Brief: two faults on the elbow holds

This brief is self-contained but for [brief-hold.md](brief-hold.md): read its "Coordinates", "Rules" and "Check and pictures" once, nothing else. **You change `models/rigs/arm-mast/build_hold.py` only,** run it (`elbow_hold_r`, `elbow_hold_l` in `output/`) and draw `work/hold/sheet.jpg` again. Don't commit.

Look first at your own last sheet, `models/rigs/arm-mast/work/hold/sheet.jpg` if it is there, and at `look.jpg` for finish.

1. **The pull handle reads as a piece of the wheel.** From where the player stands to push the shoe in, (1.55, .36, 1.60), its black loop lies right beside the wheel's black rim. Make the loop `steel`, bright and bare, with two welded steel feet, and put a ribbed `rubber` sleeve on its middle 80 mm only, radius .0155. Place, bar radius and centre line of the loop stay. `hold_spec.json` already asks for both pieces.
2. **The shoe's cheeks are bare slabs,** worst on the left hold, which has no wheel to draw the eye. Give the outer faces of front and aft cheek a shallow recess, 3 mm deep, with a rim of 16 mm and rounded corners; hold each bronze lining and each steel lip with countersunk screws, flush or sunk, that can be seen; show a weld seam wherever two plates of the shoe meet and a seam is allowed. Every box in the JSON stays filled to its faces, and nothing stands outside it.

Then build, check (`check_hold.py` must print `ALL PASS`) and render the six views as in the first brief; at most four rounds of render, look and correct. View 5 must show the four bolts of each foot: look at them from outside, from (2.0, −1.0, 1.7), upright, not from below. End with six lines at most: triangles and KB, and what you left out and why.
