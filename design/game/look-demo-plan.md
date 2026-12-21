# Look demo: foot → leg → hip in the approved look

Started 2026-12-20. Plan for a playable demo of the left foot, both legs and the
hip assembly, built from detailed parts and finished in the approved look.
Read [workshop state](workshop-state.md) first.

## Decisions (user, 2026-12-20)

- **Demo endpoint:** the hip assembly and both legs docked in the gantry. The rest
  of the robot stays blockout. The hip may enter the gantry before or after the
  first leg is built.
- **Look governs the outside.** Where the approved concept sheets conflict with
  older engineering interfaces or workshop rig sizes, the sheets win and the
  mechanism or rig adapts. Joint centres and the robot's datums stay fixed.
- **Both look and engineering.** Internals must read as a convincing real
  mechanism to Gundam builders: frames, bearings, actuators, hoses, bolts.
- **Full build detail.** Keep the detailed part breakdowns (the foot is meant to
  be complicated). For performance, a finished subassembly merges into combined
  meshes, as the pitch actuator already does
  (`game/workshop/scripts/assembly_render_group.gd`). Internals hide only behind
  closed armor.
- **Real models, made by Astra in Blender.** Not parametric generator scripts.
  The `.blend` is the source file. Astra models to the concept images with
  hard-surface technique (chamfers, folded plate returns, recessed hardware,
  weighted normals, baked detail), edits the file in place and iterates on
  side-by-side renders against the sheets. Astra drives Blender through Python in
  a headless session; that is the tool, not the method.
  The LG-01-3D-01 model was the other kind: coordinates fixed by the specs and the
  whole scene rebuilt by code. That is why it reads as CAD (round-3 scores 2–4/5).
  This supersedes the 2026-12-18 "no content pipeline / no leg-model integration"
  direction for these three sections.

## What exists (inventory, 2026-12-20)

Everything robot-related is in the repo; Codex image history holds only drafts
of the same sheets. No hip, torso, arm or head concept art exists.

| Section | Concept art | Part breakdown | 3D model | In game now |
| --- | --- | --- | --- | --- |
| Whole robot | Approved [turnaround, three-quarter, style sheet](../visual-design/turnaround/README.md); [concept B](../visual-design/concepts/README.md); [silhouette mannequin](../../models/silhouette-mannequin/README.md) | — | Mannequin only | — |
| Foot | [FA-02](../legs/foot-and-ankle/images/README.md) assembled, armor/soles, structure: generated, **not approved**. FA-01 sheets superseded | [foot-components.csv](../legs/foot-and-ankle/foot-components.csv) (180 rows, 737 objects; the 4 shin bolts + washers moved to the leg 2026-12-20), [hardware.csv](../legs/foot-and-ankle/hardware.csv) (254 bolts + washers), [parts.md](../legs/foot-and-ankle/parts.md), [actuators](../legs/foot-and-ankle/actuators.md), [dimensions](../legs/foot-and-ankle/dimensions.md), [assembly](../legs/foot-and-ankle/assembly-and-review.md) | Inside LG-01-3D-01 (FA-02, 3.36 m); FA-01 package (3.00 m) | FA-01 GLB, grey, old size, arrives built; player fits heel pads and pitch actuator |
| Leg | [LG-01](../legs/images/README.md) assembled, armor/thrusters, structure: **approved** | [leg-components.csv](../legs/leg-components.csv) (41 rows, 68 objects) | [LG-01-3D-01](../../models/leg-lg01/README.md): 813 objects, 582k tris, 69-step viewer, not user-reviewed, 11 open questions | 13 structural parts at old proportions, no armor |
| Hip/waist | **None** | Only the spec's [connection allocation table](../torso/pelvis-and-waist.md#physical-connection-allocation-and-manual-outline); spec predates the 3.60 m silhouette | None | Prepared PV blockout delivered as one module; player fits rings, stops, cylinders, pins |
| Workshop | — | — | — | Rigs, cradles and gantry sized for the old envelopes (leg cradles X±0.80 vs a 1.80 m thigh) |

