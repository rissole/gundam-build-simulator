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
0.51 m (core bottom Y17.53, collar top 1.40 + 15.62), and `crane_gantry_test:61` asks for 0.50. What breaks comes from building it on the rig:

| What | Where | Change |
| --- | --- | --- |
| Start place | `author_core.py:70`, `stages:90` | F3's "home is the rig" can only be the stage start. In a new game the hip fills that support and it holds one thing. The first part must start loose on its shelf, like a hip cylinder (`builds` with `base` and `home`) |
| Carrying it | `author_core.py:67`; `assembly_model.gd:408` | Class `equipment` can never be hand-carried or loose. Give the core a hand class and a root slot |
| Setting it on the saddles | `foot_jig.gd:170`, `:889` | Reuse the foot cradle's way: a station on the rig that accepts only the core, handed straight to the rig's support |
| **Backpack jumps the queue** | `rig:282`, `rig:346`; `author_backpack.py:176` | Today only the waiting core holds the backpack back in `crane.order`. With no stand, the backpack can take the rig, then cover the dock, before the core exists. Refuse the backpack's trip and inserts until `chest:core_seated`, and add that milestone to its hinge |
| Core blocks the chest | `rig:346` | Refuse the core inserts until `pelvis:chest_secured`. The dock already asks for it (`author_core.py:106`), but too late |
| Lifting a half-built core | `rig:299`, `author_core.py:74` | Refuse until a new `built` milestone. `rig:332` shares this check for undo |
| **Jaws** | `blockout:749–753`, `:517`; `rig:392`, `:405–412` | Open, they rise 0.25 m and still hang over the top. They need their own way clear and their own close. Accepted rig: ask the user |
| Jaws and the state check | `rig:533` | Saving in play still works, but `validate`, which only tests call, says a loaded rig has closed jaws. Allow an unfinished core |
| **Fitted parts turn into plain boxes** | `workshop.gd:575–585`, `solid_handling.gd:8–11`; `author_core.py:14–37` | Supplied pieces collide by `motion_shapes`; fitted ones by the part's or slot's `collision_shapes`, or else a box. A boxed nose reaches 0.127 in a 0.095 bore, so the core would jam short of its seat. Carry the shapes over for the nose, keys and notched flange |
| Work while it hangs | `author_core.py:67` | Any `support` allows fitting, so also the crane and the guide. Limit it to `support:bulky_fixture` and `parent` |
| Manual and part counts | `manual-chapters.json`; `author_leg_prototype.py:1068` | Add the core's pages to its chapter; the generator insists on exactly 380 parts |
| Captive bolts | `core_guide.gd:27–30` | The guide draws all four from the start, so they would float in the air. Show them once the flange is on |
| Stage setup | `stages:97`, `:119`, `:169`, `:695–699` | Core on its shelf, not `core_store`; fill the core instead of craning it. `:701–711` stay |
| The stand | `blockout:38`, `:504`, `:740–748`, `:1945–1950`, `:2040`; `workshop_zones.py:204`; `author_core.py:71`, `:90` | Remove. Lines 741–747 also make the rig's saddles: split the loop. The generator edits the old layout file, so also `pop` the task, its ride and its place and drop it from the order, as `:1834` does for the foot |
| Shelves | `blockout:145` | F3's aisle 5 moves |

`service_crane.gd`, the dock trip (`blockout:1951–1959`), the dock geometry (`author_core.py:39–56`) and `author_crane_ride.py` don't change.

**Tests**

| Test | |
| --- | --- |
| `core_content_test` | Change: fill the core first. Dock fit and rolled-core checks stay. The envelope check (`:9–15`) and count (`:28–30`) read supplied sources only: with none left the envelope passes on nothing, so measure fitted parts |
| `core_delivery_test` | Change: `:19–32` (stand trip and return) become the build. `:33–85`, the dock and its undo, stay |
| `crane_gantry_test:38–61` (routine) | Change: it also sizes the core from supplied sources, and would measure only the lifting bridge |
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
   parts, shelf, manual, collision and stage fill. Run `core_content_test` and `core_delivery_test`: only they would show a nose that jams. **Not the flange:** it carries the rear lifting point (`:60`), which the stand trip needs.
