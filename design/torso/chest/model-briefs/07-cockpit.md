# Run 7: the cockpit's corners, fan, lamp, handles and padding

Read [README.md](README.md) first; with it this brief is complete. RUN is `chest_cockpit`. Size: about 40 steps.

The cockpit is a cage the pilot sits in, on a floor that rolls into the chest on four wheels. This run makes what isn't plate or bar in it: the four cast corner boxes of the floor, the feet of the cage's posts, the fan in the back wall, the ceiling lamp, handles, and the padding the player looks at for the rest of the game.
**Where they go,** view once: `design/torso/chest/parts/cage-apart.jpg` and `floor-apart.jpg`.

## Parts

| CH- | Part | Copies | Finish | Size, mm | Triangles | Shape it as |
| --- | --- | --- | --- | --- | --- | --- |
| 455 | Rear corner | 2 | Frame | 415 × 300 × 108 | 2680 | Cast aluminium box, open above, that holds a wheel's drive: walls with draft between the bolt bosses, ribs outside from boss to boss, the thin floor stiffened by two low ribs, thick corner where the rail bolts on |
| 456 | Front corner | 2 | Frame | 240 × 200 × 108 | 2020 | Its smaller sister over a front wheel: two cheeks and the bridge between them cored from below, the same ribs and bosses |
| 501 | Corner foot | 4 | Frame | 300 × 120 × 120 | 1050 | Foot of a cage post: a base plate thinner towards its ends, the upright plug an I with a boss round its pin hole, no gussets, because the post stands round the plug: instead a step 6 high and 12 wide on the base round the post |
| 511 | Hinge seat | 2 | Steel | 160 × 80 × 20 | 600 | Machined plate the door hangs on: on each face two bright lands round the bolts with the middle between them milled 4 deep; its edges and corners stay as they are |
| 531 | Fan ring | 1 | Frame | 421 × 144 × 76 | 1020 | Duct with two long straps to the roof: a rolled lip at both mouths, the three-legged motor mount like folded sheet, the straps with a pressed bead down the middle and rounded ends |
| 533 | Fan rotor | 1 | Ochre | 124 × 118 × 16 | 520 | Nylon rotor: five **twisted** blades, thick at the root and thin at the edge, on a domed hub |
| 535 | Air grille | 1 | Ochre | 147 × 147 × 18 | 580 | Round grille: the rim rounded on its two faces, its outside as it is, four slats tilted the same way, a spine across them behind |
| 541 | Lamp body | 1 | Frame | 90 × 90 × 18 | 760 | Turned cup of the ceiling lamp: a stepped rim below, two cooling grooves round the side; the hollow the lens snaps into stays as it is |
| 468 | Release handle | 1 | Red | 112 × 50 × 14 | 420 | T-handle in the floor, pulled with four fingers: a rounded grip with finger dents below, two legs, a foot with a groove for its wire |
| 477 | Hatch latch | 2 | Ochre | 45 × 22 × 19 | 420 | Thumb latch: the round part turns in its hole, so its side stays; a thumb bar left standing in its dished top, below it a tongue that tapers to a round nose |
| 583 | Grab handle | 2 | Ochre | 370 × 42 × 36 | 960 | Bent tube, bends of radius 25 where the design draws corners, a knurl-like row of rings on the middle 0.18 m, flattened feet with rounded ends |
| 571 | Low side pad | 2 | Leather | 1310 × 608 × 19 | 1020 | Side wall below the window. Quilted: see Padding |
| 575 | Front roof pad | 1 | Leather | 1198 × 694 × 18 | 1660 | Above the pilot, the lamp in its opening: quilted, a piped edge round the opening too |
| 577 | Window top pad | 2 | Leather | 1310 × 178 × 19 | 900 | Long narrow one above the window |
| 579 | Door step pad | 1 | Rubber | 1158 × 326 × 14 | 900 | Kick plate below the door: a moulded rubber sheet with a raised border and upright ribs 3 deep, closer together in the middle where boots land |

## Padding

571, 575 and 577 are leather over foam on a board, one maker's work:
- **The side the pilot sees** (571 and 577 towards the middle of the cockpit, 575 below): cushions between sewn channels, 8 wide and 5 deep with a round bottom, each cushion domed by 3 to 4; the channels run **across** the pad, 120 to 160 apart, on 571 also one along it at a third of its height. A piped hem 10 wide round the whole edge. No buttons, no diamonds.
- **The back** is the board: say so with `r.plain`, for the way it faces, and give it a hem of leather 15 wide and 1 proud folded round it. `r.plain` may be used for all three and for 579's back here.
- **Relieve** all four: they lie on posts and rails.
- Channels go round the pad's holes, never through one. On the pilot's side of 571 the stick's rail lies along it with a socket below (orange on the sheet): leave that strip a flat land 10 wider than the orange; the channels end beside it.

## In this run

- **One foundry** for 455, 456 and 501: walls 8 to 12 thick, pockets 10 to 14 deep, chamfer 4, inner corners 10 to 14. A boss round every bolt; between bosses the wall steps in.
- **Paint `K.Steel`** on 455, 456 and 501: the faces the rails and posts bolt to, whole flats only. Nothing else.
- **Relieve** also 455, 456, 501, 511 and 541.
- **On every side:** the undersides of 455 and 456 and the back of 511 are where this run could stay a box.
- **455 sits among gears,** a motor and brake cables. If the check names one, step back there; don't thin the wall under 6.
- **Order:** 455 and 456, 501; the pads together; the fan's three; the handles; the rest.

## Done

`r.finish(budgets={'CH-541': 760})` prints PASS for all 15, in at most 2 rounds after the first full sheet. Report as the shared page says.
