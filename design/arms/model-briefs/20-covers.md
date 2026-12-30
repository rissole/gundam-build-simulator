# 20 · The closing pages

Use the Proposal on [the accepted sheet](../parts/elbow-covers.jpg) and [the six seats](../parts/elbow_covers.md). The drawing already contains the finished curvature, steps, catches and running clearances. Keep the constant gauge faces as drawn. Seams are the actual gaps between pressings. Break free edges for light and touch. No added fields or flutes. Keep the 0.5 mm limit on projection.

| Run | Number | Triangles per copy | Keep |
| --- | --- | ---: | --- |
| arms_clip_skins | 265 | 3200 | Four half barrels. Dark lining only under the two curved spring saddles. |
| | 266 | 3200 | Dark bridge with a blade gap on each gear and both tails accessible. |
| | 697 | 1800 | One end turned round at the rear, with two three-degree shoes. |
| arms_clip_seats | 267 | 2200 | One plain oval with two running holes. Neither sliding face takes a recess. |
| | 268 | 2000 | Satin annulus, dark centre, continuous socket. Keep the button and seat flat. |
| | 147 | 1200 | Chrome on the stationary split wrap, grip lining inside. Three copies at installed eye height. |

Use the arm runner and accept.py with 500 KB for skins and 330 KB for seats, rounded up from 60 bytes per budgeted triangle. Inspect both sheets, then the assembled [comparison](../parts/arm-comparison.jpg). Run covers.py, whole.py, elbow_covers.py check 5 and whole_fit.py from the parts folder. For the comparison run python3 -B design/arms/parts/compare.py from root with TMPDIR set to scratch.
