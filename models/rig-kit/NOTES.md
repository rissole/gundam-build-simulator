# Rig hardware kit

The shared Blender kit from the [rig redesign](../../design/game/rig-redesign/README.md)
("one Blender `build.py`", language.md B4/B5 and Part C). It holds the seven hand
controls, their post and console, the shared fittings and the platform fittings.
**The hand controls are in the game** (2026-12-23): `scripts/rig_controls.gd`
draws every handle from these GLBs through `scripts/rig_kit.gd`; see
[In the game](#in-the-game). The fittings and platform modules are still
models only.

[Contact sheet](output/renders/contact-sheet.jpg) · close-ups from the player's eye (1.7 m, 0.8–1.4 m away):
[grab handle](output/renders/closeup-grab-handle.jpg) · [jog lever](output/renders/closeup-jog-lever.jpg) ·
[selector](output/renders/closeup-selector.jpg) · [hand wheel](output/renders/closeup-hand-wheel.jpg)
([from its stand](output/renders/closeup-hand-wheel-stand.jpg)) ·
[toggle clamps](output/renders/closeup-toggle-clamp.jpg) · [manifest](output/manifest.csv)

## Rebuild and check

Run from the repository root with Blender 5.2. A rebuild gives the same
geometry, but not always the same bytes: in `clevis_bracket`, `cylinder` and
`lead_screw` the glTF exporter writes one smooth lathe's triangles in a
different order from run to run (18–60 bytes of one index buffer). Compare
GLBs by geometry, not by checksum.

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
  | `slate` | #58666B (the game paints it #5D6A78, `ROLES.frame`) | frame |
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
| `t_bar` | 0.33 × 0.08 × 0.08 | 400 | Centre of the bar, at the end face of a 50 mm square pull arm that comes from −Z | None: it rides on the arm. A clamp block on the arm's end, the bar through it along X with a rubber grip each side. Scale X for another length | `Hand` (0, 0, 0), a hand on each grip |
| `lock_pin` | 0.12 × 0.10 × 0.17 | 652 | Bottom of the lug's base plate (horizontal face) | `Pin` at (0, 0.07, 0.004): slides **+Z** 0 to 0.09 to pull out. Rest: home | `Hand` = the steel ring, `Pin` + (0, 0, 0.06) |
| `brace_slide` | 0.70 × 0.24 × 0.18 | 1,212 | Bottom of the two saddle base plates | `Slide` at the sleeve mouth (0.235, 0.10, 0): **+X** 0 to 0.30. `Slide/Handle` is the yellow end plate with its black pull handle (456 triangles): the game bolts it alone to a brace's lock link. `Pin` at (0.2175, 0.175, 0): **+Y** 0 to 0.05. Rest: slide in, pin home | `Hand` = slide handle (0.215, 0, 0) in `Handle`; `PinHand` = ring |
| `jog_lever` | 0.20 × 0.64 × 0.15 | 1,152 (300–900) | Back face of the bracket, on a vertical face. Bolts to `control_post`'s `Mount_Control` | `Lever` at (0, 0.106, 0.077), the centre of a rubber ball in the mouth of the fixed bellows boot: `rotation.x` ±25°; positive tips the knob toward the player (+Z). Rest: 0 (spring centre). The boot is part of the fixed mesh and never moves. `Lever` is the ball and shaft only: the game stretches it along Y to each machine's lever length. The valve block is `slate` on a `deep_slate` bracket, so it stands out from dark faces | `Lever/Knob` at (0, 0.39, 0) is the Ø50 knob, its own node, with `Hand` at its origin (0.496 above the mount) |
| `jog_lever_side`, `jog_lever_top` | as `jog_lever` | 1,152 | As `jog_lever` | The same lever. `_side`: the top plate's arrows run across (X), for a lever thrown along the face it bolts to. `_top`: the pilot lamp sits on the top plate behind the boot instead of on the front face, for a block seen from above or lying on its back plate. The game uses these two | As `jog_lever` |
| `jog_lever_console` | 0.10 × 0.36 × 0.11 | 676 | Top of the console lid at a `Mount_i`. The valve block hangs below, inside the cabinet | `Lever` at (0, 0.030, 0), in its boot's mouth: `rotation.x` ±25° | `Lever/Knob` with `Hand` at (0, 0.198, 0) in `Lever` (0.228 above the lid) |
| `selector_table`, `selector_3way` | 0.20 × 0.63 × 0.18 | 988 | Back face of the gate box's bracket, on a vertical face (`Mount_Control`) | `Pivot` at (0, −0.058, 0.058) is tilted 15.9° with the gate plate. `Lever.basis = Basis(Z, −γ) · Basis(X, β)` in `Pivot` space. γ is the notch angle, positive to the player's right. β = −15.9° (the gate's own slope) seats the lever in a notch, away from the player, so a seated lever stands upright; β = 0 is the main slot. Each notch and the slot are r/cos γ + t·tan γ + 3.5 mm wide each side of centre (shaft r 0.0105, plate t 0.006): the game swings the lever in the upright plane, up to 3 mm off the gate's own plane at the end notches. Rest: notch 2, seated | `Lever/Knob` with `Hand` at (0, 0.54, 0) in `Lever`; `Lever` (ball and shaft) stretches along Y |
| `hand_wheel` | 0.40 × 0.45 × 0.26 | 1,492 (300–900) | Back of the flange bearing, on a vertical face. The axis is +Z, toward the player | `Wheel` at (0, 0, 0.135): `rotation.z`. Its child `Shaft` is the stub that runs back into the bearing: a wheel set closer to its face than 0.155 m leaves it out (the hub then meets the housing). **Clockwise as the player sees it is negative.** The spinner sits at 3 o'clock at rest. The pilot lamp stands on a bracket above the rim, at (0, 0.222, 0.036) tilted 15° up: a ray test sees it from 0.4–1.2 m on the axis and at 30° and 60° to it, with the wheel at rest or turned. The mount face needs no room above the flange: the bracket stands clear | `Hand` = spinner knob (0.185, 0, 0.085) in `Wheel` |
| `toggle_clamp` (push) | 0.12 × 0.17 × 0.72 | 1,260 | Bottom of the base plate. The plunger pushes toward **−Z** | Over-centre slider-crank, see [Toggle clamps](#toggle-clamps). Rest: closed | `Hand` (0, −0.103, 0.282) in `Handle`, 0.30 m from the pivot |
| `toggle_clamp_hold` (hold-down, T2) | 0.12 × 0.26 × 0.67 | 1,368 | Bottom of the base plate. The arm reaches toward −Z | Over-centre four-bar, see [Toggle clamps](#toggle-clamps). Rest: closed | `Hand` (0, −0.103, 0.282) in `Handle` |
| `roll_ring` | 1.41 × 0.82 × 0.33 | 988 | On the roll axis, at the back of the yoke's hub plate. The operator is on +Z | The whole ring turns with the yoke. `RollRing` is the yellow arc of radius 0.86 (45° to 150°) with a steel tooth every 10°, its spokes and its flange; `Pins` the three graphite hand pins | `Hand_1..3` at 60°, 90° and 120°, 0.191 ahead of the flange |
| `tip_ring` | 0.87 × 0.89 × 0.13 | 972 | On the turning axis, at the back of the hub. The operator is on +Z | A piece of the roll ring for the foot rig's cradle: `TipRing` is the yellow arc of radius 0.80 (70° to 135°) with its two spokes and hub, `Lamp` on the hub's face, `Pins` the three hand pins | `Hand_1..3` at 74°, 103° and 131° |
| `ring_pawl` | 0.29 × 0.15 × 0.08 | 452 | On the head plate's face, 0.43 out and 0.47 up from the roll axis. It stays put | None: the nose rides the ring's teeth. `Lamp` faces the operator | – |
| `chain_wheel` | 0.40 × 0.35 × 0.34 | 1,068 | Back flange, on a vertical face. The axis is +Z | `Wheel` at (0, 0, 0.30) turns about Z; pitch radius 0.1432, ten links a turn | – (the strand) |
| `chain_link` | 0.06 × 0.12 × 0.02 | 36 (`Link`), 24 (`LinkFar`) | Its centre, upright in XY | Pitch 0.09, every other link turned 90° about Y. `Link` is for the links in reach, `LinkFar` for the rest of the loop | The strand hangs at x = ±0.1432 |
| `wall_lamp` | 0.09 × 0.14 × 0.08 | 336 | Back plate, on a vertical face | `Lens` looks along +Z. For a control whose own body has no place for a lamp | – |
| `palm_button` | 0.34 × 0.19 × 0.34 | 1,000 | Centre of the housing's underside; the cap's axis is +Y and the operator stands on +Z. A yellow ring round a black cap in a slate housing | `Cap` at (0, 0.10, 0): `position.y` 0 to −0.025, pressed. Rest: 0 | `Hand` (0, 0.072, 0) in `Cap` |
| `lift_buttons` | 0.23 × 0.13 × 0.46 | 1,416 | Centre of the housing's underside; the caps' axis is +Y, Up is the far cap (−Z) and the operator stands on +Z. Two caps in one housing, one `Lamp` for the lift | `CapUp`, `CapDown`: `position.y` 0 to −0.025, pressed | `HandUp`, `HandDown`, one in each cap |
| `ride_bar` | 0.51 × 0.97 × 0.16 | 1,124 | Underside of the post's base flange (0.18 × 0.13). A post with a brake head and a cross bar; the rider stands on +Z | `Bar` at (0, 0.755, 0): `rotation.x`, positive tips it toward the rider; the game tips it 0.35 rad with the brake off. Rest: 0 | `Hand` (0, 0.115, 0.07) in `Bar` |
| `throw_handle` | 0.26 × 0.71 × 0.26 | 1,484 | Top of the bracket's plate, on a downward face: it hangs. Two-handed over-centre handle; open it hangs along −Y, closed it stands out along +Z. The valve is on −Z, its hoses running up past the plate; the lamp looks down | `Handle` at (0, −0.35, 0): `rotation.x` 0 (open) to −90° (closed). `Spring` at (0, −0.115, 0) and `Rod`, at the crank pin 0.06 from the pivot (45° up and out when open), both reach along −Y from their pins and point at each other; the spring is shortest half way. Rest: open | `Hand` (0, −0.33, 0) in `Handle` |
| `swing_ram` | 0.34 × 1.65 × 0.70 | 1,444 | The slings' top pins; the bar strikes along −Z and the operator stands on +Z. The trolley runs on an arm 0.10 wide, its underside 0.10 above the pins | `Slings` and `Ram` (at (0, −1.30, 0)): the game leans and hoists them together | `Hand` (0, 0.135, 0.262) in `Ram` |
| `ram_davit` | arm 2.37 | see manifest | The deck's surface on the mast's axis; +Z outboard, clamped to the edge beam's face at z −0.04. The arm reaches along −Z | `Arm`: `rotation.y`. Rest: 0, over the work | – |
| `clatter_bar` | 1.44 × 0.15 × 0.27 | 1,000 with one latch | The brackets' back face, midway; pulled along +X | `Grip` at (−0.62, 0, 0.105): `position.x` to +0.62. `Latch` at (−0.45, −0.075, 0.066), three more 0.30 apart: `rotation.z` 0 (up) to −90° (over) | `Hand` (0, 0, 0.105) in `Grip` |

Notch angles for the selectors:
- `selector_table`: **γ = −25°, +8.33°, +25°**. From the stand, left to right,
  that is a long gap then a short gap: the user's "|____|__|" table gate (PARK,
  BUILD, LEFT HIP).
- `selector_3way`: −25°, 0°, +25° (the walkway levers).
- Any other gate: change the `notches` list in `selector()`.

### Mounts

| GLB | Size | Tris | Origin | Mount points and notes |
|---|---|---|---|---|
| `control_post` (P1) | 0.32 × 0.63 × 0.71 | 768 (400) | Floor, under the post | SHS 100 post, 0.63 m tall, on a 300 × 300 × 20 base plate with four anchors on a grout pad. **`Mount_Control` (0, 0.55, 0.05)** on the +Z face takes `jog_lever` or a selector. The post alone (`ControlPost`) is 320 triangles. The `Hoses` node (436) runs from the lever's port ferrules at (±0.09, 0.47, 0.13), clipped down the post's sides by two clamps that belong to it, into the floor duct cover (`Duct`, its own node), which is open at z = −0.55 for the rig's duct run. Hide `Hoses` if no hydraulic lever is fitted, and `Duct` where no duct runs. Assembled heights: jog-lever knob **1.05 m**, selector knob 1.03 m (seated) |
| `console_pedestal` (P2) | 0.65 × 0.99 × 0.73 | 1,612 (1,200) | Floor, centre of the plinth | 0.60 × 0.35 cabinet on a plinth with a 0.06 m toe recess and four anchor tabs. The lid is sloped 15° toward the player, 0.90 m at its centre. Side door (+X) with two hinges and a latch; cable gland and conduit into a rear floor duct. **`Mount_1..3`** at x −0.17 / 0 / +0.17 sit on the lid, with the tilt in their basis; `jog_lever_console` knobs end at about 1.13 m. `Lamp_1..3` are on the back strip, 0.07 m right of each lever. The rear floor duct is its own node (`Duct`) |

### Shared fittings

| GLB | Size | Tris | Origin | Moving nodes and notes |
|---|---|---|---|---|
| `cylinder` | 0.16 × 0.18 × 0.76 | 1,380 (800) | **Base pin centre.** The pin axis is X and the rod points **−Z** | `BaseClevis` is fixed; the underside of its base plate is at y = −0.10. `Barrel` pivots about X at the origin: aim its −Z at the rod-end pin, which must lie in the root's YZ plane. **`Barrel.rotation.x` from −20° to +90°** is clear of the base clevis (tested at −20, −15, −10, −5, 15, 30, 60 and 90°, closed and extended); below −20° the head meets the base plate. `Barrel/Rod`: `position.z = −0.66 − e`, e from 0 to 0.25 (closed pin-to-pin 0.66 m, stroke 0.25 m). `RodPin` is the rod-eye pin centre. Scale uniformly for other sizes |
| `clevis_bracket` | 0.16 × 0.12 × 0.13 | 532 | Bottom of the base plate | `Pin` (0, 0.075, 0), axis X, with a 0.05 gap for a 0.044 eye. The T1 clevis tile: cheeks, pin and bolted keeper |
| `lead_screw` | 0.88 × 0.13 × 0.16 | 872 (600) | Bottom of the slate bed. The screw runs along X at y = 0.075 | `Screw`: `rotation.x = 2π · travel / lead`; the lead is per rig, e.g. 0.10 m per turn for the foot's toe carriage. `Nut` (bronze block, yellow plate): `position.x` −0.27 to +0.27 (at ±0.30 the plate meets the bearing housings). **`Mount_Wheel` (0.414, 0.075, 0)** is the end bearing's face, with +Z mapped to +X: `hand_wheel` bolts here and its `Wheel` turns with `Screw` |
| `slewing_ring` | 0.94 × 1.01 × 0.41 | 1,732 (1,200) | Centre of the mount face (vertical). The axis is +Z | `Rotor` (yellow, 36 teeth) turns about Z. `Pinion` at (0, 0.426, 0) turns about Z at **−3 ×** the rotor's angle (12 teeth). The motor and gearbox sit on two side plates on the fixed ring |
| `rail_carriage` | 1.00 × 0.09 × 0.09 | 604 (200) | Bottom of the base bar. The rail runs along X | `Carriage`: `position.x` −0.32 to +0.32. `Mount_Member` is the top of the yellow plate. No drag chain (B4: procedural) |
| `valve_block` | 0.24 × 0.11 × 0.16 | 572 | Bottom of the foot plate | Four port fittings on the +Z face (`Ports` empty, x = −0.05, −0.016, 0.016, 0.05). Hoses are procedural |
| `status_lamp` | 0.12 × 0.09 × 0.11 | 596 (150) | Bottom of the foot plate (horizontal) | The T1 pilot lamp: a hood with a short visor over a `Lens` tilted 18° up, so it shows from a 1.7 m eye |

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
  below horizontal; the hand (the grip's middle) is 0.30 m from the pivot
  (`HANDLE_LEN` 0.35, so the game's hand point sits on the grip).

The handle turns as `Handle.rotation.x = −ψ`, with ψ = 0 closed and 110° open.
The link's origin follows the handle's crank pin C. All angles are about local
X. B is the plunger pin (push clamp) or the arm's link pin (hold-down clamp).

Shared rules:
- angle(v) = atan2(v.y, v.z), in the clamp's (z, y) plane.
- C = A + r·(cos φ, sin φ), in the clamp's (z, y) plane.
- `Link.position` = C, in the clamp's (z, y) plane.
- `Link.rotation.x` = −(angle(B − C) − angle(B0 − C0)), where C0 and B0 are
  the closed pose's pins.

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

In the closed pose both grips dip 38 mm below the base plane, 0.35–0.40 m out
toward the player. Mount them on a bracket at an edge, as foot.md places H4/H5.

## Placement recipes

- **Jog lever, fore-aft throw** (foot H1, on a vertical face): place `jog_lever`
  at the face with +Z toward the stand.
- **Jog lever, horizontal, knob moving up and down** (foot H2, on a post cap):
  rotate it −90° about X, then 180° about Y. The bracket then lies on the cap
  and the lever points at the player.
- **Side throw:** turn the GLB 90° about the face normal. The cast arrows turn
  with it.
- **Stand points** are per placement. language.md P1 puts the stand 0.8 m in
  front of the post.

## In the game

`game/workshop/scripts/rig_kit.gd` loads the GLBs the game uses from
`game/workshop/assets/rig-kit/` (copies of `output/`): after a rebuild, copy
the changed ones there and run `./play.command --headless --editor --import --quit`
from the repository root. `rig_handle_models_test` (routine) holds every handle
with its post and lamp to 1,500 triangles and 4 draw calls (a toggle clamp: 5; a
hand chain: 2,000 in 5, plus 3,200 for the links out of reach, one MultiMesh),
its hand to the spec's own point, and something solid under every base.

- **Budget exception (lead, 2026-12-23): a floor post with its hose pair and
  duct may reach 1,900 triangles.** The leg rig's table lever has them (1,756).
- **The machine's lever length wins.** A spec's `at` is the pivot and `length`
  the hand's distance from it; the kit's `Lever` is stretched to end in the
  `Knob`, which sits at that length. Pivots and hand points are read from
  the models' nodes (`Lever`, `Pivot`, `Hand`), not copied into the game.

- **One material.** Each mesh node is folded into one surface whose vertex
  colour carries its palette material (RGB the colour, alpha the finish), drawn
  by `rig_finish.gdshader` with the hangar's grain, the same material as the
  rigs' built structure. A new palette material needs a line in `rig_kit.gd`
  `MATERIALS`, naming its role in `platform_kit.gd` `ROLES`. Lamp lenses stay separate meshes;
  the game swaps their material (green, red, dark).
- **What draws what** (`rig_controls.gd`; the moving node hangs under the
  handle's grip, so the cue glow outlines it; a lever's `Knob` alone hangs
  there, its shaft under the arm; a control's fixed body and the seat or post
  that carries it are folded into one mesh):

  | Handle | GLB nodes | Seat |
  |---|---|---|
  | jog lever | `jog_lever_top` (thrown toward the operator) or `jog_lever_side` (operator beside the throw); `Lever`, `Knob` | upright: back plate on the machine's face or on `control_post` (stretched up to ±20%; with `Hoses` and `Duct` when the spec says `hoses`); raked or lying: on a slate wedge the kit builds (base flange, four bolts, a gusset plate each side), with a plain column when it needs a post and, with `hoses`, a hose pair down the column's back into a duct cover |
  | selector | `selector_table` (spec `gate` "table") or `selector_3way`; `Lever`, `Knob`. At rest the lever hangs upright in its notch; held, it leans 15.9° out into the slot | `control_post`, or the machine's own block under the gate box (the record's `under`) |
  | hand wheel | `hand_wheel`; `Wheel` (with `Shaft` at the kit's depth) | the flange on the machine's face, 0.155 m behind the rim or, with the spec's `standoff`, as close as 0.06 (hip stands: 0.07); a plain steel rod stands for the screw |
  | toggle | `toggle_clamp` with `Handle`, `Link`, `Plunger` posed from the table above | the base on the machine's block |
  | ride (`rig_ride_bar.gd`) | `ride_bar`; `Bar`, `Lamp` | the flange on the machine's own step (the leg cart's crosshead) |
  | throw (`rig_throw_handle.gd`) | `throw_handle`; `Handle`, `Spring`, `Rod`, `Lamp` | the plate on the end of the member it works (a strongback's beam) |
  | ram (`rig_ram.gd`) | `swing_ram`; `Trolley`, `Slings`, `Ram`, `Lamp`, under `ram_davit` (`Mast`, `Arm`) | the trolley on the davit's arm; the davit on a walkway's outer edge beam |
  | clatter (`rig_clatter_bar.gd`) | `clatter_bar`; `Latch` (a MultiMesh of four), `Grip`, `Lamp` | the brackets' back faces; not on a machine yet |
  | press (`rig_palm_button.gd`) | `palm_button`; `Cap`, `Lamp` | raked on the slate wedge and column the raked jog levers use |
  | run (`rig_run_button.gd`) | `lift_buttons`; `CapUp`, `CapDown`, `Lamp` | the plate on the foot rig's own post |
  | grab | `grab_handle`, its bar along the path or square to it and fitted to the face (`across`, `span`: the leg rig's fork arm); `brace_slide`'s `Handle` on a leg brace; `lock_pin`'s `Pin` on the hip's plugs and lock pins; `t_bar` on the hip keel drawer's pull arm; `status_lamp` where the handle has a lamp | the member it moves |
  | ring (`rig_ring.gd`) | `roll_ring` (`Pins` under the grip) and `ring_pawl`, or `tip_ring` (spec `model`), whose lamp is on its hub | the turning part itself; the pawl on the fixed plate behind it |
  | chain (`rig_chain.gd`) | `chain_wheel`, `chain_link` (the links in reach are one mesh under the grip, the rest a MultiMesh) and `wall_lamp` | the machine's own bevel box, or a plain column with a bevel box at its head (spec `post`) |

- **Not used:** `jog_lever_console` (the foot rig's console, gone 2026-12-24), `jog_lever` (its lamp sits where a standing operator does
  not see it), `console_pedestal`, `toggle_clamp_hold`, `lead_screw`, and `lock_pin`'s and
  `brace_slide`'s fixed parts (the robot and the braces draw their own).

## Decided (lead, 2026-12-23)

These departed from language.md; the lead chose the kit's version, and
language.md B5 now records them.

- **Lamps sit on the control (T2), not on a hood at 1.30 m** (P1). The approved
  T2 sheet and the foot hero put each pilot lamp on the valve block, gate box,
  wheel or clamp base. A hood over a lamp on a block hid the lens from a 1.7 m
  eye, so control lamps have no hood. The hand wheel's lamp stands on a bracket
  above the rim: on the flange, the hub, spokes and rim hid it from the stand. `status_lamp` (T1, hooded) is the standalone
  lamp for structures.
- **The console lid is at 0.90 m, not 0.95, with 0.20 m levers.** A 0.45 m
  lever on a 0.95 m top would put the knob at about 1.4 m, against A3's
  1.0–1.1 m. The console knobs end at about 1.13 m.
- **Both toggle clamps stay.** The push clamp is what foot.md H4/H5 specify
  ("its plunger pushes the jaw"). The hold-down clamp is T2's picture. Both
  share the handle convention.
- **Selector notches point away from the player,** as built. They read as the
  bars of the user's "|____|__|" drawing, and the seated lever stands upright.
- **The integrator hides `Hoses` on a bare post.** The hose tops end beside the
  mount and meet the lever's ferrules only when a lever is fitted.

## Open items

- **Triangles: 36.8k for all 37 GLBs.** Most controls are over the language's
  budgets:

  | GLB | Tris | Budget | Over |
  |---|---:|---:|---:|
  | `hand_wheel` | 1,492 | 900 (B4 handle) | 66% |
  | `toggle_clamp_hold` | 1,368 | 900 | 52% |
  | `toggle_clamp` | 1,260 | 900 | 40% |
  | `jog_lever` and its variants | 1,152 | 900 | 28% |
  | `ride_bar` | 1,124 | 900 | 25% |
  | `throw_handle` | 1,484 | 900 | 65% |
  | `swing_ram` | 1,444 | 900 | 60% |
  | `clatter_bar` (four latches) | under 1,500 | 900 | up to 67% |
  | `palm_button` | 1,000 | 900 | 11% |
  | `lift_buttons` (two buttons) | 1,416 | 900 | 57% |
  | `tip_ring` | 972 | 900 | 8% |
  | `brace_slide` | 1,212 | 900 | 35% |
  | `selector_table`, `selector_3way` | 988 | 900 | 10% |
  | `control_post` + `jog_lever` | 1,920 (1,472 without `Hoses` and `Duct`, as the game draws the leg cart's) | 1,500 (B9) | 28% |
  | `control_post` + selector | 1,756, as the game draws the table lever's (budget exception above) | 1,500 (B9) | 17% |
  | `console_pedestal` | 1,612 | 1,200 (B4) | 34% |
  | `cylinder` | 1,380 | 800 | 73% |
  | `lead_screw` | 872 | 600 | 45% |
  | `slewing_ring` | 1,732 | 1,200 | 44% |
  | `rail_carriage` | 604 | 200 | 202% |
  | `status_lamp` | 596 | 150 | 297% |
  | `control_post` | 768 | 400 | 92% |

  The review round added about 450 to the jog lever (its fixed boot and ball,
  and a rounder knob), 570 to the wheel (rounder rim and spinner, the lamp
  bracket) and about 110 per control lamp (16-sided lenses). The status lamp's
  28-sided lens and bezel added 250: at 8 sides it read as a stop sign. Bolt heads and anchors are about a
  third of the fittings; instancing them (B9) is the cheap fix if a rig gets
  tight.
- **The platform reference GLBs are over the platform-kit budgets:**
  `stair_flight` 2,688 for six risers against S1's 1,600–2,200 for 7–12,
  `landing` 3,124 against L's 400, `handrail_bay` 564 against R1's 250 per
  1.5 m. They fix the look, not the density: **`platform_kit.gd` must not copy
  their bolt and anchor count.** platform-kit.md still lists its Blender
  fittings as not built (about 3k in all); `stair_tread` (112), `rail_post`
  (204) and `stringer_foot_plate` (204) here can serve as those, while the
  assembled flight and landing are reference only.
- **Not built:**
  - the ride-on footplate F with its grab hoop. I read "foot plate" as the
    stringer foot plate;
  - crank and T-handle sizes of the wheel (A8);
  - drag chain and hoses (B4: procedural);
  - hazard stripes (geometry: `rig_builder.gd` `stripes`);
  - the T1 gusset and pinch-edge tiles, which belong to the structure kit.
- **The thread normal map** is a 12 mm visual pitch, separate from any game
  lead. It survives only if the integrator keeps `steel_thread` instead of
  overriding it with the gantry finish.
