# The chest from single pieces: the split and its interfaces

The chest is built as the sub-assemblies below. Each has a page (`NAME.md`), its pieces and pages in Python (`NAME.py`), a parts list made from that (`NAME.csv`) and two pictures.
The standard is [build detail](../../../game/build-detail.md); the order and the approved look are on [the direction page](../direction.md). **Numbers here win** over a sub-assembly's own page; nobody
changes one alone. Robot axes in metres: X to the robot's right, Y forward, Z up; `|X|` means both sides. "Floor" is the workshop floor: Z10.30 with the lift up, Z12.40 with it down.

## The split

| Name | What | Numbers | Built |
| --- | --- | --- | --- |
| `base` | Waist flange, feet, lower legs, ledges, spine legs, track, deck | CH-101..149 | On the lift, up: the flange is 1.0 m above the floor |
| `mounts` | Four rubber mounts with their latches | CH-301..320 | Bench, then onto the base |
| `skeleton` | Ribs, spine, shoulder beam, backpack rails, bands, front rail, lifting posts, lugs, front ties | CH-201..299 | On the lift, down |
| `neck` | Neck mount: bridge box, fixed spoke, key | CH-351..399 | Bench, then the crane |
| `dock` | Core dock; power from it to the waist, cockpit, shoulders, chest front, neck and backpack | CH-151..199 | On the lift, up, from behind, inside the finished skeleton |
| `hubmotor` | Motor and brake in the middle of each turning joint | CH-480..499 | Bench |
| `turn` | Shoulders' turning joints: ball ring, planet gears, stops, tongue | CH-801..803, 807..810, 815..820, 827..828 | Bench |
| `sockets` | Shoulder sockets, both sides, built on the turning joints | CH-804..806, 811..814, 821..826, 829..849 | Bench, then the crane |
| `hull`: `wheels`, `floor`, `cage` | Cockpit floor, wheels and their drive, cage, walls, roof | CH-401..599 | On the track in front of the lift |
| `seat` | Pilot's seat and harness | CH-700..749 | Bench |
| `controls`: `sticks`, `pedals` | The two sticks with their linkages; the pedals | CH-751..799 | Bench |
| `door`, `screens` | Cockpit's inner door, hinge, latch, seal; the three screens and their mounts | CH-601..699 | Bench, then the cockpit |
| `intake` | Intake cartridge behind and with each ochre grille | CH-851..879, 981..990 | Bench |
| `hatch` | Sternum hatch, hinge, opener, catch | CH-881..899 | Bench |
| `armour` | Chest front with the leads to intakes and hatch, top with collar, back plates | CH-901..949, 992..995 | Stand beside the lift |
| `coreframe` | Core frame: gunmetal heart frame with corner covers, ivory side plates and sill, round the core's door | CH-321..349 | Stand, then the lift, up; its two corner covers at the gantry |
| `belly` | Belly plates with rails and catches, under-chest panel, side covers | CH-951..979, 996..998 | Bench and stand |

**Order:** base → mounts → lift down → skeleton → neck → lift up, the whole skeleton in sight → dock → core frame → lift down → sockets → back plates → hull, seat, controls, door hung open → ride in → screens → door shut → ties
→ chest front → intakes → hatch → top → lift up → side covers, belly. Bench work can be done at any time before it is needed.

## Rules for everyone

- **Hardware numbers are shared:** `H-ddlll` cap screw with a socket head (H-10040 is M10 × 40), `C-ddlll` the same where the rest of the robot has that H- number for a **hex bolt** (H-12030, H-12040, H-12050: here C-12030, C-12040, C-12050; `kit.screwno` picks the letter and `kit.check` refuses the wrong one), `L-ddlll` the same with a low head, where a full one has no room, `W-dd` washer, `N-dd` nut, `D-ddlll` dowel or pin, `R-dd` spring ring for a shaft or bore, `OR-ddd` round seal, `P-ddlll` split pin, `G-01` grease nipple.
  Use these thread sizes only: M6, M8, M10, M12, M16, M20, M24, M36. The same screw used in two places is one number: write `H-10025@hinge` for the second place.
  Their sizes are tables in `kit.py`, and the check refuses one drawn differently.
