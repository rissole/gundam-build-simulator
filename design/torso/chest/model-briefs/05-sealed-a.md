# Run 5: sealed things of the dock, shoulders and cockpit

Read [README.md](README.md) first; with it this brief is complete. RUN is `chest_sealed_a`. Size: about 40 steps.

Twenty-two things that come ready-made because nobody builds a motor or a switch by hand: motors, plugs, sockets, a breaker, a lamp, a battery, magnets. Each is fist-size or smaller and gets turned in the hand once. The design draws them as plain drums and boxes. Here you decide the look, and it must be **one maker's catalogue.**
**Where some go,** view once: `design/torso/chest/parts/dock-apart.jpg`.

## Parts

| CH- | Part | Copies | Finish | Size, mm | Triangles | Shape it as |
| --- | --- | --- | --- | --- | --- | --- |
| 195 | Magnet clip | 24 | Ochre | 43 × 33 × 28 | 320 | Clip: a round magnet cup with two springy jaws that open towards the cable; jaws rounded, thin at the root |
| 179 | Start switch | 1 | Ochre | 122 × 96 × 74 | 660 | Box with a key-shaped knob on its face, set in a ring; the knob `Red`, case `Frame`, face plate `Ochre` |
| 180 | Status lamp | 1 | Frame | 122 × 96 × 74 | 660 | The same box with a round lens instead: lens `Ivory`, domed, in a turned `Steel` ring |
| 184 | Breaker | 3 | Ivory | 111 × 75 × 68 | 450 | Circuit breaker: ivory case with a stepped front, a rocker button with a small window, ribs down the sides, claw at the back |
| 198-B | Round magnet | 4 | Chrome | 28 × 28 × 8 | 420 | Bare magnet disc, broken edges |
| 196 | Cable comb | 4 | Ochre | 110 × 28 × 24 | 480 | Comb that presses cables flat: rounded hooks, feet with a round magnet seat (`Steel`) |
| 198 | Power socket | 2 | Copper | 99 × 99 × 75 | 760 | Large socket on the robot's back, where the backpack's plug lands: its flat face with five blind contact holes Ø13 and the key slot is the design's and stays exact. Work round it: a round `Frame` body with a stepped rim, the holes' walls and floors `Copper`, a raised ring round the five, grips and a cable gland behind |
| 823 | Angle sensor | 1 | Ivory | 109 × 70 × 59 | 420 | Sensor: ivory can on a threaded nose, a hexagon to turn it by, a cable stub |
| 839 | Motor plug | 1 | Ivory | 89 × 69 × 60 | 420 | Three-way plug: a flange, a grip part with flutes, a latch lip |
| 849 | Arm plug | 1 | Ochre | 76 × 76 × 63 | 500 | Large screwed plug: a knurled ochre ring behind a `Copper` face |
| 421 | Motor | 2 | Frame | 121 × 87 × 70 | 1110 | Electric motor: a finned `Frame` can, a turned end flange (`Steel`) with its holes, a terminal box on the side with rounded lid |
| 425 | Brake magnet | 2 | MotorGreen | 69 × 69 × 34 | 680 | Electromagnet: a green drum with a copper coil just visible in a ring groove on its face (`Copper`), three screw bosses |
| 462 | Battery block | 4 | MotorGreen | 120 × 79 × 62 | 900 | Battery: its green case with a ribbed side, a lid line, two `Copper` posts in collars, carrying lip at each end |
| 465 | Drive box | 2 | Grey | 105 × 68 × 62 | 420 | Drive box: `Grey` case with cooling fins on top, a round cable gland |
| 478 | Pedal socket | 1 | Bronze | 75 × 36 × 15 | 420 | Flat floor socket: flange with rounded corners, a mouth, a snap tail |
| 522 | Side connector | 2 | Copper | 88 × 80 × 80 | 500 | Panel connector: a threaded barrel, flange, a deep mouth with contacts |
| 586 | Suit socket | 1 | Bronze | 60 × 60 × 30 | 420 | Small round socket in a panel ring with two pry notches |
| 584 | Window socket | 2 | Bronze | 90 × 90 × 30 | 420 | Flat round socket on the back of 522, contacts in a ring |
| 532 | Fan motor | 1 | MotorGreen | 51 × 44 × 44 | 420 | Tiny motor can with two vent slots and its shaft |
| 585 | Door socket | 1 | Bronze | 49 × 40 × 40 | 420 | Lintel socket: round nose, collar, snap groove |
| 542 | Light | 1 | Ivory | 44 × 44 × 10 | 420 | Cockpit light: a shallow domed lens with fine rings, in a thin `Steel` rim. The game lights it |
| 582 | Stick socket | 2 | Copper | 40 × 34 × 18 | 420 | Small square socket: a mouth with two contacts, snap lips |

## In this run

- **One maker:** every case has the same 1.5 mm broken edge, the same corner radius for its size, a 0.8 mm parting line where the lid meets the case, and a small raised blank label plate where a hand would look for it. No text. Mouths of sockets are truly hollow, at least 8 mm deep where the design is solid there, with round contacts standing in them.
- **Two or three finishes a part are welcome here,** as named in the table; paint with `r.paint`. The finish in the third column is the main one, change it where the note says so by painting every face. Small electric things are `K.MotorGreen`, everything dark is `K.Frame`, everything a hand works is `K.Ochre`.
- **Relieve** only 198, 478, 585, 582, 584 and 586, whose sides lie in a panel or a sleeve: grooves and lands there, 1 mm deep or more, not on the face that shows. Every one of these is turned in the hand, so its back and underside count as much as its face: a screwed or snapped-on lid with its line, cooling ribs, a cable gland, feet, a grip. A box with a picture on one side is what the first runs were sent back for.
- **As drawn:** 198-B is a plain magnet, every face of it a seat: `r.as_drawn('198-B', 'a plain magnet')`, broken edges only. No other part here.
- **One closed solid each,** also with several finishes.
- **Mirrored copies** come by themselves.
- **Order:** 421, 184, 522 and 179 first: they set the catalogue. Then the rest beside them.

## Done

`r.finish(budgets={'CH-198': 760})` prints PASS for all 22, in at most 2 rounds after the first full sheet. Report as the shared page says.
