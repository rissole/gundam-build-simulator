# The chest intakes

One idea: **the chest breathes, and you build the lung.** Vanes open, a filter catches the dust, a fan you wound yourself pulls the air in. One takes 150 pieces, 59 part numbers (47 of our own, 2 borrowed from the wheels and sticks, 10 shared hardware), 28 pages, about 20 minutes. Thirteen of the numbers come right and left, so both intakes together take 72.
Pieces and pages: [intake.py](intake.py), [intake.csv](intake.csv). Rules and room: [README](README.md).

![Pulled apart](intake-apart.jpg)
![Together](intake-together.jpg)

## How it works

- **Vanes.** Three dark bars stand on pins. Each has a short arm; one yellow bar joins the arms to a small motor, so all move as one, through 70 degrees. They rest half open: that is the approved look.
- **Filter.** Mesh stops stones, folded paper stops dust. Both sit in a drawer that slides out of the top.
- **Fan.** Six copper coils pull a drum of magnets round. The drum turns the shaft, the shaft turns the hub, seven blades push the air. It hangs on rubber so the chest doesn't hum.
- **Catches.** Four sprung noses snap out behind the chest's skin. A hard tug on the strap brings the intake out again.

## The build

Every page's `tell` line is in intake.py. The whole thing grows upwards from the ochre frame lying face down, so most pieces lie where you put them. Frame, fan plate, motor and magnet drum can each be started first.

| Page | Control | Joint | What goes on | Held by | What you see |
| --- | --- | --- | --- | --- | --- |
| **Frame and vanes** | | | | | |
| The ochre frame | lay out | mitre | Four rails, each a different length | Felt | A slanted frame, face down |
| Corner keys | bolts, small wrench | bone-shaped key | Four keys, eight screws | Their pockets | It locks: pick it up |
| Pull strap | screw in | screw | Strap | Your thumb | A dark loop at the bottom edge |
| Three round feet | mallet, two screws | press, bolt | Lower rail, three bushes | The frame's lip | Three bronze holes |
| Three vanes | stand up | flat on a pin | An arm, then its vane, three times | The feet | Each turns with a finger |
| The other ends | push on | pin, bolt | Three bushes, upper rail | The vanes' pins | It looks like the intake already |
| **Box** | | | | | |
| A box round them | slide | groove | Four walls | A groove | The mouth gets a throat |
| Vane motor | bolts, long wrench | bolt | Bracket, motor, four screws | Your hand | A small motor in the corner |
| One bar for all | pin | pin, split pin | The same arm again, link bar, four pins | Pin heads | Four arms on one bar |
| **Work the vanes** (test) | push and pull | | | | All open and shut together |
| Fan plate and filter runs | bolts, small wrench | bolt | Plate, two runs, four screws | Your hand | A round hole and two tracks |
| Spring catches | wind in | spring, thread | Nose, spring, cap, four times | Their holes | Press a nose: it jumps back |
| Duct ring | bolts, all round | bolt | Ring, six screws | Its weight | A short round tunnel |
| Rubber mounts | squeeze in | snap | Four rubbers | Their waists | Four black dots |
| Pull it together | nuts, torque wrench | rod and nut | Two long rods, two short, washers, nuts | Threads in the frame | The box goes stiff |
| **Fan motor** | | | | | |
| Six coils | push on | tight fit | Iron core, six coils | The teeth | A copper flower |
| Motor case | mallet | press | Case, bearing | The core | Copper disappears |
| Magnet drum | key and ring | key, spring ring | Shaft, key, drum, ring | The shaft's collar | A red drum |
| Shut the motor | bolts, small wrench | bolt | Drum and shaft in, bearing, cap, four screws | The front bearing | Magnets tug at your hand |
| Hub | key and slide | key | Ring, key, hub | The ring | It drags: magnets |
| Seven blades | drop in, one by one | wide foot in a slot | Seven blades | Their slots | A fan grows |
| Nose plate | one big screw | bolt | Plate, M8 screw | The screw | One plate holds all seven |
| Hang the fan | bolts, small wrench | bolt in rubber | Four arms, eight screws | The rubbers | It floats |
| **Spin it** (test) | spin | | | | It runs on, tick by tick |
| **Closing up** | | | | | |
| Fan guard | quarter turn | hooks | Guard | The arms | Safe to touch |
| Pipe and plug | plug | thread, quarter turn | Cable pipe, wires, plug | The plate's thread | Two wires in, one plug out |
| Filter drawer | slide | slide, spring wire | Mesh, filter, wire, drawer | The runs | Drops in from the top |
| Seal | press | groove | Seal | Its groove | Done |