2. **Gates, with nothing to see:** backpack waits for the core, core inserts wait for the chest.
3. **The whole core from the shelf,** with the jaws answer, the station and the stand removed. It can't be split further: without the
   supplied body there is nothing for the other parts to hang on.
4. **Stage split:** `Power core` (build) and `Core delivery` (dock), so either can be loaded alone.

## 2. The other stages

"Page" is the page number in the chest's manual unless it says hip. New sizes are F1's.

| Stage | Keep | Change | Remove |
| --- | --- | --- | --- |
| **Chest** | Hip 26–28: lift to the waist, four M36, two services | Hip 25: stand to rig becomes the frame build. New gantry steps: pectoral plates, hatch, entry tunnel, collar | The supplied chest, last |
| **Backpack** | 5–9: hinge pins, struts, services, close, latch | 4: stand to rig becomes the build, lying open on its inserts | Its stand |
| **Left arm** | 11–17: lift, split ring, brace, three drives, service | Build it on the parked arm rig, where it already waits. 10 (arm rig trip) must refuse an unfinished arm | — |
| **Right arm** | 19–25, as the left | Build it on the empty arm rig in the Limb Bay | 18 and its store, but only then |
| **Pauldrons** | 26, 27, 30, 31: lift and four M20 | New shells; the restraint release on 29 and 33 needs a page of its own | 28, 29, 32, 33: F1 says the end faces can now be whole. Look decides |
| **Head** | 35–37, 39, 40, 42, 43, 45, 46: lifts, bolts, loom, and their order | 34, 38, 41, 44: each stop at the rig becomes building that piece | Its stands |
| **Head sensors** | 47–53: already fitted by hand. 55, 56: crown | 54, as the other head pieces | — |
| **Complete** | All: no machine, route or test of its own, and nothing breaks | Only the milestone names it checks (`stages:195–199`) | — |

### What breaks, tests, and what to hand over

| Stage | Breaks at the new size | Tests | Next stage needs |
| --- | --- | --- | --- |
| Chest | Width 5.98 (`author_chest.py:80` has 5.48); loading opening 6.30 (5.80); 0.01 m left to the side docks; the 3.80 m deep chest (user, 2026-12-25) reaches world Z23.70 in front, so the upper leaves (Z23.4..24.6) stand open while it comes in, and no deck edge moves; sockets, see section 3. `rig:334` refuses to lift a chest with any slot filled, so a hand-built one could never come back off | Change `chest_content`, `chest_delivery`, `crane_gantry_test:50` (top must be exactly 16.98; 17.02 with the collar on) | `pelvis:chest_connected`, rig empty. The seat asks for `prepared` (`author_chest.py:91`): make it `built` |
| Backpack | Hinge: nothing. The new folding floor for the rear neck bolts sits in its delivery opening, and the core's: both trips must refuse while it is out | Change `backpack_fixture`, `backpack_delivery`, `backpack_preflight` | `chest:backpack_connected`, closed, latched, covered |
| Arms | Hands 0.13 m from the lift shafts (0.38), overlapping them by 0.16 on the approach; 0.05 m over the bay towers, so lift 0.1 higher; new saddle pads. The generator insists each arm is 22 supplied pieces, no slots, 2,033 kg (`author_leg_prototype.py:1060–1066`), and the arm rig takes its balance from supplied pieces alone (`arm_delivery_geometry.gd:80–85`) | Change `shoulder_content` (routine), `arm_cassette`, `arm_delivery`, `arm_preflight` | `<side>_arm_connected`, shoulder secured, elbow, wrist and finger restraints **on**: the pauldron stage takes them off |
| Pauldrons | Load 1.67 × 1.90 × 2.20 (1.18 × 1.30 × 1.40); right stand overlaps the thigh plate stand by 0.27; both stands move; the upper deck is 0.50 below their tops and must clear them | Change `pauldron_preflight`, `pauldron_delivery` | `<side>_pauldron_closed`, restraints off |
| Head | Rear neck bolts need the folding floor at (±1.60, −1.50), and the rear deck out to world X16.5 (16.3); shell edge up to Z15.68, only the feet at Z15.52 | Change `head_preflight`, `head_crane`; keep their order and wrong-way-round checks | Four pieces retained, loom in, rig empty |
| Head sensors | Nothing known | Keep `head_closure`; crown part changes | Crown, mask, faceplate and sensors retained |

