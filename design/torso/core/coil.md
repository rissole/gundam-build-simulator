# PC-130 Coil, PC-131 Lead and the earth cap: wound by hand

2026-12-25, packet P4. Look: [heart.jpg](images/heart.jpg). Fixed sizes: [interfaces](interfaces.md). Sums: `coil_checks.py`. Pictures: [pulled apart](coil-apart.svg), [put together](coil-together.svg).
**117 pieces, 22 part numbers of its own and 1 shared, 11 pages.** A coil is 19 pieces and 129 kg, a lead 9 and 3 kg, the cap 5. y is forward from the coil's middle, r the distance from the axis; angles from behind, anticlockwise from the right.

## How it works

- **An electromagnet** is a long copper strip wound round a hole. Current through it pulls iron into the hole; four in a row, fired in turn, snatch the heart in.
- **Wound on edge.** The strip is 45 wide and 8 thick and lies flat, turn on turn, like a stack of washers. Big motors' pole coils are made so. It gives the approved look: copper rings on the faces, fine lines round the rim.
- **Out and back.** Twelve turns climb from the rear cheek to the front one, step outwards through a gap in the sleeve, and twelve come back. So both ends finish at the rear, ready for the two terminals.
- **Every turn is insulated** by a 1 mm tape bonded to one side of the strip, and lacquer. The ribbed sleeve between the layers lets air through. The tube is slit, so no current runs round it.
- **The strip comes bitten.** The outer layer's part has small bites cut in its edge, a turn apart. As it winds, they line up: the notch for the cradle's dog, the trough for the terminals, three shallow seats for the straps.
- **The lead's lock:** a wedge in each split copper pin. A quarter turn of the knob rides up a cam, pulls the wedge 3 mm and spreads the pin tight in a plain socket. A dip at the cam's end holds it. Knob in line with the lead: locked; across: open.
- **The way back to earth:** a sprung tongue on the cap reaches behind the last coil. The near panel's rear rim slides over it and presses it 4 mm: tongue, panel, shell, rails, robot. Until that panel is on, the coils have no return path, like the door switch on a power cabinet.

## Pieces

Quantities are for all four coils, four leads and the cap. Millimetres.

| No. | Piece | Qty | Size | Job and joint |
| --- | --- | --- | --- | --- |
| 301 | Core tube | 4 | r 190..198 × 120, light alloy, slit 10 wide at 225° | Carries all. A ring groove at each end |
| 302 | Rear cheek | 4 | Hub r 195..212, five legs to r 300, 6 thick, dark board | Slides on; its tongue in the tube's slit sets the angle. Slot for the start bar, hole Ø17 |
| 303 | Front cheek | 4 | The same, without slot and hole | Slides on, tongue in the slit |
| 304 | Cheek ring | 8 | Ø397 × 3, split, spring steel | Snaps into the tube's groove, holds a cheek |
| 305 | Core sleeve | 4 | r 198..201 × 108, off-white | Slides on; insulation |
| 306 | Start bar | 4 | 88 × 42 × 6, copper, button Ø20 × 8 | Drops in the rear cheek's slot; a step stops it falling through |
| 307 | Inner winding | 4 | r 201..246, 12 turns of 9 | Hole in its first end clips over the button |
| 308 | Layer sleeve | 4 | r 246..255 × 108, ribbed, open 40 | Sprung open round the coil, closes itself |
| 309 | Outer winding | 4 | r 255..300, 12 turns of 9 | The same strip; its last end hooks in the rear cheek |
| 310 | Short terminal | 4 | Socket Ø32, bore Ø26 × 22, a foot | One flush screw through the start bar |
| 311 | Long terminal | 4 | The same socket on a 90 tail | One flush screw through the strip's last end |
| 312 | Terminal cover | 4 | 67 × 107 × 24, dark board, two holes | Snaps over both sockets; no live copper to touch |
| 313 | Coil strap | 12 | 30 × 120 × 2, hooked ends, dark steel | Hook one end, push the other till it clicks. At 105, 225, 345° |
| 314 | Notch shoe | 4 | 34 × 54 × 16, black rubber | Pressed in the bites; notch 26 × 44, floor r 288 |
| 315 | Lead bar | 4 | 284 × 30 × 18, copper | Drops in the jacket; two M24 holes |
| 316 | Lead jacket | 4 | 300 × 70 × 45, black rubber, open below | Two wells with cam ramps for the knobs |
| 317 | Lead base | 4 | 292 × 62 × 8, black rubber | Closes the jacket, clamped by the pins |
| 318 | Lead pin | 9 | Ø25.2 × 21 in four fingers, neck M24, copper | Screwed through the base into the bar |
| 319 | Wedge rod | 9 | Ø10 × 70, foot Ø18, bright | Up through the pin; thread in the knob |
| 320 | Lock knob | 9 | Ø43 × 23 with a grip bar | Spun onto the rod, quarter turn locks |
| 321 | Cap body | 1 | 50 × 70 × 45, black rubber | Takes one pin, rod and knob |
| 322 | Earth tongue | 1 | Strip 18 × 2, 126 long, eye Ø34, hard spring copper | Eye clamped by the pin's collar; stepped, round tip free at Y −1.004 |

**Shared:** PC-F8X16 ×8.

## The winding

