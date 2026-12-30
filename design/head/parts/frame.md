# Frame: the skeleton of the head

[frame.py](frame.py), [frame.csv](frame.csv). Pictures: [apart](frame-apart.jpg), [together](frame-together.jpg). 134 pieces, 9 pages, about 24 minutes of handling, about 795 kg. The hinge and catches are in `latch.py`, the top in `top.py`.

**How it works.** Like the roll cage of a car. A heavy **hub** slides over the neck's pilot; a drilled **baseplate** lies on the neck's flange. On it stand two gates of square tube. A **knee** leads each front post in through the collar's opening. A **brace** in each gate is drawn tight by a **turnbuckle**: right-hand thread below, left-hand above, so one turn pulls both ends. The **bridge rails** carry the eyes' drawer, the **shelf** ties both gates together.

## Pages

To fetch, the first piece named glows. Right and left are built side by side; the second one goes faster.

| Page | Where | Control | What goes on, and its joint | Held until then by | Place | Green pose | What you see |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 Hub and baseplate | Bench, upside down | Hoist, then bolts | Baseplate on the hub, seven sunk screws, then press the cable ring into the bore | Its weight | Hub's face | Slot over slot, ring flush | A ring stands on its plate |
| 2 Baseplate on the stand | Stand | Hoist and turn over | Hub, baseplate and ring as one thing, 455 kg; nothing is fixed | The hoist, then its weight | Pilot and yellow key | Level, slot over the key | The hub drops over the pilot |
| 3 Two front posts | Bench | Slide in, then clamp | Knees on the rests, posts on the knees, thread strip up inside, two sunk screws; rail seat, two screws; collar in two halves, two long screws | The tube; a hand; the collar's nib | Open end; two holes; the nib's hole | Strip's threads behind the holes; ledge inboard; ears to the rear | A bare tube gets a ledge and two ears |
| 4 Four feet | Bench | Mallet | Rear feet first, then rear posts, taper pins through all four tenons and locating pins into the feet | The tenon | Post's lower end, then the pin's hole | Foot square to the post, inboard | Each post stands by itself |
| 5 Upper rails | Bench | Hoist down, then bolts | Caps' tongues in the rail, two sunk screws an end; spigots down in both posts, two screws each | The tongues; the spigots | Rail's ends; posts' tops | Cap in line with the rail; rail over both posts | Two posts become a gate |
| 6 Bridge rails | Bench | Slide | Rail's tenon in the rear post, taper pin; two screws up through the seat; ochre gusset, four screws | Post and seat; a hand | Slot in the rear post | Tenon at the slot, edge outboard | The gate gets its middle bar |
| 7 Braces | Bench | Turn | Rods and lock nut in the turnbuckle; lower pin; swing the brace forward; upper pin; spring rings; nut | The lower pin | Ears on the foot, then on the collar | Eye between its ears | **You turn, and the upper eye walks up until the holes line up** |
| 8 Sides on the baseplate | Stand | Hoist, two locating pins | Each gate as one thing; eight screws a side | Locating pins and hoist | Two locating pin holes a side | Locating pins over their holes | It is the size of a head now |
| 9 Shelf | Stand | Lay in | Two beams, tongues in the rails' notches, one sunk screw each; two plates, four sunk screws each | The notches; the beams | Four notches | Beam level over both | Both gates stop swaying |

**Free order:** 3 may come before 1 and 2.

## What moves

`TURN`, `BODY`, `UPPER` (0 loose, 1 tight) and `HOME` (the baseplate going down over the pilot), `LOWER` (a side going down) at the top of the file. Four turns of the turnbuckle bring the upper eye 24 mm. `TILT`: the lower eye goes in from the rear with the brace leaning back 12 degrees, then the brace swings forward; more than that and it meets the upper rail.

## Ready-made

Nothing.

## What others need

- **Top:** `CAP_TAPS`: on each cap, Z16.860, two M12 threads 28 deep, 0.050 apart along Y, with a 10 mm locating hole 20 deep between them on the front right and rear left only.
- **Top's arms:** `top.TAPS` are cut in all four posts, 10 mm of wall each. Collar and gusset keep clear of the arms.
- **Latch:** `latch.TAPS` is read. The threads are cut in the front post and in the strip behind it: 38 mm of steel, |X| 0.711..0.779, Z15.823..16.380. Two sunk screw heads at Z15.892 and 16.368, |X| 0.745 must stay free of threads. Hinge and catch ask for different threads, so posts and strips are -R and -L parts.
- **Wiring and bridge:** all their holes are cut. Only the left rear post has the wiring's, so it is another part than the right one.
- **Shelf:** `BEAMS`, `SHELF_X` and `SHELF_FEET` near the top of the file; notches, pockets, plates and screws follow when they move. Run the check again after a move.
- **Left empty on purpose:** four plain holes for the neck's M24, the caps' holes, and whatever waits for a neighbour.

## Strength by hand

The head hangs from the roof: 2.8 t, taken twice for a jerk, 55 kN, and only two posts taking it, 27.5 kN each.

| Where | Can carry | Has to carry |
| --- | --- | --- |
| Two M12 in a cap, sheared once, 34 kN each | 67 kN | 27.5 |
| Taper pin 12, sheared twice | 45 kN | 27.5 |
| Two inner screws of a knee: the load stands 85 mm outside the foot's middle, screws 70 mm apart | 100 kN | 47 |

This is cautious: most of the head's weight hangs on the top and never reaches the feet.

## Clash in the brief

"Nothing below Z16.14 within 0.45 of the middle" can't hold together with a shelf whose top is at Z16.140: its two beams reach down to Z16.068. Over each neck screw 62 cm stay free for a hand and a socket; checked.

## Not proven

Stiffness, welds and wear. Overlaps up to 1.5 mm count as touching in the kit. Threads are plain cylinders. How a gate balances on the hoist is not worked out.

The right knee tenon takes the lowest mask screw at 15.808. The thread strip starts 3 mm above the tenon and backs the screw at 15.850. The two front arms per post locate on 14 mm round lips in 15 mm holes.
