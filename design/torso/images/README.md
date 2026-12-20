# PV-01 hip assembly concept sheets

2026-12-20 · Look demo phase 1 · **approved by the user 2026-12-20** (all four sheets; drawing errors below are fixed in the model, not redrawn)

| Sheet | Selected image | What to review |
| --- | --- | --- |
| Assembled | [PV-01 assembled](pv01-assembled.jpg) | Low front three-quarter, front, right-facing side and back. Check the guard overlap, widened thigh tops, rear silhouette and gap between the two waist bands. |
| Armour | [PV-01 exploded armour](pv01-armor.jpg) | Front guards, top panels, spring hinges, outer plates, central plate, socket caps, three rear skirts and two four-panel waist bands. |
| Structure | [PV-01 structure](pv01-structure.jpg) | Bare bridge, sockets, six hip drives, services and exploded waist stack. The inset separates one socket, leg ball, retaining halves and stop cage. |
| Cylinder | [PV-200 exploded cylinder](pv200-cylinder.jpg) | One of the six interchangeable bench builds, with the external neutral lock and hose pair. |

![PV-01 hip assembly in four views](pv01-assembled.jpg)

## Drawing authority and checks

Use the [20 December hip revision and decisions](../pelvis-and-waist.md#look-demo-revision--2026-12-20)
for the exterior and build order, the [interface specification](../pelvis-and-waist.md#working-interface-specification--2026-10-24)
for joint geometry, the [CSV](../hip-components.csv) for parts and the
[proportions](../../proportions.md) for scale. The December decisions put **both**
waist bands on the hip and the front guard hinges along the **top**.

I checked the printed part numbers against the CSV, including both suffixes in
paired labels. All 12 assembled, 22 armour, 22 structure and 10 cylinder callout
IDs match. Some captions shorten the names or identify a pair together. PV-01
identifies the sheet set. PV-200 names a prepared assembly. The inventory totals
614 physical items including 472 hardware items when the six PV-200 assemblies
are excluded from the sum. (Since 2026-12-20 the keepers are part of their
pins, giving 598 and 456.)

The drawings follow the project's original turnaround. I found no outside
character or unit markings. The observations below concern the selected images.
Use the written dimensions and stock counts wherever an illustration disagrees.
Approval of the look is the next checkpoint before modelling. No model, solid
clearance check or playable assembly was made in this pass.

## Known drawing errors

### Assembled

- The four printed dimensions are correct. The 3600 mm span covers fixed armour
  only. The side HIP 9200 dot lies on the outer cover in projection, forward of
  the visible circular joint. The waist looks wide in front and the view scales
  vary. Use hip centres X ±1100 at Z9200, bearing Z10500, chest seat Z11300,
  waist width 2200 and band gap 50 mm. Each thigh reaches 2150 mm wide with
  200 mm between the inner faces.
- The rear centre panel is too broad relative to its neighbours. Use 1200 mm
  in the middle and 1020 mm per side. The front guard tips, recesses, ochre
  side trim and bolt wells vary between views. The dark socket caps blend into
  the lower band. The exposed upper hinges are clearest in the front views.

### Armour

- All 28 non-fastener pieces in the armour group are visible, including four
  PV-502 brackets, two PV-503 pins and two PV-511 hinges. The 70° and 65° arcs
  give the opening limits. The drawn plates are partway through their swings.
  The two PV-511 axes look nearly parallel to the front hinge pins. The side
  hinges should run fore and aft so the lower edges swing outboard.
- The pins float above the bracket bores for visibility. Withdraw them along
  the transverse axis. The rear arrows read as downward on paper. All three
  rear panels come straight aft, while PV-505 comes straight forward. The cap
  lift and band panel offsets are illustrative pending access checks.
- The rear pieces are almost equal in width here. The outer plates lose the
  assembled view's ochre edge detail. Bolt wells on the band pieces vary and
  the core simplifies the sockets and omits the waist mechanism. Use the
  written allocation of 40 captive bolts across fixed armour, caps and bands.

### Structure

- **Three frame leaders are misplaced.** PV-101 is the
  upright centre block. PV-102-L/R are the two sloped braces. PV-103 is the
  small plate directly under the toothed bearing. The PV-101 line stops short,
  PV-102 points to that plate and PV-103 points toward the beam below. The
  PV-401 text sits beside the right service block without a clear leader.
- Three long PV-200 cylinders per side are countable. The drawing flattens them
  into a row on one lower bracket and puts the middle drive under the cage.
  Use three separate leg-owned lug carriers around each spar and three housing
  clevises outside the ring. The outer/front, inner/front and inner/rear axes
  follow the [A/B eye centres](../pelvis-and-waist.md#three-cylinder-hydraulic-hip-drive),
  mirrored in X. The housing hoses suggest only part of the six pairs. The
  index rails, parking catches, keepers and pin access are unresolved here.
- The inset has two PV-120 halves with four vertical holes and two PV-130 halves
  for one hip. The holes cluster toward the back. Place them at 45°, 135°,
  225° and 315° on a 575 mm radius. The retaining annulus is too narrow and
  the cage too tall. The three upper clevises look like single tabs. Each needs
  two cheeks. The inset truncates the leg-owned ball and neck, which continue
  into the spar as one part.
- Four lifting eyes, four chest keys and two short lean cartridges are visible.
  The cradle appears supported only by the cartridges. It pivots on both
  trunnions. The journals, locks, hose routes and open service passage require
  the written waist layout.

### Cylinder

- All nine PV-201 through PV-209 pieces and one PV-402 pair are identifiable.
  The rod and barrel look short and thick. The gland, collar and rod-eye
  openings appear oversized for the rod. Use the specified 140 mm barrel,
  70 mm rod, 1323 mm neutral eye spacing and 660 mm stroke.
- The two opposed parking lugs are small. Check their reach to ±110 mm along
  robot X in the installed pose. The separated PV-208 guide looks loose.
  The pin remains captive on the external rail and never enters the pressure
  chamber. Rail anchorage, collar seating, threads and valve port interfaces
  are illustrative. The two installation eye pins belong to the gantry step.

## Reference and correction record

Codex built-in `image_gen` produced all four sheets. Every round used the
[turnaround](../../visual-design/turnaround/turnaround-v3.jpg),
[low three-quarter](../../visual-design/turnaround/three-quarter-v3.jpg) and
[style sheet](../../visual-design/turnaround/style-sheet-v3.jpg), followed by
the corresponding LG-01 [assembled](../../legs/images/lg01-assembled-v3.jpg),
[armour](../../legs/images/lg01-armor-v3.jpg) or
[structure](../../legs/images/lg01-structure-v3.jpg) reference. Both mechanical
sheets used LG-01 structure and initially included the
[mechanical kit](../../../models/kit/output/board-mechanical.jpg). Armour v1
also used the selected assembled hip. Edits took the preceding JPEG first.
The [FA-02 register](../../legs/foot-and-ankle/images/README.md) informed the
review process. All images here are 1536 × 1024 JPEGs at quality 92.

Each unversioned JPEG above is v3 after two correction rounds. The links below
preserve the exact prompts and both superseded drafts for each sheet.

| Sheet | Initial drawing | First correction | Second correction |
| --- | --- | --- | --- |
| Assembled | [v1 prompt](prompt-pv01-assembled-v1.txt) · [draft](pv01-assembled-v1.jpg) | [v2 prompt](prompt-pv01-assembled-v2.txt) · [draft](pv01-assembled-v2.jpg) · Width and top hinges | [v3 prompt](prompt-pv01-assembled-v3.txt) · Restore rear seams and redirect skirt leader |
| Armour | [v1 prompt](prompt-pv01-armor-v1.txt) · [draft](pv01-armor-v1.jpg) | [v2 prompt](prompt-pv01-armor-v2.txt) · [draft](pv01-armor-v2.jpg) · Rear arrows and hinge bores | [v3 prompt](prompt-pv01-armor-v3.txt) · Close caps, broaden outer plates and show axial pin withdrawal |
| Structure | [v1 prompt](prompt-pv01-structure-v1.txt) · [draft](pv01-structure-v1.jpg) | [v2 prompt](prompt-pv01-structure-v2.txt) · [draft](pv01-structure-v2.jpg) · Move frame above sockets and separate legs | [v3 prompt](prompt-pv01-structure-v3.txt) · Support lower eyes and correct ring holes |
| Cylinder | [v1 prompt](prompt-pv200-cylinder-v1.txt) · [draft](pv200-cylinder-v1.jpg) | [v2 prompt](prompt-pv200-cylinder-v2.txt) · [draft](pv200-cylinder-v2.jpg) · Eye interfaces, pin guide and hose separation | [v3 prompt](prompt-pv200-cylinder-v3.txt) · Oppose the parking lugs |

The generator rejected an earlier wording of the second correction for
[structure](prompt-pv01-structure-rejected.txt) and
[cylinder](prompt-pv200-cylinder-rejected.txt) before rendering. Neither
produced an image. Both revised prompts used the original v2 drafts.

## Proposed clarifications for the specification

- Mark upper band ownership as settled in the waist-band paragraph, consistent
  with decision 4. Keep both bands in the hip inventory.
- Reconcile the socket cap edge at |X| 1.81 m with the fixed limit of 1.80 m
  before tracing. Check the fixed depth too. The front plate at Y +0.92 and
  rear skirt at Y −1.00 imply 1.92 m against the 1.80 m shared envelope.
  Keep the 3600 mm width datum for review.
- No CSV changes proposed. After look approval, check hinge travel against the
  widened thighs, the three cylinder routes per side, ring tool access and
  waist movement with both bands in place.