- **The game's rule for a number:** letters, digits, at most one letter behind them: `CH-774-A` or `CH-110-R`, never `CH-851-A-R` or `CH-779-1`. A right and left pair needs a number of its own. The check refuses the rest.
- **Fasteners:** each has its own piece and hole. [joints.py](joints.py) refuses a screw hole nothing sits in, in any copy of its piece, and one that is filled on one side of the chest and empty on the other. Holes that stay empty on purpose are listed there with their reason. A screw with a washer is two pieces. Yellow is only for what the player works or a screw head they look for.
- **Planned squeezes** (press fits, seals, soft wires) are named in `fits`. Where one goes deeper than 1.5 mm, [squeezes.csv](squeezes.csv) says how deep it may go in place and on the way in; the check measures both.
- **One number, one shape:** a different shape is a different number with its own place on the shelf, and one shape never has two. First make a piece fit both sides, by turning it round. If it can't, `hands=True` gives the right one `-R` and its mirror image `-L`. Where one unit is drawn and the second is its mirror image (`second="mirror"`: shoulder sockets, intakes), every piece of it has to pass the same test, or be soft, or say with `alike` how the very same piece lies in the second unit. [shapes.py](shapes.py) compares every copy and `whole.py fit` runs it.
- **Seconds:** `kit.py` works them out; don't invent others. Long bench work is broken by a test, a first movement or a carry.
- **Controls:** name what the hands do. Neighbouring pages differ, the kit checks it. Tools the player has: hands, torque wrench, mallet. A new tool needs a reason; so does a fixture. No levers.
- **No gate that can't be obeyed.** Each page waits for what it names, and its `tell` line says what to do: "Fit the drive wheels first." Verb first, name the thing, no "it", no jargon the player hasn't seen, no axis words.
- **What the player sees matters:** covers go on last, moving parts move by hand once before they close.

## How the heavy parts come

Over 25 kg a part takes both hands; over 60 kg nobody lifts a part or a finished unit by hand. `HEAVY` in [kit.py](kit.py) names the way for each number, the parts lists follow it, and `whole.py fit` weighs every part and refuses a wrong way, or more than six in a row by crane or by hoist. It weighs finished units too. `goes` in [whole.py](whole.py) reads off the pages where each thing was built and where it goes on, whatever the page is called: a thing over 60 kg is refused unless that page's own control names the crane or the hoist, or it rolls there on its stand or wheels (`WHEELED`). The shoulder socket's two ring halves, 318 kg each, go on trial by crane and to their peg by hoist ([how](sockets.md)); its turning joint, 565 kg, stays on the socket stand, and the crane brings the cup to it.

**Lifting eyes:** `EYES` in kit.py says for the first stage which part takes which eye, where, from hoist or crane, or which strap or pin instead. It cuts the threads into the parts, adds the eyes to the parts lists as workshop gear (E-12020, E-16027, E-24036, one number for all alike) and an M12 low screw as plug where a thread still looks at open air in the finished chest. **By hand once:** on the first side beam, CH-101, the player screws both eyes in and, once it has landed, out again. After that every part comes off its shelf with its eyes in, and they leave with the hook, in the one action that lets go. Two stay in for a second flight: the top bands' until they are on the ribs, the flange's four M24 until the neck is bolted on. `whole.py eyes` checks metal, balance and load, writes [eyes.csv](eyes.csv) and counts what is left to do on each page in [lift-actions.csv](lift-actions.csv). The later stages' eyes aren't in it yet. A part has one weight, the `kg` of its row in `game/workshop/assets/chest/chest-parts.json`, and the hoist reads that one; eyes.csv gives only the eyes' places.

**Nobody turns over more than 60 kg by hand either.** `turnovers` in whole.py (`whole.py turns`, one minute) follows each separate thing off the chest from page to page. A page may name which way of the drawing lies up (`up`). It refuses, unless the control has the crane, the hoist or the socket stand's hand wheel at work (unhooking the crane or locking the wheel isn't): another way up than before, words that say it is turned, tipped, rolled or flipped over, and pieces of 15 kg or more from two opposite sides when no page names the way it lies. It doesn't see whether a thing would stay put in the way a page names.

