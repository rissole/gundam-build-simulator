# CH-01 chest concept sheets

2026-12-24 · **Look packet, ready for the user, not yet approved.** All four sheets are usable with
the errors listed below. Where a sheet and its guide differ, the guide is right.

Order of authority: [upper-body interfaces](../upper-body-interfaces.md) and
[chest specification](../chest-and-cockpit.md) for numbers, the guide pages for shape and place, the
sheets for surface and detail, the [turnaround](../../visual-design/turnaround/README.md) for the
overall look.

| Sheet | State | Rules |
| --- | --- | --- |
| [Assembled](ch01-assembled.jpg) · [guide](ch01-guide-assembled.jpg) | Use | Plate surfaces, intakes, hatch pulls, where the ochre goes |
| [Armour](ch01-armour.jpg) · [guide](ch01-guide-armour.jpg) | Use | Which plates exist and how they split |
| [Structure](ch01-structure.jpg) · [guide](ch01-guide-structure.jpg) | Use, two labels corrected | How the frame is rendered; members and joints come from the specification |
| [Waist options](ch01-waist-options.jpg) | Use | The abdomen choice only |
| [Side comparison](ch01-side-comparison.jpg) | Use | Chest depth, for the user |
| [Back vents](ch01-vent-options.jpg) | Use | The vent choice only |

`python3 design/torso/images/ch01_guides.py` redraws the guides from the settled numbers (Pillow
only, about 30 s); add `side` or `vents` for those two pictures.

## True proportions

Metres; X right, Y forward, Z up.

| Item | Size and place |
| --- | --- |
| Chest | 4.80 wide at Z14.80, 2.85 deep (Y−1.20..+1.65), 4.32 high (Z11.30..15.62) |
| Pectoral plates | From \|X\| 0.62 to 2.40; main face Z13.10..15.35, lower facet tucks in to Z12.60 |
| Sternum hatch | 1.20 × 1.70, Z12.86..14.56, hinged along the top edge, opens 90° up |
| Intakes | One per pectoral, 0.82 × 1.20, ochre four-sided frame, three upright louvres |
| Shoulder bay | Open from Y−1.09 to +1.10, above Z13.25, outside \|X\| 1.70 |
| Shoulder socket | Ball centre (±2.45, 0, 14.40); a cup opening down, tilted 15° out, on a short straight root from the chest side |
| Collar | Separate ring 2.10 × 1.70, top Z15.62; a dark deck slopes down to the plate tops |
| Rear plates | Centre 1.20 wide; side plates out to \|X\| 2.40, upright at Y−1.15 up to Z15.20 |
| Vent strips | \|X\| 1.36..1.64, Z12.60..13.95, beside the backpack |
| Lower frame | Rear corner posts out to \|X\| 1.32 below Z12.0, proud of the taper |
| Abdomen (option A) | Three lapping segments, Z12.10..10.90, 1.90 wide narrowing to 1.30 |
| Waist bands | 2.20 × 1.60; upper Z10.86..11.25, lower Z10.40..10.70 at the front |
| Backpack | 2.40 × 2.80, Z11.30..14.10, 1.00 behind the rear plates |

## Must not change

- Two large pectoral plates with one ochre intake each, and a dark hatch between them.
- The pectorals are the widest and furthest forward mass; everything below narrows quickly.
- Dark open bay between the front and rear chest wings, on both sides.
- Off-white plates over gunmetal, ochre only on intakes, hatch pulls and nozzle lips, red only as
  tiny bars. No windows, no paired horizontal chest slots.
- Nothing bridges the gap between the waist bands.

## The side view is slimmer than the approved picture

![Approved picture and chest sheet at one scale](ch01-side-comparison.jpg)

The turnaround draws the chest about **3.8 m** deep: 204 px at 53.4 px per metre, or 3.75 m if
scaled from its own 4.80 m chest width. The approved silhouette is 2.85 m, a quarter less. The
turnaround README said the opposite and is corrected. The cockpit, core and hatch layouts all use
2.85 m.

## Abdomen choice

![A and B](ch01-waist-options.jpg)

