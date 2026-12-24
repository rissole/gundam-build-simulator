# Power core: parts breakdown

2026-12-25. For Modelling and Game Integration. It settles every part of [the approved design](direction.md). Counts are in
[core-components.csv](core-components.csv); [breakdown_checks.py](breakdown_checks.py) checks the numbers (2 s).
23 loose parts of 12 types, 18 loose bolts of 2 types, 4 captive dock bolts.

**Axes:** metres, installed on the robot, origin on the core's axis at robot (0, 0, 11.95): X right, Y forward, Z up. Angles are seen
from behind, anticlockwise from +X. "Near" is +X, the player's side on the rig. On the rig, x = 3.25 + X, height = 1.30 + Z and z = 13 − Y.

## Shell

| Part | Shape and place | Meets |
| --- | --- | --- |
| **PC-100 Bottom shell** | Skin r 0.39..0.42, Y −1.03..+0.57, 219.6..320.4°. End rims r 0.30..0.42, 0.03 thick. Nose disc r 0.30, Y +0.54..+0.57, with a notch in its top 0.40 wide, floor at Z 0.15. Plug Ø0.18 to Y +0.65, key X 0.08..0.11 × 0.04 high at +X. Two T rails the length of the drum, r 0.41..0.447: neck 0.020, head 0.040 wide at 225°, 0.060 at 315° | Rig pads under both rails |
| Its upstands | 12 thick, r 0.378..0.390, up to 20° past each long edge. At Y +0.30, −0.23 and −0.76: clear holes Ø17 at 205° (far), spot-faced Ø26 × 0.3 inside so the flat heads seat, threaded M12 at −25° (near). In the rear rim: M16 threads at r 0.36, 248 and 292°; pockets Ø22 × 13 at r 0.33, 225 and 315° | Inside of the side panels |
| Its coil slots | Four, centred Y +0.10, −0.22, −0.54, −0.86. Each two walls 0.020 thick, 0.124 apart, r 0.27..0.39, 232..308°, on a floor at r 0.302 | Coils, 2 mm clear each side |
| **PC-110 Side panel ×2** | Skin and rims as the bottom shell's, 86.4°: near −39.6..46.8°. One row of three holes 14.6° above its lower edge, same Y as the upstands: thread M16 right through, Ø28 × 13 counterbore outside. Two blind M12 threads for a pad bolt, at 42.3°, Y +0.15 and −0.61: turned end for end, one of them is always under the pad and the other stays open. In each end rim also two M16 threads at r 0.36, 22° and −22° (the far panel uses its rear pair). Pocket Ø22 × 13 in each end rim, 1.8° from its upper edge, at r 0.33, running out level through that edge | The far one is the same part turned end for end: its row sits at 205° |
| **PC-112 Lid** | Same skin and rims, 46.8..133.2°, one blind M12 thread under each pad, at 51.3° and 128.7°, Y +0.15; none in sight. Four spring catches along each long edge, inside, at Y +0.40, 0, −0.40, −0.80, r 0.365..0.390, 5 mm clear of the leads | Catch plates inside both side panels' upper edges. Its front rim traps the nose cover |
| **PC-115 Nose cover** | Flat, 0.40 × 0.148 × 0.03, top edge cut to r 0.299 | Slides straight down into the disc's notch, 5 mm clear of the far panel's rim |

**Why the lid is its own part:** three equal panels would leave three open holes on the lid. Near and far are one part because the
near side's M12 bolts pass through the holes' M16 threads into the upstand, while the far side's M16 bolts come from inside and use those threads.
(`core_checks.py` aims at 207° for the far row, 14 mm away; `breakdown_checks.py` uses 205.)

## Rear ring

**PC-120, four identical quarters**, each 90° between diagonals, Y −1.14..−1.03, r 0.19..0.47.

- Floor Y −1.06..−1.03. Well r 0.40, 80 mm deep. Diagonal notches: nothing beyond r 0.42 within 7° of each end, right through.
- **Pinwheel laps:** at its anticlockwise end the floor's rear 17 mm runs 5° on; at its clockwise end the front 13 mm does. Both laps, and the cut-aways for them, reach r 0.42, where the notch starts. One M16 thread through each front lap, r 0.33 on
  the diagonal. Quarters slide in from outside towards the axis, so identical laps never lock (checked). Order: far, bottom, near, **top last**.
- **Bolts:** joint holes at r 0.33 on the diagonal; rim holes at r 0.36, 22° either side of the middle. Heads flush in the well's floor: counterbore Ø28, 10 deep at joints, 13 at rims.
  Only the far and bottom quarters' four rim holes get bolts; the others stay empty under the shut door.
