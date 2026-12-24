# The cockpit door

One idea: **turn the handle and the door lifts itself; pull it down and it snaps shut.** 199 pieces, 54 part numbers (39 of our own, 15 shared hardware), 30 pages, about 29 minutes.
Pieces and pages: [door.py](door.py), [door.csv](door.csv). Rules and room: [README](README.md).

![Pulled apart](door-apart.jpg)
![Together](door-together.jpg)

## How it works

- **Latch.** Either handle turns one shaft. A gear on the shaft pushes two racks apart, and each rack slides a bolt 40 mm through a rod. The bolts go sideways through the cockpit's two strikers. Springs push the bolts out, and their sloped noses let the door snap shut.
- **Gas springs.** They pull. The rod is out when the door is shut, and the gas draws it back in, so the door rises to level and stays. A spring that pushes would need an arm across the door seal; this kind stays outside it.
- **Seal.** One rubber loop on the cockpit's front face. The latch sits outside the seal, so only the handle shaft needs a seal of its own.

## The build

Every page's `tell` line is in door.py. "Held by" is what holds the piece until it is fixed.

| Page | Control | Joint | What goes on | Held by | Tool | What you see |
| --- | --- | --- | --- | --- | --- | --- |
| **Gas springs, on the bench (build both)** | | | | | | |
| Rod and piston | screw in | thread, nut, ring | Rod, piston, seal ring, nut | Soft vice jaws | wrench | A rod with a bronze piston |
| Tube and cap | slide | thread | Tube over the piston, cap with its eye | The piston | hands | It slides like a pump |
| Rod nut | wind on | thread, two rings | Nut with one ring inside, one outside | The rod | wrench | The rod drags on its seal |
| Fill with gas | plug | thread, hose | Gas valve, rod eye, then the gas hose | Threads | wrench | Hiss: the rod pulls itself in |
| **Frame, in the door stand** | | | | | | |
| Posts and keys | mallet | press | Left post, eight rail keys | Stand clamps | mallet | Four keys on each post |
| Four rails | slide | key | Two end rails, two cross rails | The keys | hands | A comb |
| Second post | push together | key | Right post | The keys | mallet | A frame |
| Cross pins | mallet | driven pin | Eight pins | A tap | mallet | It stops wobbling |
| Inner sheet | bolts | bolt | Sheet, ten screws | Stand hooks | wrench | Square and stiff |
| Shaft bush | screw in | thread, squeezed ring | Bush, two rings, ring nut | Your hand | wrench | One bronze hole |
| Door seal | press | groove | Seal loop | The groove | hands | A black line all round |
| **Latch, in the open** | | | | | | |
| Bolt guides | bolts | bolt | Four guides, eight screws | Your hand | wrench | Four square holes in line |
| Bolts and springs | slide | slide, driven pin | Two springs, push blocks, bolts, pins | The guides | mallet | Push a bolt in: it jumps back |
| Gear case | bolts | bolt | Case, four screws | Two dowels | wrench | A case round the hole |
| Shaft, key and gear | key and ring | key, spring ring | Shaft, key, gear, ring | The shaft's collar | hands | Shaft and gear turn as one |
| Two racks | drop in, mark to mark | gear teeth, bolt | Two racks, lid, four screws | Case walls | wrench | One goes left, one right |
| Latch rods | wind on | thread, lock nut | Two rods, four forks, four nuts | Threads | wrench | Forks line up with the eyes |
| Join the rods | pin | pin, split pin | Four pins, four split pins | Pin heads | hands | One machine |
| Inside handle | bolts | square, end screw | Handle, screw | The square | wrench | Handle up: bolts out |
| **Throw the bolts** (test) | turn | | | | hands | Both bolts draw in. Let go: they snap out. A short bolt? Wind its fork |
| Latch cover | bolts | bolt | Cover, six screws | Two pegs | wrench | Only shaft and bolt noses show |
| Outside handle | push on | square, end screw | The same handle again | The square | wrench | Both handles move together |
| **Closing up** | | | | | | |
| Hinge arms | bolts | press, bolt | Four arms, four bushes, eight screws | Your hand | mallet, wrench | One line of holes on top |
| Spring feet and screen studs | screw in | bolt, thread | Two feet, four screws, three studs | Your hand | wrench | Forks outside, studs inside |
| Outer skin | bolts | bolt | Skin, ten screws | The cover's edge | wrench | It looks like a door |
| Padding | snap | snap clip | Eight clips, four pads | The clips | hands | Soft, except where the screen goes |
| **On the cockpit** | | | | | | |
| Hinge plates | bolts | bolt, washer | Two plates, four M10 screws and washers | Your hand | wrench | Two plates over the opening |
| Hang the door | crane | pin, spring ring | Door (level), four thrust washers, two hinge pins, rings | The crane | hands | It hangs |
| Fit the gas springs | pin | pin, spring ring | Four pins, four rings | Pin heads | hands | Unhook: the door stays level |
| **Shut the door** (test) | swing | | | | hands | Clack. Turn the handle: it rises by itself |

**For the ride: shut.** Hang the door before the ride, try it, then ride in with it latched. It is 0.09 deep in front of the cockpit, so it clears everything the cockpit clears. Open it again for the screens.

## What stops a mistake

- One handle, one end rail, one cross rail, one rail key, one fork, one hinge arm: any of them fits any of its places.
- Racks and gear carry marks. A rack one tooth out leaves a bolt 10 mm short, which shows on the test page.
- The cover won't go on before the bolts have been thrown.
- The springs are pinned on with the door level, where they are at their shortest, so nothing has to be squeezed.
- You can't shut the door from the seat (direction page).

## Ready-made

**Gas valve** (20 mm): sealed, bought like a tyre valve. Everything else is built, gas springs included.

## Needs

- **Workshop:** a door stand that clamps the posts and leaves both faces free (both are worked on); a small gas bottle with a hose at the bench; the crane with two lifting eyes, which screw into the posts through the skin at |X| 0.48, Z13.62, and come out again. Drawers for about 20 kinds of small part. A soft-jawed vice.
- **Modelling:** real teeth on gear and racks (16 teeth, 10 mm apart). Moving groups: handles with shaft and gear; each rack with its rod and bolt; the door; each spring's tube and rod.
- **Hull:** a striker each side is an 8 mm plate, |X| 0.356..0.364, standing out to Y+1.03, Z12.92..12.96, with a 20 mm square hole at Y+1.015, Z12.94. **Not agreed yet:** [cage.py](cage.py) now draws a mushroom stud there (CH-512), which these bolts would run into. One of the two must change; the plate is the smaller change.

## Checked

`door.py`: each piece's way in, the finished door against the cockpit front, strikers and hatch tunnel, and the bolts drawn in 40 mm. `door.py swing`: the whole door with the main screen on it, from shut to level in 3-degree steps, with the springs following. All clear. Tightest: about 4 mm under the tunnel's roof.
The kit reports one failure: it doesn't accept `CH-620@out`, the second place of the same handle. That is the kit's number rule, not the door.

## Not proven

- Weight (guessed at 40 kg with the screen) and gas force (4.2 kN each). With those the springs beat the weight at every angle checked, by only a tenth when level. Shutting takes a pull of about 20 kg at the bottom edge.
- That the sloped bolt noses ride over the strikers: the shape allows it; the moment of snapping was not simulated.
- Seal squeeze, strength, and how the handle feels.