| | A: three segments on the upper band | B: third segment on the lower band |
| --- | --- | --- |
| Look | 0.55 m of dark waist between the last segment and the hip guards | Closer to the turnaround, whose third segment sits at Z10.5..10.9 |
| When the waist moves | All three move with the chest | The third stays with the hips and slides past the second by up to 0.34 m |
| Cost | None to the hip | A new bolted plate on the finished hip, over the yaw-lock window (X±0.15, Z10.44..10.67) that the user chose to keep open |

**Recommended: A.** It leaves the finished hip and its lock window alone. The price is a darker
waist than the approved picture. The last segment must stop at Z10.90, because the chest leans.

## Back vent choice

![A and B](ch01-vent-options.jpg)

The user chose vents that run down to the hip (2026-10-20). The silhouette approved later is too
narrow below Z12.60 to carry them straight down.

| | A: stop at Z12.60 | B: turn inward and follow the taper |
| --- | --- | --- |
| Look | A 1.35 m slot on each side of the backpack | 2.10 m shows; below Z12.60 about 60% is behind the backpack, all of it by Z11.85 |
| Cost | Gives up the run to the hip | A tail on each rear side plate, over the frame's rear posts, the rear waist-bolt windows and the backpack latch roots. Those would move, or the tail needs gaps |

**Recommended: A.** The approved turnaround has no long strips on its back. B shows
0.75 m more, but narrowing behind the backpack, and it covers bolts the player has to reach.

## Rulings

- **Front rail:** the front ties bolt to a fixed rail across the front above the cockpit opening,
  Z14.88..15.04. The chest breakdown confirms the place and moves the ties' upper ends up to it; the
  specification stops them at Z14.65. It also has to settle two clashes: the rail overlaps the front
  lifting-shoe space by 0.06 m in height, and the guide draws the ties at Y1.12..1.20 where the
  specification has 1.05..1.12.
- **Collar:** one ring. Its dark deck stays on the body.

## Known drawing errors

Measured against the guides on 2026-12-24. The plates agree within 2% in FRONT, SIDE and BACK, and the
cups reach 0.1 m too far out. Labels, dimensions and counts match, except where listed.

**Every off-white plate** is tanner than approved. The palette value, #D2C8BC, rules.

**Assembled**
- The upper WAIST BANDS leader ends on the third abdomen segment. It means the dark band behind it.
- SIDE draws a thick border round the shoulder bay, leaving 1.6 m. The bay is 2.19 m, open at the top.
- The cup is 1.12 m across in SIDE; it is 0.96 m.
- The abdomen segments are three blocks with dark gaps; each laps over the one below.
- The intake frames are about 15% too wide.
- BACK: the vents end at Z12.78, not 12.60, and the lower band has a window that belongs only on the front.
- The gap between the waist bands is 0.08 to 0.11 m; it is 0.16 m at the front.
- The dashed pauldron outline is missing in SIDE and stops at the body in FRONT.

**Armour**
- The pectorals' lower facet, 0.50 m high, is drawn as a narrow bevel. Take the plate from the
  assembled sheet and guide.
- The intake frames are 15 to 25% too wide, and their openings match them.
- The dark body only shows where plates go. Its panels and bolts are invented.

**Structure**
- The front rail is half as deep again as it should be (0.24 against 0.16 m) and hides the shoulder
  crossmember behind it. The run's crossmember label pointed at the rail, so that label now says FRONT
  RAIL and the crossmember is labelled in the inset. Only those labels were edited.
- The inset shows three diagonals. There are two ties; take them from the main view.
- The waist band is 15 to 20% too wide, its side windows are missing, and the flange overhangs it. The
  flange is narrower than the band, and the spine stands on its own feet outside it.
- The four bolts on each shoulder root's face are invented; the root bolts go in from behind.
- The 4900 dimension runs between the cup centres. The right one is hidden, so it looks like the rail's
  width; the rail is 3.34 m.
- The dashed cockpit box is faint on the left.

**Waist options**
- The segments are drawn 17 to 28% too narrow: 1.6 m at the top and 0.9 m at the bottom, against 1.90 and
  1.30. Both options will show less dark waist than the picture.
- The gap between the bands is drawn about 0.03 m high; it is 0.16 m at the front.
- The lower band is drawn taller than the upper one; it is shorter (0.30 against 0.39).
- The yaw-lock window in the lower band is missing. B's plate would cover it.
- The segments are drawn edge to edge; each laps over the one below.
- In B the second segment stops at the top of the upper band; it should cover it to Z10.90.
