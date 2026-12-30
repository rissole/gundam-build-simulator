# BPI5 booster engines: handoff for the second engine

The first engine is playable from its axles to its closed windows, on `swarm/BPI5k` (main at merge 62 plus the pump, chamber and cover pages). The next piece of work is the second engine. The notes on every page of the first one are in this file's history, up to commit `69b129815`.

Read first: [thrust.md](../../../torso/backpack/parts/thrust.md) "The second engine" and [direction.md](../../../torso/backpack/direction.md) "The second one".

## Settle before you build

- **Where the first engine goes.** There is one engine cart, and the finished engine stands on it at the end of "Booster engine covers". I found no page or place that takes it off. The second flange needs that cart, or one of its own.
- **Build it or take it.** The same 18 pages as the first, and page 1 offers the finished one as a Swap. If it is built, each star of screws goes in as one sweep. Only the chamber's wedge ring differs, and that is already set.

## What is shared and what names the first engine

| Works for both as it is | Names the first engine only |
| --- | --- |
| `engine_frame.gd`: every push, tap, slide, wind, snap and quarter turn. It loops over all builds that have `engine` data | `author_thrust.py`: `page(reg, 1, …)` throughout, `engine()` for the parent, one fuel plug |
| `turn_rig.gd`, `pit_stand.gd`, `mallet.gd`, `loom_clips.gd`, `nut_wind.gd` | `engine_crane.py`: trips `flange_1`, `axle_1/2`, `base_1`, `service_1`, `joined_1` |
| `floor_way.gd`, `way_arrows.gd` | `engine_cart.gd`, `engine_bed.gd`, `engine_head.gd`, `pump_drive.gd`: constants `ENGINE`, `CHAMBER`, `AXLES`, `TRIPS`, `FIRST` |
| `finished_copy.gd`, the Swap of pumps, axles and chambers | `engine_rack.gd` `TIERS`: two of its four tiers |
| Both pumps, chambers, ring pairs and clamp bands exist | `author_chamber.py` `served()`: the service bed pages, chamber 1 only |
| The service bed's block has four shoulders (`engine_stands.py SHOULDERS`), two in use | `build_stages.gd` `BOOSTER_ENGINE`, `BOOSTER_PLUGS`; `stage_recipes.gd` |

The registry `assets/boosters/rest/booster-rest.json` already lists all 18 pages of unit 2. Axles 1 and 2 both belong to engine 1; engine 2 needs two more. The beam rack's upper shelf holds the first engine's pieces.

## Which generator writes what

Run in this order, then import, `render_part_images.py`, `author_lettering.py` and import again. Set `GODOT_BIN`, or two of the checks fail for want of `godot`.

1. `author_booster_parts.py`
2. `author_chamber.py`: `boosters/chamber.json`
3. `author_thrust.py`: `boosters/thrust.json`, the `thrust_*.glb` files and its chapters in `manual-chapters.json`. It takes places from `engine_stands.py` and trips from `engine_crane.py`
4. `author_workshop_blockout.py`: `workshop-layout.json`, with the shelves from `thrust_storage.py`
5. `author_chamber.py` and `author_thrust.py` once more, then `author_head_parts.py`

By hand: `build-stages.json`, `build_stages.gd`, `stage_recipes.gd`, `restraints` in the layout. After a merge make the generated files again; never join them by hand.

## Tests to copy

| For | Copy |
| --- | --- |
| A crane trip | `flange_ride_test`, `axle_ride_test`, `base_ride_test`, `joined_ride_test` |
| A load held until hand work is done | `shoes_guard_test`, `service_ride_test` |
| Pushed, tapped, slid or wound pieces | `frame_beams_test`, `frame_pipe_test`, `frame_pump_test`, `flange_screws_test`, `barrel_test`, `engine_covers_test` |
| A Swap | `axle_swap_test`, `pump_swap_test`, `chamber_swap_built_test` |
| Landings beside finished work | `engine_trips_test` |
| Cues | `cue_booster_…` in `test_inventory.py`, one per stage |

A case that may pass 110 s on GitHub is split, with a save of its own in `stage_recipes.gd` (`booster_met`, `booster_barrelled`).

## Traps

- **The cue walk never sees a half-done piece.** It supplies what is pushed, tapped or wound as already home. Each hand movement needs its own real-input test, let go and saved half way.
- **The crane's platform comes down beside its load.** Check every trip, old and new, against the finished engine and the new stand, at pickup, landing and seat (`ends_clear`). The cart's trips need x -4.55 to -1.45 free at z 17.7 to 19.3, and x -4.35 to -2.05 at z 20.0 to 21.65, above 1.2 m.
- **Hands full.** A control that needs both hands refuses it in `action_error`, and is dark while a part is held (`manual_control_entries`).
- **A load on a support that moves** needs `release_error` on that support, for every trip that starts or ends there, and a check in `validate`. The support waits for the head's grip, not only for the magnets.
- **The magnets' refusal names the next job:** `retention_error` on the receiver.
- **A `seat` row with hand work after it** on the same page needs its own `completed_by`, or the page goes back to it when the crane leaves.
- **A piece that moves** needs `render` = `separate`, or the drawing batch holds it still.
- **A new machine command** goes into two lists: `manual_objectives.gd` (`_check_proof`) and `manual_objectives_test.gd`.
- **Shelves:** new ones change the numbers in `shelf_aim_test.gd` and `parts_hall_test.gd`. A drawer listed by two catalogues appears twice (`thrust_storage.py BANK`).
- **Layout limits:** 62 islands and 8 narrow gaps are the most allowed, and both are used up.
- **Stands that become free** move the cue for later builds: with pump 1 in the engine, the eye, range finder and finger hang on Workbench 3. Pump 2 will free the stand beside it.
- **The stage "Backpack delivery"** starts with the first engine finished. The second engine's stages go before it.
- **Checklist:** every new stage, step, title and player text goes in with the same commit.

## When the neck box joins

`swarm/CP6-s6` brings its own `_come_to()` in `manual_control_guidance.gd`. Take that one, drop `_step_round()` and `from_below`, and let it look with `entry.get("sight_depth",.065)`. `turbine_way_test` then says whether the last spin is still found.

## Can wait, from review RVB3

- The shoes' bar is dragged almost along the line of sight: looking half the way moves it 12%. Project the drag onto its rail, or turn the handle across the rider.
- The bar's clamp stands in the rail block over its last 5 mm.
- The two flat port seals, OR-080 and BP-230, stand 2.6 mm into the faces they lie between. Ask Modelling before the second engine: compressed, or recessed?
