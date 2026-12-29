# FB2: stop the light errors in the console

The user, 29 Dec 2026: "ERROR: BUG, indexing did not unpair geometries from light." spammed in the console.

Read `AGENTS.md` ("Routine verification") and `design/game/astra-ways-of-working.md`.

## What is known

- The player's log is `/private/tmp/claude-501/s/345820669209/scratchpad/FB2/player-godot.log`: Godot 4.7.2, Metal, Forward+, 44 errors and nothing else after the engine's header. The first 22 are at `instance_set_scenario (renderer_scene_cull.cpp:844)`, the next 22 at `instance_set_base (renderer_scene_cull.cpp:616)`. That looks like about 22 drawn things leaving the tree and then being freed, in one go: perhaps a group that is rebuilt, a stage or room that is unloaded, or the game closing. Find which. Four other logs of that day have none, one of them from a long session.
- It's Godot issue #121989: changing a live mesh's render layers, or a light's cull mask, so that the pair no longer matches leaves the old pairing behind. The error then shows when the thing leaves the tree.
- October's repair is `assembly_render_group.gd` (about line 129): it withdraws the render instance, changes the mask, and puts it back. The story is under "Left-leg docking renderer errors" in `design/game/history/playtest-checklist-archive-20261218.md`.
- These don't use it, and are suspects, not proven: `part_storage.gd:309` (`source.layers = 0`) and `:716` (`prop.layers = layer`), `gantry_dressing.gd:62`, `hangar_dressing.gd:132`, `:385` and `:525` (cull masks). Setting layers before a node enters the tree is harmless; setting them on a node already drawn isn't.

## Do

1. **Read the log first:** where the errors start, what was printed round them, whether they come in one burst or at each action. Work out which nodes change mask or cull mask while in the tree, and which of those then leave it or are reparented. Look too at anything that changes a light's mask, range or visibility, and at meshes hidden by `layers = 0`, scenes included, not only scripts.
2. **Fix the cause everywhere, once.** One shared helper for every live change of render layers and light masks, moved out of `assembly_render_group.gd` to a small script of its own, and used by all callers. Where a mask can be set before the node enters the tree, do that instead. Nothing may look different: same layers, same lights, same visibility, no flicker for a frame.
3. **Keep it fixed:** a routine test that fails when a script sets `layers`, `set_layer_mask_value`, `light_cull_mask` or the RenderingServer equivalents on a live node outside the helper, with a short, reasoned list for the places that act before entering the tree. Prove it with a planted fault. Class it in `game/workshop/tools/test_inventory.py`.
4. **Say what is proven.** Headless Godot has no real renderer, so it can't show this error. Don't open a window. Test the helper's calls and their order headless, and say plainly that the player's own console is the final check. If the log or code points to a cause other than masks, follow that and say so; don't stop at the suspects above.

Run the affected cases with `python3 game/workshop/tools/run_regressions.py --jobs 1 --only NAME ...`: render groups, outlines, part storage, hangar and gantry dressing, and `workshop_smoke`. Never raise a limit or loosen a check.

## Limits

Change only `game/workshop/scripts/`, `game/workshop/tests/`, `game/workshop/scenes/`, `game/workshop/tools/test_inventory.py`, `game/workshop/README.md` and your notes. Another run is changing the controls in `desktop_input.gd`, `hud.gd`, `targeting.gd`, `manual_cue_marker.gd` and `manual_progress.gd`: leave those alone. No commit, push or branch. Godot headless only, one at a time, never a window. Don't touch the player's saves, or programs you didn't start. No names, home paths or personal details in files.

Write `design/game/handoff/swarm/FB2-notes.md`, at most 40 lines: the cause and the evidence for it, what changed by file, cases run with results, what isn't proven.
