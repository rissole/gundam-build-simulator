# Power core: parts and build

2026-12-25, packets P3 and P4. For Modelling, Game Integration and Workshop. It joins the sub-assemblies of [the approved design](direction.md) into one build.
Each has its own document, with every piece, joint and page: **[shell, ring and front contact](shell.md), [coils and leads](coil.md), [heart](heart.md), [pressure door](door.md)**. What they agreed on is in the [interfaces](interfaces.md).
The parts table is [core-components.csv](core-components.csv), joined from the four `rows-*.csv` by [join_parts.py](join_parts.py); change the rows, then run it with `--write`. [breakdown_checks.py](breakdown_checks.py) checks the whole (10 s), and [fit_together.py](fit_together.py) the real pieces of each sub-assembly against the others' (30 s).

**Axes:** metres, installed on the robot, origin on the core's axis at robot (0, 0, 11.95): X right, Y forward, Z up. Angles are seen
from behind, anticlockwise from +X. "Near" is +X, the player's side on the rig. On the rig, x = 3.25 + X, height = 1.30 + Z and z = 13 − Y.

## The core in short

**770 pieces, 154 part numbers (10 of them screws, washers and pins used in several places), 87 pages.** The pitch actuator has 91, 34 and 13.

| Sub-assembly | Pieces | Own numbers | Pages | Built | How it goes together | What the hand does | Bought ready-made |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **Bottom shell** PC-100 | 121 | 22 | 11 | On the rig, rails first | Tongue and groove, a keyed plug behind a ring nut, cramps, tabs with tapered wedges, screws | Lower, spin the big nut, tap wedges, press, screw | – |
| **Side panels ×2** PC-110 | 58 | 6 | 3, twice | Bench | Rims in grooves, cramps, ribs on quarter-turn studs | Tilt, tap, quarter turn, screw | – |
| **Lid** PC-112 | 65 | 8 | 4 | Bench | The same, and eight sprung hooks | Flick the hook, press the pins | – |
| **Ring quarters ×4** PC-120 | 24 | 4 | 4 | Bench | Pressed sleeves and bushes, a sprung keeper | Long presses, a pull to test | Bolt keepers |
| **Front contact** PC-170 | 31 | 10 | 4 | Bench | Holders and nuts, spring, pin, snap ring, a blade in a fork | Squeeze, snap, push a pin | – |
| **Nose cover, pads** PC-115, PC-160 | 12 | 5 | 2 | Bench | Gasket, buttons, steel face on two screws | Press, slide | – |
| Joining them on the rig | 26 | – | 5 | Rig | Bolts, dowels | Two-handed lifts, bolts | Dock bolts |
| **Coil ×4** PC-130 | 76 | 14 | 8 | Four benches at once | Snap rings, tongues, hooks, two screws, a sleeve that springs open | **Hold TURN and wind 24 turns of copper** | Copper strip on its reel |
| **Leads ×4** PC-131, **earth cap** | 41 | 8 | 3 | Bench | Threads, a wedge that spreads a split pin | Quarter turns | – |
| **Heart** PC-140 | 108 | 35 | 18 | Bench, long hold | Taper, threaded posts, springs, seals, tie bars, hoops, ring nut, quarter turn | **Slide the arc tube and the glass home**, tighten crosswise, **strike the first glow** | Sodium capsule, gas flask, starter cartridge |
| **Pressure door** PC-150 | 208 | 39 | 22 | Bench, long hold | Dowels, pressed bushes, cross pins, keys, snap ring, sprung struts, gaskets, tab washer | Pinch the hinge pins, squeeze springs, run a thumb round the seals, **throw the lever once** | Cam followers |

Numbers used in two sub-assemblies are counted in both. **Time:** about two hours, a rough sum at 6 s a screw and 9 s any other piece; the rig's own steps are 13 minutes of it.

