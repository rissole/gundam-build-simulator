# Drop beam

[beam.py](beam.py), [beam.csv](beam.csv). Pictures: [apart](beam-apart.jpg), [together](beam-together.jpg). 120 pieces, 46 part numbers (30 our own, 12 bought by size), 11 pages, about 18 minutes of handling, 497 kg, of which 398 kg ride up.

**How it works.** A heavy bar across two hooks, like the bar on a castle door. Two **necks** carry it to **carriages** that slide on upright **guide rods** in the spine. Under each carriage a long **lift spring** carries the weight. Beside each a short sprung **strut** leans from the carriage to a fixed point at half height: below it the strut pushes down, above it the strut pushes up. That is the over-centre, as in a light switch. At each end a **catch** snaps under the hook's seat. The **grab bar** first slides up 25 mm on its own: a bell crank and a pull rod draw the catch. Only then does the beam come.

## Pages
| Page | Pieces | Control | Joint | What you see |
| --- | --- | --- | --- | --- |
| 1 Springs | 8 | Stand up | Dish, tube in a spring, rubber neck pressed in | Two tall ochre springs, tied short |
| 2 Carriages and guide rods | 8 | Drop in | Pressed bushes, sliding rod | Swing the service lid aside; a rod slides down through everything. Pull the wire loops: both carriages rise |
| 3 Over-centre struts | 18 | Pin | Clamp in the web's window, pressed pins | Push a carriage up: it fights you until half way, then jumps up |
| 4 Box beam (bench) | 14 | Bolts | Plates screwed to four diaphragms | An open box 1.56 m wide |
| 5 Grab bars and cranks (bench) | 21 | Slide in | Slots, sleeves, shoulder pin | Lift a bar: its slide turns a crank inside |
| 6 Tongues and catches (bench) | 14 | Hang | Tenon, pressed pin, bronze pads | A yellow catch swings in each tongue |
| 7 Pull rods (bench) | 16 | Thread | Thread and lock nut, cross pin, spring | Turn the yoke until the catch stands right; lift the bar and it draws |
| 8 Close the box (bench) | 7 | Press on | Top plate; long screws into the tenons | One plate hides the works |
| 9 Necks (bench) | 10 | Bolts | Four screws each | Two green arms in front |
| 10 Hang the beam | 4 | Crane | Tongue in a slot, two screws a side | It comes in from behind onto its carriages |
| 11 First drop | 0 | Heave | none | Heavy, light, it stays up. Past half way again: boom, snap, snap. Leave it up for the rear cover |

## What moves
| Height | Lift springs | Struts | Your hands |
| --- | --- | --- | --- |
| 0 (shut) | 4915 N up | 1119 N down | Lift 110 N |
| 0.155 | 4411 up | 1136 down | Lift 632 N, the hardest point |
| 0.31 | 3906 up, the whole weight | 0 | Nothing: it balances |
| 0.465 | 3402 up | 1136 up | Hold it back, or pull, 632 N |
| 0.62 (parked) | 2897 up | 1119 up | Pull 110 N to start it |

- **Lift springs:** 9 mm wire, 58 coils, 1.6 N a millimetre, 2.33 m long when free, 0.81 to 1.43 m in use, 869 MPa. **Strut springs:** 5 mm wire, 33 coils, 742 to 1306 N, 1150 MPa: high, fine for a few thousand lifts in good spring wire.
- **Fall:** from half way it gains 133 J, lands at 0.8 m/s, and the rubber takes it over the last 15 mm with about 9 kN.
- **Catch:** its nose swings 10.5° to pass the seat's edge; a full lift of the bar gives 14.4°. At rest it holds the beam down.
- **Checked in 32 steps over 0.62 m:** nothing touches spine, rear cover, necks' slots, drive or hooks; both tongues land in both hooks; both struts clear everything as they swing and shorten. Every piece, and the whole beam, passes the finished spine from behind; the rods come through the roof.

## Ready-made
**Nothing sealed.** The lift springs arrive tied short with a wire loop: free, they are longer than the spine is tall. The loops come off once the carriages are on.

## Clashes and requests
1. **The struts clamp in the web's window** (Y−2.27 to −1.98, Z 14.32 to 14.74), an opening spine.md doesn't mention. The clamp needs no new hole and reaches |X| 0.192, over the worm box. If the window has another use, say so.
2. **`arms`:** the catch needs free room under the hook's seat: |X| 0.89 to 0.93, Y−2.80 to −2.76, Z 14.10 to 14.19. The seat must be 75 mm thick there (14.19 to 14.265), as in `arm()`.
3. **The direction page** says it is heavy in the first half: it is, by up to 632 N. That is a lot for one person; a lighter beam is the only real cure.
4. **whole.py** lifts every piece without "guide" in its name. Lift springs, struts, their upper pins and the clamp screws stay behind or change length: use `beam.MOVING_NOT`.
5. Guide rods sit at (±0.35, −2.04), as spine.md proposes.

## Not proven
Friction in the bushes, which must stay below 110 N or the beam won't park or shut by itself. The way the nose slides over the edge is a shape check, not a force check. How the struts push the carriages sideways is only estimated: about 1.3 kN at half way, 5 mm of bend in a rod at worst. Strength of the beam against a booster's pull in flight wasn't calculated. The hooks are the outline's. 42 part numbers is over the 34 asked for: 12 are screws, nuts and pins.
