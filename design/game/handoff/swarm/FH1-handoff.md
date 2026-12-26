# FH1: the floor hoist in the game

## Design
A counterbalanced stacker, pushed and pumped by hand. Script `floor_hoist.gd`, id `floor_hoist`; numbers, solids, home and
loads (weight and eyes of CH-222, 107, 363, 367-L and -R) are one row, `floor_hoist()` in `author_workshop_blockout.py`. Front is -z;
the hook hangs 1.55 m ahead.

| Control | By hand | What moves |
|---|---|---|
| Push bar | hold E, walk with W A S D | turns about its front wheels, casters trail; the bail closes. Let go, the wheels lock |
| Pump handle | hold E, mouse up and down | only the stroke away from you lifts, 0.12 m whole; stiffer with a load |
| Valve knob | hold E, turn with the mouse sideways | the further open, the faster it sinks; let go, it springs shut |
| Sling | E at the part under the hook | eyes and chains on, or off again |

**States:** empty; hooked and slack (part stands, hook moves); hanging (part swings under the hook and turns after the machine).
Pumping draws the chain tight, then the part comes up and swings in under the hook. Lowered onto flat ground it stands, the
chain goes slack (each leg's links then lie at their true length, on the part's face), and only then it can be unhooked. A frame on the ground shows where it will stand: green if it can.

**On its way** a hanging part is never in anything: swung over an edge it lies on it with the chain slack, beside it it stops; the pump and S take
it off. It is drawn leaning with the chain only as far as there is room. The physics rounds a box's edges by up to a centimetre, so the part's own
edges are run as rays too (`_edge_hits`).

**Refused:** rolling with the part hooked and standing; hooking from too high, too low or beside the part; unhooking in the
air; setting down on an edge, or on anything that can move away with the part (any machine, a loose or set-down part; the chest lift's plate is floor); anything in the way of machine, arm or part, up, down or along (it stops, never pushes).

**Beside other machines**
- Chest lift: its plate is floor while closed; over the open pit the hoist stops at the edge. The hoist or its part on the
  plate keeps the lift up, each by name; a part does not ride yet.
- Trestles: any flat top that isn't a machine's and carries all four corners takes a part; nothing special is needed.
- Trolley, crane, mobile platform: solids to each other.

**Off a shelf:** the next part of a kind can be hooked where its bin shows it, eyes up, with room over it: `waiting` in the script. A shelf without
that room doesn't promise the hoist on its prompt (`out_of_reach`). What a rack must give (rack B1 does, `tests/floor_hoist_rack_input_test.gd`):
- `game.bins[kind]` with a child `ShelfPart` standing where the next copy lies, moved to the following copy as the count drops.
- Solid decks and posts, and solid stock; a copy's own solid goes when it is taken.
- .74 clear over the face with the eyes (two eyes .384 apart; .78 for CH-107's, .16 apart), or nothing at all. The hook reaches .90 past the chassis.
- CH-107's eyes are .163 off its middle along its length, so the hook goes in that far beside the bay's middle.
- A copy that goes in turned over lies turned over: `over` in `chest_racks.py`, its own eyes under `copies` in `floor_hoist()` (CH-107__002).

**Model:** a part on the hook is at `support:floor_hoist`, one set down at `floor`; where it stands is the hoist's own data.

## State (26 December, FH3)
Home `[-8.40, 24.63, 90]`, hook low and pointing into rack B1: no island of its own, W8's limits unchanged. Tested by real input: `floor_hoist_input_test`
(rolled, pumped, a part hooked, carried, saved in the air, set down), `_rack_` (from its home into B1's bay, both rear feet out, turned and driven off),
`_stops_` (player under the arm, open pit, tall crate, lift's plate), `_edge_` (low crates, the platform's deck, the trolley).
A model change costs it 0.1 ms (5 to 18 before): it looks up only the kinds it can load.
Pictures: `floor-hoist`, `floor-hoist-controls`, `floor-hoist-slack`, `floor-hoist-load` in `tools/look_places.json`.

**Eyes** are swarm/R1's `eyes.csv` at 221645fd. The threads aren't drilled in the game's models yet; CH-222's eyes now stand on full steel.
CH-224, 231, 201, 204 are lifted by the hoist too, in the same file, and have no `loads` row yet: their shelves don't show them eyes up with room over.

**Models:** `models/rigs/chest-hoist` is swarm/R1's commit 23dc2e4e, no shared faces; its GLBs are copied to `assets/rig-kit` (`hoist_*` as `floor_hoist_*`).

**Open**
- In B1's bay the arm fits only with the hook under .94; higher, W stops with "Roll the floor hoist clear of the chest rack.", which doesn't say to lower the hook.
- CH-363 and both CH-367 came out of B1 by the same keys in a trial, not in a test. A CH-367 then stands on its 25 mm edge on the open floor: its step should give it a stand.
- No manual step uses the hoist yet. A step cues it with `machine: floor_hoist` and `command: push, pump, lower, hook` or `unhook`.
- Texts are in the playtest checklist, "Floor hoist".
