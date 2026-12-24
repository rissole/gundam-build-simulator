# Brief 1: the power core

**Don't launch.** Packet P4 splits the core into sub-assemblies and rewrites this brief. The sizes, the swing and the export lines below are checked and stay true.

Open no other docs or skills unless named here. Work from the repository root. Two runs of about 45 steps, at most 2 render-compare-fix rounds each. **Run A:** ring, door and their bolts. **Run B:** everything else, in the same file. Do only the run you were launched for.

Model a robot's cylindrical power core in the 23 pieces the player builds it from: off-white shell, copper coils, a glowing glass "heart", and a rear ring
closed by a round pressure door with a heavy forged lever and eight bolts, as on a submarine.

## Files

- **Look, view once each:** `design/torso/core/images/door.jpg` (the look for door and lever), `design/torso/core/guide-door.jpg` (the same, to scale), `design/torso/core/images/power-core.jpg` (whole), `design/torso/core/images/heart.jpg` (glow, cage, copper).
  Pictures decide surface and light; this brief decides shape, size and count. Ignore in `door.jpg` the raised dock-bolt heads (yours are sunk); in `power-core.jpg` the panel ribs, panel lines, bolted nose cover, three equal panels, six pins, dished lock ring, light slots and rear pad; and every bolt not listed here.
- **Kit:** `models/kit/kit.blend` (materials `K.*`); `finish(mesh)` in `models/kit/src/finish.py` writes the `Detail` UVs and `COLOR_0` masks. Copy `skin()` from
  `models/leg-3d03/src/knee_build.py`: sharp edges from 0.53 rad before weighted normals, no edge wear on long facets of round parts.
- **New:** `models/power-core/power-core.blend`, scripts in `models/power-core/src/`, output in `models/power-core/output/`. Collections: `shell`, `ring`, `coils`, `heart`, `door`, `pads`, `bolts`.

## Axes

Metres, Z up, X right, Y forward; origin on the core's axis. Model everything in its finished place. Angles are seen from behind (from −Y), anticlockwise from +X.
r is the distance from the axis. "Rear" is −Y.

## Parts

