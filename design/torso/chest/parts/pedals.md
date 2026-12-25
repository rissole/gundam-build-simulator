# Pedals

Two foot pedals on one plate. Each has its own spring and air damper under your heels.
**69 pieces for the pair, 28 part numbers (18 its own, the sticks' angle sensor, 9 shared hardware), 19 pages, about 10 minutes** by the kit's count. Pieces and checks: [pedals.py](pedals.py); list: [pedals.csv](pedals.csv).

![Pulled apart](pedals-apart.jpg)

![Together](pedals-together.jpg)

## How it works

- Both pedals swing on one shaft, each on its own bronze bushes, so one can move without the other.
- Below the shaft each pedal has a short arm. It pushes a rod into a cylinder and squeezes the ochre spring round it.
- **Damper:** the piston pushes air out past a yellow screw. Screwed in: slow. Screwed out: quick. No oil.
- **Fork and nut** join damper and pedal and set the pedal's angle.
- Two rubber heads under each pedal are its stops, up and down.

## The build

| # | Page | Control | Goes on | Held, then fixed by | You see |
| --- | --- | --- | --- | --- | --- |
| 1 | Pistons | Screw together, by hand | 2 rods, 2 pistons, 2 seal rings | Thread; ring in its groove | A brass disc on a rod |
| 2 | Glands | Slide on | 2 seal rings, 2 glands | The seal grips the rod | It drags a little |
| 3 | Cylinders | Push in, screw in | 2 cylinders, 2 air screws | The gland's thread | A sigh of air |
| 4 | **First puff** | Push | – | – | Hiss. Turn the screw in: slower |
| 5 | Springs and forks | Squeeze, wind on | 2 springs, 2 nuts, 2 forks | The fork's thread, then the nut | It comes back by itself |
| 6 | Buffers | Screw in, by hand | Floor plate, 4 buffers | Thread | Two pairs of rubber heads |
| 7 | Brackets | Torque wrench | Centre, 2 side brackets, 6 screws | Stand by themselves | Holes in one line |
| 8 | Pedals | Mallet | 2 pedals, 4 bushes, pressed in before a pedal goes between its brackets | Tight in the hub | Bronze rings |
| 9 | Pedal sectors | Press on | 2 | Two flats on the hub | **The end you choose makes a left or right pedal** |
| 10 | Cross shaft | Push through | Shaft, 2 spring rings | The brackets, then the rings | Both pedals flop about |
| 11 | Dampers in | Mallet | 4 pins | Tight in fork and ears | Each pedal springs up |
| 12 | **First stomp** | Push | – | – | Down to the rubber, slowly back |
| 13 | Sensors | Torque wrench | 2 sensors, 4 screws | Your hand, then a screw | Small gears run |
| 14 | Pedal lead | Plug | 1 | Plugs that click | A copper Y |
| 15 | Treads | Press on | 2 | Four rubber studs each | Pop, pop, pop, pop |
| 16 | Into the cockpit | Carry | – | Stands on the floor | Four holes over four threads |
| 17 | Floor screws | Torque wrench | 4 washers, 4 screws | Thread in the floor | – |
| 18 | Plug in | Plug | – | The lead's plug | One click |
| 19 | Heel plate | Lower on, torque wrench | Plate, 2 screws | Stands on the floor plate | The works are gone |

1 to 15 are on the workbench. **The player chooses** where to start: dampers, floor plate or pedals. The two dampers are the same, and so are the two pedals.

## Into the cockpit

- Checked with **seat and sticks already in**: the pedals still go in through the front opening, in front of the seat. Before them works too.
- The heel plate goes on last, in the cockpit. It covers two of the four floor screws and the plug.

## What stops a mistake

| If | Told |
| --- | --- |
| A page is missing | Its own line, such as "Press a pedal sector on each pedal first." |
| Both sectors are on the same end | "Press one pedal sector on the other end first." |
| The heel plate comes too early | "Plug the pedal lead into the floor first." |

## Ready-made

The **angle sensor** (62 mm, sealed), the same part as in the sticks. The lead comes with its plugs on. Everything else is built.

## Others need to know

- **Hull:** the pedal lead plugs into the floor socket at (0, +0.53, 12.70), CH-478 in [floor.py](floor.py).
- **Workshop:** one tray. No fixture, no new tool.
- **Modelling:** turning are pedal, bushes, sector and tread (12 degrees). Sliding are piston, seal, rod, nut, fork and front pin (10 mm). The spring shortens.

## Checked

- Pushed in 2 degree steps: nothing touches, nothing leaves the room. The pedal's top moves 52 mm.
- A boot 110 mm wide with its heel at the given place stands free on both sides; only treads are near it.
- A straight wrench reaches all four floor screws.

## Not proven

- Spring and air: how heavy a pedal feels.
- The heel plate is thin and wide between its walls; it may need ribs below.
- The rod's tiny change of angle (0.2 mm) is taken up by the seals.
