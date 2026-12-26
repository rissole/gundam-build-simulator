# FH1: the floor hoist in the game

## Design
A counterbalanced stacker, pushed and pumped by hand. Script `floor_hoist.gd`, id `floor_hoist`; numbers, solids, home and
the part lying ready are one row, `floor_hoist()` in `author_workshop_blockout.py`. Front is -z; the hook hangs 1.55 m ahead.

| Control | By hand | What moves |
|---|---|---|
| Push bar | hold E, walk with W A S D | turns about its front wheels, casters trail; the bail closes. Let go, the wheels lock |
| Pump handle | hold E, mouse up and down | only the stroke away from you lifts, 0.12 m whole; stiffer with a load |
| Valve knob | hold E, turn with the mouse sideways | the further open, the faster it sinks; let go, it springs shut |
| Sling | E at the part under the hook | eyes and chains on, or off again |

**States:** empty; hooked and slack (part stands, hook moves); hanging (part swings under the hook and turns after the machine).
Pumping draws the chain tight, then the part comes up and swings in under the hook. Lowered onto flat ground it stands, the
chain goes slack, and only then it can be unhooked. A frame on the ground shows where it will stand: green if it can.

**Refused:** rolling with the part hooked and standing; hooking from too high, too low or beside the part; unhooking in the
air; setting down on an edge; anything in the way of machine, arm or part, up, down or along (it stops, never pushes).

**Beside other machines**
- Chest lift: its plate is floor while closed; over the open pit the hoist stops at the edge. A part set on the plate is an
  obstacle to the lift (by name) and does not ride yet.
- Trestles: any flat top that carries all four corners takes a part; nothing special is needed.
- Trolley, crane, mobile platform: solids to each other.
- Low shelves: the arm needs about 0.75 m over the part's top. Aisle 6's shelves don't give that, so a shelf part is not
  offered yet; one CH-222 lies on the floor by the hoist for now (`ready` in the row).

**Model:** a part on the hook is at `support:floor_hoist`, one set down at `floor`; where it stands is the hoist's own data.