- **Dock bolt:** one captive M16 at r 0.445 in the middle, head Ø24 × 16 in a Ø30 × 20 counterbore, shank forward. It travels on the quarter.
- **Two hinge pockets** at 0.043..0.124 either side of the middle, open to the rear, floor Y −1.092 (3 mm under the barrel). A Ø16.5 × 8 pin socket in each pocket's two end walls, on the hinge line (0.42 from the axis along the quarter's middle, Y −1.12), with a 45° ramp at the mouth.
- **Two latch sockets** Ø38 at ±22.5°, axis Y −1.10, from r 0.40 to 0.439; a 16 mm slot from each to the rear face shows the bolt home.

## Coils and leads

- **PC-130 Coil ×4:** r 0.19..0.30, 0.12 long, copper windings. Three dark straps cut 2 mm in, so nothing stands past the outline. Goes in from above, leaning 15° towards the near side; straight down it catches the far panel.
- **PC-131 Lead ×4:** dark rubber, r 0.30..0.36, 0.27 long, all alike: from its plug 0.02 behind the coil's middle at 45° to 0.25 ahead. The front one's end stands free behind the nose cover. Lies in the space above the coils; the lid clears it by 30 mm.

## Heart

Ø0.36 × 1.30. Home, its back is at Y −1.055, 5 mm short of the door.

- **PC-140 Front end** 0.24 long. **PC-141 Cell** 0.78: amber glass Ø0.30 behind six flat bars 60° apart and three hoops, flush at r 0.18.
- **PC-142 Rear end** 0.28: hollow Ø0.30, 0.07 deep, amber glass at the bottom, grab bar 0.026 square across it, 20 mm inside the back edge.
- The pieces join by a Ø0.20 × 0.03 spigot on each end piece into the cell. No bolts and no catches in sight.

## Pressure door

**PC-150**, one part with ten moving nodes. Shut, it touches metal to metal on the ring's floor at Y −1.06.

| Node | Pivot, motion | Shape |
| --- | --- | --- |
| Door | Hinge line (−0.42, −1.12), upright; opens 100°, free edge to the rear | Plate r 0.395, 20 thick; rim r 0.35..0.395 back to Y −1.14, cut for each bolt. **Beside the hinge, within Z ±0.045, the rim behind Y −1.10 is eased to r 0.388:** left at 0.395 it bites 2 to 3 mm into the ring's wall between the pockets, from 18 to 72° of the swing (0.391 just clears). Free-edge notch from r 0.345, ±0.08 high; grab bar Ø28 across it at r 0.375 |
| Two hinge barrels (fixed to the door) | Sprung pin ends Ø16 travel 8 mm at both ends of each barrel | r 0.025, Z ±0.045..±0.122, on straps as wide, Y −1.14..−1.095, that stop at r 0.366: carried in to 0.33 they cut two latch bolts and their guide blocks |
| Lever, boss, disc | Door axis; 112.5°, from 90° (up) to −22.5° (home) | Arm to r 0.415, half width 0.050 at the boss, 0.034 at the grip, Y −1.25..−1.19, back hollowed; grip r 0.031 from r 0.25; boss r 0.075; nut to Y −1.28. Disc r 0.106, 14 thick, eight slots 8.5 wide |
| Latch bolt ×8 | Slides 50 mm out along 22.5 + 45k° | Ø36, r 0.21..0.437 home, axis Y −1.10. **Nose: last 14 mm tapers to Ø22.** Inner end a tang 14 wide, Y −1.094..−1.082, between plate and disc, with a Ø8 pin in the disc's slot. A dark guide block on the door at r 0.31 |

- **Slot shape:** pin at r 0.045 with the lever up, moving out evenly to r 0.095 at 12.5° before home, then a plain arc. `bolt()` in `core_checks.py` is the law.
- **Outer seal:** rubber 22 × 13 in a 30 × 10 groove, r 0.240..0.270; 3 mm proud. **Heart's rubber:** 23 × 18 in a 27 × 8 groove, r 0.153..0.180; 10 mm proud, pressed 5.
- **Windows:** eight, r 0.110..0.150, ±15° about 45k°, dark amber glass 6 mm thick, flush with the plate's front and back faces (two panes).

## Lifting pads

**PC-160 ×2:** r 0.42..0.455, 0.11 across the seam at 46.8° and 133.2°, Y +0.05..+0.25. Two M12 × 40 each, level at Y +0.15,
4.5° either side of the seam, so both pads are one part. No pad at the rear: the crane hooks the ring ([rig packet](../../game/rig-redesign/core.md)).

## Bolts

| Type | Where | Head |
| --- | --- | --- |
| PC-H16X30 ×11, low head Ø24 × 9 | Ring joints 4, ring rims 4, far panel 3 (from inside) | Flush in the ring; proud on the upstand |
| PC-H12X40 ×7, Ø18 × 12 | Near panel 3, lifting pads 4 | Recessed |

