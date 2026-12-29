# FB1: cues at once, and turning only while R is held

The user, 29 Dec 2026: "delete the 20 second delay on the yellow arrow in the orientation, just make it appear. remove the "click to turn" feature, the user should always have to hold R to rotate."

Read `AGENTS.md` ("Player-facing text", "Routine verification") and `design/game/astra-ways-of-working.md`. Both changes are decided: don't offer alternatives.

## 1. No delay on the yellow cone and arrow

The booklet's cone and the edge arrow wait 20 s without progress. Make them show as soon as the step wants them, in the orientation and for the Human Manual's pickup.

Delete the mechanism, don't set it to 0: `hint_delay_seconds` in `game/workshop/assets/manual-chapters.json`, `hint_delay()` and `hint_key()` in `manual_progress.gd` if nothing else needs them, `hold_hints`, `hint_ready`, `hint_delay` and `_hint_idle` in `manual_cue_marker.gd`, the call at `workshop.gd:479`. Then the tests (`orientation_test.gd`, `orientation_playthrough_test.gd`) must check that the cue is there at once.

## 2. Work turns only while R is held

Three things turn work without holding R. All go:
- **Click brings a hidden place round:** `_bring_round()` in `desktop_input.gd` with its call, its 0.4 s motion, the prompt "Click Bring round" (`hud.gd`, about line 346) and whatever else serves only it.
- **Tap R to lock:** `latched`, `TAP`, `turn_latched()`, the prompt "R Let go", and the click and Esc that let go. Letting go of R always ends the turn.
- **Right-drag turns:** the `button` that isn't R. The right button keeps whatever else it does.

Holding R with the mouse stays exactly as it is: near side follows the hand, Shift in eighths, quiet outline that turns green, the view held still. The user loves that part.

**The step must stay obvious without the click.** When the next place, or a knob the step asks for, is hidden behind the work:
- the work still glows amber where the hidden place is, and the bent turn arrow stands there, alone; today the arrow can be left out while a click would do it;
- the prompt offers "Hold R" with the verb "Turn", in the prompt's existing form, once;
- a click there does nothing silently wrong: it gives the existing short refusal "Wrong side", and never fits a part into a place the player can't see;
- "Step along the bench" stays for places no turn can show.

Search for every other user of this: `targeting.gd`, `hud.gd`, the cue code, the pause menu's control list ("Attach · bring a hidden place round" becomes "Attach"), manual pages ("Hold or tap R" becomes "Hold R"), `game/workshop/README.md` (the controls table, about line 519), and tests such as `work_turn_input_test.gd` and cue walks that turn work by clicking or tapping. Rewrite those tests to hold R through real input; don't delete coverage of a step because it used the click. Leave no dead code, and keep player text at the lengths in `AGENTS.md`.

## Prove it

Run the affected cases with `python3 game/workshop/tools/run_regressions.py --jobs 1 --only NAME ...`: the orientation tests, the work-turn input test, every cue walk on a bench where work turns, and `workshop_smoke`. Add a test that a click on hidden work leaves it unturned, that a tapped R turns nothing once released, and that a right-drag turns nothing. Never raise a limit or loosen a check. If a case also fails on main, say so and show it.

## Limits

Change only `game/workshop/scripts/`, `game/workshop/tests/`, `game/workshop/assets/*.json`, `game/workshop/tools/test_inventory.py`, `game/workshop/README.md` and your notes. No commit, push or branch. Godot headless only, one at a time, never a window. Don't touch the player's saves, or programs you didn't start. No names, home paths or personal details in files.

Write `design/game/handoff/swarm/FB1-notes.md`, at most 40 lines: what changed by file, every player text old → new, cases run with results, what isn't proven.
