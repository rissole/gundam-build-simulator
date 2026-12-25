# The screens

One idea: **you build a picture out of squares.** Small display tiles click into a grid, a milky sheet blends them, and glass closes the front. Each side window takes **two equal panels, one above the other**; all four panels are the same.
**The user's choice** (2026-12-25, "Chest screens A"): the sides stay open for the ride and the panels go in afterwards. The dark bar about 11 cm high where two panels meet is part of it and stays.

| | Pieces | Part numbers | Pages | Minutes |
| --- | --- | --- | --- | --- |
| One panel | 87 | 26 | 10 | about 10 |
| Main screen | 61 | 24, 16 of them shared with the panel | 9 | about 8 |
| Everything: four panels, two cables, two link plugs, main screen | 413 | 36 | 21 different | about 50, less what the player saves on panels two to four |

Pieces and pages: [screens.py](screens.py), [screens.csv](screens.csv). They hold one panel, in the lower place, and the main screen. Rules and room: [README](README.md).

![Pulled apart](screens-apart.jpg)
![One window's two panels, and the main screen](screens-together.jpg)

## How it works

A cable brings power and picture to a socket. A driver board splits the picture and sends it down a feed bar to upright tile rails. Each tile throws its square onto a milky sheet, where the squares join up. A fan blows the heat out of the back. There are no light strips: the tiles make their own light.
A panel has a socket at its top and one at its bottom, so a **link plug** pushed in across the joint lights the upper panel from the lower one.

## One panel, page by page

It lies flat on the bench. Every page's `tell` line is in screens.py.

| Page | Control | Joint | What goes on | Held by | Tool | What you see |
| --- | --- | --- | --- | --- | --- | --- |
| Frame and corner keys | bolts | key, bolt | Four rails, four corner keys, eight screws | The bench mat | wrench | A long picture frame, face down |
| Tongue and buttons | mallet | driven pin, push fit | Tongue, three pins, two rubber buttons | Its slot | mallet | One pale edge |
| Two quarter-turn latches | key and ring | spring ring | Two knobs, drag rings, arms, spring rings | The rail | hands | Turn a knob: an arm swings up behind |
| Back plate | bolts | bolt | Plate, ten screws; then turn it all over | The frame | wrench | An open tray |
| Fan, board and leads | push in | push fit, plug | Two leads, four posts, board, fan, four rubber buttons, two sockets | Posts and buttons | hands | The works, in the open |
| Feed bar and tile rails | hook and drop | hook, snap | Feed bar, five rails | Pockets in the frame | hands | A grid |
| Contact strips | press | press | Five copper strips | The rail | hands | Copper down every rail |
| Display tiles | snap | spring clip | Ten tiles, any tile in any place | The clips | hands | Ten dark squares |
| Sheet, seal and glass | lay in, then clip | squeezed seal, snap | Milky sheet, seal, glass, eight clips | The frame's step | hands | One smooth dark face |
| **First light** (test) | plug | plug | Cable, from the bench | The socket | hands | Fan spins; squares light one by one, then one picture |

**The next three go faster.** The player may lay out all the frames at once, or load the tile rails on the mat, strip and tiles on each, and hang them five at a time. They choose the order, and any panel goes in any of the four places.

## Into the window, after the ride

| Page | Control | What happens | Held by |
| --- | --- | --- | --- |
| Lower panel | set down | In through the front opening above the stick, out into the window, straight down: its tongue stands in the sill's groove. Plug its cable into the cockpit | The groove |
| Upper panel | tip up, turn | In the same way. Its tongue goes into the lower panel's top edge, leaning in; tip it up. Two quarter turns under the window's top edge hold both panels. The lower panel's own two knobs then stop the joint rattling. Push in the link plug | The tongue, then the knobs |

**Checked, with seat, both sticks and pedals in their full rooms: clear for both places** (`screens.py way`). A panel goes in upright between the seat and the wall, at least 20 mm above the stick's room. The upper one leans 12° at most. The two panels were also checked against each other, piece against piece, with all arms turned up.

## Main screen

| Page | Control | What differs |
| --- | --- | --- |
| Main screen's frame | bolts | Other rails, same corner keys |
| One latch | key and ring | One, at the bottom |
| Back plate with keyholes | bolts | Two keyholes; sunk screws |
| Fan, board and lead | push in | One lead, one socket, at the top |
| Two bars, three tile rails | hook and drop | A feed bar at each end of the rails |
| Contact strips | press | Three |
| Six tiles | snap | Six |
| Sheet, seal and glass | lay in, then clip | Other size; four clips |
| Onto the door | hang | Push over two studs, drop 20 mm, one quarter turn under the third stud, plug in |

It has no first-light page of its own; it lights when it is plugged in on the door.

## What stops a mistake

- A tile that isn't clicked home holds the milky sheet up, so the glass clips won't close.
- Top and bottom rails are one part, turned over: the slot takes the panel's own tongue below, and the next panel's tongue above.
- The upper panel has nothing to stand in until the lower one is in: "Set the lower panel in the window sill first."
- The knobs drag on a ring, so they stay where you leave them.

## Ready-made

| Part | Size | Why |
| --- | --- | --- |
| Display tile | 116 mm square | A sealed display |
| Driver board | 120 × 90 mm | Nobody solders a circuit board in a hangar |
| Fan | 80 mm | Sealed, with its own motor |
| Screen socket | 45 mm | A sealed connector |
| Link plug | 82 mm | A sealed connector |

## Needs

- **Hull:** the two blades, |X| 0.648..0.658, 40 mm wide, down to Z14.418, and the three cable sockets, as the README has them.
- **Workshop:** a soft mat 1.3 × 0.7 m on the bench, a bench plug for the test, a tray for 46 tiles, a rack for four finished panels.
- **Modelling:** tiles, sheet and glass that can light up separately; one picture running across both panels.

## Not proven

- The lower panel stands alone in its 20 mm groove until the upper one is in. It should lean a little and stay; that was not worked out.
- The left window takes the same panels turned round: latches, sockets and tongue lie the same from a panel's middle. Their way in was tried on the right only. The person carrying a panel was not checked, only the panel. By their parts a side panel weighs about 59 kg and the main screen 44, not the 8 guessed here before: just under what a person may lift, and set down over the stick.
- The main screen's cable is drawn 0.66 m long; how it hangs as the door swings was not checked.
- Heat, glare, and how 40 panel tiles feel to click.

**The cockpit cable** goes in last on the lower panel: past the open front corner of the stick's wall plate, then out to the wall socket.