## Merge groups, motion and colour

- **Merge group = part id.** Moving nodes under the door: `door`, `lever`, `latch_1`..`latch_8`, each its own group. The three heart pieces share motion group `heart`.
- **Off-white:** shell, nose cover. **Gunmetal:** ring, door, rails, nose plug, heart ends. **Steel:** latch bolts, hinge barrels, lever's nut. **Dark steel:** boss, disc, bolts.
  **Ochre:** lever's arm and grip, both grab bars, lifting pads. Copper coils, black rubber, amber glass (its own material, so the glow can rise). One small red bar on the bottom shell's near side.

- **For Game Integration:** the models use two new kit materials, `K.Copper` (coils) and `K.CoreGlow` (amber glass; emission in the GLB). `robot_kit_finish.gd` knows neither yet, so it needs a finish for
  copper, and one for the glow that keeps its emission and lets the priming scene raise it. The exporter and its audit accept both.

## Taking it apart again

The last thing on comes off first, by the same hand action that put it on. The lid's catches let go when you take hold of it: no clamps.
`breakdown_checks.py` walks all 167 states with fitting, docking and removal mixed: every refusal can be obeyed and ends in success.

| Taking off | Needs first | Told while that is missing |
| --- | --- | --- |
| Backpack | Crane unhooked | "Unhook the crane first." |
| Power cable, docked | Backpack off, crane hooked on | "Take the backpack off first." / "Hook the crane onto the core first." |
| Four dock bolts | Power cable unplugged, crane hooked on | "Unplug the core's power cable first." / "Hook the crane onto the core first." |
| Core out of the dock | Four dock bolts undone | "Undo the four dock bolts first." |
| Crane off a docked core | Four dock bolts in | "Bolt the core into the dock first." |
| Door lever up, docked | Crane unhooked, backpack off | "Unhook the crane first." / "Take the backpack off first." |
| Anything but the door, once docked | Core back on the rig | "Crane the core back to the rig first." The door still opens in the dock |
| Front pads | Crane unhooked | "Unhook the crane first." |
| Lid | Front pads off, clamps aside | "Take off the front lifting pads first." / "Swing the clamps aside first." |
| Near panel | Lid off | "Take the lid off first." |
| Heart back | Door open | "Open the door first." |
| Heart out | Heart back | "Pull the heart back first." |
| Nose cover | Near panel off | "Take off the near panel first." |
| Leads | Nose cover off | "Slide the nose cover up first." |
| Coils | Heart out, leads off | "Take the heart out first." / "Unplug the coil leads first." |
| Door off its hinge | Heart out | "Take the heart out first." |
| Rear ring | Door off | "Take the door off first." |
| Far panel | Rear ring off | "Take off the rear ring first." |
| Bottom shell | Coils out, far panel off | "Take out the four coils first." / "Take off the far panel first." |

## What the sums say

- **The core weighs about 1.9 t and balances at Y −0.50,** not −0.23 as the old estimate had it: ring and door are 0.4 t at the very end. The yoke carries
  45 to 47% whatever the heart weighs, 10 kN at most. The crane's middle hangs at Y −0.60, 0.10 m from the balance point (before: 0.37).
- **The top quarter is strong enough:** at twice that load each top joint's M16 takes 10 kN of its 60, and the notch sides 3 MPa. The yoke's arch must be 90 × 40 mm: 75 MPa.
- **Hinge:** the 160 kg door puts 4 kN on each barrel; 16 MPa in its sockets. The ring keeps 6 mm behind each outer socket.
- **Latch:** the rubbers hold the door 5 mm off its seat. The noses still enter at 8 mm and draw it on between 26 and 54° of the pull, before the snatch at 68.
- **Ways in:** the far panel crosses the empty bottom shell 0.15 up and 0.04 to the rear, goes 0.08 past its place, down, forward, then back in, 25 mm from the turned clamps. The near panel comes straight in; the ring's joint bolt enters its rim by the pocket's open edge.
- **Swing:** with both rubbers on, the door first touches 1.1° before shut.

Densities are our choice (steel 7.85, light-alloy shell 2.7, coils 65% copper, cell 2 to 8).

## Checks for the models

1. Every size above within 0.5 mm, measured from the mesh. 2. Closed solids; no overlap in the finished core with the door shut and latched, or open.
3. The door swings 0..100° clear of ring and heart apart from the rubbers in the last 1.1°. 4. The lever's pins stay in their slots at every degree. 5. The heart slides 0.845 m clear.
6. One quarter copied four times, and one side panel turned end for end, make the assembly. 7. All 12 types under 60,000 triangles together, the door at most 20,000.

**Left for the game build:** how it feels, walked stands, the coils holding the half-in heart (they float it; it never tips), rope sway while bolting, and the save.