## Phases

Each phase ends at a user checkpoint. Agents: Astra (Codex) for images and all
model work; Opus writes briefs, docs and game integration and verifies.

### 0. Method, kit and thigh-and-knee pilot (revised 2026-12-20)

The first single-run pilot was stopped at blockout: one long self-scored run is
the LG-01 pattern again. The revised method:

- **Trace the orthographic views.** The concept sheets' orthographic views go
  into Blender as calibrated reference images. Each plate is traced in two views,
  both outlines are extruded and the overlap kept, which sets the silhouette before
  detailing. The sheets are not true orthographics and carry documented drawing
  errors (thigh and calf drawn nearly equal width, ankle too tall). So calibrate
  each view by its printed joint heights, take shape from the trace and take size
  from the [proportions](../proportions.md) envelopes.
- **Shared parts kit first.** Bolts in wells, clevises and eyes, cylinders, hoses,
  hatches with latches, grab rails, plate edges and grooves, and the edge-wear
  materials. The user approves the kit once; the foot, leg and hip reuse it.
- **Independent review.** An objective check renders the model's black outline in
  the sheet's view and measures the match against the sheet's outline. A fresh
  reviewer agent scores the comparison sheets without reading the modeller's
  notes. The modeller's self-scores don't count as review.
- **Smaller runs.** One Astra run per subassembly, each with its own review.
  Briefs, run budgets, gates and cut-off recovery follow
  [Astra ways of working](astra-ways-of-working.md) (Astra quota is the
  constraint).

Steps (Astra does the modelling; Opus briefs, verifies and integrates):

- **0a Kit (Astra):** `models/kit/`. The approval board reproduces the style
  sheet's tiles beside the kit renders, plus a mechanical board. Opus shows the
  kit GLB in the hangar. **Approved by the user 2026-12-20 (v2).**
- **0b Reference and overlay check (Astra, parallel with 0a):**
  `models/reference/`: calibrated sheet views, the Blender tracing setup and the
  outline-match measurement. Baseline: run it on LG-01-3D-01.
- **0c Thigh armour:** the trace-and-intersect silhouette can start once 0b is
  done; detailing waits for kit approval. Then the overlay check, a fresh
  reviewer, and a static display in the hangar. **Checkpoint:** is this the look?
  Round 7 accepted for now (user, 2026-12-20) after review 3.
- **0d Knee joint, knee cylinders, spar and carriers:** one run each, each with
  its own review. The knee run also fixes review 3's two thigh findings: the rear
  covers stand proud like fins in profile, and the lower ochre wedge on LG-220
  faces backward ([review 3](../../models/leg-3d02/output/detail/review-r3.md)).

