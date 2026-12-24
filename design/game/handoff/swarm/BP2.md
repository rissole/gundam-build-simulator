# BP2: the tall boosters, how they are built and opened

**Owner:** Build Sequence lead, as rig designer. **Branch:** `swarm/BP1`, its worktree (`.claude/worktrees/BP1`). Documents, drawings and check scripts only.

**User, 2026-12-25:** "Backpack A, drop vents." A is the sheet `design/torso/backpack/images/backpack-boosters.jpg`: two tall armoured boosters in a V, half a metre above the crest,
ochre intakes looking forward over the shoulders, two big bells. They asked for "heroic powerful and exciting"; the old one was "too small and low". The chest's back vents are gone. They were
told: the bells come in about 0.4 m, the boosters swivel, they swing apart like gates to reach the core, and they can't swing while an arm is raised.

**Goal:** checkpoint 1's build half: a direction the user can judge from a few pictures, in the form of the core's `design/torso/core/direction.md`, which they liked.

1. **Fit first.** Trim A to the [backpack room](../../../torso/upper-body-interfaces.md) without making it smaller to the eye: pull in the bells' depth, keep the height, the V, the bell width and the front view.
   Taller than Z 18.00 is wanted; check it against the gantry, crane and head instead of the crest. Check swivel and the gate swing against the resting pauldrons, moving arms, head, gantry,
   ropes, the waist's lean, and the core's carriage and door (`swarm/P3`). Correct the room's table where A needs it.
2. **The build in order,** 8 to 14 steps from bare frame to working backpack on the robot: big satisfying modules, full detail ([build detail](../../build-detail.md))., no identical-part traps. What is built where, and in how many crane trips
   (one load is at most 3.1 m tall over the neck). Rough parts, bolts and minutes.
3. **One moment** worth looking forward to, as construction, not a show.
4. **Opening:** what holds the gates shut, what the player does, and what carries the boosters' weight when swung apart. Before the core is docked, the backpack waits (gate from `F4-stages.md`).
5. **Rig and control table** by [Start here](../../rig-redesign/controls.md#start-here-designing-a-rigs-controls). A change of direction usually needs a new input; not the same type of control many times in a
   row; new controls are welcome. The core uses lean, heavy door, door lever, grab bar and buttons: don't repeat them next to each other. Reuse a rig if one fits.
6. **What stops each mistake:** each refusal names a thing the player can do at that moment.
7. **Limits for others:** Workshop (space, stands, storage by kind, crane trips), Look (what the sheet must change), Modelling (robot and rig models for Astra), CH1 (mounting pads on the chest frame).

Decide yourself; at most two real choices for the user, each with a drawing. `BP1-handoff.md` has the sizes, known limits and rejected ideas; delete it and the three `run-*.md` once absorbed.

**Don't touch** the game, `models/`, chest or core documents. **Finish:** commit, don't push, a fresh `swarm-reviewer`, fix what it finds, report in at most 25 lines. Under 200k tokens.
