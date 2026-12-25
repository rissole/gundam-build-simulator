# The leg's services from single pieces

The service block, service loop, both manifolds, the knee hoses, the thigh harness and the thigh pipes. Today each is one lump. The outside, the places and the connections are the accepted ones and don't change. Same method and kit as the [calf engine](../engine/README.md): pieces, fits and pages are in the scripts here, the lists in the CSVs beside them.

**334 pieces, 120 part numbers, 38 pages** for one leg, about half an hour by the kit's count.

| Unit | Pieces | Part numbers | Pages | Scripts |
| --- | --- | --- | --- | --- |
| Service block, LG-250-L | 92 | 33 | 10 | [block.py](block.py), [block.csv](block.csv) |
| Service loop, LG-255, and its two clips, LG-256 | 54 and 4 | 23 | 7 and 2 | [loop.py](loop.py), [loop.csv](loop.csv) |
| Knee manifold, LG-500 | 31 | 13 | 4 | [manifolds.py](manifolds.py), [manifolds.csv](manifolds.csv) |
| Feed manifold, LG-505 | 23 | 13 | 3 | the same |
| Four knee hoses, LG-502-A and -B | 76, 19 each | 18 | 6 | [hoses.py](hoses.py), [hoses.csv](hoses.csv) (one hose) |
| Thigh harness, LG-510 | 48 | 21 | 6 | [harness.py](harness.py), [harness.csv](harness.csv) |
| Thigh pipes, LG-501-L and -503-L | 6 | 5 | none | in the table below |

![Cut open](services-cutaway.jpg)

## What each one is

The hip sends four lines and a cable down the leg: oil out and back for the knee, fuel and oxidiser for the engines, power and data.

- **Service block.** The loop plugs into its port and pushes four valves open; unplugged, they snap shut and nothing drips. Behind them one slide, as thick as a thumb, shuts all four lines at a push. Then the lines turn down into four pipes. Three modules on a drilled backbone: dry-break, shut-off, outlet. Two steel key plates carry the modules' weight, and a leak runs out along them, where it can be seen: those are the two grooves in the accepted block.
- **Service loop.** The leg's umbilical: four hoses and a cable in a ribbed sleeve. One end twists into the block and stays; the other, under a cap, is what the hip couples to, so it has the same four valves.
- **Knee manifold.** Shares the oil to both cylinders. A relief valve opens if the knee takes too hard a knock, and a piston on a stack of steel cups softens it.
- **Feed manifold.** Shares fuel and oxidiser to both engines, each through a flame trap, a cup of fused bronze grains. The cable passes through its turret.
- **Knee hoses and thigh harness.** Hoses with real fittings; a cable with its branch, plugs and ties.

![Pulled apart](services-apart.jpg)

## The pages

![Every page](services-pages.jpg)

| Unit | Pages: what the hands do |
| --- | --- |
| Block | 1 Shut-off slide: push it through. 2 **Click over**: push from either end. 3 Dry-break valves: drop in, thread by hand. 4 Port: push from behind, snap. 5 Backbone: hex key. 6 Backbone seals: lay in. 7 Three modules: set down in turn. 8 Long screws: torque wrench. 9 Pipes: push in, spin the nut. 10 Sockets: slide on, twist, hex key |
| Loop | 1 Free end: drop in, screw flush, four valves in one sweep. 2 **Thumb test**: press. 3 Plug: nut driver. 4 Coupling ring: slide on, snap. 5 Hoses: push and twist. 6 Sleeve: slide over. 7 Close the loop: push home, wind the cap |
| Clips, at the leg | 1 Clip liners: press in. 2 Bails: snap over |
| Knee manifold | 1 Port seats: thread in, spanner. 2 Relief valve: drop in, spin the cap down. 3 Shock damper: stack, squeeze down. 4 Port elbows: wind in until it faces out |
| Feed manifold | 1 Flame traps: drop in, spanner. 2 Turret: lay in, push on from outside. 3 Turret screws: turn it over, two long screws |
| Knee hoses | 1 Ball lock: drop in, then snap. 2 **Collar test**: pull back, let go. 3 Hose: push and twist. 4 Bend guard: push a wire staple. 5 Union nut: tap in. 6 The other three: one sweep, or from the store |
| Thigh harness | 1 Cable core: lay in a coil, pull over. 2 End plugs: push till it clicks. 3 Branch box: close two halves. 4 Sensor plugs: thread on, screw up. 5 Ties: one sweep. 6 **Lamp test**: clip a lamp on each end |

