# Head run 3: the brow

Read [README](README.md) first. RUN is `head_brow`. **This part makes the face's expression:** a deep, heavy, calm band that overhangs the eyes. It gets a run of its own so that you can bring it to perfection.

| HD- | Part | Copies | Finish | Triangles |
| --- | --- | --- | --- | --- |
| 221 | Brow | 1 | Ivory | 12000 |
| 222 | Brow marker | 1 | Red | 120 |

**The drawing's outside,** x mirrored at −X, straight between foot and top:

| Corner | Foot | Top |
| --- | --- | --- |
| Rear end | (.932, .501, 16.485) | (.885, .501, 16.875) |
| Side to corner | (.932, .815, 16.485) | (.885, .698, 16.875) |
| Corner to front | (.857, .936, 16.485) | (.808, .823, 16.875) |
| Middle | (0, .997, 16.511) | (0, .886, 16.879) |

Three fields a side: side, corner, front. **Each is one flat plane from foot to top,** the front one y = 1 − .08 x − .30 (z − 16.5). Left and right front meet at X 0 in a very flat fold: one fine line, no facet. The drawing has a crease of .9 in the corner field; with the table's corners it is flat. The foot rises from 16.485 at the corners to 16.511 in the middle: that line is the scowl, keep it exact.

## Shape

- **Wall** and inside as drawn, about 14.
- **Foot: the edge above the eyes, seen from below by everybody.** The band turns inwards into a flat underside, 45 deep from the outside and 14 thick, that follows the foot's line. A bevel of 18 on the outer lower edge, the same all along: the picture's broad bright line. A break of 4 on the inner edge. Over the last .10 before the rear ends the underside narrows from 45 to 30 and meets the rim there in one mitre.
- **Top edge:** a bevel of 8 outside, 2 inside. Only under the crest's saddle, X ±.115, it stays square as drawn, with a short slope at both ends: the saddle hides that.
- **Folds** between side, corner and front: one facet 8 wide from the foot's bevel to the top's, in clean mitres.
- **Rear ends** at y .501: from the foot up to Z 16.62 a rim turned inwards, 14 thick, 30 deep; above that just the end of the wall, or the brow can't be pushed on past the frame's arms. The outer edge is bevelled 5 over its whole height. They stand beside the upper guard with a dark gap; the brow must look like a thick slab there.
- **The dark slot:** x ±.090, z 16.722 to 16.758, through the wall as drawn. It is a window for the range finder and reads as one black line under the nut. Outside its mouth is broken by 3, nothing more; inside a frame 12 wide, 8 deep, clear of the opening. No glass, no filler.
- **Six real screws,** three a side at (.906, .606, 16.700), (.812, .923, 16.540) and (.358, .869, 16.840): holes as drawn, mouths broken by 1 at most.
- **Rows of small screws,** given on the outside, the same at −X:
  - along the foot of the front: (.740, .933, 16.527) to (.050, .982, 16.547);
  - along the top of the front: (.720, .839, 16.845) to (.200, .880, 16.847);
  - along the foot of the side: (.927, .550, 16.525) to (.927, .760, 16.525), `step=.10`;
  - along the top of the side: (.889, .550, 16.845) to (.889, .660, 16.845), `step=.10`.
- **222, the marker,** a thin red plate on the left half of the front, x −.76 to −.58, z 16.587 to 16.625: the drawn block with its four outer edges broken by .3. `r.as_drawn(222, 'a flat marker')`. Under it and 20 round it the brow stays flat.

## Rules of this run

- Outside nothing grows. Inside only foot, rear ends and the slot's frame: `r.finish(grow={'HD-221': .034})`.
- **The rest of the inside stays plain as drawn,** above all within 60 of the six screws: the frame's arms lie there, and the check doesn't know them. The foot's lip is no taller than 14 there.
- The bowl stands behind the top edge, the upper guard beside the rear ends, the crest's saddle and nut in front of and over the middle: the check knows them all.
- Calm on purpose: `r.plain(221, 'calm band', '+Y -Y +X -X')`.
- **Pictures:** from the front beside the sheet; a quarter from below; straight from below; the inside. If the outside shows a triangle or a kink in a field, it isn't done.
- **Order:** outside alone, `only 221`, look; then foot, slot, ends, rows; 222. **Export at most 900 KB.** Pass: the runner's PASS and `python3 models/head/src/accept.py head_brow 900`.
