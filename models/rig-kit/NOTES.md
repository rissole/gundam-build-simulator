# Rig hardware kit

The shared Blender kit from the [rig redesign](../../design/game/rig-redesign/README.md)
("one Blender `build.py`", language.md B4/B5 and Part C). It holds the five hand
controls, their post and console, the shared fittings and the platform fittings.
These are models only. Nothing is wired into the game yet. The integrating
sessions wire them to `scripts/rig_controls.gd`, which is on the pilot branch.

[Contact sheet](output/renders/contact-sheet.jpg) · close-ups from the player's eye (1.7 m, 0.8–1.4 m away):
[grab handle](output/renders/closeup-grab-handle.jpg) · [jog lever](output/renders/closeup-jog-lever.jpg) ·
[selector](output/renders/closeup-selector.jpg) · [hand wheel](output/renders/closeup-hand-wheel.jpg) ·
[toggle clamps](output/renders/closeup-toggle-clamp.jpg) · [manifest](output/manifest.csv)

## Rebuild and check

Run from the repository root with Blender 5.2. The build is deterministic: a
rebuild gives byte-identical GLBs.

```sh
blender -b --factory-startup --python-exit-code 1 --python models/rig-kit/build.py   # [-- name ...]
blender -b --factory-startup --python-exit-code 1 --python models/rig-kit/check.py   # exits 1 on failure
blender -b --factory-startup --python-exit-code 1 --python models/rig-kit/render.py  # [-- sheet | closeups]
```

`check.py` imports each GLB on its own and checks:
- every closed island (plate, bolt, pin, hose) touches or cuts into another;
- all of a GLB's islands form one piece, so nothing floats;
- normals point outward (positive signed volume), and no edges are open.

It also writes `output/manifest.csv`, with sizes, triangles, materials and every node's origin.

## Conventions

- **Godot space, metres, +Y up.** A control faces **+Z**: the player stands on
  its local +Z side, so +X is the player's right.
- **Origin = mount point.** This is the face or floor point the GLB bolts to.
  Every **moving node's origin is its pivot**, and its export pose is the rest
  pose described below. Empties export as plain nodes:
  - `Hand` / `PinHand`: the grip point;
  - `Mount_*`: where another GLB attaches;
  - `Pivot`: the selector's tilted lever frame.
- **Materials are named by palette colour** (language.md B1, decision B13). Map
  them to the gantry finish roles like this:

  | Material | Colour | Finish role |
  |---|---|---|
  | `slate` | #58666B | frame |
  | `deep_slate` | #39464B | foundation |
  | `deck` | #465359 | deck |
  | `yellow` | #F6AD22 | moving; also stair and deck nosings |
  | `ochre` | #BB893B | rail |
  | `steel` | #B3B9BF | metal |

  These have no gantry role yet:
  - `graphite` #31363E: grips, knobs, cuffs;
  - `rubber` #1C2025: pads, boots, hoses;
  - `bronze`: the lead-screw nut;
  - `lamp` #7FD47A emissive: swap to red or dark in the game;
  - `steel_thread`: steel plus a packed thread normal map, so threads are not
    modelled (B8).

  All materials are single-sided: every island is closed.
- **Lamps.** Each lamp's lens is its own mesh node (`Lamp`, `Lamp_1..3`, `Lens`),
  so a material swap shows green, red or dark. Its origin is the GLB origin.
- **No collision is included.** The game builds simple shapes: one slab per
  deck or rail run and **one hidden ramp per stair flight** (stairs are ramps,
  user 2026-12-23).

## GLBs

Sizes are bounding boxes (X × Y × Z) in metres. Triangles are LOD0, with the
B4 budget in brackets where the language gives one.

### Hand controls

