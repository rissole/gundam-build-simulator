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

## State (26 December, stopped at the context limit)
Built: slices A and B, and of C saving, stops, prompts and the green or amber eyes and landing frame. Home is `[-4.2, 14.8, 0]` (coordinator).

**Red on this branch**
- `workshop_smoke_test`: 77 islands, limit 75 (narrow gaps 19, fine); with the core's inserts 79, at most 77. Left red on purpose:
  the Workshop lead's final home must add none. The block lying ready counts as well as the hoist. Never raise the limit.
- `workshop_paint_test`: 33 shared faces, for the modelling lead: base 22 (20 slate and steel, 2 rubber and steel; most are the hose
  clamps' tabs on the side rails, |x| .33 to .35, y .195 to .204, z -.334, -.094, .116), mast 8, carriage 2, pump 1.

**Known fault:** `ready` is `[-2.3, 9.8, 0]`, outside the lift's ground, and the hoist standing behind the block there could not be drawn
back; nobody has looked at what is behind it. Pick another place, and prove the way there from the home by keys.

**Next**
1. A place for the ready block; `floor_hoist_input_test` then uses it instead of supplying one.
2. Tests by real input still missing: a stop under and beside a solid with its text, the stop at the open pit's edge, a save through
   `save_roundtrip.gd` (now only `capture` and `apply`), a part set down on the chest lift's plate.
3. Pictures: no place in `tools/look_places.json` yet; nobody has seen the machine in the hall, nor the slack chain.
4. `run_review.py`, then a fresh reviewer.

## New texts
"Floor hoist" with Push, Pump, Lower; the part's name with Hook on, Unhook. "Roll the hook over the <part>.", "Lower the hook to the
<part>.", "Pump the hook up over the <part>.", "Pump the <part> off the floor, or unhook it.", "Lower the <part> to the floor first.",
"Unhook the part on the floor hoist first.", "Roll the <part> over flat floor.", "Step clear of the hoist's arm.", "Roll the floor hoist
clear of the <thing>.", "Roll the floor hoist clear."