| Way | Up to | Parts (CH-) | You |
| --- | --- | --- | --- |
| **Parts trolley** | 125 kg for what you tip from it onto a seat by hand; to the hoist it may carry more, the two shoulder blocks together (460 kg). It has to fit: deck 1.20 × 0.60 with 0.95 above it, flat or on edge, or the side rack, 3.0 × 1.0 × 0.45 | 104, 105, 106, 138, 153, 203, 212, 233, 272, 281, 282, 361, 364, 365, 803, 919-A, 922, 932-B, 938, 992 | Wheel it alongside; you tip one end of the part onto its seat, half its weight, and push the rest after it. Its deck is 0.86 up, so only for seats up to 1.10: `whole.py eyes` refuses more in base, skeleton and neck; the later stages aren't checked for it yet. **Still to be built:** today's [trolley](../../../game/parts-trolley.md) is loaded and emptied by hand, a part at a time. Loading without lifting and sliding across are new, and nobody has checked the reach from it to the work at the raised lift |
| **Floor hoist** | 350 kg | 107, 111, 120, 201, 204, 214, 222, 224, 227, 231, 236, 243, 251, 351, 352, 353, 363, 367, 802, 812, 813, 816, 901, 902-C, 903, 905, 908, 917, 919-B, 919-C, 919-E, 929, 930, 931, 933-D | Hook on, pump the handle, push it over, let it down with the valve |
| **Crane** | | 101, 102, 127, 131, 132, 152, 202, 205, 206, 211, 221, 241, 244, 261, 354, 355, 356, 805, 811, 841, 932-A | From above, with the pendant |

- **Finished units over 60 kg:** a side cover (106 kg) comes by crane. Two straps, 50 mm wide, hook under its rolled top edge at |X| 1.77, Y+0.85 and −0.66, and hang from the belly rails' 2.0 m sling bar at Z15.50. They pass in front of and behind the shoulder; `whole.py fit` tries them against everything on the chest with 20 mm of air. You push the cover home, let the crane down 60 mm and the hooks drop free.
  An intake (about 150 kg) can't hang in: armour stands over its mouth. The crane lifts it from the bench by two straps round its box onto the forks of the front's left or right rolling stand, empty by then, forks 1.10 m above the floor. You roll it to the chest and push it off the forks into its hole.
  A front tie (158 kg) comes by floor hoist on one strap round its turnbuckle, see [skeleton.md](skeleton.md). The neck stands on the boosters' trestles at the bench; the crane pulls its foot, 112 kg, turned over by two of its screw holes, up under it in two straps ([how](neck.md)). `trestles` in whole.py checks that its centre stays between them. `sling` tries the tie and its strap too. The top's nose, 91 kg, is no longer finished first: its back plate goes on, 38 kg, then the rest piece by piece.
- **Close to the limit, by hand:** a side screen panel and the pilot's seat, 59 kg each.
- **Rough weights:** glass, plastic, nylon and copper no longer count as steel, and an aluminium section, drawn solid but hollow, counts as 40% full.
- **Wrong weights:** the armour plates and the collar's castings counted as steel. They are aluminium, like the core frame's: 913 weighs 56 kg, not 163, so 892-B, 892-C, 909..915, 939..941, 993 and 994 stay in the hands. The intake's filter (879-H) is folded paper, 2 kg, not 91. The cockpit's outer panels are two thin skins on foam and its pads are foam in leather: CH-552 weighs 13 kg, CH-574 7 kg, not 71 and 171.
- **The floor hoist is new:** a wheeled stand with a hook arm and a hand pump, one for lift, stands and bench. Its hook hangs 1.05 m before the front wheels and goes from 0.40 to 2.75 m; floor 1.3 × 0.9, 2.2 long with its arm ([brief](../../../../models/rigs/chest-hoist/brief.md)). The armour already asked for "a small hoist"; this is it.

## Equipment without a model

What the chest's pages use and nobody has modelled. Metres: width × depth × height. **For the Workshop:** the socket stand turns wider than its place in the hall's plan.