- **Bench:** the coil lies flat on the left stand, front cheek up. The reel hangs on the right stand, 0.76 m of clear strip between them. One reel a coil: 37.8 m, Ø0.48 × 0.10, two rows side by side. Pick up the strip's end, clip it over the button.
- **Hold TURN:** one turn a second. Each turn appears as its angle passes the strip, the bright strip runs level from the reel and climbs 9 mm a turn, the reel spins and thins. A soft tick each turn. It stops itself at twelve.
- **Let go:** coil and reel stop dead; the reel's brake keeps the strip tight and the turns stay. Hold again to go on.
- **The free end:** after the last turn the strip leaves the reel, its bent tip drops in the rear cheek's slot and can't spring back. The empty reel goes back on its shelf.
- **Model:** each layer is one part of twelve closed turns, shown one by one: the first is the part itself, the other eleven its children, `turn_02` to `turn_12`, each with its own groups. Both layers: 18,500 triangles.
- **Groups:** a lock's rod and knob turn and drop as one, `lock_1` and `lock_2` on a lead, `lock_3` on the cap. The pin stays with its lead or cap.

## The build

All four coils at once, one on each workbench. Every page goes round the four before the next; **the first coil sets the pace, the other three wind at three turns a second.** You may also finish one coil alone.

| # | Page | Pieces a coil | Way in, and what holds it | You do | You see |
| --- | --- | --- | --- | --- | --- |
| 1 | Core tube | 301, 302, 304 (3) | Tube on the stand, rear end up; cheek down its slit; ring over the end into its groove | Slide, then **spring the ring open and let it snap** | A wheel with five short spokes |
| 2 | Start bar | 306, 305, 303, 304 (4) | TILT: front up. Bar drops in the slot, sleeve over the tube, cheek, ring | Drop, push down by hand | An empty bobbin, one copper button |
| 3 | Inner layer | 307 (1) | Reel on the other stand; end over the button. Tension holds it | Clip, **hold TURN: twelve turns** | Copper fills the bobbin from the bottom up |
| 4 | Layer sleeve | 308 (1) | From the side, sprung open; the strip leaves through its gap | Pull it open, let it close | White ribs over copper |
| 5 | Outer layer | 309 (1) | The same strip, back down. Its tip hooks in the cheek | **Hold TURN: twelve more** | The bites line up into a notch and a trough |
| 6 | Terminals | 310, 311, 2 screws (4) | Sockets into the trough from outside; a tight fit holds them until the screws | Push both in, TILT to the rear face, socket key | Copper joined to copper |
| 7 | Cover & shoe | 312, 314 (2) | Straight in, at the top and at the bottom | Snap, then a hard press | The live parts disappear |
| 8 | Straps | 313 ×3 (3) | Hook at the front, over the rim | **Lever down, click,** three times, TURN between | The finished coil of the picture |
| 9 | Lead bar | 316, 315, 317, 318 ×2 (5) | Jacket upside down; bar, base; pins through both | Drop, drop, spin in by hand, then key | A heavy black bridge with two copper plugs |
| 10 | Quarter-turn locks | 319 ×2, 320 ×2 (4) | Rod up through the pin, knob down on its thread | Spin on, then **quarter turn: the fingers open** | Both locks working in your hands |
| 11 | Earth cap | 321, 322, 318, 319, 320 (5, once) | Tongue in the body's groove, pin through its eye; then as the lead | **Press the tongue: it springs back.** Spin, turn; plug it in a finished coil and pull: it stays | A short plug with a copper tail |

Pages 9 and 10 come four times, on any stand; build one, then the other three in any order. On the rig the player plugs in the leads and turns eight knobs; no tool.
Winding time: 24 s for the first coil, 8 s for each of the others. Undo takes a layer off whole, back onto the reel.

## Fit

- 190 + 8 + 3 + 45 + 9 + 45 = 300; 6 + 12 × 9 + 6 = 120. Copper fills 66% (65 was planned).
- No overlaps, lead and cap plugged in. Straight ways in for all rigid pieces; ring, sleeve and straps spring.
- The dog enters the notch on the 15° lean; pins go in and out along 45°, past the far panel. 20 mm between leads. Lid and hooks clear.
- **Tongue:** r 303..330 behind the cap, 26 mm from the ring. The near rim, sliding in, meets only the round of its tip; it runs 12 mm off the socket's middle, so the whole width bears beside the rim's bolt pocket and 15 mm from the lid. About 460 N to press, 480 MPa. The lid drops past it.
- Each cheek has a broad leg at 270° for the cradle's side rubbers; the bottom rubbers at 250 and 290° touch copper.

## Bought ready-made

**The copper strip on its reel:** raw stock, bought bitten, taped and lacquered; bigger than a fist, but nothing in it is assembled. Nothing else: no sealed parts.

## What is not proven

- **TURN is a drag today,** 0.006 rad a pixel. Holding the same dial must run the coil while a strip is clipped on. Same control, new behaviour: Game Integration.
- **The reel and its moving strip** are plain shapes made by Game Integration: two discs, a hub, one flat bar. No Astra run.
- **The tongue's 460 N** is a hard shove on the near panel. If that ever matters, 1.5 mm strip more than halves it. Its model stays in the free shape; the 4 mm in the rim is hidden once the shell is shut.
- **No pull test on the bench:** a coil on a stand has no power supply, so an iron piece jumping would be a lie. The first pull is the heart's.
- Wedge grip against a real tug; whether 24 s of holding feels good or long; the strip's crossover, a plain block.