**Ready-made, the whole list.** Sealed: 8 cam followers (their needles inside), sodium capsule (burns in air), gas flask (pressure), starter cartridge (a charge). Raw stock: copper strip on a reel, bigger than a fist. Bought singly: screws, washers, nuts, springs, snap rings, dowels, the dock bolts and
their keepers. Rolled skins, rails, rims, castings, glass and rubbers are single pieces of one material. **Nothing arrives assembled.**

## The whole build

| Chapter | Pages | Where | Next to it, the hand changes from |
| --- | --- | --- | --- |
| 1 Bottom shell | [Shell](shell.md#the-build) 1–11 | Rig (plug on the bench) | lower and screw, to spin, tap, press |
| 2 Far panel | 12–15 | Bench, rig | screws, to a two-handed lift over the shell |
| 3 Rear ring | 16–20 | Bench, rig | long presses, to four lifts and bolts |
| 4 Front contact | 21–25 | Bench, rig | spanner, to squeeze and snap, to lowering a blade into its fork |
| 5 Pressure door | [Door](door.md#the-build) 1–22, then hang it | Bench, rig | pinch and tap, springs, seals, big nut; the bench throw; a two-handed push |
| 6 Coils and leads | [Coils](coil.md#the-build) 1–11, then drop them in, plug and lock the leads; nose cover, 26 | Four benches, rig | winding, snaps, quarter turns, a slide |
| 7 Heart | [Heart](heart.md#the-build) 1–18 | Bench | long slides, crosswise screws, the first glow |
| 8 **Push, swing, lever** | [Direction](direction.md#the-build) 6–8 | Rig | lean, shove, haul |
| 9 Near panel, lid | [Shell](shell.md#the-build) 27–34 | Bench, rig | bolts, flicked hooks, the Down button |
| 10 Pads, clamps up and aside | 35–36 | Bench, rig | bolts, button, grab handle |
| 11 Into the robot | [Direction](direction.md#the-build) 16–19 | Crane, dock | crane, bolts, one press |

Bench work is free in order: the manual gives this one, but any sub-assembly can be made at any time, and the rig asks only for what goes on next. The four coils, eight latches, eight windows, eight catches and four quarters are built in full once;
the rest go by kind, a round at a time, with nothing fitted for the player. The far panel teaches the near one.

## Shared hardware

Screws, washers and pins that more than one sub-assembly uses; totals are in the CSV. The M12 screws and washer are the game's own. H-12040 replaces PC-H12X40. **PC-H16030 ×11:** ring joints 4, ring rims 4, far panel 3 (from inside).
Of H-12040, three hold the near panel and four the pads. The rest is inside the sub-assemblies.

## Mating sizes

How the finished sub-assemblies meet. Their pieces are in the four documents above; where a piece is finer than this, the piece rules.

## Shell

| Part | Shape and place | Meets |
| --- | --- | --- |
| **PC-100 Bottom shell** | Skin r 0.39..0.42, Y −1.03..+0.57, 219.6..320.4°. End rims r 0.30..0.42, 0.03 thick. Nose disc r 0.30, Y +0.54..+0.57, with a notch in its top 0.40 wide, floor at Z 0.15. Plug Ø0.18 to Y +0.65, key X 0.08..0.11 × 0.04 high at +X. Two T rails the length of the drum, r 0.41..0.447: neck 0.020, head 0.040 wide at 225°, 0.060 at 315° | Rig pads under both rails |
| Its upstands | 12 thick, r 0.378..0.390, up to 20° past each long edge. At Y +0.30, −0.23 and −0.76: clear holes Ø17 at 205° (far), spot-faced Ø26 × 0.3 inside so the flat heads seat, threaded M12 at −25° (near). In the rear rim: M16 threads at r 0.36, 248 and 292°; pockets Ø22 × 13 at r 0.33, 225 and 315° | Inside of the side panels |
| Its coil slots | Four, centred Y +0.10, −0.22, −0.54, −0.86. Each two walls 0.020 thick, 0.124 apart, r 0.27..0.39, 232..308°, on a floor at r 0.302 | Coils, 2 mm clear each side |
| **PC-110 Side panel ×2** | Skin and rims as the bottom shell's, 86.4°: near −39.6..46.8°. One row of three holes 14.6° above its lower edge, same Y as the upstands: thread M16 right through, Ø28 × 13 counterbore outside. Two blind M12 threads for a pad bolt, at 42.3°, Y +0.15 and −0.61: turned end for end, one of them is always under the pad and the other stays open. In each end rim also two M16 threads at r 0.36, 22° and −22° (the far panel uses its rear pair). Pocket Ø22 × 13 in each end rim, 1.8° from its upper edge, at r 0.33, running out level through that edge | The far one is the same part turned end for end: its row sits at 205° |
| **PC-112 Lid** | Same skin and rims, 46.8..133.2°, one blind M12 thread under each pad, at 51.3° and 128.7°, Y +0.15; none in sight. Four spring catches along each long edge, inside, at Y +0.37, −0.03, −0.43, −0.83 (even about −0.23, so a turned panel's keepers meet them), r 0.365..0.390, 5 mm clear of the leads | Catch plates inside both side panels' upper edges. Its front rim traps the nose cover |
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
- **Dock bolt:** one captive M16 at r 0.445 in the middle, head Ø24 × 16 in a Ø30 × 20 counterbore, shank forward. It travels on the quarter. **Hold all four drawn back, `dock_bolt_1` to `_4` at −0.020 m, while the near panel or the lid goes on or off:** thrown, their ends stand in the way.
- **Two hinge pockets** at 0.043..0.124 either side of the middle, open to the rear, floor Y −1.092 (3 mm under the barrel). A Ø16.5 × 8 pin socket in each pocket's two end walls, on the hinge line (0.42 from the axis along the quarter's middle, Y −1.12), with a 45° ramp at the mouth.
- **Two latch sockets** Ø38 at ±22.5°, axis Y −1.10, from r 0.40 to 0.439; a 16 mm slot from each to the rear face shows the bolt home.

## Coils and leads

- **PC-130 Coil ×4:** r 0.19..0.30, 0.12 long. Three dark straps cut 2 mm in, so nothing stands past the outline. Goes in from above, leaning 15° towards the near side; straight down it catches the far panel. A notch over the cradle's dog sets its angle.
- **PC-131 Lead ×4:** r 0.30..0.36 at 45°, two plugs 0.25 apart: from its own coil's forward socket to the next one ahead, the front one's into the front contact. The rearmost socket takes the earth cap. The lid clears them by 30 mm.
- **PC-170 Front contact:** in front of the coils; the heart pushes its four sprung pins 6 mm.

## Heart

**PC-140,** Ø0.36 × 1.30. Home, its back is at Y −1.055, 5 mm short of the door. Dark front end 0.24, amber cell 0.78 (a clear tube, `K.CoreGlass`) behind six flat bars and three hoops, dark rear end 0.28, all flush at r 0.18. Its back is hollow, Ø0.30 and 0.07 deep, with amber glass at the bottom
and a grab bar 0.026 square across it, 20 mm inside the back edge. Six small flush screws on the hoops and four sunk ones for the bar show until it is in. PC-141 and PC-142 are retired.

## Pressure door

**PC-150.** Its moving groups: `door`, `lever`, `latch_1` to `latch_8`. Shut, it touches metal to metal on the ring's floor at Y −1.06.

| Node | Pivot, motion | Shape |
| --- | --- | --- |
| Door | Hinge line (−0.42, −1.12), upright; opens 100°, free edge to the rear | Plate r 0.395, 20 thick; rim r 0.35..0.395 back to Y −1.14, cut for each bolt. **Beside the hinge, within Z ±0.045, the rim behind Y −1.10 is eased to r 0.388:** left at 0.395 it bites 2 to 3 mm into the ring's wall between the pockets, from 18 to 72° of the swing (0.391 just clears). Free-edge notch from r 0.345, ±0.08 high; grab bar Ø28 across it at r 0.375 |
| Two hinge barrels (fixed to the door) | Sprung pin ends Ø16 travel 8 mm at both ends of each barrel | r 0.025, Z ±0.045..±0.122, on straps as wide, Y −1.14..−1.095, that stop at r 0.366: carried in to 0.33 they cut two latch bolts and their guide blocks |
| Lever, boss, disc | Door axis; 112.5°, from 90° (up) to −22.5° (home) | Arm to r 0.415, half width 0.050 at the boss, 0.034 at the grip, Y −1.25..−1.19, back hollowed; grip r 0.031 from r 0.25; boss r 0.075; nut to Y −1.28. Disc r 0.106, 14 thick, eight slots 10.5 wide |
| Latch bolt ×8 | Slides 50 mm out along 22.5 + 45k° | Ø36 where it enters the ring, Ø24 inside with its return spring round it, r 0.21..0.437 home, axis Y −1.10. **Nose: last 14 mm tapers to Ø22.** Inner end a tang 14 wide, Y −1.094..−1.082, between plate and disc, with a Ø10 roller in the disc's slot. A dark guide block on the door at r 0.31 |

- **Slot shape:** pin at r 0.045 with the lever up, moving out evenly to r 0.095 at 12.5° before home, then a plain arc. `bolt()` in `core_checks.py` is the law.
- **Outer seal:** rubber 22 × 13 in a 30 × 10 groove, r 0.240..0.270; 3 mm proud. **Heart's rubber:** 23 × 18 in a 27 × 8 groove, r 0.153..0.180; 10 mm proud, pressed 5.
- **Windows:** eight, r 0.110..0.150, ±15° about 45k°, dark amber glass 6 mm thick, flush with the plate's front and back faces (two panes).

## Lifting pads

**PC-160 ×2:** r 0.42..0.455, 0.11 across the seam at 46.8° and 133.2°, Y +0.05..+0.25. Two H-12040 each, level at Y +0.15,
4.5° either side of the seam, so both pads are one part. No pad at the rear: the crane hooks the ring ([rig packet](../../game/rig-redesign/core.md)).

## Taking it apart again

The last thing on comes off first, by the same hand action that put it on. The lid's catches let go when you take hold of it: no clamps.
A finished sub-assembly comes off as one thing, and its pieces come out only on the bench; the bottom shell alone comes apart on the rig.
`breakdown_checks.py` walks all 213 states with fitting, docking and removal mixed: every refusal can be obeyed and ends in success.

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
| Front contact | Coils out | "Take out the four coils first." |
| Coils | Heart out, leads off | "Take the heart out first." / "Unplug the coil leads first." |
| Door off its hinge | Heart out | "Take the heart out first." |
| Rear ring | Door off, front contact out | "Take the door off first." / "Take out the front contact first." |
| Far panel | Rear ring off | "Take off the rear ring first." |
| Bottom shell | Coils out, far panel off | "Take out the four coils first." / "Take off the far panel first." |

## What the sums say

- **The core weighs about 1.6 t and balances at Y −0.51:** the heart is lighter than first guessed (0.2 t, a hollow cell). The yoke carries 47%, 7 kN; with a fifth more weight in the worst place, 10 kN, which every sum below allows for.
  The crane's middle hangs at Y −0.60, 0.09 m from the balance point.
- **The top quarter is strong enough:** at twice that load each top joint's M16 takes 10 kN of its 60, and the notch sides 3 MPa. The yoke's arch must be 90 × 40 mm: 75 MPa.
- **Hinge:** the 160 kg door puts 4 kN on each barrel; 16 MPa in its sockets. The ring keeps 6 mm behind each outer socket.
- **Latch:** the rubbers hold the door 5 mm off its seat. The noses still enter at 8 mm and draw it on between 26 and 54° of the pull, before the snatch at 68.
- **Ways in:** the far panel crosses the empty bottom shell 0.42 up and 0.04 to the rear, goes 0.08 past its place, down, forward, then back in, 25 mm from the turned clamps. The near panel comes straight in; the ring's joint bolt enters its rim by the pocket's open edge.
- **Swing:** with both rubbers on, the door first touches 1.1° before shut.

Densities are our choice (steel 7.85, light-alloy shell 2.7, coils 65% copper).

## Merge groups, motion and colour

- **Merge group:** one per sub-assembly and motion group, as the CSV's last columns give them; a range there stands for several. Copies the player fits one at a time have a key each: side panels `PC-110_1` near, `_2` far; ring quarters `PC-120_1` near, `_2` top, `_3` far, `_4` bottom, with bolts `PC-120.bolt_1` to `_4`; pads `PC-160_1` near, `_2` far. While it is being built a sub-assembly is separate pieces; finished, it becomes its merge groups, and inside parts nobody can see are dropped. **The lid's eight hooks** turn 8° inwards when flicked on the bench and while the lid goes on or off, and are still otherwise: the near four, `catch_1`, by +8° about +Y, the far four, `catch_2`, by −8°. **Moving groups that stay:** `door`, `lever`, `latch_1` to `latch_8` with `latch_spring_1` to `_8`, `dock_bolt_1` to `_4`, `heart`. **The snatch struts,** PC-542 to PC-544, are in `door` but follow the lever's crank while the front cover, PC-545, is off.
- **Off-white:** shell, nose cover. **Gunmetal:** ring, door, rails, nose plug, heart ends. **Steel:** latch bolts, hinge barrels, lever's nut. **Dark steel:** boss, disc, screws.
  **Ochre:** lever's arm and grip, both grab bars, lifting pads (with bare steel faces for the crane's magnets). Copper, black rubber, amber glass (its own material, so the glow can rise). One small red bar on the bottom shell's near side.

## For other departments

- **Game Integration:** the models' files, keys and motions are in [for the game](for-the-game.md). Finishes in `robot_kit_finish.gd` for `K.Copper`, `K.CoreGlass` and `K.CoreGlow` (keeps its emission; the first glow and the priming scene raise it) and **a thread finish:** threads are plain cylinders in the models. **Clear glass:** the heart's works show only if glass
  draws at about 35% before the first glow; try it in the browser build first. The clear glass is `K.CoreGlass`, the frosted arc tube `K.CoreGlow`; all values are in the [kit's table](../../../models/kit/README.md). **Winding:** holding TURN on the bench stand runs the coil while a strip is clipped on (today TURN is a drag); the strip and its reel are plain shapes drawn by the game.
  The lean, the heavy door and the door lever as in the [rig packet](../../game/rig-redesign/core.md).
- **Modelling:** `fit_check.py` must let named thread pairs touch. The eight part briefs are independent; [their README](model-briefs/README.md) has the order.
- **Workshop:** drawers for about 125 small numbers, most of them at the benches; places for the long and large ones: two rails and four skins 1.6 m; glass tube 0.81; arc tube 0.60; three posts 0.75; six tie bars 0.86; door plate, nose disc, four ring quarters, four reels, two heart ends, contact plate. The heart needs 0.85 m
  free ahead of its bench hold for the glass. The rig's four pads must hold steel. The finished door is 0.80 × 0.80 × 0.25 and stands near the rig.
- **The chest's dock** needs a sprung contact for the flush copper face in the nose plug, Ø44.

## Checks for the models

1. Every size in the briefs within 0.5 mm, measured from the mesh. 2. Closed solids; no overlap in the finished core with the door shut and latched, or open; allowed: threads, rubbers on what they press, and the earth tongue 4 mm in the near rim.
3. The door swings 0..100° clear of ring and heart apart from the rubbers in the last 1.1°. 4. The eight rollers stay in their slots at every degree. 5. The heart slides 0.845 m clear. 6. One quarter copied four times, and one side panel turned end for end, make the assembly.
7. Triangles: door 45,000, latch 35,000, heart 50,000, coil 32,000, shell 40,000, nose and catches 25,000, ring 30,000, one of each piece.

**Left for the game build:** how it feels, walked stands, the coils holding the half-in heart (they float it; it never tips), rope sway while bolting, and the save.
