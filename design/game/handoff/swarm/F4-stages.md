# F4 — Which torso, arm and head stages survive

Read from the code at `swarm/F4`; nothing was run. Line numbers are for this commit. `blockout` is
`tools/author_workshop_blockout.py`, `rig` is `scripts/module_supports.gd`, `stages` is `scripts/build_stages.gd`.

## 1. Core (pilot): keep the docking half, replace the delivery half

**What the player does today** (manual pages in the chest's manual, chapter `core`)

| Page | Step | Verdict |
| --- | --- | --- |
| chest 1 | Fit the core inserts; ride the core from its stand to the rig | **Change:** keep the inserts, drop the ride. Keep the page, so the 55 pages after it keep their numbers in `manual-chapters.json` |
| — | Build the core on the rig | **New:** pages in the core's own manual |
| chest 2 | Ride the core from the rig into the rear dock | **Keep** as it is |
| chest 3 | Secure four captive bolts, connect the interlock | **Keep** as it is |

**What breaks at the new size:** nothing in the dock (F1 moved nothing). The core's crossing over the new collar drops from 0.55 to
0.51 m (core bottom Y17.53, collar top 1.40 + 15.62). What breaks comes from building it on the rig:

| What | Where | Change |
| --- | --- | --- |
| Start place | `author_core.py:70`, `stages:90` | F3's "home is the rig" can only be the stage start. In a new game the hip fills that support and it holds one thing. The first part must start loose on its shelf, like a hip cylinder (`builds` with `base` and `home`) |
| Carrying it | `author_core.py:67`; `assembly_model.gd:408` | Class `equipment` can never be hand-carried or loose. Give the core a hand class and a root slot |
| Setting it on the saddles | `foot_jig.gd:170`, `:889` | Reuse the foot cradle's way: a station on the rig that accepts only the core, handed straight to the rig's support |
| **Backpack jumps the queue** | `rig:282`, `rig:346`; `author_backpack.py:176` | Today only the waiting core holds the backpack back in `crane.order`. With no stand, the backpack can take the rig, then cover the dock, before the core exists. Refuse the backpack's trip and inserts until `chest:core_seated`, and add that milestone to its hinge |
| Core blocks the chest | `rig:346` | Refuse the core inserts until `pelvis:chest_secured`. The dock already asks for it (`author_core.py:106`), but too late |
| Lifting a half-built core | `rig:299`, `author_core.py:74` | Refuse until a new `built` milestone. `rig:332` shares this check for undo |
| **Jaws** | `blockout:749–753`, `:517`; `rig:392`, `:405–412` | Open, they rise 0.25 m and still hang over the top. They need their own way clear and their own close. Accepted rig: ask the user |
| Jaws and saves | `rig:533` | A save is refused if the rig is occupied with its jaws open. Allow that for an unfinished core |
| Captive bolts | `core_guide.gd:27–30` | The guide draws all four from the start, so they would float in the air. Show them once the flange is on |
| Stage setup | `stages:97`, `:119`, `:169`, `:695–699` | Core on its shelf, not `core_store`; fill the core instead of craning it. `:701–711` stay |
| The stand | `blockout:38`, `:504`, `:740–748`, `:1945–1950`, `:2040`; `workshop_zones.py:204`; `author_core.py:71`, `:90` | Remove. Lines 741–747 also make the rig's saddles: split the loop. The generator edits the old layout file, so also `pop` the task, its ride and its place and drop it from the order, as `:1834` does for the foot |
| Shelves | `blockout:145` | F3's aisle 5 moves |

`service_crane.gd`, the dock trip (`blockout:1951–1959`), the dock geometry (`author_core.py:39–56`) and `author_crane_ride.py` don't change.

**Tests**

| Test | |
| --- | --- |
| `core_content_test` | Change: fill the core first. Envelope, dock fit and rolled-core checks stay; `:28–30` counts supplied sources |
| `core_delivery_test` | Change: `:19–32` (stand trip and return) become the build. `:33–85`, the dock and its undo, stay |
| `crane_ride_journey_test:167`, `hip_order_freedom_test:122`, `crane_gantry_test:153`, `crane_ride_clearance_test:29`, `manual_objectives_test:160` | Change: they name `core_store` |
| `backpack_preflight_test:40`, `arm_preflight_test:202` | Change: both move a ready core from the stand to the dock |
| `manual_completion_test`, `manual_walk_test`, `hip_rig_look_inserts_test`, `stage_picker_test` | Keep |
| New | Backpack refused before the core; chest never blocked by a core; save and load half-built; each step by real input from the floor |

None is retired. The delivery, content, journey and preflight tests are diagnostics, so the routine suite won't notice them breaking: name them in the packet.

**What it hands to the backpack stage** (`stages:170–174`, unchanged): core mounted in the chest, four bolts and interlock in, guide at
the end of its travel, rig empty, crane parked. That also frees `chest_rear_work`, which lets the backpack in.

**Slices**

1. **Smallest first slice: only the nose goes on by hand.** The stand, trip, jaws, order and gates stay, so the game still finishes.
   Split the nose and its key out of `PC-BODY` (`author_core.py:14–16`), give it a slot, a shelf bay and one core manual page. The chest then asks for
   `built` (`:74`), the rig refuses an unfinished core (`rig:299`, but not the return to the stand at `:332`), and stage setup fills it after `stages:699`. It proves
   parts, shelf, manual, save and stage fill. **Not the flange:** it carries the rear lifting point (`:60`), which the stand trip needs.
2. **Gates, with nothing to see:** backpack waits for the core, core inserts wait for the chest.
3. **The whole core from the shelf,** with the jaws answer, the station and the stand removed. It can't be split further: without the
   supplied body there is nothing for the other parts to hang on.
4. **Stage split:** `Power core` (build) and `Core delivery` (dock), so either can be loaded alone.
