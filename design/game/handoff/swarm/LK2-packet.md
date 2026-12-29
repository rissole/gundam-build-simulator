# LK2: shiny shelf parts and specks on every kit part

You are LK2, the lead of this lane, and you do all of it yourself: design checks, briefs where a later run needs one, modelling, checks, pictures and the handoff. It replaces a lead that was stopped half way. Its last commit, "Checkpoint: the lead stopped here", is unfinished and unchecked: read that diff critically before you build on it. This page and the files it names are enough: skip AGENTS.md's skills, the workshop state and the board.

## Rules

- Work only in this worktree, on its branch. Commit there after each finished piece, with a plain message saying what changed. Never push, rebase, amend, switch branch or touch another worktree or the main checkout. You may read other branches and merge the ones named below.
- Change only the files under "Your files". A run that touches others is stopped.
- Start no other agents (no codex, no claude). Stop only processes you started yourself.
- No windows: Blender with `-b`, Godot only headless. No sound work, no speed measurements. Never touch the user's save or running game.
- The repository is public: no names, home folders, scratch paths or tokens in anything you commit. Write `$SWARM_SCRATCH`.
- Scratch files go to `$SWARM_SCRATCH/LK2/`. Remove your big ones at the end.
- **The approved picture decides, by eye, before any check.** Look at your own render beside it and say honestly what is worse. No panels, ribs or grooves that aren't in the picture.
- Never raise a check's limit or loosen a test to get through. A limit that is really wrong: leave it red and say so.
- Things the user has accepted aren't redesigned. A decision that isn't yours: take the careful default, write it under "Questions", go on with the rest.
- The Mac is full: one heavy job at a time, in the foreground, with a long yield. Trim every output. One montage a look, 1600 px at most.
- Near 180k context: commit, write the handoff, stop there. A fresh lead goes on from it.

## The packet

(You replace nobody: there is no checkpoint commit.) Two known faults in the hall's look. The workshop's look itself is accepted and doesn't change: dark slate walls, darker floor.

1. **Shelf parts burn out.** The aisles lie outside the hall's reflection probe. Bare metal there mirrors the bright sky: ring BP-151 on its shelf looks like polished chrome. On the workbench the same plain steel looks nearly black, because it mirrors the dark hall. Find how sky, ambient light and probes are set up in the running game and in the browser build's renderer (Compatibility), and make bare steel look like the same steel in both places: a mid grey, softly shining metal. One systemic cure (a probe or two for the parts hall, the sky's part in reflections, or the metal's roughness in the shared material), never part by part. No new light that changes the walls or the floor.
2. **Specks.** `game/workshop/assets/robot-kit/surface.png.import` has `mipmaps/generate=false`: every kit part flickers with fine specks as the player walks. Turn mipmaps on, look for other tiled pictures with the same setting, and check that the shared surface shader asks for a filter that uses them (`filter_linear_mipmap_anisotropic` or the project's usual one). Say what gets blurrier.
3. You can't render the game: no windows, and headless Godot draws nothing. Prove what can be proven by reading the engine's settings back in a headless probe (import result has mipmaps; which probe covers which part; what the sky contributes). The coordinator has the pictures drawn on GitHub. So list in the handoff the place ids of `game/workshop/tools/look_places.json` that show the change best, eight at most, and add up to two new ones if nothing shows a ring on its shelf or steel on a workbench. If two cures are close, put the second one behind a constant so that both can be drawn.
4. Run the cases that read these files by name (`run_regressions.py --only`: `workshop_paint_test`, `workshop_surfaces_test`, `test_visual_model_rules`, `visual_models_test`, `workshop_smoke_test`).

## Your files

`game/workshop/assets/**/*.import`, `game/workshop/scripts/`, `game/workshop/shaders/` or wherever the surface shader lives, `game/workshop/tools/look_places.json`, `game/workshop/project.godot` only if a rendering setting is the cure, and your handoff.

## At the end

Write `design/game/handoff/swarm/LK2-handoff.md`, 60 lines at most: done (with commits), what the pictures show, what is not proven, next steps in order, questions. Commit it. Your final report says the same in 15 lines, with the path of each picture to look at.