Image-to-3D generators for armour-plate starting shapes are deferred. Hosted
ones would upload the concept art to a third party (needs the user's OK), and
local ones need a strong GPU. Revisit if the tracing method falls short on the
thigh armour.

### 1. Approve the look of every demo section (Astra images, user approval)

- Foot: compare FA-02 with the turnaround foot, then approve the sheets or
  correct them.
- Leg: approved. Resolve the [remaining mismatches](../../models/leg-lg01/MODELING_NOTES.md#remaining-mismatches-with-the-concept-sheets)
  in favour of the sheets (knee width, ankle-guard thickness, foot roof, detail
  density).
- Hip/waist: spec updated and [sheets](../torso/images/README.md) approved
  (user, 2026-12-20).

### 2. Breakdown and build design per section (docs)

- **Foot, on the foot rig.** Built from the frame up: rails and crossmembers →
  ankle cradle and ring → three actuators (pitch already a bench build; roll and
  forefoot follow it) → forefoot hinge → services → five shells → carriers and
  pads. This triggers the deferred foot-rig conversion.
- **Leg, on the leg rig.** Skeleton → knee cylinders → thruster cradle and engines
  → services → armor → dock. Armour goes on at the rig, except LG-200
  ([leg build design](../legs/build-design.md#armour-before-or-after-docking)).
- **Hip, on the heavy module rig.** Parts list and build sequence drafted
  2026-12-20 in [hip-components.csv](../torso/hip-components.csv) and the
  [hip spec](../torso/pelvis-and-waist.md#look-demo-revision--2026-12-20); exploded
  views in the approved sheets. Bridge → socket housings → waist bearing, yoke and lean → crane to gantry;
  front guards after the legs dock.
- Hip before or after the leg: the user's choice, but blocked in today's game by
  the crane's single next route; fixed by the crane route-choice change (checked
  2026-12-20, see the hip spec's Decisions section).

### 3. Models, section by section in build order: foot, leg, hip (Astra)

One object per physical instance, as in the breakdowns. Mergeable subassemblies
marked in the scene. Exploded view and build viewer from the same file.

### 4. Game integration (Opus, with the assembly-review skill)

Visual meshes keyed by part number (first pass 2026-12-21: the accepted GLBs are
registered on same-part items, leg armour visual-only; 2026-12-22: hip frame
registered, right side shown as the left models mirrored; what doesn't map and why is in
the [visual models README](../../game/workshop/assets/robot-look/README.md));
slots, aim points and manuals rebuilt on the new parts; rigs, cradles and gantry resized with coarse boxes plus about 0.5 m
margin; stage data; routine regressions; the user's playtest. Right leg mirrors
the left.

Equipment clearance done 2026-12-20 ([audit](equipment-clearance-2026-12-20.md),
routine `equipment_clearance_test`): leg table axis 2.70 m and holder rear
members behind the calf, FA-02 foot rig, lower gantry leaves, fingers and rear
leaves, heavy module rig panel and jaws. Its proposals P1–P3 (leg holder, the
gantry's hold on the hip, holder base kinematics) are resolved in design by the
[leg holder and gantry grip](leg-holder-and-gantry-grip.md) Revision 3, look
changes approved 2026-12-21; not built.

## Open questions

- **Leg width: resolved 2026-12-20, user chose the turnaround** (now in
  [proportions](../proportions.md) and [decisions](../decisions.md)). Background: The proportions table gives a 1.80 m thigh and 1.65 m calf. The approved
  turnaround, with its horizontal scale fitted to the shoulder, chest and hip
  widths, draws about 2.18 m thighs and 2.21 m calves. The LG-01 sheet draws
  about 2.86 m (its horizontal scale is 1.68× its vertical). The first traced thigh
  follows the proportions, so at true scale it reads slimmer than both sheets. Its
  comparison renders were stretched to the sheet's scale and hid this; future
  comparisons must also show true proportions. With hips at X ±1.10, a 2.18 m
  thigh leaves about 0.1 m between the thighs.
- **Hip cylinders blocked by inherited internals (thigh silhouette run).** The new
  armour clears all three hip-cylinder corridors, but LG-01's spar fittings,
  service block and cable guard obstruct them. Resolve in the spar-and-carriers
  run (0d). Details: `models/leg-3d02/NOTES.md`.
- **Rear covers too thin.** The traced LG-220/225 rear covers came out as narrow
  strips; the armour sheet shows broad covers either side of the spar channel.
  Fix in thigh detailing.
- Armor on the leg before or after docking: **resolved**, on the rig with a
  one-sided outboard holder ([holder](leg-holder-and-gantry-grip.md) Revision 3,
  approved 2026-12-21).
- Which existing workshop rigs survive the new envelopes unchanged: answered in
  the [clearance audit](equipment-clearance-2026-12-20.md) (2026-12-20).
- Triangle budget for the web build once subassemblies merge; measure in the
  pilot rather than guess.
