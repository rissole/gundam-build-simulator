# The leg's services from single pieces

The service block, service loop, both manifolds, the knee hoses, the thigh harness and the thigh pipes. Today each is one lump. The outside, the places and the connections are the accepted ones and don't change. Same method and kit as the [calf engine](../engine/README.md): pieces, fits and pages are in the scripts here, the lists in the CSVs beside them.

@TOTALS@

![Cut open](services-cutaway.jpg)

## What each one is

The hip sends four lines and a cable down the leg: oil out and back for the knee, fuel and oxidiser for the engines, power and data.

- **Service block.** The loop plugs into its port and pushes four valves open; unplugged, they snap shut and nothing drips. Behind them one slide, as thick as a wrist, shuts all four lines at a push. Then the lines turn down into four pipes. Three modules on a drilled backbone: dry-break, shut-off, outlet. Two steel key plates carry the modules' weight, and a leak runs out along them, where it can be seen: those are the two grooves in the accepted block.
- **Service loop.** The leg's umbilical: four hoses and a cable in a ribbed sleeve. One end twists into the block and stays; the other, under a cap, is what the hip couples to, so it has the same four valves.
- **Knee manifold.** Shares the oil to both cylinders. A relief valve opens if the knee takes too hard a knock, and a piston on a stack of steel cups softens it.
- **Feed manifold.** Shares fuel and oxidiser to both engines, each through a flame trap, a cup of fused bronze grains. The cable passes through its turret.
- **Knee hoses and thigh harness.** Hoses with real fittings; a cable with its branch, plugs and ties.

![Pulled apart](services-apart.jpg)

## The pages

![Every page](services-pages.jpg)

@PAGES@

**Hands.** The torque wrench comes once on the bench, for the block's eight long screws. **Tested by hand:** the shut-off slide clicks over and back while its eight holes open and close (block 2); @LOOPTEST@. The four valves in the block open for the first time at the leg, when the loop is twisted in.

**On the bench.** The slide and the dry-break valves are made up first, each module on its face. Then the backbone lies flat, held at its four corner holes, and the modules go down on it in turn, each over the cable. The kit sees every module standing from its own page on, so `set_down()` checks that real order. The pipes come last: finished, the block is 1.3 m long and is carried up as now.

## What stays ready-made, and why

@READY@

**Honestly one piece:** every module and manifold body is one casting or one milled block, with its ways inside; every pipe is one bent pipe.

**Bundled, because it can't be otherwise:** the thigh's oil pipes carry their lower nut. The pipe is flared at the bottom and has its hexagon collar brazed on at the top, so the nut can neither come off nor go on.

## The thigh pipes

LG-501-L and LG-503-L become four single bent pipes, LG-722 to LG-725 (501a, 501b, 503a, 503b), cut from the accepted meshes. The upper end goes 14 mm into the block's socket through its seal, which is hidden; the lower ends stay as they are, with a copper cone (LG-726) under each oil nut. They have no bench page: 2 to 3 m of pipe is taken from the shelf and fitted. The clamp blocks (LG-520), the crossovers, the shin harness and the engine hoses are not in this packet; @CARRY@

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

## Fewer walkway rides: yes, from four to two

Pages 22, 23, 36 and 37 are four rides because one big part goes up in a ride, and there are four: two manifolds and two knee brackets. Finished on the bench, a manifold needn't go up by itself:

- **The feed manifold goes on the cradle** before the cradle is lifted, its four bolts in the open on the cart.
- **The knee manifold goes on the beam** (LG-120) before that is lifted.
- That leaves one ride a side: bracket, and that side's cradle bolts. The two hose rides (36 without its manifold, 52) stay, since hoses need the cylinders.

`rides.py` moves both manifolds along those lifts: @RIDES@ It doesn't know the leg rig, its holders, the crane's hook or how beam and cradle lie on their carts. So this is a proposal for its own packet, after L6b is proved; until then the four rides stay.

## What shows that is new

- **Shut-off slide:** a flush round end on each side of the block's middle module, one of them 8 mm deep.
- **Port:** four valve seats and five contacts where the port had a blank floor; three slots inside its ring.
- **Port elbows (LG-757).** In the accepted LG-500 the lower hose port on each side is a ring floating in the bolt's notch, with 1 mm of air behind it. A small elbow now joins it to the body, clear of the bolt and its tool.
@NEWFLEX@

## What is checked

`block.py`, `manifolds.py`, `loop.py`, `hoses.py` and `harness.py` each end with ALL CLEAR:

- every piece in place and on its way in (more than 1.5 mm counts), nothing unsupported;
- every line open from port to pipe, with walls between all ways and round the bolts and screws; the open slide clears its eight holes and the shut one covers them; its seals never run over a hole;
- slide and valves through their travel;
- the outside against the accepted meshes, both ways, within 4 mm: the plain drawings leave the bevels out. The models are cut from the accepted meshes, so they can't drift.

**Not proven:** sight, reach and tool room in Godot; the carry; the loop's twist at the walkway; the thigh pipes (table only, no script); flow and forces. Weights are rough: block 37 kg, manifolds 27 and 25.

## For the others

- **Integration:** `build-steps.csv` and `leg-components-detailed.csv` keep their rows until the models are in. Each finished unit merges into the accepted mesh it replaces, so frame rate holds; drop what is shut in. Movement is needed only for the slide, the valves, the loop's ring, the bails and the test in the loop. The loop is built straight and the harness as a coil: one change of mesh when they leave the bench.
- **Workshop:** one workbench at a time, both stands for block and loop. All small parts are drawer parts.
- **Modelling:** three runs, [model-briefs](model-briefs/README.md).
