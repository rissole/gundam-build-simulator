# Head run 4: the crest

Read [README](README.md) first. RUN is `head_crest`. Two ochre blades, 2.60 from tip to tip, on a yoke; the six-sided nut in the middle is the robot's last piece. From afar the crest is two strokes of colour: clean edges and one long fold are the whole effect. 6 numbers, 9 pieces.

| HD- | Part | Copies | Finish | Triangles |
| --- | --- | --- | --- | --- |
| 402 | Front skin | -R, -L | Ochre | 3600 |
| 403 | Rear skin | -R, -L | Ochre | 3000 |
| 401 | Blade core | -R, -L | Ochre | 2600 |
| 412 | Yoke with its saddle | 1 | Frame | 5000 |
| 413 | Crest nut | 1 | Ochre | 2400 |
| 231 | Crest stud | 1 | Steel | 4000 |

**Axes.** The blades lean back .28 for each 1 up: the middle of their depth is y = .878 − .28 (z − 16.986). Stud, yoke and nut stand square to them, on the line through (0, .878, 16.986) along N = (0, .963, .270). A blade's outline (x, z): (.075, 17.061) (.140, 16.889) (.274, 16.969) (1.294, 17.854) (1.300, 18.000) (1.190, 18.000). It is 90 deep along Y, 86.7 along N: skins 8, core between. Work in a frame of x, the slope upwards and N; `facts.txt` gives the rest.

## Shape

**402, front skin: the blade.** The design already draws the fold: a ridge 17 proud, a little above the middle of the face, from (.145, 17.024) to the tip at (1.289, 18.000), with a wide slope on each side and a narrower, steeper one along each long edge. A fine dark groove runs along the ridge as in the picture, 9.1 wide square to it, its floor 3 above the blade's flat. Keep all of that, straight from root to tip, and finish it:
- **One clean fold, no crosswise seam or step anywhere.** Each of the four slopes is one flat field from root to tip. If your solid shows a triangle or a kink in one, rebuild it from the design's own lines; don't smooth it.
- **Clean tip.** The design's slopes stop short of the outline there and leave two bare flats with a step, at (1.296, 17.904) to (1.289, 18.000) and at (1.147, 17.964) to (1.208, 18.000). Carry each slope's plane out to the outline: at most 7 more than drawn, no flat, no step.
- **Root.** The ridge begins in an upright wall just outside the nut, whose corners sweep a circle of .147. Cut that wall back to .150 from the stud's line, a clean arc or two straight facets. It is the one step the blade has.
- The groove as the design cuts it, its two lips broken by 1 at most, open at both ends.
- A bevel of 5 all round the outline's outer edge, mitred at the six corners. Along the upper edge the steep slope begins at the bevel's inner line, so no sliver is left between them; along the lower edge a flat strip lies between, as drawn. The tip stays blunt as in the picture: a short upright edge, a flat top. No point, no hook.
- The two root screws at (.205, 17.018) and (.260, 17.066) are the picture's dark bolts: round each a flat seat 36 across, square to the hole, let 7 into the slope where the hole's middle is, its mouth broken by 1. No deeper, or too little of the hole's wall is left.
- Behind, its four bosses stay as drawn. The skin is right as the design draws it: `r.as_drawn(402, 'its fold is the design\'s')` if the check calls it the block-out.

**403, rear skin.** The robot's back is seen from the walkways, so it gets the same fold: a ridge 6 proud on the line of the front one, falling to nothing at the edges, and the same bevel of 5 all round, also under the yoke. No groove. Flat seats 22 across, level with the drawing, so that the ridge runs on past them, round its four screws at (.44, 17.261) (.66, 17.448) (.88, 17.636) (1.10, 17.824). Where the yoke lies, x under .400, its face stays plain as drawn; the ridge ends there in one short slope.

**401, core.** Walls 16, three ribs, 36 thick. Seen only while it is built: in both flanks of each rib one shallow pocket 6 deep, 14 clear of its edges, corners cut off. No hole through a rib. Its two faces carry the skins and stay. The outer edge shows as a line between the skins: keep it at its drawn size and break both its edges by 3, which gives two fine dark seams round the blade.

**412, yoke: forged.** Three things in one piece:
- *Tube,* 110 across, from −.100 to +.042 along N, round the stud's bore. A bevel of 5 round both outer edges; the bore's mouths broken by 1 at most: the stud's collar bears on the rear one.
- *Two arms* behind the blades, x .040 to .385. Their front faces carry the blades and stay flat. Rear side: they taper in depth from 26 at the tube to 14 at the tips, with one raised spine 30 wide from tube to tip; where arm meets tube one flat gusset facet each side, no notch.
- *Saddle:* the hollow dark hood behind and under the nut, x ±.112, from Z 16.880 up. It hides the gap between bowl and blades. Outside calm and faceted, with a bevel of 5 on every edge that shows; its underside, over the brow, stays at Z 16.880. Inside only broken edges. Its rear edge follows the bowl: leave its line.

**413, nut.** Six sides, a point up, 294 over the points, 82 thick from .0455 to .1275 along N. **The front is closed:** the bore comes from behind and ends 22 under the face. On the front a facet 16 wide round all six edges, then one calm flat face, nothing on it, as in the picture. The six side faces are plain. On the rear a break of 3 and the mouth broken by 1. The drawn rear stands 3.5 clear of the yoke's tube, which it should press on: add a round land there, 100 across, 3.2 high, round the bore. The front face is what the player looks at when the robot is finished: perfect mitres.

**231, stud.** Turned, from −.400 to +.100 along N, 48 thick, with a collar 100 thick from −.300 to −.1005. Threads as rings of V-grooves 2 deep, 3 wide, 5 apart: seven at the front from .057 to .089, seventeen at the rear from −.392 to −.312. Use `r.relieve(231)`; if the check still refuses the front ones, leave that length smooth and say so. Both ends with a bevel of 4. Collar: a bevel of 4 on its rear edge, 1 on the front edge, which carries the yoke, and two flats for a wrench that face up and down the slope, never sideways, 8 deep, 40 long, starting 30 behind that front edge.

## Rules of this run

- `r.relieve` only 231. Hole places don't move. The nut turns: within .150 of the stud's line nothing on the blades stands above the blade's flat.
- Tips stay inside X 1.300 and Z 18.000.
- No rows of small screws here: the picture has none on the blades.
- Ochre stays ochre, without paint. Calm faces: `r.plain(402, ...)`, `r.plain(403, ...)`, `r.plain(413, ...)`.
- **Pictures,** four beside the sheet: 402 from a quarter; then the whole crest from the front, from behind and from below.
- **Order:** 402, look; 403, 413, 412, 401, 231. **Export at most 1200 KB.** Pass: the runner's PASS and `python3 models/head/src/accept.py head_crest 1200`.
