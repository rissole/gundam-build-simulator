# CORE2: the core's way into the chest

Branch `swarm/core-way`, from `faf931533`. Code: `a7a3cb9d3`. Not pushed, not reviewed.

**Where it stands.** Held C on the crane platform drives the core the whole 2.20 m. It seats, the magnets let go, the
hook lifts away, and the four bolts and the plug are done from the two rear ropes. Held Space brings it back.

**What was wrong**

- Nothing blocked the way past 0.85 m: on `faf931533` the supplied drive already reached the seat. The case was red
  because it looked for the core on `chest`, which is now `chest_base`.
- A blocked core said nothing while C was held: each tick wiped the reason (`core_guide.gd` `ride_drive`).
- The pass list also covered the crane's yoke and bridge, which nobody had compared. As boxes the yoke stops at 2.09 m;
  its real model is clear. `core_passage.py` now judges both, and the dock's own parts up to the last 70 mm.
- Back past the first stop asked for the front magnet, which a rider can't put on. It now takes hold by itself.

**What proves it**

| Case | Result |
| --- | --- |
| `core_crane_ends_test` | 60 checks. Held keys: stop, back over the first stop, a post in the way at 1.78 m, reload there, seat; ropes: 4 bolts and the plug |
| `trip_clearance.gd core booster_bands` | the hanger, the rider and the platform between the guide's stops |
| `test_core_parts` | a rail moved 4 mm is found |
| cue walk `core` | 10 of 10 objectives lit, 9 saves loaded |

The post was found by the sweep and by the guide. The case starts with the core set down on its guide by commands. The
whole flight from the stand by held keys passed once in a scratch run, before the Space change.

**Open**

- `core_crane_ends_test` took 51 s at load 7, but 73 to 132 s at load 9 to 26, over the 60 s warning.
- The block backpack stands up to 0.3 m inside the chest's rear armour (CH-937 to CH-945) and rear posts (CH-233, 236),
  so its hinge refuses to close. It does clear the core. The old check here was narrowed to the core. The backpack's own
  stage needs a new seat; not run.
- Red, from the joined chest by their messages (not rerun on the starting commit): `crane_gantry_test` and `manual_completion_test` (the old id `chest`; both
  stop before their core checks), `manual_objectives_test` (armour pages), `test_workshop_layout` (CH-282).
- `core_delivery_test` (opt-in) is stale: it never opens the gantry. The case above covers its way in and back.
- Staged saves are stale after this. Generated: only `core-passage.json`, for the new inputs. No layout or images.