| What | Size | Moves | Used for | Place in the hall |
| --- | --- | --- | --- | --- |
| **Socket stand** | 1.6 × 2.8 × 2.4 standing. **While it turns it needs 2.2 of free width:** the cup and bridge reach 1.07 to either side of the turning line, and that line runs from back to front, 1.10 above the floor. The lowest point stays 0.65 up, the ring halves 0.17 | Arm on one pedestal, half a turn by hand wheel; fork with four clamps, two to each long edge of the web's tail, gripping between Y−0.73 and −0.43 ([why](turn.md#the-build)), folds away; four M24 that go in from behind | Turning joints and shoulder sockets, one after the other; up to 1.8 t turning, 2.6 t at the end | Planned, but only 1.6 wide |
| **Floor hoist** | 1.3 × 0.9, hook 0.40 to 2.75, reach 1.05; 350 kg | Wheels, hand pump, valve | 31 part numbers; frame of a back plate, ring halves | None |
| **Trestles**, two | Beams 0.10 wide, tops 1.0 up; the boosters' pair, 1.0 × 1.8 together. **Four shoes** clip on for the neck's first pages: two cheeks 0.12 high, 28 mm apart, open at both ends, a knob in the outer one | – | Neck, the shoulders' cups, then their ring halves, the hatch from its bolts on | At the booster stand; all three need the crane over them |
| **Timbers**, one pair | 0.10 × 0.10 × 1.2 each, a proposal; across the two trestles, 0.54 apart from middle to middle; two halves of 0.96 × 0.48 lie flat on them, back to back. For the neck's foot they lie on the floor, 0.24 apart from middle to middle | – | The shoulder's ring halves; before that the neck's foot, lugs up | On the trestles; for the foot, behind them |
| **Front's rolling stands**, three | Forks 1.10 up; each half of the front is 1.8 wide and 2.7 high | Wheels, clamps | Chest front; the outer two then carry the intakes | None |
| **Slings** | 2.0 bar with two flat hooks; straps 30 and 50 mm; two shackles for the neck's foot; swivel eyes M20, the front one rated 2.5 t; lifting eyes and magnets as in [eyes.csv](eyes.csv): M12 for the hoist, two M16 for the neck's spoke; the [lifting bar](../../../../../models/rigs/lifting-bar/brief.md); the crane's own two-legged chain, legs 1.0, one of them can be shortened | – | Side covers, ties, neck, hatch, sockets | None |
| **Test ball** | Ø0.68 with a 30 mm rod right through and an eye | – | Socket on trial | None |


## Interfaces

**Base to skeleton.** Four lower legs end in a flat head, top face Z12.45, |X| 1.02..1.28, Y+0.89..+1.11 and Y−0.82..−0.60. On each stands a tenon, |X| 1.06..1.16, 0.08 deep about Y+1.00 and Y−0.71, to Z12.55, with a hole Ø0.04 along Y at (1.11, 12.50)
for a taper pin. The ribs drop over the tenons; the pins are the skeleton's, straight Ø0.04 pins with a cone nose. The front pair go in from in front, the rear pair from behind: nothing stands at |X| 1.09..1.13, Z12.48..12.52, Y−1.10..−0.82, though the spine legs pass there, so each has a hole. The spine legs are |X| 1.08..1.32, Y−1.10..−0.82, and end at **Z12.70** with a flat head: two dowels Ø0.04 at |X| 1.20, Y−1.03 and −0.89, to Z12.76; two M24 threads at |X| 1.13 and 1.27,
Y−0.96, 0.08 deep. The spine header sits on them.

**Base to mounts.** Deck strip |X| 0.70..1.02, top Z12.40. A mount is within |X| 0.74..0.90 × 0.16 × Z12.40..12.50, centred at Y−0.30 and +0.70, with a release handle allowed out to |X| 1.00, Z12.40..12.49. It is held by two M12 threads in the deck at |X| 0.82, Y ±0.055 from the centre.

**Mounts to hull.** The cockpit's ears are |X| 0.70..0.92, Y−0.40..+0.82, Z12.50..12.60 seated. It rolls in 0.05 higher and drops straight down at the end. Under each ear hangs a striker, a mushroom stud at (0.82, −0.30) and (0.82, +0.70): shank Ø18, head Ø30 × 8, tip at **Z12.47** seated. Nothing
of a mount may be above Z12.50. The latch closes on the head by itself, holds against 0.1 m of upward pull, and lets go with one handle.

**Base to hull.** Track |X| 0.58..0.69, top Z12.40, Y−0.50..+1.25. Rear wheels run at |X| 0.58..0.63, front at 0.64..0.69, radius 0.09, axle Z12.49 rolling and 12.44 seated. Dips 0.07 deep at Y−0.40 (inner lane) and Y+0.90 (outer lane). Between the lanes the deck over the dock is |X| ≤ 0.56, top Z12.47; its edges, 0.07 higher than the track, keep the wheels straight inside the chest.
It has to carry a person **before the dock is in**.

