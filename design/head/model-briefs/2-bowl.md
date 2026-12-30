# Head run 2: the bowl

Read [README](README.md) first. RUN is `head_bowl`. The helmet's dome: ten plates, folded once, closed by a flat roof. It is cut like a stone, and its beauty is that the corner lines run true from foot to roof. 7 numbers, 12 pieces.

| HD- | Part | Copies | Finish | Triangles |
| --- | --- | --- | --- | --- |
| 203 | Side bowl plate | -R, -L | Ivory | 3800 |
| 204 | Front corner plate | -R, -L | Ivory | 3800 |
| 202 | Rear corner plate | -R, -L | Ivory | 3800 |
| 201 | Rear bowl plate | -R, -L | Ivory | 3800 |
| 205 | Front bowl plate, one across the middle | 1 | Ivory | 5600 |
| 206 | Roof plate | 1 | Ivory | 4400 |
| 207 | Lifting eye lid | 2 | Ivory | 500 |

**Corners of the outside,** (x, y) in mm from the rear middle round to the front middle, the same at −x; straight between them and between the heights. All faces are flat:

| | Z | 0 rear | 1 | 2 | 3 | 4 | 5 front |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Foot | 16840 | (0, −965) | (375, −965) | (835, −551) | (835, 497) | (475, 785) | (0, 785) |
| Knee | 17370 | (0, -748.82) | (423.82, -748.82) | (716.45, -485.45) | (716.45, 382.63) | (440.13, 603.68) | (0, 603.68) |
| Top | 17540 | (0, -540.0) | (190.0, -540.0) | (360.0, -387.0) | (360.0, 154.0) | (215.0, 270.0) | (0, 270.0) |

201 fills field 0–1, 202 1–2, 203 2–3, 204 3–4, 205 4–5 and its mirror image. Each stops 3 short of the corner line: 6 of dark seam between neighbours. Thickness as drawn: 9 at the foot, 12 at the knee.

## Shape

**201 to 205, one function, five sets of numbers.** Nothing stands on the faces: two flat fields, one knee.

- **Seams:** along both upright edges a bevel of 6 at 45 degrees, straight on over the knee. Two bevels and the dark gap make one crisp line down each corner of the dome, the same width at all ten. The rear seam at X 0 too.
- **Knee:** one facet 10 wide, evenly between the two fields, mitred into the bevels at its ends. All knees meet at one height.
- **Foot:** a break of 5 outside, 3 inside. Top edge: 2.
- **Lips:** behind each seam the plate turns in, so nobody sees a thin edge: a lip 10 thick reaching 22 behind the plate's inside, its outer side in one plane with the seam's face. From Z 16850 to 17000 and from 17080 to 17485, ends cut off at 45 degrees. Never closer than 10 to a ring. HD-202 relieves both lips at the fold to pass the ledge and offsets the rear return along the plate by 23 below and 6 above.
- **205** has the crest stud's round hole, as drawn: a bevel of 5 round it outside; inside a collar 12 wide, 14 deep behind the plate. **It must end flat at Z 17000:** a full round one runs into the ring above it.
- **Plain:** both fields of all five, outside and inside. No panels, ribs, grooves or steps. `r.plain(number, 'calm outer faces', '+X -X +Y -Y +Z -Z')`.

**Small screws** run only just under the fold, 30 mm below it, spaced about 130 mm apart. Keep the upright bevels clean. The real fasteners stay on their seats.

**206, the roof:** eight-cornered, 9.5 thick, underside Z 17540.5, top Z 17550, edge sloped as drawn, half width 339 mm at the top. The top edge gets one bevel of 4, mitred at every corner. Round both square windows a bevel of 2. Twelve stepped holes along its edge and nothing else on top: real screws lie in them like a row of rivets, so no `r.row` here. Underneath two cross ribs 14 wide, 12 deep, at y −130 and −270, |x| up to 270, ends sloped. The outermost 60 of the underside stays bare: a ledge lies there. `r.plain(206, 'calm roof', '+Z -Z')`.

**207, the lid:** fits its window with 2 all round as drawn. Top edge bevelled by 2. In the middle of one long side a finger notch 30 long, 10 wide, 3.5 deep. Two stepped holes, for flat studs. `r.plain(207, 'a flat lid', '+Z -Z')`.

## Rules of this run

- `r.holes(o)` cuts every hole the design has. 20 of plain face round each. The screws, the rings and the lids' studs are not yours: model none.
- The rings touch the plates' inside at Z 17010 to 17070 and 17495 to 17525: nothing grows there.
- Nothing grows outside. Z 17550 is the limit. `r.finish(grow={**{f'HD-20{i}': .023 for i in range(1, 6)}, 'HD-206': .013})`, for lips, collar and ribs inside.
- **Pictures:** the whole dome from the front quarter beside `sheet-a.jpg`; two plates' seam close; the side. First question: do the seams run as one line, and are the faces calm?
- **Order:** 203 and 204, look at their seam; 202, 201, 205, 206, 207. **Export at most 1500 KB.** Pass: the runner's PASS and `python3 models/head/src/accept.py head_bowl 1500`.
