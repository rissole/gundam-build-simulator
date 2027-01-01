# Reference turnaround and style guide

2026-11-01 · **Approved by the user** (step 3 of the
[visual design process](../README.md))

Built from the user's selected concept,
[industrial service v1](../concepts/b-industrial-service/turnaround-v1.jpg), on
the [approved silhouette](../../../models/silhouette-mannequin/README.md). One
`gpt-6-astra` (high) agent generated each image with Codex's `image_gen` tool and
two corrections each. Only the approved v3 images are kept, stored as
quality-92 JPEG. All nine prompts, including the v1 and v2 generations and
corrections, record how they were made, and [notes.md](notes.md) holds the
agent's review.

| Image | Preferred | Use |
| --- | --- | --- |
| Turnaround | [turnaround-v3](turnaround-v3.jpg) | Front, side and back reference for component sheets and modelling |
| Low three-quarter | [three-quarter-v3](three-quarter-v3.jpg) | How the robot should feel from the hangar floor |
| Style sheet | [style-sheet-v3](style-sheet-v3.jpg) | Palette, surface treatment and signature details |

![Turnaround](turnaround-v3.jpg)

![Style sheet](style-sheet-v3.jpg)

## Changes from the selected concept

- **Chest intakes:** one per pectoral, an ochre-framed opening with vertical
  gunmetal louvers, replacing the concept's twin horizontal vents that echoed
  the classic RX-78. The turnaround renders these as plain vertical slots; the
  style sheet's louvered intake is the intended detail.
- **Face:** an angular gunmetal mask with a raised central ridge and a
  vertical-slat mouth grille between off-white cheek plates, replacing the
  classic slit faceplate.
- **Masses:** heavier thighs and calves, back toward the approved silhouette.

## Style guide

Derived from the style sheet and the whole-body views. It guides the concept
sheets for each component (step 4) and the in-game visual models (step 5).

### Palette

Sampled from the style sheet swatches (approximate, before lighting):

| Role | Colour | Sample | Where |
| --- | --- | --- | --- |
| Primary armor | Warm off-white | `#D2C8BC` | Every main armor plate |
| Frame and joints | Gunmetal | `#4C4C4B` | Skeleton, joints, hands, abdomen band, sternum hatch, face mask, inside gaps |
| Accent | Safety ochre | `#D4861D` | Pauldron outer corners, knee caps, hip-guard tops, toe caps, forearm side strips, crest, intake frames, grab rails, calf-nozzle lips (bronze) |
| Markings | Stencil red | `#C2332A` | Caution bars and short warning stencils only |

Keep ochre to roughly a tenth of the visible surface, on edges and
corners rather than whole plates. Paint is satin, not glossy; frame metal is
slightly rougher and darker.

### Surfaces

- **Plates:** large faceted panels with a visible chamfer on every exposed
  edge, broken by a few deep panel lines. At 18 m scale, aim for chamfers of
  roughly 60–120 mm on main plates and panel lines about 25 mm wide. Avoid
  rounded or organic forms.
- **Layering:** plates overlap with dark shadow gaps that show the gunmetal
  frame, most of all at joints, the abdomen, behind the knees and at the ankles.
- **Fasteners:** hex bolts seated in recessed wells, in small groups at plate
  corners and hatch edges, not scattered evenly.
- **Service details:** bolted access hatches with a flush latch, ochre grab
  rails near service points, and short recessed slots and vents.
- **Markings:** a few red caution bars, short stencil labels and grey unit
  numbers ("01"). Markings should be legible up close and read as small accents
  from the gantry.
- **Wear:** light edge chipping and faint grime on off-white plates, kept
  subtle. The style sheet's close-ups are heavier than intended for the whole
  robot.

### Signature details

- **Head:** off-white helmet with stepped ochre-trimmed side guards, a heavy
  brow, glowing amber eyes, the gunmetal grille mask and an ochre two-blade
  crest on an ochre forehead block.
- **Chest:** a dominant off-white block with louvered ochre intakes and a dark
  central sternum hatch.
- **Calves:** two stacked bronze-lined bell nozzles per leg in a framed rear
  recess.
- **Hands:** gunmetal fists with off-white back plates.

## Known inconsistencies

From the agent's review and inspection:

- **The chest's 3.8 m depth here is right** (user, 2026-12-25: "Chest 1B"). The CH-01 sheets and older documents
  drew it 2.85 m. Its width and height are right too. See the [side views together](../../torso/images/ch01-side-comparison.jpg).
- **The backpack and back vents here are out of date.** Use [Backpack A](#backpack-a).
- Small seams, bolt counts, stencil positions and grab rails differ between
  views, and left/right mirroring is only approximate at detail scale.
- The chest intakes are plain slots in the turnaround but louvered in the
  three-quarter view and style sheet.
- These images are not dimensioned. The [proportions](../../proportions.md)
  govern sizes and the component specifications govern construction.

## Backpack A

The [selected sheet](../../torso/backpack/images/backpack-boosters.jpg) and
[approved build](../../torso/backpack/direction.md) of 25 December 2026 supersede
the old rear view. Use [Backpack room](../../torso/upper-body-interfaces.md#backpack-room)
for the fitted outline. Measure in robot metres from the soles.

| Check | What to preserve |
| --- | --- |
| Shut | Two ivory towers in a V, 7.38 m across, tips at Z 18.57 above the 18.00 crest. Ochre cheeks face out. Both [grilles](../../torso/backpack/model-briefs/23-28-shells-and-nose.md) face forward, with dark BP-607 vanes. Keep the nose louvres and two fins. The chest back plates stay plain. |
| [Bells](../../torso/backpack/parts/bell.md) | Two Ø1.72 m mouths. Keep twelve dark tube banks per bell, three steel hoops, copper petals and six ochre lip segments. Use the fitted 6° rake and Y −3.50 rear limit. The sheet shows the earlier 23° rake. Turn each rim 90° for the last 100 mm, indexed to [its own screw ring](../../../models/boosters/src/bell_check.py). |
| Frame and core | Keep [frame B](../../torso/backpack/model-briefs/01b-forged-box.md) on BP-202/208/209 with 26–30 mm ribs and a 34 mm axle ring. Gunmetal structure and dark port caps surround the [visible core](../../torso/backpack/core-in-sight.jpg) even shut. [Core frame A](../../torso/backpack/parts/brow.md) adds the ivory brow. Omit both old core covers. |
| Open | Lift the [beam](../../torso/backpack/parts/beam.md) 0.62 m. Swing each side 48° about its upright post. Check the whole sweep to roughly 3.96 m either side and Y −3.97. The 14° flight swivel is separate. |

### Source check at `7ef5a2e68`

All 4,051 [registered sources](../../../game/workshop/assets/boosters/rest/booster-rest.json)
resolved to GLB nodes. [Listed materials](../../../models/boosters/parts.csv)
were present on the corresponding meshes. The registry still lacks 192 pieces,
including fin skins, BP-428 swivel covers, beam tongues and BP-691.
No rendered review or player verdict.

**Left top needs correction.** Transform each mesh vertex by its source pose
then its frame. Convert Godot coordinates to robot `(x, −z, y)`. The right
[nose](../../torso/backpack/parts/nose.md) reaches X +3.688 and Z 18.566.
The left reaches X −3.547 and Z 18.792. Both BP-626 caps sit at P +0.6275
and both D-20300 pins at +0.66 in booster axes. Correct the left
[key](../../torso/backpack/parts/topframe.md) to −0.66 and check the floor,
arches, crown and cheek together in the [placement source](../../torso/backpack/parts/whole.py)
and [registry generator](../../../game/workshop/tools/author_booster_parts.py).
Require equal tip heights and outboard cheeks with the intakes still forward.
For the left bell, use the [202.5° wedge index](../../game/handoff/swarm/BP1-handoff.md#following-work)
when seating the rollers. The nominal left frame fouls the catch.

Before [arm delivery](../../game/handoff/swarm/ARM-join-plan.md#delivery-gate-and-check-order),
verify four pads, eight bolts, both plugs, bands and beam catches. Reload
**Left-arm delivery** shut and neutral. The [mast study](../../game/rig-redesign/mast_flight.md)
leaves just 10 mm at the rear stay against planning bounds. Recheck both
trips and withdrawal with fitted parts. Check the opening sweep separately
with both [C+B shoulders](../../arms/parts/pauldron.md) at 18.5° rest and
through travel. The [earlier check](../../torso/upper_body_clearances.py)
used a narrower pauldron at 15°.