**Base to dock.** The dock keeps [its own settled shape](../../backpack-and-power.md): |X| ≤ 0.56, Y−1.16..+0.72, Z11.43..12.45, and what the core slides into and locks on doesn't change. It stands on the flange top (Z11.40) on four shoes 30 mm thick, |X| 0.30..0.46, Y−0.60..−0.44 and +0.40..+0.56,
each with one M20 thread in the flange at (0.38, −0.52) and (0.38, +0.48). It goes in from behind, straight along +Y, between the spine legs and under Z12.60, piece by piece or whole. Nothing of the base or skeleton is inside |X| 0.65, Z11.40..12.45 behind Y−0.60.

**Skeleton.** Sizes are `FRAME`, `RIB`, `RIB_NOTCH`, `RAIL`, `BRACKET`, `LUG`, `POST`, `PADS`, `TIE`, `BACK_CATCH` in [chest_checks.py](../chest_checks.py) and `frame()` in [chest_pictures.py](../chest_pictures.py). The spine column ends at Z14.18 under the beam. The beam is |X| ≤ 1.70, Y−1.10..−0.65, Z14.18..14.62; beyond |X| 1.53 only its rear
half stays (Y−1.10..−0.88), with four holes for M24 a side at |X| 1.57 and 1.66, Z14.27 and 14.53, bolted from behind.

**Skeleton to neck.** The neck mount's foot stands on the beam: |X| ≤ 0.48, Y−0.95..−0.65, top of beam Z14.62, a cross key 0.04 × 0.02 deep along X at Y−0.80, and four M24 threads in the beam at |X| 0.16 and 0.38, Y−0.90. The bridge box is |X| ≤ 0.48, Y−0.95..+0.48, Z14.85..15.34, flange Ø0.88 to Z15.40, spoke Ø0.40, keyed pilot Ø0.32 to Z15.58, wiring
bore Ø0.12 right through to the underside. The head bolts on with four M24 at |X| 0.27, Y±0.27 ([head](../../../head.md)). The cockpit passes under it: nothing below Z14.85 in front of Y−0.62.

**Skeleton to sockets.** The [shoulder specification](../../../arms/shoulder-and-upper-arm.md) owns the socket: root |X| 1.53..2.10, Y−0.52..+0.30, Z14.10..14.72; tongue |X| 1.53..1.70, Y−0.88..−0.52, Z14.18..14.62, tapped M24 at the four places above. It slides straight in from the side.

**Hull.** Outside |X| ≤ 0.70, Y−0.55..+1.00, Z12.55..14.75; inside |X| ≤ 0.58, Y−0.43..+0.92, Z12.67..14.63. Front opening |X| ≤ 0.48, Z13.00..14.40. Side openings Y−0.40..+0.85, Z13.30..14.45. The pilot's room, |X| ≤ 0.50, Y−0.35..+0.85, Z12.75..14.50, stays free of structure. Built where the ride starts, 3.60 further forward and 0.05 higher (floor Z12.40).

- **Seat:** four M12 threads in the floor (Z12.67) at |X| 0.20, Y−0.28 and +0.26. A socket for the suit lead in the left wall at (−0.58, +0.04, 12.79). Seat within |X| 0.29, Y−0.42..+0.44, Z12.67..14.45, pan top Z12.95; helmet centre (0, −0.12, 14.24), radius 0.15.
- **Sticks:** on the inside of each low side wall a rail, |X| 0.56..0.58, Z12.97..13.07, with M10 threads at Y−0.05 and +0.35, Z13.02. Stick unit |X| 0.32..0.56, Y−0.18..+0.50, Z12.92..13.50, grip at (0.40, +0.32, 13.42) upright. A cable socket under each rail at (0.56, +0.15, 12.95), facing in. Both sticks move 15° forward and back about an axis along X, nothing else moves the cockpit.
- **Pedals:** four M10 threads in the floor at |X| 0.25, Y+0.58 and +0.84. Unit |X| ≤ 0.29, Y+0.52..+0.90, Z12.67..13.02; heels at (0.16, +0.78, 12.77). A socket on the floor at (0, +0.53, 12.70), facing forward.
- **Side screens:** groove along the sill top, |X| 0.645..0.665, 20 mm deep; two striker blades under the lintel (Z14.45), hanging to Z14.418, at |X| 0.655, Y−0.15 and +0.60. Screen within |X| 0.59..0.69, Y−0.39..+0.84, Z13.28..14.44; fitted from inside **after the ride**, over the sticks, so it is two equal panels, one above the other, each under 0.60 high. A cable socket under each window at (0.58, +0.225, 13.08) and one for the main screen at the top of the front opening.
- **Inner door:** two hinge seats on the front face (Y+1.00), |X| 0.30..0.46, Z14.43..14.51, two M10 threads each at |X| 0.34 and 0.42, Z14.47; hinge axis (Y+1.03, Z14.44). Two strikers on the front face under the opening at |X| 0.36, Z12.94, standing out to Y+1.03: 8 mm plates with a 20 mm square hole for a 16 mm square bolt that slides sideways. Door within |X| 0.50, Y+0.92..+1.10, Z12.90..14.52,
  opening 90° up; the main screen on its inside, |X| ≤ 0.42, Z13.35..14.00.
