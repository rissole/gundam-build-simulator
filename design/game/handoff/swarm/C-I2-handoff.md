# C-I2: coils, leads and earth cap on the bench — settled design

Branch `swarm/C2`. Look and moves: [coil.md](../../../torso/core/coil.md). Data so far: [C-I1](C-I1-handoff.md). Pattern: `hip_cylinder` (its data in `assets/hip-workshop.json`, `_apply_hip`, `build_stages.gd _hip_cylinders`).

## Data (part A)
- `tools/author_core_build.py` (new) reads `core-parts.json` and writes `assets/power-core/core-build.json`: only the kinds, items (location `bin`), sources and definitions of `PLAYABLE = core_coil, core_lead, core_cap`, their manual pages, nine `builds` (`core_coil_1..4`, `core_lead_1..4`, `core_cap`) with labels and homes, `kit_columns`, chapters. `--check` like the other generators. Never edit JSON by hand.
- `workshop_content.gd _apply_core` loads it as `_apply_leg_wiring` does; meshes come from `core_parts.gd`. The prepared `core` and every other stage stay exactly as they are.
- **Stock place:** one constant `CORE_STOCK` in that generator (columns and build homes near the benches). The Workshop packet W3 replaces it; nothing else knows a position. No trolley.
- **Strip:** kind `pc-307` in the hand and on the shelf is the full **reel** (two discs, hub, copper strip: plain shapes built in code, Ø0.48 x 0.10), shown through the item's `source_id`; the slot's `pose_source` stays the wound layer. `pc-309` is the same strip: no shelf place, no pickup, not in any "collect" list. The winder takes it from stock when the outer layer starts.
- **Pages:** coil 8, lead 2, cap 1, titles from coil.md; goals name the act and the part (AGENTS.md "Player-facing text"). Chapter `core_coils`, "Power core coils", after `chest`, before `core`. Order: coil 1, lead 1, cap, coils 2 to 4, leads 2 to 4.
- **Station hold:** coil axis upright, rear end up at first (page 1), front up from page 2 on, by the player's TILT. Lead and cap: upside down first.
- `render_groups` on for the coil (merged once ready). Leads and cap: only if the locks' groups still turn.
- **Stage** `core_coils`, "Power core coils", group torso, before `core`. Completing it fills all nine on benches and puts them back at their homes, finished; benches end empty.

## Winder (part B): `scripts/coil_winder.gd`, equipment `coil_winder`
- **State:** `turns {build: {inner, outer}}` floats 0..12, `locks {build: {lock_1, lock_2 / lock_3: 0..1}}`. Captured, validated (outer > 0 needs PC-309 fitted), restored mid-turn. `supplied()` sets full turns and shut locks. No drawn state is saved.
- **Reel:** clipping `PC-307` puts the reel on the bench's other stand and a level strip between. Refuse the clip while that stand holds work ("Move the X off stand B first."); that stand refuses work while the reel hangs there.
- **Hold TURN:** while a layer is clipped and short of 12, that stand's dial is a *hold* (`hold_handler`), in place of the drag: `work_stands.gd` only skips an entry the winder claims and ignores right-drag on that stand. TILT, TURN and every other stand and build are untouched. It first eases the stand level, front up; then ramps in 0.6 s to 1 turn/s (3 turns/s once another coil is finished); stops dead on release; stops itself at 12. Each turn shows as its angle passes the strip (`CoreParts.pieces`), inner climbing, outer coming back down; the strip's height follows; the reel turns the matching way and thins. `tick` each turn, `clunk` at 12, `hum` while turning (`rig_sounds.gd`).
- **Outer layer:** with the layer sleeve on, the first hold carries `PC-309` from stock and installs it in the same tick; hands must be free.
- **Can't go wrong:** `placement_error`: sleeve waits for 12 inner turns, terminals and all after for 12 outer ("Hold TURN to wind the inner layer first."). `busy_reason`: the coil stays on its stand while a layer is part wound. Undo takes a whole layer off, back to the reel's shelf (item to `bin`, never loose).
- **Manual:** objective `operate` + `completed_by {"machine":"coil_winder","winding":"inner","owner":"@self"}` through `manual_proves`. The glow cues the dial.
- **Locks:** each fitted knob is a drag (as the dials): a quarter turn clockwise from across to in line, snaps home past 70%, rod and knob draw in 3 mm, `snap`. Page done when all are shut. As modelled = shut. Undoing a knob opens it.
- **Finished copies:** once one coil is ready, a finished coil stands beside the bare tubes; E takes it: the next untouched coil build, filled from stock, straight into the hands. The bare tubes stay: build or take, each time. Same for leads. (The boosters' choice isn't built yet; this is the smallest version, one table row a definition.)
