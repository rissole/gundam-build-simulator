# Brief 1, round 2: shin beam and calf stays, form and finish

**Superseded in part (round 3, 2026-12-24, `src/build.py`):** the brace's "keep
clear" space is gone. The side webs reach |X| 0.265 (|Y| ≤ 0.080), from Z 1.410 on
−X and 1.660 on +X; the ankle brace grips them. The rear rib is X −0.150…+0.050
to Y −0.210. The front lands' roots end in blunt ribs within |X| 0.317. LG-513 has
a stand-in on its land until brief 6.

Self-contained, with `design/legs/model-briefs/01-shin-and-calf-stays.md` as the
source of every interface (tables, checks, export, working rules). Where this page
differs, this page wins. Don't open other docs.

Round 1 (`models/leg-3d03/`, commit 2e51f01) fits: every check passed on review.
The form failed: silhouette, solidity, detail, finish and knee match scored 2 of 5.
It reads as a thin stalk with plain blocks stuck on. Edit `src/build.py` and
`src/stays.py` and rebuild; don't start again. Keep every hole, land face, seat,
receiver, pad face and the copied upper end exactly where it is.

Look at two images once: `design/legs/images/lg01-structure-v3.jpg` (a stout,
bolted, layered beam, near full width down to the ankle) and round 1's
`models/leg-3d03/output/views.jpg`. Match the smooth, layered, gusseted finish of
the `knee` collection.

## Fixes, in order

1. **Lower beam.** Keep the 0.300 x 0.200 core and add:
   - side webs, |Y| <= 0.080, from |X| 0.150 at Z 1.990 widening to 0.320 at
     Z 2.420, blending into the flare;
   - on -X only, a foot gusset, |Y| <= 0.080, |X| 0.250 at Z 1.410 tapering to
     0.150 at Z 1.640. None on +X: the socket land is there;
   - a rear rib, X -0.130 to +0.040, out to Y -0.200, Z 1.410-2.190, ends
     chamfered into the core and flare.
   **Keep clear:** |X| > 0.150 for Y -0.540 to +0.110, Z 1.660-1.970, both sides.
   A workshop brace grips there: keep both side faces flat at |X| 0.150. Keep the
   sockets' space above the flange holes and the front magnet flat, as in brief 1.
2. **Shading and edges.** Shade faces smooth, with sharp edges marked or weighted
   normals, before `finish()`. Break the box, flare and pocket edges by 8-10 mm.
   Bosses O0.120 get 24 sides (32 triggers false wear).
3. **Front of the box.** Replace the six slots with one raised spine: |X| <= 0.150,
   face Y 0.325, Z 2.460-4.420, 12 mm edge breaks, with 12 modelled O0.036 screw
   heads in two rows, part of the solid. At most two pockets of unequal length on
   each side, none cut by a land.
4. **Lands grow out of the beam.** Taper each root into the box instead of a plain
   block: front Z 2.940-3.510, side 3.230-3.770, knee cylinder 3.960-4.500. The
   land faces keep their size and place. Add a collar where each pad strut leaves
   the box, |X| <= 0.430.
5. **LG-480.** Taper the post from 0.150 wide at the centre to 0.110 at the bosses.
   Close the foot's sides with cheeks 45-65 mm off the centreline, Y 0.396-0.430,
   clear of the wrench window.
6. **LG-482/483.** Gusset post to arms, Y -0.205 to -0.100, at Z 2.487-2.590 and
   3.900-4.030. Gusset the rest arms' roots, 60 mm.
7. **LG-482/483 post** ends at Z 4.160, not 4.226.

These sizes haven't been fit-tested. If one breaks a check, shrink that feature,
keep the interface and report it.

## Checks and evidence

All four checks of brief 1 again, with the same commands, plus one: print the
smallest gap from the beam to the brace space in fix 1 (must be >= 0, side faces
at |X| 0.150). Budgets unchanged. At most 2 render-compare-fix rounds.

Evidence, one montage of at most 1600 px at `models/leg-3d03/output/views-r2.jpg`:
the sheet's angle, front three-quarter, rear three-quarter, the lower beam close
up, stays fitted from the rear three-quarter, and the beam with the `knee`
collection on top. Light it so the dark metal reads.

End with at most 10 lines: files, results, triangles, deviations.

## This run

Work only inside the current directory and write only under `models/leg-3d03/`.
Don't change git state, use the network, or stop any process you didn't start:
others are using this computer. One Blender process at a time, in background mode,
in the foreground of your command. Keep `models/leg-3d03/work/CHECKPOINT.md` current.
