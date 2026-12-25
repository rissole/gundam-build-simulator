# Run 11: sealed things of the seat, sticks, door, screens, intake and hatch

Read [README.md](README.md) first; with it this brief is complete. RUN is `chest_sealed_b`. Size: about 35 steps.

Seventeen more things that come ready-made. Run 5 made the first twenty-two and set the catalogue: **the same maker.** Look once at `models/chest/output/chest_sealed_a.jpg` and take its helpers from `models/chest/src/chest_sealed_a.py` (copy, don't import): case edge, parting line, blank label plate, connector mouths, motor cans.
**Where some go,** view once: `design/torso/chest/parts/screens-apart.jpg`.

## Parts

| CH- | Part | Copies | Finish | Size, mm | Triangles | Shape it as |
| --- | --- | --- | --- | --- | --- | --- |
| 665 | Display tile | 16 | Frame | 116 × 116 × 18 | 400 | One of 16 tiles that make the main screens: a thin `Frame` case. Front (−X): the whole face `BlueGlass`, flat, 0.4 below a rim 1.5 wide. Back (+X): the middle band, 44 wide from bottom to top, stays, for there the tile clicks on its rail (rail and contact strip are pieces of their own); in it six `Copper` contacts, 0.4 deep; on both sides of it the case steps down 6, with two cooling ribs left standing. The one part here seen every minute |
| 661 | Driver board | 2 | MotorGreen | 120 × 90 × 9 | 900 | Circuit board 2.5 thick on the +X side of the design's 9 mm, solder side smooth; on it, towards −X: chips in `Frame`, a heat sink with fins in `Steel`, a row of capacitors, plug strips in `Ivory`. Full height stays in the middle of its lower and upper edge, 10 wide, where a lead plugs in |
| 659 | Fan | 2 | Frame | 80 × 80 × 26 | 1700 | Square fan: frame with rounded corners and round duct, seven swept blades and a hub, behind them three struts in a pocket |
| 885-A | Opener motor | 1 | Frame | 124 × 90 × 90 | 1950 | Run 5's motor, thicker: finned can, turned `Steel` flange, a brake drum behind, terminal box |
| 863 | Vane motor | 1 | Steel | 69 × 52 × 40 | 1600 | Small gear motor: a `MotorGreen` can beside a `Steel` gear case with a parting line and screw lugs of radius 6 round its holes, a shaft with splines 0.5 deep |
| 771 | Angle sensor | 3 | MotorGreen | 62 × 38 × 24 | 1150 | Flat sensor with two screw ears and a tiny toothed wheel in `Bronze`, sixteen teeth 0.5 deep (two toothed sectors pass close by) |
| 776 | Button switch | 2 | MotorGreen | 16 × 16 × 14 | 420 | Microswitch: a stepped case, a `Red` button, three legs flush in a recess opposite the button |
| 638 | Gas valve | 2 | Ochre | 20 × 10 × 10 | 800 | Fill valve like a tyre's: a hexagon, a neck, a knurled cap |
| 673 | Screen socket | 3 | Bronze | 45 × 18 × 18 | 1850 | Round panel socket: a mouth 8 deep and at most 9.5 across with contacts, a hexagon nut's flats, a cable end |
| 676 | Link plug | 1 | Ochre | 82 × 40 × 10 | 420 | Bridge with a plug at each end that ties two screens: one flat side lies on the screen's rail, so all form is on the other: a grip waist 3.5 deep in the middle, through 7 of the 10 thickness, both ends 1.5 thinner as blades, in `Copper` |
| 749-A | Suit socket | 1 | Bronze | 50 × 40 × 28 | 1550 | Socket beside the seat for the pilot's suit: round mouth with a bayonet slot, a square foot |
| 906-B | Intake socket | 2 | Copper | 52 × 52 × 40 | 2100 | Panel socket: `Frame` ring with four grips, a mouth 8 deep and at most 14 across with contacts in `Copper` |
| 879-E | Plug | 1 | Ochre | 40 × 40 × 34 | 1750 | Its plug: eight grip flutes, a skirt, `Copper` pins on a circle of radius 5 at most, to match 906-B |
| 919-J | Hatch socket | 1 | Copper | 35 × 28 × 28 | 1600 | The same pair, smaller; its grips are notches, for it sits in a tunnel |
| 897 | Hatch plug | 1 | Ochre | 35 × 28 × 28 | 1950 | Plug for 919-J: the same grip flutes |
| 894-A | Shut switch | 1 | Frame | 51 × 30 × 28 | 900 | Limit switch: a case, a plunger with a `Steel` roller at most 4.4 across, flush in its tip |
| 894-B | Shut lamp | 1 | Frame | 34 × 26 × 24 | 2150 | Panel lamp: domed `Ivory` lens in a `Steel` ring, a barrel with a thread 0.4 deep and its nut |

## In this run

- **Pairs match:** 879-E goes into 906-B, 897 into 919-J: contacts and grips of the same kind. Mouths are hollow at least 8 deep where the design is solid there.
- **665 is a mosaic:** all 16 lie edge to edge, so its front is dead flat and the glass without any mark: `r.plain(665, 'a display', '-X')`. For the board `r.plain(661, 'the solder side', '+X')`.
- **Real form, not bands:** a thread is rings, a knurl is 24 even teeth, a flute ends in a clean step, a contact stands in its mouth, at most 10 mm past the design. Build turned parts from one profile: far cheaper than many cuts. Contact pins may have 8 sides.
- **Two or three finishes a part,** as named. Everything dark is `K.Frame`, small electric things `K.MotorGreen`, what a hand works `K.Ochre`.
- **Relieve** 749-A, 673, 676, 776, 906-B, 919-J, 879-E and 897: their sides lie in a panel or in each other. Not on a face that shows.
- **One closed solid each,** and every side counts: a back needs its lid line, screws' bosses, cable gland or feet as in run 5.
- **Order:** 665, 661, 659; 885-A, 863; the two socket pairs; the rest.

## Done

The script ends with

`r.finish(budgets={'CH-665': 400, 'CH-659': 1700, 'CH-885-A': 1950, 'CH-863': 1600, 'CH-771': 1150, 'CH-638': 800, 'CH-673': 1850, 'CH-749-A': 1550, 'CH-906-B': 2100, 'CH-879-E': 1750, 'CH-919-J': 1600, 'CH-897': 1950, 'CH-894-A': 900, 'CH-894-B': 2150})`

and prints PASS for all 17, in at most 2 rounds after the first full sheet. Report as the shared page says.

**Coordinator,** from the root of the worktree `swarm/M3`, one Blender at a time:
- Before launch: `python3 models/chest/src/run.py chest_sealed_b start`
- Each round: read `models/chest/src/chest_sealed_b.py`, then `python3 models/chest/src/run.py chest_sealed_b` (1 to 3 minutes). Send back what it prints and `models/chest/output/chest_sealed_b.jpg`. A script that breaks before the first `ok` or `NO` line isn't a round.
- To see parts large, after a run: `python3 models/chest/src/run.py chest_sealed_b look 661 863` draws `models/chest/work/chest_sealed_b/look.jpg`.
