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
chain goes slack, and only then it can be unhooked. A frame on the ground shows where it will stand: green if it can.

**Refused:** rolling with the part hooked and standing; hooking from too high, too low or beside the part; unhooking in the
air; setting down on an edge; anything in the way of machine, arm or part, up, down or along (it stops, never pushes).

**Beside other machines**
- Chest lift: its plate is floor while closed; over the open pit the hoist stops at the edge. The hoist or its part on the
  plate keeps the lift up, each by name; a part does not ride yet.
- Trestles: any flat top that carries all four corners takes a part; nothing special is needed.
- Trolley, crane, mobile platform: solids to each other.

**Off a shelf:** the next part of a kind can be hooked where its bin shows it, eyes up, with room over it: `waiting` in the script. A shelf without
that room doesn't promise the hoist on its prompt (`out_of_reach`). What a rack must give (`tests/floor_hoist_rack_input_test.gd` builds rack B1's
bay so, at its real place, and there is room to draw back there):
- `game.bins[kind]` with a child `ShelfPart` standing where the next copy lies, moved to the following copy as the count drops.
- Solid decks and posts, and solid stock; a copy's own solid goes when it is taken.
- .74 clear over the face with the eyes (two eyes .384 apart), or nothing at all. The hook reaches .90 past the chassis.
- CH-107's eyes are .163 off its middle along its length, so the hook goes in that far beside the bay's middle.

**Model:** a part on the hook is at `support:floor_hoist`, one set down at `floor`; where it stands is the hoist's own data.

## State (26 December, FH2)
Built and tested by real input: rolled, pumped, let down; a part hooked, carried, saved in the air, set down; a part out of a rack under a deck; stops
under and beside a solid, at the open pit, over the player's head, a hanging part at a crate, each with its reason. The reason lights the control it
names; the part aimed at is outlined; its eyes are amber or green; the ground under a hanging part is marked.
Pictures: `floor-hoist`, `floor-hoist-controls`, `floor-hoist-slack`, `floor-hoist-load` in `tools/look_places.json`.

**Red on this branch**
- `workshop_smoke_test`: 76 islands (limit 75), 78 with the core's inserts (at most 77), by the hoist's provisional home `[-4.2, 14.8, 0]`; W8 gives the final one. Never raise the limit.

**Models:** `models/rigs/chest-hoist` is swarm/R1's commit 23dc2e4e, no shared faces; its GLBs are copied to `assets/rig-kit` (`hoist_*` as `floor_hoist_*`).

**Next, seen in the pictures**
- **The slack chain isn't slack.** `_pose_load()` draws each leg straight and shrinks it to fit (69 % at .12 slack), so its links get small. The
  leg meshes (`chain_sling`, `Leg_L`, `Leg_R`) are separate closed links, .026 apart along the leg, the last .10 (from .237) the hook. Split each into
  its connected pieces once; while slack, lay them along a hanging line of the true length (.340) from ring to eye that rests on the part's face
  (radius .011), worked out only when the slack or the hook's place changes. Tight, keep the whole mesh. Then photograph `floor-hoist-slack` again.
- **CH-222's eyes stand over its recess,** their threads bare in the air. The places come from swarm/R1's `eyes.csv`; the block has no boss there. For
  the modelling lead.

**Open**
- CH-107__002 goes in upside down (turned 180 degrees about z): it must hang by eyes on its other face. `loads` has one set of eyes a kind.
- No manual step uses the hoist yet. A step cues it with `machine: floor_hoist` and `command: push, pump, lower, hook` or `unhook`.
- New texts are in the playtest checklist, "Floor hoist".
