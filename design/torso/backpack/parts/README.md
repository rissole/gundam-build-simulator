# The boosters from single pieces: the split and its interfaces

The backpack is built as the sub-assemblies below. Each has a short page (`NAME.md`), its pieces and pages in Python (`NAME.py`), a parts list made from that (`NAME.csv`) and two pictures.
The standard is [build detail](../../../game/build-detail.md); the order on the robot and the approved look are on [the direction page](../direction.md). **Numbers here win** over a sub-assembly's own page; nobody
changes one alone: report a clash instead. Shapes marked "outline" are functions in [boosters.py](../boosters.py): nothing may stand out of them.

**Two sets of axes, metres.** *Robot axes* (X to the robot's right, Y forward, Z up; `|X|` means both sides) for the hinge frame. *Booster axes* for everything that swings with a booster: **P** sideways to the robot's right, **Q** forward, **A** up the booster, zero in the
middle of its axles. In a booster file write (P, Q, A) as (x, y, z). Left and right boosters are then the same numbers; "outward" is +P on the right one and −P on the left. `kit.on_booster` turns booster shapes into robot ones.

## The split

| Name | What | Numbers | Axes | Built |
| --- | --- | --- | --- | --- |
| `pump` | Turbopump: turbine, shaft, bearings, impellers, housing | BP-101..149 | Booster | Bench |
| `chamber` | Injector, igniters, main valve, chamber with cooling, flare, wedge ring, screw ring | BP-151..199 | Booster | Bench |
| `thrust` | Thrust frame with the axles, barrel, pump and chamber joined, pipes, wiring | BP-201..249 | Booster | Engine cart, upside down |
| `bell` | Neck, cooling tubes, bands, lip | BP-251..289 | Bell | Bench, then its stand |
| `band` | Clamp band round the waist | BP-301..319 | Booster | Bench |
| `spine` | Spine box, cross pieces, pad hooks, back plates | BP-321..369 | Robot | Heavy module rig |
| `arms` | Two swing arms, hinge posts and bearings, engine cups and caps, beam hooks | BP-371..409 | Robot | Bench, then the rig |
| `swivel` | The drive behind each round waist disc that swings the bells back 14° | BP-411..439 | Booster | Bench |
| `gears` | Hand wheel, worm, long cross shaft, the gear on each arm | BP-441..479 | Robot | Bench, then the rig |
| `beam` | Drop beam, guides, springs, two catches | BP-481..509 | Robot | Bench, then the rig |
| `fan` | Intake fan cartridge | BP-511..549 | Booster | Bench |
| `topframe` | A top's frame: joint flange, uprights, ring tank, air duct, armour rims | BP-551..589 | Booster | Rig, lying down |
| `nose` | Nose with intake grille, elbow duct, rear vent, ochre cheek | BP-591..629 | Booster | Bench |
| `shells` | Lower and top armour shells with their latch rails | BP-631..669 | Booster | Bench |
| `fins` | Two fins | BP-671..689 | Booster | Bench |
| `neck` | The neck plate and its two roof clamps | BP-707..719 | Robot | Bench, rig |
| `lines` | Coiled power lines, the spine's wiring, the plugs into the chest, the two port caps | BP-721..749 | Robot | Bench, then the rig |
| `brow` | The [ivory plate](brow.md) under the lower cross piece | BP-691..706 | Robot | Bench, then the robot |

**Order:** pump, chamber → thrust = an engine (twice). Spine → arms → swivel → gears → beam → lines = the frame on the rig. Bells and bands (twice). Then steps 1 to 10 of the direction page. Topframes → fans, shells, noses = the tops. Bench work can be done any time before it is needed.

**The second one.** Write one unit; `units=2` in the `Sub`. The player builds the first in full. For the second, its pieces lie ready in order on one tray, and its first page offers a choice: build it, or take the finished one from the store. Say on your page what differs in the second.

## Rules for everyone

- **Hardware numbers are shared:** `H-ddlll` cap screw (H-12040 is M12 × 40), `W-dd` washer, `N-dd` nut, `D-ddlll` dowel or pin, `R-dd` spring ring for a shaft or bore, `OR-ddd` round seal, `P-ddlll` split pin, `B-ddDDD` ball or roller bearing (bore, outside), `G-01` grease nipple.
  Threads: M6, M8, M10, M12, M16, M20, M24, M36 only. The same thing used in a second place is one number: write `H-10025@hinge`. **One name a number:** "Screw M10×25", "Washer M10", "Nut M10", "Dowel 12×40", "Spring ring Ø20", "Round seal Ø50", "Split pin 4×40", "Bearing 20×42".
- **Fasteners:** each has its own piece and hole. A screw with a washer is two pieces. Yellow is only for what the player works or a screw head they look for.
- **Left and right:** a mirrored piece that truly differs is `-L` and `-R`, and looks it. Design to avoid that.
- **Weight and rest:** nothing over 25 kg is held by a hand (use the hoist); a piece that rests is borne on both sides of its middle. The kit checks both.
- **Overlap:** more than 1.5 mm counts as a clash.
- **Seconds:** `kit.py` works them out; don't invent others. Long bench work is broken by a test, a first movement or a carry.
- **Controls:** name what the hands do. Neighbouring pages differ, the kit checks it. Tools the player has: hands, torque wrench, mallet. A new tool or fixture needs a reason. No levers.
- **No gate that can't be obeyed.** Each page waits for what it names, and its `tell` line says what to do: "Fit the turbine wheel first." Verb first, name the thing, no "it", no axis words, no jargon the player hasn't seen on a page.
- **What the player sees matters:** covers go on last, moving parts are moved by hand once before they close. Round things are round: use `around` for blades, tubes and bolt circles.
- **Vary the joints** (thread, key, press, ring, pin, spline, quarter turn, clamp, seal, plug, bolt), and vary the page length.
- **Ready-made:** only what a hangar buys sealed, no side over 125 mm.

## Interfaces: the engine (booster axes)

**Outline.** Waist block P ±0.73, Q −0.57..+0.45, A −0.38..+0.23, the rails under the base plate to −0.39. Below it nothing wider than radius 0.44 to A −0.95, the barrel's bands and ribs 0.465 between A −0.90 and −0.41, **0.36 at A −1.20..−1.38**, 0.50 from A −1.69 down, but 0.525 on the side away from the bell's lean, below A −1.93 (wedge and screw ring); the catch's knob stands 14 mm further out until the bell is home, at bell 45°, Z +0.10. An engine is built upside down, so parts go in along +A (`way` from below, e.g. (0, 0, −0.3)).

**Thrust frame.** Body P ±0.64, Q −0.48..+0.36, A −0.36..+0.165; **below A +0.10 its forged ribs stand out to P ±0.676, Q −0.514..+0.394** (|P|+Q ≤ 0.93, |P|−Q ≤ 1.02). Joint flange A 0.165..0.190, octagon P ±0.69, Q −0.53..+0.41, corners cut 0.26; its under side slopes 15° at the edge for the band. Air way through the middle, radius 0.27.
Stub axles Ø0.30 along P, |P| 0.50..0.90; their last 30 mm is a tongue, |Q| ≤ 0.05, that drops into the swivel drive. Barrel radius 0.44 outside (its bands and ribs 0.465), 0.40 inside, A −0.93..−0.36, with windows; its two halves close after the chamber is on; its bottom flange has twelve M16 threads at radius 0.39 (first at 15°) and stays outside radius 0.35, where the chamber's six guide vanes stand up to A −0.90.
**Armour rings** radius 0.47..0.50, 30 mm thick, middle at A −0.55 (thrust's) and **A −1.75** (chamber's): the shells' ribs grip over them.
**Joint plugs** in the flange, both in the top's way down so it can't go on backwards: fuel at (0, +0.34), Ø0.08, self-sealing; power at (0, −0.44), Ø0.06. **Rear power socket** for the line to the spine: (0, −0.57, −0.18), Ø0.10, facing back. Four M8 threads for the band's keepers at (±0.30, −0.48, 0.12) facing back and (±0.30, +0.36, 0.12) facing forward.

**Pump.** Inside radius 0.30 (0.33 at the corners of its fuel flange and pipe clamp), A −0.90..−0.44, turning about the booster's middle line; air flows down all round it. Three feet at 90°, 210°, 330°: pads with their top face at A −0.60, radius 0.30..0.37, 0.08 wide, one M12 hole each at radius 0.34, screwed up from below into the thrust frame's brackets. Fuel comes in at a stub, middle (0, +0.18), facing up at
A −0.44, Ø0.08. High-pressure fuel leaves at a square flange, middle (+0.18, +0.18), facing down at A −0.90, bore Ø0.06, four M10 on a circle of radius 0.055 at 45° and every 90°. Hot gas comes in at a three-hole flange, middle (−0.18, −0.18), facing down at A −0.90, bore Ø0.06, three M10 on a circle of radius 0.055 at 90°, 210°, 330°. Spent gas leaves into the air stream.

**Chamber.** From A −0.90 down. Mounting ring A −0.96..−0.93, radius 0.30..0.42, twelve M16 holes at radius 0.39 (first at 15°), screwed up from below. Main valve's top flange and the hot-gas pipe's top flange meet the pump's two at A −0.90. Air enters round the injector between radius 0.20 and 0.29. Throat at A −1.29.
**Wedge ring:** the bell leans 8.8° outward from the engine, so the engine ends in a ring that is thicker on one side. Sixteen M12 holes: on the right engine its arrow points outward and a little back (−11.25°), on the left one it is turned nine holes further. Its lower face is flat at **bell Z +0.24**.
**Screw ring** under it, bell Z +0.06..+0.24, radius 0.465..0.490: four tracks open at the bottom, climbing 0.10 in a quarter turn, at the bell's 0°, 90°, 180°, 270° when home. One sprung catch at 45°, bell Z +0.10, drops into the neck when the bell is home.

**Bell** (*bell axes*: `kit.on_bell`; X outward as it leans, Z up into the engine, zero at the armour's mouth). Neck radius 0.455 outside, 0.40 inside, Z −0.13..+0.22; four rollers at Z +0.19, 0°, 90°, 180°, 270°, Ø0.036, out to radius 0.482; four holes Ø0.024 for the catch at Z +0.10, 45° and every 90°. A seal on the neck's top face is squeezed to 20 mm.
Collar radius 0.56, Z −0.24..−0.13. Then the bell, outline `bell()`: outside radius 0.48 at Z −0.24 to 0.86 at Z −1.50, lip to Z −1.53. It waits 0.10 lower on three rollers under its rim at radius 0.80. The player turns it by the rim, hanging beside it.

**Band.** Shut within P ±0.73, Q −0.57..+0.45, A 0.150..0.230; handle and its link at the back, Q −0.66..−0.45. It grips both flanges round the joint at A 0.190. Open, it stands off by 0.022 all round (within P ±0.755) on its four keepers, resting on the engine until the top is down. The keepers reach down to A 0.04 against the frame. The thrown handle reaches back to Q −1.22.
One handle, worked from behind with both hands.

## Interfaces: the hinge frame (robot axes)

**To the chest** (the chest's, not ours to change): four pads |X| 0.76..1.00, faces Y−1.46, Z 12.72..12.98 and 14.15..14.60, each with a slot 60 mm deep behind its top edge, Y−1.42..−1.36, for a hook finger up to 50 mm thick; two M24 threads a pad, |X| 0.82 and 0.94, Z 12.80 and 14.35. Our hooks bear flat on the pads' faces and come straight down the last 0.08. Nothing else of ours is in front of Y−1.51 but the brow, below the pads. The chest has a rubber side buffer beside each lower pad, |X| 1.002..1.04, Y−1.476..−1.41, Z 12.80..12.90: stay out of it. Power
sockets (±0.35, −1.12, 12.82), Ø0.12, facing back.

**Spine.** Outline `spine()`. Box |X| ≤ 0.58, Y−2.35..−1.52, Z 12.72..14.90; the lower end narrows. Lower cross piece |X| ≤ 2.50, Y−1.70..−1.51, Z 12.70..13.00, a box of plates; upper one Z 14.02..14.24 between |X| 1.05, drooping outward to Z 13.85..14.05 at |X| 2.50. Both end in an **eye** round the hinge line (|X| 2.45, Y−1.62), radius 0.105, bored Ø0.16: Z 12.70..13.00 and 13.85..14.05.
Kept free inside the box: power tubes |X| 0.27..0.43, Z 12.74..12.90, all the way through; wiring |X| 0.47..0.54, Y−2.20..−2.00, Z 13.08..13.45, and from the power tubes up to there |X| 0.44..0.49, Y−2.08..−1.95; worm box |X| ≤ 0.20, Y−2.35..−1.55, Z 13.15..13.80; beam guides and springs |X| 0.24..0.46, Y−2.33..−1.95, Z 13.20..14.86 (the web's ribs stand in it to |X| 0.25; rearward of Y−2.10 from Z 14.12 to 14.49 to 0.241 only). Openings: rear cover, wheel shaft Ø0.10 at (0, 13.62) and two slots |X| 0.27..0.39, Z 14.14..14.90;
side plates, cross shaft Ø0.09 at (Y−1.62, Z 13.42) and power socket Ø0.12 at (Y−2.10, Z 13.35). The rear cover (spine's last page) goes on after gears, beam and wiring, with the beam parked up; the hand wheel goes on after it. Until then everything goes in from behind.

**Arms.** Outline `arm()`. Each hinges on a post Ø0.16, Z 12.60..14.02, dropped or driven through eye, sleeve and eye once the arm is held in place. Sleeve radius 0.11, Z 13.04..13.60, bushed; the arm's weight stands on a ring on the lower eye. Swing 48°, bells outward and back; the right one turns anticlockwise from above. Cup and hinged cap round each engine axle, |P| 0.76..0.90, two bolts an axle on the inner and outer cheek
(the direction page counts 4 bolts in all: one a cap, the other side of the cap is its hinge). **The outer 30 mm of the outer cup is bored for the swivel drive's hub.** Engines come down along the booster's own line, −A. A rubber stop on the front beam at |X| 1.15, Z 14.13 leans on the upper cross piece when the arm is shut.
Beam hook: `arm()`'s seat |X| 0.89..1.00 at Z 14.265, open upward.

**Swivel** (booster axes, outward side; written for +P; on the left its sector goes in other face up, so there is a finished right and left one). It has a power plug at both edges, Q +0.40 and −0.40, A +0.10, |P| 0.90, facing inward: a bore Ø0.017, 0.015 deep. The drive sits turned half round on the left, so on either side one of them is in front; `lines` feeds that one along the arm and shuts the other with a dust plug. Between the cheek's face |P| 0.90 and the outline of the disc: radius 0.50 to |P| 0.97, radius 0.44 to 0.99, ochre boss radius 0.26 to 1.04. Hub Ø0.30, |P| 0.87..0.92, its slot |Q| ≤ 0.051 open upward (+A) when level. Turns the engine 14° so the bells go back, and holds it with no power. Bolts to the cheek inside radius 0.45: six M12 threads at radius 0.24, every 45° from 22.5° but not in the engine's way down (67.5° and 112.5°)
(`arms` leaves metal there: a round flange radius 0.27, |P| 0.86..0.90, joined to the cheek; above A +0.04 it stops short so the engine can come down between |Q| 0.155).

**Gears.** Worm shaft along Y at (0, 13.62), wheel at Y−2.62..−2.76, outside radius 0.335. Worm wheel on the cross shaft along X at (Y−1.62, Z 13.42), centres 0.20 apart. The shaft runs from side to side through the side plates to a bearing bracket on the lower cross piece at |X| 2.18..2.26 (two M12 threads in its top at |X| 2.22, Y−1.66 and −1.58), then a bevel pinion. It lies in that bracket and, with a nose Ø0.022 at its inner end, in the open slot of the coupling's star. Its mate is a toothed quarter on the arm's sleeve, outside radius 0.14 about the hinge line, teeth up,
Z 13.33..13.385, on a flange of the sleeve (radius 0.135, Z 13.30..13.33, cut off in front at Y−1.505 when shut, three M10 threads at radius 0.122, straight inward and 35° each side). The arm leaves the sleeve's inner side clear there, Z 13.33..13.48. One turn of the wheel must move the arms 3° to 6°, and the load must never turn the wheel.

**Beam.** Outline `beam()`; seat Z 14.265, lift 0.62, so it also passes everything 0.62 higher. Its catches need |X| 0.89..0.93, Y−2.80..−2.76, Z 14.10..14.19 free under the hook seat. Two over-centre struts use the window in the spine's web, Z 14.32..14.74. Two necks |X| 0.28..0.38, Z 14.16..14.28 when down, reach through the rear cover's slots to a carriage on two guide rods Ø0.04 inside the spine, at (±0.35, −2.04) (their seats are the spine's). The roof starts at Z 14.86 in front of Y−2.158, so the necks drop to the carriage behind that line. The springs carry most of its weight, hold it up at the top and let it fall in the lower half. A catch at each end snaps over the hook by itself and is drawn by the grab bars as the beam is lifted.

**Lines.** The chin's holes round the power tubes are Ø0.195, open at the bottom, for the **port caps**: Ø0.19, Y−2.26..−2.00, held by a rubber strip on the tube's end, a slot for the cable. Two plug carriers in the power tubes: pushed home by hand from behind once the frame is bolted, 0.40 forward into the chest's sockets, then locked. Wiring up to a socket in each side plate, middle (±0.58, −2.10, 13.35), facing out. A coiled line for each side from there to the engine's rear socket: 1.5 m apart when shut, 2.6 m when open. It may not hang into the 0.29 m between spine and armour so that it is pinched. The engine's rear socket has a ramped rim of radius 0.060 for the plug's locking ring.

**Power plug and socket** (chest, spine's side and engine: all six alike, `kit.contacts`; `kit.reaches` checks them). The chest's two sockets, robot axes:

| | Backpack's plug | Chest's socket |
| --- | --- | --- |
| Middle; direction | (±0.35, 12.82), along +Y | the same |
| Where they meet | rim at Y−1.120 | face at Y−1.120, flat, radius 0.0495 |
| Five contacts | pins Ø12.0, on radius 30.0 mm | blind holes Ø13.0, on radius 30.0 mm |
| Angles, from +X toward +Z | 90° (straight up), 162°, 234°, 306°, 18° | the same |
| How deep | stand out 7.0 mm, to Y−1.113 | 8.0 mm deep, to Y−1.112 |
| Key: a flat blade, its middle 12.5 mm above the plug's middle | 14.0 wide (X) × 5.0 high (Z), stands out 7.0 | blind slot 15.0 × 6.0, 8.0 deep |

So 0.5 mm play all round and 1 mm behind the tips. The pattern is its own mirror image: left and right are the same part, and the key lets it in one way only.

**Neck plate.** Outline `neck()`. It locks onto two clamps on the front lip of the spine's roof. Its front skin ends at Z 14.67, over the chest's rail covers (|X| 0.76 to 1.00, front Y−1.36, top Z 14.65).

**Brow.** Under the lower cross piece, |X| ≤ 1.02, Y−1.74..−1.47, Z 12.63..12.70, a lip up to Z 12.715 behind Y−1.736. Four M10 threads at (±0.30, −1.605) and (±0.88, −1.605) and a hole Ø0.0136 at (0, −1.56), all 13 mm deep from below, in the cross piece's bottom plate (`brow.holes()`, cut in spine.py).

## Interfaces: the tops (booster axes)

**Topframe.** Joint flange A 0.190..0.215, same octagon as the engine's, its top side sloping 15° at the edge; two dowels Ø24 stand 20 mm down from it at (±0.58, −0.06) into holes in the engine's flange, to guide the top on and take side push; the body above it stays inside P ±0.64, Q −0.48..+0.36 up to A 0.26. Plugs down at (0, +0.34) and (0, −0.44). Air duct radius 0.27 at A 0.19 to 0.45 at A 0.77. Fuel tank: a ring round the duct, outside radius 0.48, A 0.32..0.74. Fan seat radius 0.44..0.54, top face A 0.80, eight M12 threads at radius 0.52 (first at 0°). Uprights at (±0.575, ±0.33). The fan goes in before the intake sleeve.
Armour rims, 30 mm thick: middle A 0.50, P ±0.82, Q −0.66..+0.52, corners cut 0.33; middle A 1.90, P ±0.82, Q −0.70..+0.64, corners cut 0.33. Intake sleeve above the fan, radius 0.50, A 1.47..2.13. Neck skin P ±0.75, Q ±0.67, corners cut 0.30, A 2.09..2.25. Four tenons 0.08 square to A 2.30: (±0.62, −0.42) and (±0.56, +0.42), each with an M20 thread from outside along P at A 2.19. Power socket for the nose at (0, −0.585), top at A 2.20. Key pin Ø20 at (+0.66, 0) on the right top, (−0.66, 0) on the left, up to A 2.282: it lets only the right nose on.

**Fan.** Radius 0.50, seat flange 0.54, A 0.80..1.45, blades to radius 0.485. Drops in along −A on eight M12. Power socket at (0, −0.50, 1.00), Ø0.06, facing back; the topframe brings the plug.

**Nose.** Outline `top()` above A 2.26, front opening at A 3.03 on Q +0.79. Four sleeves over the tenons, A 2.15..2.30; one M20 screw each from the side, through the neck skin. Duct opening radius 0.50 at A 2.15. The ochre cheek is on the outward side only, so there is a right and a left nose.

**Shells.** Outlines `lower()` and `top()` below A 2.10. Front and back halves meet at Q 0 on both sides. Ribs carry claws over the armour rings and rims. Top halves and the lower back half go in along Q; the **lower front is two quarters**, split at P 0 on the side that faces the chest and joined there by a tongue and groove, because the swing arm leaves no room in front: with the boosters 48° apart the inner quarter slides in along P from the middle, the outer one from its own side, 0.25 low, 19 mm out and turned 16° under the waist disc, then up and in. A padded prop on the rig holds each quarter until its latches are run. A latch rail runs up each seam on the inside of the front half, four hooks each, strikers on the back half; the latch runner rolls up the outside of the seam and throws them one by one. Four **fin studs** a side on the lower shells: Q ±0.07, A −1.05 (standing out to |P| 0.875) and A −1.85 (to 0.765), shank Ø18, head Ø30 × 8.
The runner passes between them.

**Fins.** Outline `fin()`. Hooks over the four studs, 0.05 down, one sprung catch. The same part left and right.

## What the checks can't tell

Every script ends with "All checks pass". What they don't measure, so a model or the game can still show it wrong:

- **Forces.** Springs, magnets, clips, snap rings and tight fits hold because their text says so; only their room is checked. The same goes for the props that hold the shells before their latches are run.
- **Soft parts.** Cables, hoses and rubber are checked where they lie at the end. Three are only judged by eye on their way in: the leads outside the engine past the chamber, the swivel lead over the hinge, and the coiled lines while they are carried across.
- **Threads and gear teeth** may overlap by their depth; each such pair is named in its script's `fits` with the reason.
- **Two sealing faces:** the pump's petal seats and the fuel valve's saddle touch by their drawn shape; nothing proves they close tight.
- **Hands and tools.** A part's own way in is checked, the space for a wrench or a hand round it is not.
- **Six numbers are excused from the rest check** with `borne`, each for one reason. The thrust ring BP-377, the end bracket BP-452 and the gear shoe BP-453 stand on another sub-assembly (hinge eye, hinge eye, arm sleeve), which their own script doesn't hold; measured against it, all three bear on it all round their middle. The long tube BP-638 hangs a little slanting by its collar, and two rib holes stop it tipping; `shells.py` checks the collars on their own. The bottom row's side and corner panels BP-654 and BP-655 lean out over the groove they stand in, like planks in a slot; its two lips hold them, and `shells.py` checks that each is stopped within 5°.
- **What a hand, trestle, stand or crane holds** isn't tested, only that a hand gets no more than 25 kg. The `holds` text of each piece says which it is.
- **Shared hardware** is drawn by its name, but not from one drawing: the same screw may be up to 2.4 mm longer or shorter from one script to the next. Its real model comes from the hardware library.

## The files

`python3 design/torso/backpack/parts/NAME.py draw` checks one, `NAME.py only BP-634 BP-638` looks quickly at a few part numbers while you work; [kit.py](kit.py) explains how to write it. Each piece is solid shapes with holes, its way in, what holds it and what it does; the kit builds the thing in order and moves every piece along its way in against what is already there.
[whole.py](whole.py) puts them together: counts, order (`whole.csv`), ready-made list, hardware, weights, with `fit` every piece against the other sub-assemblies, right and left, every power plug into its socket, every end of every lead into its plug, and the frame past the chest's pads and buffers (`wires` does the last three alone); with `ways` the big loads on their way in, down to the last 2 mm. All scripts here share two places in a queue, so no more than two run at once.
[models.py](models.py) sorts the part numbers into [groups for modelling](../model-briefs/README.md), lists their contact faces and proves that each number is one shape.
