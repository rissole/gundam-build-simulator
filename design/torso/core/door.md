# PC-150 Pressure door, from a single nut and bolt

2026-12-25, packet P4. **208 pieces, 39 part numbers of its own and 7 shared, 22 pages, two turns.** Rows: [rows-door.csv](rows-door.csv).
[door_checks.py](door_checks.py) holds every shape and checks it (10 s). Fixed by [interfaces](interfaces.md) and [breakdown](breakdown.md): outside sizes, cam law, look.
Millimetres; r from the axis, **d = depth behind the seat** (Y = −1.06 − d/1000).

![Apart](door-apart.svg)
![Together](door-together.svg)

## How it works

As on an autoclave: one shaft, one cam plate, a ring of bolts.

- **Lever to bolts.** The lever turns a shaft in a bronze bush. A slotted disc, on the same long key as the lever, turns with it. Each bolt's tail carries a roller in one of the disc's eight curved slots, so all eight slide out together, 50 mm.
- **Back up by itself.** Eight return springs push the bolts in. They stay in sight, without sleeves (user, 2026-12-25: "Core springs A"). That turns the disc, and the lever goes back up, against its own weight.
- **The snatch is real.** It can't sit between disc and plate: the bolts' tails sweep that space. It sits in a pocket in the plate's front face, under the front cover: two sprung struts push on a crank on the shaft's front end.
  At 51° before shut they point straight at the shaft; past that they push it home. Let go above 43.5° and the lever rises; below, it runs home (sums without friction). For the last 12.5° the slots are plain arcs: the return springs lose their hold and it lands hard (28 Nm).
- **Hinges.** Each barrel holds two pins pushed apart by one spring. A finger stud through a slot in the barrel stops each pin. **Pinch the two studs of a barrel together** and both pins go in flush; let go and they snap out 8 mm.
  To hang the door you only push: the ring's ramps drive the pins in. To take it off, pinch both barrels, one in each hand.

## Pieces

| Id | Piece | Count | Size, material | Joins, and how |
| --- | --- | --- | --- | --- |
| 501 | Door plate | 1 | Ø790 × 20 disc, 12 mm hub ring behind; gunmetal | Carries everything |
| 502 | Rim block | 6 | r 350..395, d 20..80 | Two dowels, one flush screw |
| 503 | Grab-bar block | 1 | C-shaped, web r 325..345 | Two dowels, two flush screws |
| 504 | Hinge block | 1 | As 502, two pockets, eased between them | Same |
| 505 | Door grab bar | 1 | Ø28 bow, ochre | Two H-12040, W-12 from inside |
| 506 | M12 × 40 flush screw | 10 | New: PC-F12025 would leave 5 mm of thread past the plate | Plate to blocks |
| 507 | Hinge barrel | 2 | Ø50 × 77 with a 45 thick strap; bright | Two H-12040, W-12 each, into the strap |
| 508, 509 | Hinge pin; spring | 4; 2 | Ø16 × 32; Ø15 × 29 | Slide in the barrel |
| 510 | Finger stud | 4 | M8, 42 long, Ø14 knob | Screws into its pin |
| 511 | Window glass | 16 | 6 thick, stepped; amber. The same pane turned over does the back | Rubber lip |
| 512, 513 | Window gasket; frame | 8; 8 | 14 thick; 3 thick | Press; one PC-F8016 between two frames holds both |
| 514, 515 | Outer seal; heart rubber | 1; 1 | 22 × 13; 23 × 18 | Pressed into grooves |
| 520 | Guide block | 8 | 44 × 64 × 46, 2 mm sunk | Two PC-H8020 in low ears |
| 521 | Guide bush | 8 | Ø30/24 × 44, bronze | Press |
| 522 | Latch bolt | 8 | Ø24 rod, Ø36 head; its shoulder stops on the guide | Slides in the bush |
| 523 | Return spring | 8 | Ø34, 2.5 wire, 51 N drawn, 112 N home | Between guide and tail |
| 524 | Bolt tail | 8 | Ø36 collar with a flat foot, 14 × 12 tang | Dowel pressed in from the foot's side, across into the bolt; the hole opens nowhere else, and the door plate shuts it |
| 525 | Cam follower | 8 | M8 stud, Ø10 roller | Thread |
| 530 | Shaft bush | 1 | Ø62/52, flange, bronze | Press in the hub |
| 531 | Lever shaft | 1 | Ø70 collar, 210 long, two flats in front, M50 behind | Turns in the bush |
| 532 | Long key | 1 | 16 × 12 × 150 | Disc and boss to shaft: they can't go on wrong |
| 533, 534 | Slotted disc; retaining ring | 1; 1 | r 106 × 14, slots 10.5 wide; 3 thick | Key; ring in its groove |
| 540, 541 | Snatch crank; shaft end cap | 1; 1 | Lozenge with two Ø10 pins; Ø34 × 8 | Two flats; PC-F12025 holds the shaft in |
| 542, 543, 544 | Strut rod; tube; spring | 2 each | 332 N at most | Rod slides in tube; eyes on crank pin and dowel |
| 545 | Front cover | 1 | r 104, 8 thick, hollowed 4 | Two dowels' tops, four PC-F8016 |
| 550 | Lever boss | 1 | Ø150 × 146, dark | Key, nut |
| 551 | Lever arm | 1 | Forged, tenon and peg; ochre | Tenon in the boss, two H-12050 from its front, out of sight |
| 552, 553, 554 | Grip sleeve; ring; collar | 1; 5; 1 | Ochre | Slide on the peg; collar on an M30 thread |
| 555, 556 | Lock washer; lever nut | 1; 1 | Tab washer; hex 76, 23 thick | Tongue in the key's slot; M50; tab bent up |

