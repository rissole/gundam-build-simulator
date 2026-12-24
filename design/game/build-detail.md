# Build detail: from a single nut and bolt

**User, 2026-12-25:** "remember the whole point of this game is building a mecha from a single nut and bolt where possible. engines and jets should be subassemblies. [...] the pitch actuator is a good example. we need high
high detail in the build sequence." The same day, on the chest: "make sure the chest frame and cockpit are constructed though - too boring if those are one piece."

This outranks any older line that asks for few parts, few bolts or a short build.

## The standard: the pitch actuator

`game/workshop/assets/pitch-actuator-definitions.json`: **91 pieces, 34 part numbers, 13 pages** for one drive you can hold. Of it the user said "building the actuator feels good". Match what makes it good:

- **It is a real machine.** Motor, gearbox, coupling, bearing, lead screw, collars, travelling nut, output rod, guide key, end sensors, seals, housing, caps, eyes. Each piece has a job you can see, and you know how it works once it is built.
- **It is built from the inside out.** The works go together in the open; the housing closes over them near the end.
- **Every fastener is fitted by the player,** washer and bolt, in its own hole.
- **Each page is one idea** ("Lead screw", "Guide key") of 1 to 18 pieces, with a name a mechanic would use.
- **It ends as one thing** you carry away and mount.

## Rules

1. **Start from the smallest sensible piece.** Nothing large arrives finished. A frame is members and joints; a door has hinges, seals, a mechanism; an engine has a pump, chamber, injectors, lines, gimbal and bell.
2. **Every working thing is a sub-assembly of its own,** with its own pages: engines and jets, actuators, cylinders, pumps, latches, gearboxes, fans, sensors, seats, hands. Aim for the pitch actuator's depth: about 25 to 40 part numbers for a
   main one, 8 to 20 for a small one.
3. **Never bundle hardware to save steps.** No bolts "already in", no covers "already on", unless the player truly can't see or reach them. Then first move the step, turn the work or change the joint; bundling is the last resort, with its reason.
4. **Detail isn't repetition.** Vary the joints: thread, key, press, ring, pin, spline, quarter turn, clamp, seal, plug, bolt. The controls rule still holds: not the same control many times in a row. Repeated units, such as a second engine, are built
   in full once; say how the next one differs or goes faster, and let the player choose where it can't.
5. **Length is not a fault.** Give minutes as a fact, never as a limit. Break long work with a carry, a test, a first movement or a lift.
6. **Prefab only for what a real hangar buys sealed,** the size of a fist: a bearing, a sensor, a connector. List every one on the design page, with its reason, and say plainly there what is built and what isn't.
7. **Tell the player what they are making** through the shapes and the page title, not with more text.

## What it costs others

- **Modelling:** every piece is its own object with its own pickup point; joints are real (threads, keys, bores).
- **Integration:** finished sub-assemblies merge into one object once closed, so frame rate holds.
- **Workshop:** small parts live in drawers by kind; count them early.