**Hands.** The torque wrench comes once on the bench, for the block's eight long screws. **Tested by hand:** the shut-off slide clicks over and back while its eight holes open and close (block 2); the loop's free-end valves spring back under the thumb; the hose's collar lets go and grips; a lamp at each end of the harness lights. The four valves in the block open for the first time at the leg, when the loop is twisted in.

**On the bench.** The slide and the dry-break valves are made up first, each module on its face. Then the backbone lies flat, held at its four corner holes, and the modules go down on it in turn, each over the cable. The kit sees every module standing from its own page on, so `set_down()` checks that real order. The pipes come last: finished, the block is 1.3 m long and is carried up as now.

## What stays ready-made, and why

Sealed or soft, as a hangar buys them: the contact sets (18 to 43 mm; the port's comes on its cable), the steel balls (8 and 3 mm), and the soft cables: port lead, turret cable, service cable, trunk cable, two sensor leads. **Everything else is built.**

**Honestly one piece:** every module and manifold body is one casting or one milled block, with its ways inside; every pipe is one bent pipe.

**Bundled, because it can't be otherwise:** the thigh's oil pipes carry their lower nut. The pipe is flared at the bottom and has its hexagon collar brazed on at the top, so the nut can neither come off nor go on.

## The thigh pipes

LG-501-L and LG-503-L become four single bent pipes, LG-722 to LG-725 (501a, 501b, 503a, 503b), cut from the accepted meshes. The upper end goes 14 mm into the block's socket through its seal, which is hidden; the lower ends stay as they are, with a copper cone (LG-726) under each oil nut. They have no bench page: 2 to 3 m of pipe is taken from the shelf and fitted. The clamp blocks (LG-520), the crossovers, the shin harness and the engine hoses are not in this packet; their hoses take the same nipple, ferrule, nut and bands (listed at the top of `hoses.py`)

## Into the leg

Page numbers are those of `swarm/L6b`. Its 13 hand-made ends and page order stay.

| Page now | What changes |
| --- | --- |
| 19 Service block | The finished block comes from the bench. Bolts as now |
| 20 Service loop | Each clip gets its liner. The loop comes in 45 mm in front of its place (25 today, but its probes are longer), down, and back; checked against the block's pipes. **New: twist its ring a sixth of a turn,** a 14th hand-made end, which opens the four valves. Then snap both bails over it. Today nothing holds it in its open clips when the leg is turned over |
| 22 Cradle and knee manifold, inner side | The manifold comes from the bench |
| 36 Feed manifold and outer hoses | Both from the bench |
| 50 Thigh pipes | Four pipes instead of two pairs, same place, same nuts |
| 51 Thigh harness, 52 Inner hoses | From the bench |
| 54 Hose ends and sensor leads | Nothing |

**When.** Block and loop before page 19, knee manifold before 22, feed manifold and hoses before 36, harness before 51: every bench job is followed by its carry, so bench and leg take turns.

## Fewer walkway rides: yes, one fewer, and four become lighter

Pages 22, 23, 36 and 37 are four rides because one big part goes up in a ride, and there are four: two manifolds and two knee brackets. Finished on the bench, a manifold needn't go up by itself:

- **The feed manifold goes on the cradle** before the cradle is lifted, its four bolts in the open on the cart.
- **The knee manifold goes on the beam** (LG-120) before that is lifted.
- Then page 22 carries the inner bracket and bolts the cradle's inner side, page 23 does the same outside, and page 37 goes. Pages 36 and 52 stay as hose rides, since hoses need the cylinders. **Five rides become four,** each with one job; of the four in question, 22, 23, 36 and 37, three are left.
- Inner bracket before the first cylinder is a change of order. Its step waits only for the cradle (K02), but nobody has checked it against that cylinder's way in.

`rides.py` moves both manifolds along those lifts: **both are clear** of the shin, fork, knee brackets, hip lugs and stays, 31 pieces in all. The turned pieces it can't read, but the reviewer tested those as well, every 15 mm: clear. It leaves out bolts and washers, and doesn't know the leg rig, its holders, the crane's hook or how beam and cradle lie on their carts. So this is a proposal for its own packet, after L6b is proved; until then the four rides stay.

## What shows that is new

- **Shut-off slide:** a flush round end on each side of the block's middle module, one of them 8 mm deep.
- **Port:** four valve seats and five contacts where the port had a blank floor; three slots inside its ring.
- **Port elbows (LG-757).** In the accepted LG-500 the lower hose port on each side is a ring floating in the bolt's notch, with 1 mm of air behind it. A small elbow now joins it to the body, clear of the bolt and its tool; the notch is rounded out by 4 mm above it, so the elbow can be wound in.
- **Backbone:** eight flush plugs, four in its top edge and four in its bottom edge, where the lines were drilled.
- **Loop:** a hairline round the plug at the coupling ring; two steel bands in the sleeve's valleys. **Clips:** two 2.6 mm holes in each LG-256, a liner's lips and the bail, which lies in a valley of the sleeve.
- **Hoses:** a slot and a wire staple on the long coupler, a groove behind its collar, a copper ring. At the manifold the first 13 mm stand square, up to 5 mm off the accepted line, which leaves the port at an angle.
- **Harness:** a slim branch box (r 11.5, 120 long) in place of one band, and one more band near the top.

## One accepted part has to change

**LG-363, the knee cylinder's valve port plug, is blank:** the hose end is pushed onto a plain face, with no way for the oil and nothing to hold it. It needs a short bored stub with a ball groove, hidden inside the hose's coupler (size in the [model briefs](model-briefs/README.md)). Until then hose and cylinder look as they do today.

## What is checked

`block.py`, `manifolds.py`, `loop.py`, `hoses.py`, `harness.py` and `joins.py` each end with ALL CLEAR:

- every piece in place and on its way in (more than 1.5 mm counts), nothing unsupported;
- every line open from port to pipe, with walls between all ways and round the bolts and screws; the open slide clears its eight holes and the shut one covers them; its seals never run over a hole;
- slide, valves, relief cone and damper through their travel, and the elbows wound in;
- `joins.py`: the loop's plug goes straight into the block's port, its lugs pass, turn a sixth and hold, and its probes push the four valves; the harness's plug does the same in the block's socket with a quarter turn;
- the outside against the accepted meshes, both ways, within 4 mm: the plain drawings leave the bevels out. This check sees what stands out or is missing, not a new hole; those are the ones listed above. The models are cut from the accepted meshes, so they can't drift.

**Not proven:** sight, reach and tool room in Godot; the carry; the loop's twist at the walkway; the thigh pipes (table only, no script); how hoses, sleeve and braid stretch; the finished loop against the accepted mesh (checked by its profile); the hose on the changed LG-363 (against a drawn stub); flow and forces. Weights are rough: block 37 kg, manifolds 27 and 25.

## For the others

- **Integration:** `build-steps.csv` and `leg-components-detailed.csv` keep their rows until the models are in. Each finished unit merges into the accepted mesh it replaces, so frame rate holds; drop what is shut in. Movement is needed only for the slide, the valves, the loop's ring, the bails and the test in the loop. The loop is built straight and the harness as a coil: one change of mesh when they leave the bench.
- **Workshop:** one workbench at a time, both stands for block and loop. All small parts are drawer parts.
- **Modelling:** three runs, [model-briefs](model-briefs/README.md).