One object per instance, named `<part_id>__001` and up. Extras: `instance_id`, `part_id`, `part_name` and `finish` (read in code from the part's `name` and `finish` in `design/torso/core/core-components.csv`; the export compares them), `merge_group` (= part id), `armor` and `provisional` false.
`motion_group`: "heart" on the three heart pieces, "door" on PC-150. A moving piece of a part is a child object named `PC-150__001.<piece>`, its origin on its pivot, with its own `motion_group` and `merge_group` and no `instance_id`.

| Part | Count | Shape |
| --- | --- | --- |
| PC-100 Bottom shell | 1 | Skin r 0.39..0.42, Y −1.03..+0.57, 219.6..320.4°. End rims r 0.30..0.42, 0.03 thick. Front disc r 0.30 at Y +0.54..+0.57, with a notch in its top 0.40 wide and floor at Z 0.15. Plug Ø0.18, Y +0.57..+0.65; key X 0.08..0.11, Z ±0.02, same length. T rails, full length: neck 0.020 wide r 0.41..0.438, head r 0.435..0.447, 0.040 wide at 225° and 0.060 at 315°. Upstands r 0.378..0.390, 20° past each long edge, 0.10 long at Y +0.30, −0.23, −0.76: hole Ø17 at 205° with a Ø26 × 0.3 spot face inside, M12 thread at 335°. Coil slots centred Y +0.10, −0.22, −0.54, −0.86: two walls 0.020 thick, 0.124 apart, r 0.27..0.39, 232..308°, floor r 0.302. Pocket Ø22 × 13 in the rear rim at r 0.33, 225° and 315°; M16 holes in it at r 0.36, 248° and 292° |
| PC-110 Side panel | 2 | Same skin and rims, −39.6..46.8°. Holes at −25°, Y +0.30, −0.23, −0.76: Ø16 through, counterbore Ø28 × 13 outside. In both rims: pocket Ø22 × 13 at r 0.33, 45°, running out level (along X) through the upper edge; M16 hole at r 0.36, 22° and −22°. Blind holes Ø12 × 18 from outside at 42.3°, Y +0.15 and −0.61 (one stays empty). The far one is the same mesh turned 180° about Z through Y −0.23 |
| PC-112 Lid | 1 | Same skin and rims, 46.8..133.2°. Blind holes Ø12 × 18 at 51.3° and 128.7°, Y +0.15, under the pads. Four spring catches 0.06 long × 0.02 wide inside each long edge, r 0.365..0.390, Y +0.40, 0, −0.40, −0.80 |
| PC-115 Nose cover | 1 | Fills the front disc's notch: 0.398 wide, from Z 0.15 up to r 0.299, 0.03 thick |
| PC-120 Ring quarter | 4 | See below. One mesh, turned 0, 90, 180, 270° |
| PC-130 Coil | 4 | r 0.19..0.30, 0.12 long, wound copper; three dark straps cut 2 mm into the surface, none proud |
| PC-131 Coil lead | 4 | Dark rubber cable with a plug, r 0.30..0.36, 0.08 wide at 45°, from 0.02 behind its coil's middle to 0.25 ahead of it. One mesh |
| PC-140 Heart front end | 1 | Ø0.36, Y +0.245..+0.005, dark metal, contact ring on its front. Spigot Ø0.20 × 0.03 into the cell; the rear end has one too |
| PC-141 Heart cell | 1 | Y +0.005..−0.775. Amber glass Ø0.30 behind six flat bars 60° apart and three hoops, flush at r 0.18 |
| PC-142 Heart rear end | 1 | Ø0.36, Y −0.775..−1.055. Hollow Ø0.30, 0.07 deep from the rear, amber glass at the bottom, ochre bar 0.026 square across it, level, centred Y −1.035 |
| PC-150 Pressure door | 1 | See below |
| PC-160 Front lifting pad | 2 | r 0.42..0.455, 0.11 wide at 46.8° and 133.2°, Y +0.05..+0.25. Two recessed holes at Y +0.15, 4.5° either side of its middle; both pads one mesh |
| PC-H16X30 bolt | 11 | Ø16 × 30, low head Ø24 × 9, hex socket. Ring 8, far upstand 3 |
| PC-H12X40 bolt | 7 | Ø12 × 40, head Ø18 × 12, hex socket. Near panel 3, pads 4 |
| PC-H16-CAPTIVE | 4 | Ø16 × 110, head Ø24 × 16; one in each quarter's dock hole |

**Ring quarter** (the one centred on 0°, from −45 to +45°): Y −1.14..−1.03. Floor r 0.19..0.40, Y −1.06..−1.03. Wall r 0.40..0.47 back to Y −1.14; nothing beyond r 0.42 within 7° of each end.
Laps in the floor, both out to r 0.42: at +45° its rear 17 mm runs on to 50°, at −45° its front 13 mm runs on to −50°; the matching halves are cut away to r 0.42, under the wall too. Hole Ø17 in the rear lap, M16 thread in the front lap, both at r 0.33 on ±45°, counterbore Ø28 × 10 from the rear.
Rim holes Ø17 at r 0.36, ±22°, counterbore Ø28 × 13. Dock hole Ø17 at r 0.445, 0°, counterbore Ø30 × 20. Two hinge pockets through the wall, 0.043..0.124 either side of the middle, floor Y −1.092, a Ø16.5 × 8 socket in both end walls on the hinge line (X 0.42, Y −1.12, along Z).
Two latch sockets Ø38 at ±22.5°, axis Y −1.10, r 0.40..0.439, each with a 16 mm slot to the rear face.

**Pressure door**, modelled shut and latched: `Door` is the root object `PC-150__001`, and the nine others are its children (`PC-150__001.Lever`, `PC-150__001.Latch_1`...), each with its origin on its pivot:

| Node | Pivot and motion | Shape |
| --- | --- | --- |
| `Door` | (−0.42, −1.12, 0), about Z, 0 to 100°, free edge to the rear | Plate r 0.395, Y −1.08..−1.06; rim r 0.35..0.395 to Y −1.14, cut 40 mm wide at each bolt. Between the barrels (Z ±0.045) the rim behind Y −1.10 is eased to r 0.388, or the door jams. At +X a notch from r 0.345, Z ±0.08, with an ochre bar Ø28 upright in it at r 0.375. Two hinge barrels r 0.025, Z ±0.045..±0.122, on straps as wide, Y −1.14..−1.095, that stop at r 0.366, a Ø16 pin end showing 8 mm at each end. Eight guide blocks 0.044 × 0.064 × 0.044 at r 0.31. Eight openings r 0.110..0.150, ±15° about 0, 45, 90°..., with amber panes 6 mm thick flush front and back. Front face: black seal r 0.241..0.263, 3 mm proud, in a groove r 0.240..0.270 × 10 deep; black ring r 0.155..0.178, 10 mm proud, groove r 0.153..0.180 × 8 |
| `Lever` | Axis; −22.5° as modelled, turns to 90° | Shaft r 0.035. Disc r 0.106, Y −1.110..−1.096, with eight curved slots 8.5 mm wide. Boss r 0.075, Y −1.118..−1.264, then a hex nut r 0.044 to Y −1.280. Arm along the lever to r 0.25: half width 0.050 at the axis, 0.034 at its end, Y −1.25..−1.19, back hollowed like a girder leaving a 16 mm border. Grip r 0.031 on Y −1.235 from r 0.25 to 0.415, five raised rings, end collar r 0.035 |
| `Latch_1`..`Latch_8` | Slide 50 mm inwards along their angle, 22.5° + 45° steps | Ø36 on Y −1.10, r 0.210..0.437; the last 14 mm tapers to Ø22. Inner tang 14 wide, Y −1.094..−1.082, in to r 0.089, with a Ø8 pin through the disc at r 0.095 |

**Slot law:** with the lever t degrees short of shut, every bolt stands back `max(0, t − 12.5) × 0.0005` m. Cut the slots from it.

## Form

- **The door and lever are the showpiece.** Heavy and forged: generous fillets where the arm grows from the boss, broken edges 4 to 8 mm, no text, no extra bolts, no lifting eye.
- **Outside is a plain smooth drum.** Only rails and pads stand out; other detail is cut in, at most 4 mm deep. Seams 3 mm.
- **Finish:** `K.Ivory` shell and nose cover; `K.Frame` ring, door, rails, plug and heart ends; `K.Chrome` latch bolts, barrels and nut; `K.Grey` boss, disc and loose bolts; `K.Ochre` lever arm and grip, both bars and pads;
  `K.Rubber` seals and leads; one small `K.Red` bar on the bottom shell's near side. Make two new ones in the kit's style: `K.Copper` (coils) and `K.CoreGlow` (dim amber, emissive: cell, rear end, windows).
- Revolved shapes 96 sides. At most 60,000 triangles for one of each part, 20,000 of them the door.

## Checks (write one script; print PASS or the failing pair)

1. Every size above within 0.5 mm, from the mesh. All solids closed. Counts as the table.
2. Nothing overlaps, door shut and latched, and door open 100° with the bolts drawn. Allowed: rubbers pressed on ring and heart, threads.
3. The door swings 0..100° clear of ring and heart in 1° steps, rubbers excepted below 1.5°. The lever turns 112.5° with each pin in its slot.
4. The heart slides 0.845 m to the rear past open door, ring and coils. Each coil lifts 0.6 m at 75° (leaning towards +X) past the far panel, with near panel, lid and heart away. Each ring quarter slides 0.2 m outwards along its middle.
5. The turned side panel's holes meet the far upstand's within 0.5 mm.
6. Export every collection with `models/tools/blender_export.py -- --collection NAME --out models/power-core/output/NAME.glb --parts design/torso/core/core-components.csv --subset`; each must print PASS.
   It takes the new materials and moving children. It keeps only plain values: viewport colour, metallic and roughness, and for `K.CoreGlow` the Principled node's emission colour and strength.

## Evidence

One montage a round, at most 1600 px, viewed once, lit so dark metal reads. Final: open with the heart half in; door open from the rear right; shut and latched from the rear right;
straight from behind; the finished core from the front; all pieces pulled apart.

## Working rules

- Run Blender in the foreground: start exec with `// @exec: {"yield_time_ms": 600000}`. Never poll. Trim output with `| tail -20`. Run shared scripts, unread.
- Rewrite `models/power-core/work/CHECKPOINT.md` each round, at most 15 lines. At 180k context, write it and finish the round.
- If numbers conflict, keep the mating size, change form, and report it. End with at most 10 lines: files, checks, triangles, deviations.
