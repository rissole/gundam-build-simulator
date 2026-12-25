# Shoulder's turning joint

**One joint: 114 pieces, 16 pages, about 18 minutes** by the kit's count. There are two, and the left is the mirror image of the right. Two pieces come right and left: the long plate (CH-802-R, -L) and the turning plate (CH-827-R, -L).
Pieces and checks: [turn.py](turn.py) (add `more` for the whole swing, the stops, the gears and the balls' way in); list: [turn.csv](turn.csv).

![Pulled apart](turn-apart.jpg)

![Together, before the shoulder's box goes round it](turn-together.jpg)

## How it works

- **Two halves.** The tongue, web, inner race, drum and toothed ring stay with the chest. The turning plate and everything bolted to it go round with the arm: the hub motor, the carrier and the whole [shoulder socket](sockets.md).
- **The ball ring** between them carries the shoulder: 24 balls Ø32 in a bronze cage. They go in one by one through a hole that a plug then closes.
- **The gears:** the [hub motor](hubmotor.md)'s little gear drives three planets, and they walk round inside the toothed ring.
- **The stops:** two yellow blocks stand still, one goes round between them. The arm swings from hanging to 130° forward and up, with a rubber face at each end.
- **The lock pin** goes through both halves and holds the joint still until the arm is on.

## The build

All on the **socket stand**: page 1 clamps the web's tail in its fork, and from page 14 on the stand's own four M24 hold the tongue head from behind, as the chest will. A **hand wheel** turns the work over, three turns for half a turn: it weighs 123 kg at page 3 and 565 at the end. The [hub motor](hubmotor.md)'s last page, 11, comes between pages 15 and 16.

**The fork** has two arms, one along each long edge of the web's tail, with two clamps each. They may grip from Y−0.73 to Y−0.43, up to 80 mm in from the edge: the tongue's head comes to Y−0.74 with the stand's M24 behind it, and the turning plate sweeps as far as Y−0.415. On the chest side a jaw is at most 0.10 thick, because page 14 lays the long plate 0.12 above the web while the clamps still hold. Then both arms fold away past the edges. `turn.py more` tries the four jaws.

| # | Page | Up | Control | Goes on, and its joint | Held until then by | You see |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Web on the stand | arm side | Clamp | Web, slid across from the parts trolley | The stand's fork, four clamps on its tail | A round plate with a tail |
| 2 | Inner race | | Wrench | Inner race, 8 M12 | It lies on the web | A bright ring with a groove |
| 3 | Toothed ring | chest side | Wheel, then mallet | Ring of teeth, 3 pins | Its step | Three turns of the wheel, and three pins sing as they go home |
| 4 | Drum | | Wrench | Hoop, 12 M12 from two sides | The web | A thick hoop round the teeth, one slot toward the tail |
| 5 | Outer race | arm side | Wheel, then lower over | Seal, cage, outer race | It lies on the web round the inner race | The bright ring comes up again. It is loose and rattles |
| 6 | **Twenty-four balls** | | Drop in and turn | 24 balls | The cage's windows | With each ball it rattles less, and after the last it glides |
| 7 | Filler plug | | Mallet | Plug, pin | Its hole | Pull at the outer ring: it can't come off any more |
| 8 | Grease | | Pump | Seal, nipple | Thread | The hiss stops and the ring floats |
| 9 | Turning plate | | Wrench | Plate, 8 M12 | The outer race | Push a corner and it goes round and round |
| 10 | Stops | | Screw, then swing | 3 blocks, 2 rubber faces, 6 M12 | First screw | A soft bump at either end |
| 11 | Planet carrier | chest side | Wheel, then wrench | Thick wheel, 6 M16 | Its step | The teeth come up; it goes down between them |
| 12 | Planet pins | | Mallet | 3 pins, 3 bronze washers | Tight fit | Three posts stand up |
| 13 | **Three planets** | | Slide on, then turn | 3 wheels, 3 bushes, 3 washers, 3 spring rings | The pins | Turn the plate below: three wheels walk round inside the big one |
| 14 | Tongue | | Mallet | Head, long plate by the floor hoist, 3 pins | The head's step | The stand takes the head from behind; the clamps let go and the fork folds away |
| 15 | Shut | | Wrench | 5 M12, heads sunk | Thread | In the round window three wheels wait for a fourth |
| 16 | **The brake holds** | arm side, since the motor | Press and hold | Lock pin | A spring ball in its nose | Push: nothing moves. Press the motor's yellow release: it turns, slow and heavy. A pin through both ears: now it stands still whoever pushes |

Then the [socket's](sockets.md) box goes round the motor, on the same stand.

## What stops a mistake

- The balls only go in where the hole meets a window of the cage, one at a time.
- Each stop block fits the holes of its own place only.
- The box waits for page 16, so a joint that isn't locked gets no socket.

## What others need

- **Arm:** the lock pin comes out once the arm is on; nothing turns before that.
- **Workshop:** the **socket stand** ([equipment list](README.md#equipment-without-a-model)), the floor hoist, the grease pump, bench power for the brake.
- **Modelling:** what goes round with the arm: turning plate, outer race, carrier, planets, the third stop block, hub motor, the whole socket. The long plate is a new shape, with a round window over the gears.

## Not proven

- Strength, wear and the friction of the ball ring.
- By hand estimate only: the fork's four clamps, 3 to 6 kN each, and about 55 MPa in the web when it alone carries the joint.
- Weights with the arm on, above all on the five screws and three pins of the tongue.