| GLB | Size | Tris | Origin (mount) | Moving nodes: pivot, motion, rest | Hand point |
|---|---|---|---|---|---|
| `grab_handle` | 0.29 × 0.05 × 0.11 | 536 (300–900) | Centre of its two foot pads, on any face of the member it moves; the loop stands out along +Z | None: it rides on the member | `Hand` (0, 0, 0.095), grip along X |
| `lock_pin` | 0.12 × 0.10 × 0.17 | 652 | Bottom of the lug's base plate (horizontal face) | `Pin` at (0, 0.07, 0.004): slides **+Z** 0 to 0.09 to pull out. Rest: home | `Hand` = ring, `Pin` + (0, 0, 0.06) |
| `brace_slide` | 0.70 × 0.24 × 0.18 | 1,212 | Bottom of the two saddle base plates | `Slide` at the sleeve mouth (0.235, 0.10, 0): **+X** 0 to 0.30. `Pin` at (0.2175, 0.175, 0): **+Y** 0 to 0.05. Rest: slide in, pin home | `Hand` = slide handle (0.215, 0, 0) in `Slide`; `PinHand` = ring |
| `jog_lever` | 0.20 × 0.64 × 0.15 | 776 (300–900) | Back face of the bracket, on a vertical face. Bolts to `control_post`'s `Mount_Control` | `Lever` at (0, 0.076, 0.077): `rotation.x` ±25°; positive tips the knob toward the player (+Z). Rest: 0 (spring centre) | `Hand` (0, 0.42, 0) in `Lever`, Ø50 knob |
| `jog_lever_console` | 0.10 × 0.36 × 0.11 | 412 | Top of the console lid at a `Mount_i`. The valve block hangs below, inside the cabinet | `Lever` at (0, 0.006, 0): `rotation.x` ±25° | `Hand` (0, 0.222, 0) |
| `selector_table`, `selector_3way` | 0.20 × 0.63 × 0.18 | 752 | Back face of the gate box's bracket, on a vertical face (`Mount_Control`) | `Pivot` at (0, −0.058, 0.058) is tilted 15.9° with the gate plate. `Lever.basis = Basis(Z, −γ) · Basis(X, β)` in `Pivot` space. γ is the notch angle, positive to the player's right. β = −12° seats the lever in a notch (away from the player), and β = 0 is the main slot. Rest: notch 2, seated | `Hand` (0, 0.54, 0) in `Lever` |
| `hand_wheel` | 0.40 × 0.40 × 0.26 | 984 (300–900) | Back of the flange bearing, on a vertical face. The axis is +Z, toward the player | `Wheel` at (0, 0, 0.135): `rotation.z`. **Clockwise as the player sees it is negative.** The spinner sits at 3 o'clock at rest | `Hand` = spinner knob (0.185, 0, 0.085) in `Wheel` |
| `toggle_clamp` (push) | 0.12 × 0.15 × 0.67 | 1,148 | Bottom of the base plate. The plunger pushes toward **−Z** | Over-centre slider-crank, see [Toggle clamps](#toggle-clamps). Rest: closed | `Hand` (0, −0.086, 0.235) in `Handle` |
| `toggle_clamp_hold` (hold-down, T2) | 0.12 × 0.25 × 0.62 | 1,256 | Bottom of the base plate. The arm reaches toward −Z | Over-centre four-bar, see [Toggle clamps](#toggle-clamps). Rest: closed | `Hand` (0, −0.086, 0.235) in `Handle` |

Notch angles for the selectors:
- `selector_table`: **γ = −25°, +8.33°, +25°**. From the stand, left to right,
  that is a long gap then a short gap: the user's "|____|__|" table gate (PARK,
  BUILD, LEFT HIP).
- `selector_3way`: −25°, 0°, +25° (the walkway levers).
- Any other gate: change the `notches` list in `selector()`.

### Mounts

| GLB | Size | Tris | Origin | Mount points and notes |
|---|---|---|---|---|
| `control_post` (P1) | 0.32 × 0.63 × 0.71 | 768 (400) | Floor, under the post | SHS 100 post, 0.63 m tall, on a 300 × 300 × 20 base plate with four anchors on a grout pad. **`Mount_Control` (0, 0.55, 0.05)** on the +Z face takes `jog_lever` or a selector. The `Hoses` node runs from the lever's port ferrules at (±0.09, 0.47, 0.13), clipped down the post's sides, into a floor duct cover that is open at z = −0.55 for the rig's duct run. Hide `Hoses` if no hydraulic lever is fitted. Assembled heights: jog-lever knob **1.05 m**, selector knob 1.03 m (seated) |
| `console_pedestal` (P2) | 0.65 × 0.99 × 0.73 | 1,276 (1,200) | Floor, centre of the plinth | 0.60 × 0.35 cabinet on a plinth with a 0.06 m toe recess and four anchor tabs. The lid is sloped 15° toward the player, 0.90 m at its centre. Side door (+X) with two hinges and a latch; cable gland and conduit into a rear floor duct. **`Mount_1..3`** at x −0.17 / 0 / +0.17 sit on the lid, with the tilt in their basis; `jog_lever_console` knobs end at about 1.13 m. `Lamp_1..3` are on the back strip, 0.07 m right of each lever |

### Shared fittings

| GLB | Size | Tris | Origin | Moving nodes and notes |
|---|---|---|---|---|
| `cylinder` | 0.16 × 0.15 × 0.76 | 1,380 (800) | **Base pin centre.** The pin axis is X and the rod points **−Z** | `BaseClevis` is fixed; the underside of its base plate is at y = −0.075. `Barrel` pivots about X at the origin: aim its −Z at the rod-end pin, which must lie in the root's YZ plane. `Barrel/Rod`: `position.z = −0.66 − e`, e from 0 to 0.25 (closed pin-to-pin 0.66 m, stroke 0.25 m). `RodPin` is the rod-eye pin centre. Scale uniformly for other sizes |
| `clevis_bracket` | 0.16 × 0.12 × 0.13 | 532 | Bottom of the base plate | `Pin` (0, 0.075, 0), axis X, with a 0.05 gap for a 0.044 eye. The T1 clevis tile: cheeks, pin and bolted keeper |
| `lead_screw` | 0.88 × 0.13 × 0.16 | 872 (600) | Bottom of the slate bed. The screw runs along X at y = 0.075 | `Screw`: `rotation.x = 2π · travel / lead`; the lead is per rig, e.g. 0.10 m per turn for the foot's toe carriage. `Nut` (bronze block, yellow plate): `position.x` −0.30 to +0.30. **`Mount_Wheel` (0.414, 0.075, 0)** is the end bearing's face, with +Z mapped to +X: `hand_wheel` bolts here and its `Wheel` turns with `Screw` |
| `slewing_ring` | 0.94 × 1.01 × 0.41 | 1,732 (1,200) | Centre of the mount face (vertical). The axis is +Z | `Rotor` (yellow, 36 teeth) turns about Z. `Pinion` at (0, 0.426, 0) turns about Z at **−3 ×** the rotor's angle (12 teeth). The motor and gearbox sit on two side plates on the fixed ring |
| `rail_carriage` | 1.00 × 0.09 × 0.09 | 604 (200) | Bottom of the base bar. The rail runs along X | `Carriage`: `position.x` −0.32 to +0.32. `Mount_Member` is the top of the yellow plate. No drag chain (B4: procedural) |
| `valve_block` | 0.24 × 0.11 × 0.16 | 572 | Bottom of the foot plate | Four port fittings on the +Z face (`Ports` empty, x = −0.05, −0.016, 0.016, 0.05). Hoses are procedural |
| `status_lamp` | 0.12 × 0.09 × 0.11 | 348 (150) | Bottom of the foot plate (horizontal) | The T1 pilot lamp: a hood with a short visor over a `Lens` tilted 18° up, so it shows from a 1.7 m eye |

### Platform fittings

These are reference modules. The procedural `platform_kit.gd` builds the real
decks, stringers and rails from layout data (platform-kit.md); these GLBs fix
the look and supply the fittings.

| GLB | Size | Tris | Origin | Notes |
|---|---|---|---|---|
| `rail_post` | 0.09 × 1.27 × 0.07 | 204 | **Outer face of the edge beam, at the walking surface.** The deck is on the −Z side | Ø48 ochre post, centre at z = +0.035, on a side clamp bolted to the beam (walking surface clear). Graphite tees along X: `TopRail` at 1.10 and `MidRail` at 0.55 |
| `handrail_bay` | 1.59 × 1.27 × 0.08 | 564 (250) | As `rail_post`, at the bay centre | R1: posts at x = ±0.75, top and mid rails, 150 mm slate toe board with clips |
| `stair_tread` | 0.90 × 0.10 × 0.30 | 112 | Top front edge of the nosing, width centre. The tread runs to −Z | 30 mm deck-grey tread, 50 mm yellow nosing, angle cleats that bolt to stringer webs at x = ±0.45 |
| `stringer_foot_plate` | 0.16 × 0.08 × 0.21 | 204 | Floor, under the stringer web | The "foot plate": 200 × 150 × 15 with two anchors and a web cleat |
| `stair_flight` | 1.20 × 2.03 × 1.92 | 2,688 (1,600–2,200) | Floor at the bottom nosing line, width centre. The flight rises toward **−Z** | S1: six risers of 0.17 m, 0.30 m goings (29.5°), C200 stringers (webs at x = ±0.45, flanges out to ±0.533) on foot plates, top cleats. **`Mount_Landing` (0, 1.02, −1.50)** = the landing's front edge. R3 rails at x = ±0.568, 0.95 m over the nosing line, mid rail at 0.50. The rail runs 0.30 m past the bottom nosing with a downturn; its top end stops at z = −1.55 against the landing's front post |
| `landing` | 1.22 × 2.15 × 1.18 | 3,124 (400 + rails) | Floor below the centre of the front (stair) edge. The deck runs to −Z | 1.05 × 1.0 deck at **1.02 m** on C150 edge beams and four SHS 100 posts on base plates. Yellow nosing on the stair edge. R1 rails and toe boards on the other three sides; posts on side clamps, the back corners on brackets. `Mount_Stair` (0, 1.02, 0) |

### Toggle clamps

Both clamps share one handle convention, taken from the foot's H4/H5:
- **open** = the handle points straight up;
- **closed** = the handle has swung 110° toward the player and points 20°
  below horizontal; the grip is 0.30 m from the pivot.

The handle turns as `Handle.rotation.x = −ψ`, with ψ = 0 closed and 110° open.
The link's origin follows the handle's crank pin C. All angles are about local
X. B is the plunger pin (push clamp) or the arm's link pin (hold-down clamp).

Shared rules:
- C = A + r·(cos φ, sin φ), in the clamp's (z, y) plane.
- `Link.position` = C, in the clamp's (z, y) plane.

| Clamp | A (handle pivot) | Crank pin C | Driven part |
|---|---|---|---|
| `toggle_clamp` (push) | (z 0, y 0.10) | r = 0.04, φ = 198.2° + ψ | Link l = 0.12; B rides the plunger axis y = 0.05, B_z = C_z − √(l² − (C_y − 0.05)²). `Plunger.position.z` = −0.152 + dz. Stroke: 0.058 m at ψ = 110°; the pad face is at z ≈ −0.374 when closed |
| `toggle_clamp_hold` | (z 0.05, y 0.10) | r = 0.06, φ = 84.8° + ψ | Arm pivot D (z 0, y 0.18); arm pin B0 = (0.06, 0.21). Link l = 0.0505; B = the intersection of circle(D, \|B0 − D\|) and circle(C, l) that is nearest the previous B. `Arm.rotation.x` = −(angle(B − D) − angle(B0 − D)). The pad face is at y ≈ 0.064, z = −0.25 when closed |

Sampled poses, in degrees unless marked (from `build.py`, which prints them).
The dead band near closed is the over-centre lock.

| ψ | Push: plunger dz (m) | Push: link rot.x | Hold: arm rot.x | Hold: link rot.x |
|---:|---:|---:|---:|---:|
| 0 | 0 | 0 | 0 | 0 |
| 20 | +0.0032 | +6.1 | +10.3 | +30.9 |
| 40 | +0.0120 | +10.6 | +42.2 | +70.3 |
| 60 | +0.0243 | +13.0 | +66.6 | +82.2 |
| 80 | +0.0382 | +13.2 | +78.6 | +71.8 |
| 110 | +0.0582 | +9.3 | +91.3 | +41.4 |

In the closed pose both grips dip 21 mm below the base plane, 0.33 m out
toward the player. Mount them on a bracket at an edge, as foot.md places H4/H5.

## Placement recipes

- **Jog lever, fore-aft throw** (foot H1, on a vertical face): place `jog_lever`
  at the face with +Z toward the stand.
- **Jog lever, horizontal, knob moving up and down** (foot H2, on a post cap):
  rotate it −90° about X, then 180° about Y. The bracket then lies on the cap
  and the lever points at the player.
- **Side throw:** turn the GLB 90° about the face normal. The gate slot turns
  with it.
- **Stand points** are per placement. language.md P1 puts the stand 0.8 m in
  front of the post.

## Decided (lead, 2026-12-23)

These departed from language.md; the lead chose the kit's version, and
language.md B5 now records them.

- **Lamps sit on the control (T2), not on a hood at 1.30 m** (P1). The approved
  T2 sheet and the foot hero put each pilot lamp on the valve block, gate box,
  flange or base. A hood over a lamp on a block hid the lens from a 1.7 m eye,
  so control lamps have no hood. `status_lamp` (T1, hooded) is the standalone
  lamp for structures.
- **The console lid is at 0.90 m, not 0.95, with 0.20 m levers.** A 0.45 m
  lever on a 0.95 m top would put the knob at about 1.4 m, against A3's
  1.0–1.1 m. The console knobs end at about 1.13 m.
- **Both toggle clamps stay.** The push clamp is what foot.md H4/H5 specify
  ("its plunger pushes the jaw"). The hold-down clamp is T2's picture. Both
  share the handle convention.
- **Selector notches point away from the player,** as built. They read as the
  bars of the user's "|____|__|" drawing, and the seated lever leans only 4°.
- **The integrator hides `Hoses` on a bare post.** The hose tops end beside the
  mount and meet the lever's ferrules only when a lever is fitted.

## Open items

- **Triangles: 23.5k for all 25 GLBs.**
  - Every hand control is 412–1,256, within or near B4's 300–900.
  - The post plus the jog lever is **1,544**, against B9's 1,500. The four
    anchors (192) are modelled here; as MultiMesh bolts (B9) they bring it
    under.
  - Over B4's line figures:

    | GLB | Tris | B4 figure |
    |---|---:|---:|
    | `cylinder` | 1,380 | 800 |
    | `lead_screw` | 872 | 600 |
    | `slewing_ring` | 1,732 | 1,200 |
    | `rail_carriage` | 604 | 200 |
    | `status_lamp` | 348 | 150 |
    | `control_post` | 768 | 400 |
    | `stair_flight` | 2,688 | 1,600–2,200 |
    | `landing` | 3,124 | 400 + rails |

  - Bolt heads and anchors are about a third of most of these. Instancing
    them, as B9 proposes, is the cheap fix if a rig's budget gets tight.
- **Not built:**
  - the ride-on footplate F with its grab hoop. I read "foot plate" as the
    stringer foot plate;
  - crank and T-handle sizes of the wheel (A8);
  - drag chain and hoses (B4: procedural);
  - hazard stripes (a shader band, B2);
  - the T1 gusset and pinch-edge tiles, which belong to the structure kit.
- **The thread normal map** is a 12 mm visual pitch, separate from any game
  lead. It survives only if the integrator keeps `steel_thread` instead of
  overriding it with the gantry finish.