- **Power:** one connector each side, facing out, at (0.70, +0.20, 13.10), Ø0.08.

**Power.** A cable hole goes down at (0, −0.90): Ø0.10 through the beam's top, Ø0.08 through the neck's foot, which leaves 10 mm to its rear edge. Sockets for the backpack at (±0.35, −1.12, 12.82), Ø0.12, in the header's rear face, with [holes for the plug](#the-backpacks-power-plugs); waist tails end at (±0.80, 0, 11.15) as [settled](../../chest-and-cockpit.md). Each shoulder cable carries a branch at |X| 1.08 under the beam; a front cable runs from it to a front socket on the top band, axis Z at (±1.49, +0.915), foot Z14.85, top Z15.06. The chest front's outer hooks carry the other half inside their lips (nothing below Z15.02), so it plugs in over the last 2 cm of its drop. Intakes and hatch hang on the arms' breakers. Cables never cross the core's way in (|X| 0.65, Z11.30..12.60, behind Y−1.15) or the cockpit's (|X| 0.98, Z12.45..14.85).

**Chest front.** `FRONT`, `HOOKS`, `HOOK_LIP`, `FRONT_BOLTS`, `INTAKE` in chest_checks.py. The two bolts of a side are in its back wall (Y+1.12..+1.20), reached through the open intake. The intake cartridge then fills the opening from Y+1.35 to 0.05 proud of the front skin, |X| 1.46..2.06, Z13.62..14.58, and presses in along Y.

**Hatch.** Opening |X| 0.56, Z12.90..14.50 in the tunnel of the chest front, face at Y+2.00..2.12. Hinge axis along X at (Y+2.12, Z14.60), leaning 4°, opens 94° to level. The tunnel carries the hinge lugs |X| 0.42..0.56 and two strikers on its sill at |X| 0.30, Z12.90, Y+2.00.

**Top, back plates, belly, covers:** "Settled here" on the direction page and the same names in chest_checks.py.

## The files

[whole.py](whole.py) puts all of them together: counts, the default order (`whole.csv`), the ready-made list, hardware, and with `fit` every piece against every other sub-assembly.

`python3 design/torso/chest/parts/NAME.py draw` checks one; [kit.py](kit.py) explains how to write it. Each piece is solid shapes with holes, its way in, what holds it and what it does; the kit builds the thing in order and moves every piece along its way in against what is already there. Soft cables and their ends are laid, so they are checked where they sit; a part that goes in turned says so. [whole.py](whole.py) `fit` also checks that a finished part rests on its neighbour before its last bolts, that plugs meet, that every screw has material round its tip, and that the default order respects what each step waits for.

## The backpack's power plugs

Agreed with the backpack. `pins()` in [whole.py](whole.py) reads this table and tries the plug in both sockets, so change it here first. Both sides are the same part. Socket middles (±0.35, 12.82) in X and Z; the plug comes along +Y and its rim stops on the socket's flat face, Y−1.120.

| | Plug (backpack) | Socket (chest, CH-198) |
| --- | --- | --- |
| Five contacts | pins Ø12.0, on radius 30.0 mm, stand out 7.0 | blind holes Ø13.0, on radius 30.0 mm, 8.0 deep |
| Angles, from +X toward +Z | 90° (straight up), 162°, 234°, 306°, 18° | the same |
| Key, its middle 12.5 mm above the plug's middle | 14.0 wide (X) × 5.0 high (Z), stands out 7.0 | blind slot 15.0 × 6.0, 8.0 deep |