No test retires. Only `chest_content`, `crane_gantry` and `shoulder_content` run routinely; the rest are diagnostics.

### Smallest first slice

- **Chest: resize it with everything that hangs on it, still delivered** (section 3). Then armour, hatch and collar by hand at the gantry, which
  leaves the supplied frame and both its trips alone. The frame on the rig comes last. The rig is taken by the hip in a new game, so the first
  frame part starts in the chest's store and comes by crane. There is no deck beside the rig by then: the hip galleries are put away once the hip
  leaves (`hip_rig.gd:105–109`), though F3 section 2 counts on them.
- **Backpack:** its covers or exhausts on the rig, stand kept. Leave the parts with the two lifting points to the supplied body.
- **Left arm:** one group of forearm plates on the parked arm rig. **Right arm:** stays supplied until the left is accepted.
- **Pauldrons:** move both stands and deliver the new shells whole.
- **Head:** the baseplate first, built on the rig. The other pieces stay delivered. **Head sensors:** nothing until the crown is built like them.

**Crane order:** each stand-to-rig trip leaves the order when its stand goes: `core_store`, `backpack_store`, `right_arm_store` and the five `head_*_to_fixture`.
`chest_store` stays, carrying the first frame part. Trips to the robot, `cassette` and the pauldrons keep their places.

## 3. Where two sections share code

| Shared | Sections | Risk |
| --- | --- | --- |
| **Shoulder centre, typed by hand in five generators**: `blockout:494`, `:575`, `:580`; `author_chest.py:75–79`; `author_arms.py:111`; `author_shoulders.py:58`, `:150`; `author_pauldrons.py:31`, `:107`, `:110`; and `gantry_layout_test:75`, `:80` | Chest, arms, pauldrons, gantry | Moving it from 2.20 to 2.45 is one change across all of them, before any of these sections starts |
| **Crane order as the only gate** (`service_crane.gd:1083–1100`) | All | Removing a stand lets the next section overtake. The backpack and the arms check only that the chest is on the waist, so without its stand the backpack no longer holds back the arm rig |
| **Supplied chest geometry added by others**: `author_core.py:66`, `author_backpack.py:85`, `:132`, `author_arms.py:113`, `author_shoulders.py:159` | Chest with core, backpack, arms | Dock, hinge roots and drive mounts would float in the air once the chest starts empty |
| **One manual, one slot list**: everything fitted on the chest belongs to the chest's definition | All | Adding or removing a page renumbers every later chapter. Two branches can't both do it |
| **The heavy module rig** (`module_supports.gd`) | Chest, core, backpack, head | One load at a time, and one set of gates and jaws. Do the core's change so the others only add data |
| **Stand and insert made in one loop** (`blockout:741`, `:757`) | Core, backpack | Deleting a stand carelessly deletes the rig's insert |
| **Pauldron end panels named in the head's gates** (`author_head.py:313`, `:352`; `stages:187`) | Pauldrons, head | Removing the panels blocks the head |
| **Both arms from one loop** (`author_arms.py:13`) | Left, right arm | Taking supplied pieces off the left also takes them off the right |

## Not proven

Nothing was run. Whether an arm could safely go on before the backpack, whether the rig's jaws block hands and sight, and where the
chest's upper parts can be reached on the rig (its top is about 5.1 m up) all need a check in the game. The nose jam is worked out from sizes, not seen.