Shared: PC-D12025 26, PC-F8016 12, PC-H8020 16, H-12040 6, W-12 6, H-12050 2, PC-F12025 1.

## The build

"Stand": on a magnetic stand. "Door": hanging in the long hold. No fixture, no loose piece on the door at any turn.

| # | Page | Pieces | Way in, and what holds it | Hand or tool | The player sees |
| --- | --- | --- | --- | --- | --- |
| 1 | Hinge barrels | 12 | Stand. Pin, spring, pin from the ends; stud through the slot into each pin | Push, screw in by fingers | Pinch: both pins dip and snap out. The second goes faster |
| 2 | Plate and rim | 19 | Plate up, its back to you. Two dowels tapped into each block; the block pushed on from behind | Tap, press | Six thick blocks, a gap for every bolt |
| 3 | Grab bar | 8 | Stand. Bar into the C block, two screws from inside; block pressed on at the right | Hex key | A handle on the free edge |
| 4 | Hinge side | 12 | Stand. Barrels into the pockets, four screws from inside; block pressed on at the left | Wrench | The door has a hinge |
| 5 | First latch | 9 | Stand. Bush, bolt, spring; follower into tail; guide on its back, squeeze the tail on until the holes line up, press the dowel in tight until its end sinks just below the foot; turn it over onto the door, two screws | Press, slide, squeeze, pin | Push the bolt: it springs back |
| 6 | Seven guides | 14 | Four blocks on one stand, three on the other; bushes pressed in | Press | Seven bronze eyes |
| 7 | Seven tails | 14 | Followers into tails | Spin in | Rollers that turn |
| 8 | Bolts and springs | 21 | Guides on their backs. Bolt, spring, tail, squeeze, dowel, seven times over | Slide, squeeze, pin | Seven latches, all springing |
| 9 | Round the clock | 14 | Each latch lowered straight into its gap; its sunk seat holds it; two screws | Click in, driver | A star of eight bolts |
| 10 | Lever shaft | 3 | Bush pressed into the hub; key laid in the shaft; shaft slid through | Press, slide | The shaft spins |
| 11 | Slotted disc | 2 | Over the key and all eight rollers at once: the springs hold them in line; ring snapped on | Lower, ring pliers | Turn the shaft by hand: eight bolts move for the first time |
| | **Turn 1** | | Blocks on dowels, latches on screws, shaft by its ring and the springs' squeeze on the disc | TURN | The plain front |
| 12 | Rim screws | 10 | From the front, flush | Driver | Round once |
| 13 | First window | 5 | Back glass, gasket over it, front glass, frame, one screw | Push, driver | Amber, flush |
| 14 | Snatch springs | 11 | Lever-up is held by the return springs. Crank on its flats, cap, screw; dowels; strut squeezed and dropped over its two pins | Squeeze | A push past the middle kicks over |
| 15 | Glass and gaskets | 21 | Seven back panes, seven gaskets, seven front panes; the rubber holds them | Push with the palm | The ring lights up pane by pane |
| 16 | Window frames | 14 | Seven frames, seven screws; the last closes the circle | Driver | |
| 17 | Two rubbers | 2 | Laid on the groove, pressed in all the way round | Run your thumb round | Fat black rings |
| 18 | Front cover | 5 | Drops on the two dowels, four flush screws | Driver | The front is plain again |
| 19 | Lever arm | 4 | Stand. Tenon into boss, two long screws from the boss's front | Long hex key | |
| 20 | Grip | 7 | Sleeve, five rings, collar | Drop on, spin | |
| | **Turn 2** | | Everything screwed, pressed or pinned | TURN | |
| 21 | Lever on | 2 | Lever over the key, washer, nut, tab bent up | Big wrench, hammer | The approved face |
| 22 | Bench test | 0 | One throw down, one up | Haul the lever | Eight bolts slide out, thump, and come back |

**The eight.** The first latch and window are built in full. The other seven latches lie side by side on two stands and are served one kind of piece at a time; the windows are done round the clock face. A player who likes to may finish them one by one: only the count matters.
**Carry:** lever up, by the grab bar.

## Ready-made

Only **PC-525, the cam follower:** a real hangar buys it sealed, with its roller's needles inside; it is 28 mm long. Everything else is built.

## Checked

Every piece against every other with the lever at 8 places, and rollers in slots at every half degree (0.25 mm clear). Ways in for 16 groups, and for a latch piece by piece, every 2 mm. The swing, 0 to 100° in 2° steps, against ring and heart. All 8 mm proud or less in front. The door weighs 160 kg, 26 of it lever.

## For the lead

- **Clash: slots.** The breakdown and `core_checks.py` give 8.5 mm slots for a plain Ø8 pin. A roller on an M8 stud needs **10.5** (`WIDE = .0105`); 4.9 mm stays between slots. Path, disc and law are unchanged.
- **Finer than the breakdown, inside its envelope:** bolt Ø24 between tail and head, with the spring round it (Ø36 only from r 382 at home); a 12 mm hub ring behind the plate; the grab-bar block's web, r 325..345; roller Ø10 for the Ø8 pin.
- **Outside it:** four finger studs stand 11 mm behind the barrels, to Y −1.156. They clear the ring through the whole swing.

## Unproven

- **The snatch on a shut door.** On the bench the springs finish the throw alone. On the ring, rubbed noses (our estimate: 17 Nm) can stop that until the last 12.5°: the player's pull must carry it. Just past the kick-over the springs win by only 0.4 Nm, friction not counted.
- How the squeeze, the thumb run and the bent tab feel. Whether seven of a kind on two stands reads well. How much the return springs change the approved look of the bolts.
- Fits and strengths are sums, not tests.
