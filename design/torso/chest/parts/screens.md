# The three screens

One idea: **you build a picture out of squares.** Small display tiles click into a grid, a milky sheet blends them, and glass closes the front.
One side screen: 106 pieces, 26 part numbers, 11 pages, about 13 minutes. Main screen: 59 pieces, 7 new part numbers, 9 pages, about 7 minutes. Together 33 part numbers; with the second side screen, 271 pieces.
Pieces and pages: [screens.py](screens.py), [screens.csv](screens.csv). Rules and room: [README](README.md).

![Pulled apart](screens-apart.jpg)
![Together, main screen beside a side screen](screens-together.jpg)

## How it works

The cable brings power and picture to a socket. A driver board splits the picture and sends it down a feed bar to upright tile rails. Each tile throws its square onto a milky sheet, where the squares join up. A fan blows the heat out of the back. There are no separate light strips: the tiles make their own light.

## Side screen, page by page

It lies flat on the bench. Every page's `tell` line is in screens.py.

| Page | Control | Joint | What goes on | Held by | Tool | What you see |
| --- | --- | --- | --- | --- | --- | --- |
| Frame and corner keys | bolts | key, bolt | Four rails, four corner keys, eight screws | The bench mat | wrench | A picture frame, face down |
| Tongue and feet | mallet | driven pin, push fit | Tongue, three pins, two rubber buttons | Its slot | mallet | One pale edge |
| Two quarter-turn latches | key and ring | spring ring | Two knobs, drag rings, arms, spring rings | The rail | hands | Turn a knob: an arm swings up behind |
| Back plate | bolts | bolt | Plate, ten screws; then turn it all over | The frame | wrench | An open tray |
| Fan, board and lead | push in | push fit, plug | Lead, four posts, board, fan, four rubber buttons, socket | Posts and buttons | hands | The works, in the open |
| Feed bar and tile rails | hook and drop | hook, snap | Feed bar, ten rails | Pockets in the frame | hands | A grid |
| Contact strips | press | press | Ten copper strips | The rail | hands | Copper down every rail |
| Display tiles | snap | spring clip | Twenty tiles, any tile in any place | The clips | hands | Twenty dark squares |
| Sheet, seal and glass | lay in, then clip | squeezed seal, snap | Milky sheet, seal, glass, eight clips | The frame's step | hands | One smooth dark face |
| **First light** (test) | plug | plug | Cable | The socket | hands | Fan spins; squares light one by one, then one picture |
| Into the window | tip up | tongue, quarter turn, plug | The screen | The groove in the sill | hands | Tongue in, tip up, two quarter turns, plug in |

**The second one goes faster.** It is the same screen turned round, with no left or right. The player may load all ten rails on the mat, strip and tiles on each, and hang them in one go. They choose which side to build first and the order of the tiles.

## Main screen

| Page | Control | What differs |
| --- | --- | --- |
| Main screen's frame | bolts | Shorter rails, same corner keys |
| One latch | key and ring | One, at the bottom |
| Back plate with keyholes | bolts | Two keyholes; sunk screws |
| Fan, board and lead | push in | Nothing |
| Three tile rails | hook and drop | Shorter feed bar, at the bottom |
| Contact strips | press | Three |
| Six tiles | snap | Six |
| Sheet, seal and glass | lay in, then clip | Smaller; four clips |
| Onto the door | hang | Push over two studs, drop 20 mm, one quarter turn under the third stud |

It shares 16 part numbers with the side screen. It has no first-light page of its own; it lights when it is plugged in on the door.

## What stops a mistake

- A tile that isn't clicked home holds the milky sheet up, so the glass clips won't close.
- Long rails are one part, turned over: the slot takes the tongue below and the rubber buttons above.
- A latch arm can't swing up until the screen stands upright, behind its catch.
- The knobs drag on a ring, so they stay where you leave them.

## Ready-made

| Part | Size | Why |
| --- | --- | --- |
| Display tile | 116 mm square | A sealed display |
| Driver board | 120 × 90 mm | Nobody solders a circuit board in a hangar |
| Fan | 80 mm | Sealed, with its own motor |
| Screen socket | 45 mm | A sealed connector |

## The way in: fit the side screens before the sticks

`screens.py way` moves a side screen, as one plate, from in front of the cockpit through the front opening and into the right window.

| Already in the cockpit | Result |
| --- | --- |
| Seat, pedals | **Clear.** In upright beside the seat, sideways and up over the sill, tongue in, tip up |
| Seat, pedals, sticks | **Blocked.** It runs into the right stick |

No other way round the sticks was found, and the sizes say why. The screen is 1.16 tall. Above a stick (its room ends at Z13.50) there is 1.13 to the ceiling, and only 0.90 to the top of the front opening. **Asked for:** sticks after the side screens. The other order needs a stick room no higher than about Z13.24.

## Needs

- **Hull:** a catch under the window's top edge at each striker place: a blade |X| 0.648..0.658, 40 mm wide, hanging down to Z14.418. **Not agreed yet:** [cage.py](cage.py) now draws a flat plate with a hole (CH-513), which the swinging arm can't catch. A cable socket below each window near (0.58, +0.225, 13.08), and one for the main screen near the top of the front opening. Neither socket is in the README yet.
- **Workshop:** a soft mat 1.3 × 1.3 m on the bench, a bench plug for the test, a tray for tiles (46 in all), a stand for finished screens.
- **Modelling:** tiles, sheet and glass that can light up separately; the picture itself.

## Not proven

- The left side screen: taken as the mirror of the right. The person carrying the screen was not checked, only the plate.
- The kit reports the main screen's shared parts (`CH-...@main`, `CH-660@feet`) as "not a part number". With that one rule loosened, every check passes.
- The main screen's cable over the hinge: it needs about 0.7 m and a loop; not drawn.
- Weight, heat, glare, and how 20 tiles in a row feel to click.
