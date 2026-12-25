# C-I2 handoff: the coils, leads and earth cap are played; the rest of the core is next

Branch `swarm/C2`. Stage `core_coils`, chapter "Power core coils", 41 steps. The prepared `core` and every other stage are as they were.

## What there is to build on
- **Data:** `tools/author_core_build.py` reads `core-parts.json` and writes `assets/power-core/core-build.json` for the kinds in `PLAYABLE`: items, pages, builds with homes, chapters. Add a sub-assembly there; never edit JSON by hand; `--check` like the other generators. `workshop_content.gd _apply_core` loads it. Stock switch: `CORE_STOCK` in `tools/core_storage.py`. What goes on when, and where: the table in [C-I1](C-I1-handoff.md#pages-to-build-next).
- **Waiting rack:** `scripts/waiting_rack.gd`, 23 named places, one for each finished sub-assembly. A new build with a place there is found on it at once. Its offers are the winder's (`coil_winder.gd`, "finished ones"): Swap for kinds in `SPARE`, a click to set a carried build down for `coils` and `locked`. **Move that section into `waiting_rack.gd` when the first other kind needs it;** nothing in it is about winding.
- **Swap:** fills the carried bare build from the shelves and pockets, then from the floor and the parts trolley. Never off another build.
- **A control that sits on a build, or on its stand,** names the build in `"undoes"`, or Z there undoes the manual's step instead (`workshop.gd undo_build`). Knobs, the winding dial and the TURN and TILT of a stand with work on it do; an empty stand's still mean the manual's step.
- **Winder:** holds TURN while a layer is short, from `work_stands.gd`'s dial. The reel tips with the coil.
- **Tests:** `tests/kit/core_bench_input.gd` has the bench, rack, swap and knob helpers. Each suite boots once where it can: a boot is most of its time. Keep each under 90 s on GitHub.

## Next, smallest first
1. **Clamps, yoke, bridge** (models on main) and the crane's rear pickup at (0, +0.545, +1.245) from the core's middle: [direction](../../../torso/core/direction.md#the-rig), [rig packet](../../rig-redesign/core.md). The clamps rise, then turn a quarter aside by the grip. The hip build on the same rig must stay exactly as it is.
2. **Order gates** ([F4](F4-stages.md), section 1): refuse the backpack's trip and inserts until the core is docked; refuse the core's inserts until the chest is secured; refuse lifting a core that isn't built. Then the prepared core and its stand can go.
3. **Shell on the rig**, nose first and by hand, everything else unchanged; the core needs a hand class, a root slot and a round solid for the nose.
4. **Door and heart** on the benches (the heart needs 0.85 m free ahead of its hold), then push, swing, lever, and the lid.

## Watch for
- **Leads on the rig:** on a bench a finished lead's knobs rest, so aiming at one lifts the lead. A plug goes in with its knob open, so the rig needs its own control that opens and shuts them (eight knobs).
- The coils' order in the manual follows progress: the most advanced coil takes the first coil's pages. A test that needs the manual on one coil must put that coil ahead.
- Nothing puts a carried part back on its shelf; Z leaves a big part lying. The swap copes, the rack doesn't take single parts.
- With a finished one on offer, a bare one can't be clicked back into its place: the swap has that spot. Q or a stand takes it.
- Not measured: the browser's frame rate with the core's parts in sight. Not played by a person: any of it. Open questions are in the [playtest checklist](../../robot-workshop-playtest-checklist.md#power-core-coils--2026-12-25).