**Then on the chest:** tighten the two bolts through the open mouth. An intake weighs about 150 kg: the crane stands it on the forks of an empty rolling stand of the front ([how](README.md#how-the-heavy-parts-come)); roll it to the chest and push it off the forks into its hole. The plug finds its socket and the four noses click.

**The second intake.** It is the mirror image, and goes faster. **Thirteen pieces come right and left** (`-R`, `-L`), each with its own place on the shelf: the four frame rails, the four walls, both vane rails, the vane motor's bracket, the link bar and the filter drawer.
Everything else is the same part in both:

- **Turned over:** the fan plate (the same groove in both faces, every hole right through), the seal, mesh, filter and spring wire.
- **Both fans turn the same way round,** so motor, hub, blades and guard are the same, and both guards close with the same quarter turn. The wires leave the motor cap at its lowest point.
- Vanes, strap, arms, catches, keys and all hardware fit either side; the wires are soft.

 The player may do the motor or the frame first.

## What stops a mistake

- The four rails, and the four walls, are each a different length; only one order closes.
- The two long tie rods go on the inner side, the two short ones on the outer; a short one in a long place doesn't reach its thread.
- A vane's ends slope, so upside down the arm won't line up with the bar.
- Core before case, drum before cap, hub before nose plate: each is a page's wait.
- The rods wait for the catches and the vanes' test, while you can still reach in.
- Outside the chest nothing locks the drawer; inside, the edge of the hole does.

## Ready-made

**Two bearings** (42 mm, the wheels' CH-402), **vane motor** (65 mm), **plug** (40 mm across): sealed things you buy. The fan's motor is built.

## Needs

**From the chest front (each side, robot's right given):**

- A hole with the `INTAKE` outline through a skin **12 mm thick** at its edge, square behind, with 10 mm clear behind the edge all round.
- Skin flat for 0.12 round the hole, on the approved slant; nothing standing on it.
- Free room behind the hole back to Y+1.35, straight along Y.
- A socket on the back wall at (1.514, 13.673), Ø52 at most, its face at Y+1.349, floating a few millimetres. Clear of both bolts and of the line you see them along.

The coils press onto the iron teeth. The strap foot is screwed down, with no intended squeeze against the bottom rail. Load the mesh, paper and wire from behind the loose drawer on either side, then slide all four pieces down the runs together.

**Workshop:** a felt mat; drawers for about 20 kinds of small part. No fixture.
**Modelling:** the frame's inner lip is part of the ochre rails but painted dark. Moving groups: three vanes with arms and link; the fan with hub, shaft and drum; catch noses.

## Checked

`intake.py`: each way in, the finished intake sliding in from 0.75 in front, the vanes and link through 70 degrees, the fan turning. The outside is the approved outline, 50 mm proud.

- More part numbers than the 18 to 28 asked for. The fan motor (9 numbers) and the vane drive (6) are the extra. If it must be shorter, take the filter runs and the guard out first.

- **The link bar has a plane of its own:** it lies flat half a millimetre above the vane arms and a millimetre below the motor's, and climbs only between them. The motor stands 10 mm further from the wall than the first vane, so arm, bar and pin clear it when the vanes are wide open.

## Not proven

- The push off the forks, perhaps 30 to 45 kg; pulling an intake out again needs the stand in front of it.
- The noses' spring force: firm enough to hold, light enough to pull. The snap itself is allowed for, not simulated.
- Vanes shut leave gaps of 5 to 25 mm at their ends: a shutter, not a seal.
- Air flow, magnet pull, how the plug lines up, strength.
- **A little play:** the intake can move out 6 to 9 mm before its four noses catch; the rubber seal has to take that up.
