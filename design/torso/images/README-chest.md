# CH-01 chest concept sheets

2026-12-24 · **Look packet, not yet approved.** Waist options is usable. Assembled, armour and
structure are being redrawn ([task file](../../game/handoff/swarm/F2-image-rerun.md)); until then
use their guide pages, never the pictures.

Order of authority: [upper-body interfaces](../upper-body-interfaces.md) and
[chest specification](../chest-and-cockpit.md) for numbers, the guide pages for shape and place, the
sheets for surface and detail, the [turnaround](../../visual-design/turnaround/README.md) for the
overall look.

| Sheet | State | Rules |
| --- | --- | --- |
| [Assembled](ch01-assembled.jpg) · [guide](ch01-guide-assembled.jpg) | Redraw | Plate surfaces, intakes, hatch pulls, colour balance |
| [Armour](ch01-armour.jpg) · [guide](ch01-guide-armour.jpg) | Redraw | Which plates exist and how they split |
| [Structure](ch01-structure.jpg) · [guide](ch01-guide-structure.jpg) | Redraw | How the frame is rendered; members and joints come from the specification |
| [Waist options](ch01-waist-options.jpg) | Keep, with the errors below | The abdomen choice only |
| [Side comparison](ch01-side-comparison.jpg) | Remake after the redraw | Chest depth, for the user |

`python3 design/torso/images/ch01_guides.py` redraws the guides from the settled numbers (Pillow
only, about 30 s).

## True proportions

Metres; X right, Y forward, Z up.

| Item | Size and place |
| --- | --- |
| Chest | 4.80 wide at Z14.80, 2.85 deep (Y−1.20..+1.65), 4.32 high (Z11.30..15.62) |
| Pectoral plates | From \|X\| 0.62 to 2.40; main face Z13.10..15.35, lower facet tucks in to Z12.60 |
| Sternum hatch | 1.20 × 1.70, Z12.86..14.56, hinged along the top edge, opens 90° up |
| Intakes | One per pectoral, 0.80 × 1.15, ochre four-sided frame, three upright louvres |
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

## Known drawing errors

**Waist options**
- The gap between the bands is drawn about 0.03 m high; it is 0.16 m at the front.
- The lower band is drawn taller than the upper one; it is shorter (0.30 against 0.39).
- The yaw-lock window in the lower band is missing. B's plate would cover it.
- The segments are drawn edge to edge; each laps over the one below.
- In B the second segment stops at the top of the upper band; it should cover it to Z10.90.

**First run of the other three, and why they are redrawn**
- All: the shoulder socket is a round porthole facing sideways or forward. It opens downward.
- Assembled: the hero wraps the socket in an off-white shell with an ochre corner, so it reads as
  shoulder armour fixed to the chest. The collar is a strip 3.5 m wide instead of a 2.1 m ring.
  The chest is about a tenth too short for its width, BACK is about a sixth narrower than FRONT, and
  the vent strips sit 0.5 to 0.8 m too high.
- Armour: pectorals overlap the body, an intake overlaps its plate, arrows point inward, the body is a
  solid lump, and the collar is in two halves.
- Structure: no cockpit outline, the front ties are missing from the inset, the shoulder roots don't
  come straight out, and the ties run to the neck bridge.

## For Build Sequence

- **Front ties:** the specification ends them at (±0.64, Z14.65) but names nothing for them to bolt
  to. The guide shows a rail across the front above the capsule opening, at Z14.88..15.04.
- The guide's collar is one ring and its dark deck stays on the body. The part split is open.
