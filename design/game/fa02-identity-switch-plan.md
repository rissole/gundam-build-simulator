# FA-02 foot: identity switch plan

Plan, 2026-12-22; revised the same day after review. Phases 0–5 are built
(§9 notes); only the leg-owned flange washers and bolts are still placeholders.
It carries out the user's
[decisions of 2026-12-22](fa02-game-foot-scope.md#decisions-user-2026-12-22):
FA-02 ids and meshes become the foot's sources now. It replaces the scope doc's
"Proposed generator changes" (the pose overlay).

**End state.**
- The foot's sources are the FA-02 GLBs plus one placeholder GLB that shrinks as
  models land.
- Every foot slot, stock item, part image, kit rack entry and test uses FA-02
  ids.
- Each source has a part frame chosen by one rule (§3.1), so build frames,
  homes and crane data keep working.
- `foot-fa01.glb`, `source_poses` and the foot entries in the visual-model
  registry are gone.
- Old saves are discarded by the existing notice.
- FA-02 geometry was authored in the FA-01 GLB source space, so `FOOT_CENTER`
  and the foot frame do not change.

The counts below were measured on 2026-12-22 against the committed GLBs with
throwaway scripts. The reviewer rebuilt the 745 ↔ 745 bijection independently.
Phase 0 turns these scripts into the real generator.

## 1. Identity map

The FA-01 foot has 745 sources. FA-02 has 619 instances: 187 parts and 432
fasteners, which form 216 bolt-and-washer stacks. The other 126 have no FA-02
model yet. They keep their FA-01 ids as their FA-02 ids (§2).

| Group | Rule | Count |
| --- | --- | ---: |
| Same id, same part | Frame, shells, actuator parts; pitch fasteners (64); heel-pad H-24120 `__001–008` and W-24 `__035–042` (16) | 108 + 80 |
| Renumbered parts | <ul><li>**FA-107** nut plates by position (FA-02 numbers A 001–004, B 005–006, C 007–010): 002→005, 004→007, 005→009, 006→002, 007→006, 008→004, 009→008. 001, 003 and 010 keep their ids.</li><li>**FA-305** sleeves follow their pad bolt's hole. FA-02 numbers sleeve n, bolt n and washer 34+n in parallel.</li><li>**FA-405** collars follow the S-12050 stack whose axis they lie on (0.0 mm off axis, 32.5 mm along it).</li><li>**FA-607** clips by harness, from `wiring_fix.py` `ORDER` (clips 1–3 FA-606-A, 4–6 FA-606-B, 7–11 FA-605-L, 12 FA-606-C): main 001–005→007–011, pitch 006–008→001–003, roll 009–011→004–006, forefoot 012→012.</li></ul> | 66 |
| Letter swaps | FA-524 001↔002, 003↔004, 005↔006, paired by function (clearance or threaded half). FA-529 003↔004, 005↔006. Pitch FA-529 keeps its ids; only its A/B part numbers swap (§5). | 10 |
| Renamed shells | FA-401/403/404`__001` → `FA-401-L__001`, `FA-403-L__001`, `FA-404-L__001` | 3 |
| Fastener stacks by owner | Same owner (after the renumbering above) and kind (H-12050-C → S-12050). **Holes are assigned first**: FA-01 stacks (manifest `paired_instance_id`) go to FA-02 stacks (bolt and washer of one owner, seats ≤ 10 mm apart, axes parallel) by nearest stack. The bolt and washer then follow. Results: frame 3001+, soles and shells 5001+, and the 32 owned roll/forefoot actuator fasteners 1001+/2001+. FA-01's nut-to-rod screws are owned by FA-517; FA-02's by FA-518. | 256 |
| Actuator stacks by pitch twin | FA-01's ownerless roll/forefoot fasteners (by use and rank) go to their pitch twin, whose id is the same in FA-02. That stack's owner then has a twin by family and role; for example, the FA-524 clearance-half owners run pitch `__001` → roll `__003` → forefoot `__005`. Twin holes pair by nearest position in each actuator's frame (`base_eye`, `rod_eye`, `pin_axis` on FA-510). | 96 |
| Pending, ids kept | <ul><li>42 parts: FA-200–209, FA-220 ×6, FA-221/222 ×6, FA-230 ×6.</li><li>76 fasteners: H-24070/W-24 ×24 each on the clevises and stops, H-24060/W-24 ×8 each on the pin caps, H-12030/W-12 ×6 each on the keepers.</li><li>8 leg-owned: H-36090 `__001–004` and W-36 `__021–024`.</li></ul> | 126 |

**Why holes go first.** Paired fastener by fastener, the reviewer's map split 5
stacks: two on the roll front cap (FA-511`__002`) and three on the roll gearbox
(FA-514`__002`), each with its bolt on one hole and its washer on another. Hardware residuals are large: median 165 mm, maximum 672 mm
on the upper-plate screws. That is FA-02's new hole layout, not a pairing error.
Distance only orders stacks within one owner. No owner gains or loses a fastener
of any kind.

**File and checks.**
- `models/foot-fa02/identity-map.csv` (checked in) has the columns `fa01_uid,
  fa02_id, rule, owner, partner, glb, residual_mm`.
  - `partner` is the other half of the fastener stack.
  - `glb` is pre-filled for pending ids with the model GLB that will supply
    them (§2).
  - The table lives beside NOTES.md because model runs work from its pending
    rows. For the Opus passes it is the hole-per-id table: owner, bolt and
    washer partner, target GLB.
- `game/workshop/tools/fa02_identity_map.py [--check]` builds it from
  `models/foot-fa01/output/parts-manifest.json` and the extras of the FA-02 GLBs
  in `FOOT_GLBS`: frame, shells, actuators and each accepted model GLB
  (`ACCEPTED_MODEL_GLBS`, §2). It asserts:
  - a bijection of 745 ↔ 745, where every FA-02 instance appears once and the
    pending rows are exactly the families above;
  - the normalised family is the same on both sides;
  - for hardware, the mapped FA-01 owner equals the FA-02 owner;
  - the count per (owner, kind) is equal on both sides;
  - **each FA-01 stack maps to one FA-02 stack**;
  - no id sits in two GLBs, and every model-supplied pending id appears in the
    GLB its row names.
- An accepted model GLB that adds an id not in the map fails `--check`. Adding
  one takes a deliberate map change (§2).
- After Phase 5 the test shrinks to the pending-id contract: model ids stay
  stable, and any pending ids that remain are listed. (Done: `--check` is the
  contract since Phase 5, and the FA-01 rebuild is `--audit`; §9.)

The generators don't read the map. They build from FA-02 data (§3). The map is
the transition audit, the guide for updating test fixtures, and the model runs'
id contract.

## 2. Placeholders, and how models replace them

**Why the 126 ids stay as they are.** FA-02 uses none of them, and they are
already in FA-02 form (`family__NNN`). Keeping them leaves the `pitch/…`,
`roll_drive/…` and `toe_drive/…` slot ids, the leg's flange slots and their
fixtures unchanged, both now and when the models land. The ankle briefs already
use them.

**Placeholder GLB.** `author_foot_sources.py` (§3) writes
`assets/foot-fa02/pending.glb`. It uses the FA-01 mesh for each pending id and
names each node by its bare id. Each part's pose is baked into its node
transform, using the rigid-group motions the pose overlay would have applied:

- **Forefoot group, +140 mm Y with H** (dimensions.md): FA-220-E/F, FA-230-E/F,
  FA-221/222 `__005/006` and their fasteners.
  - FA-220-E then holds the FA-02 base eye (0, 790, 520). Its seat stays 34 mm
    under the Z440 boss until 08b, as in actuators.blend's stale context. (Since
    Phase 5 the 08b model sits on the boss.)
- **Pitch cradle eye stack**: moves by FA-02 eye − FA-01 eye, as shipped today.
- **Unchanged**: the ankle core, the ring clevis (FA-220-B), the roll clevises
  and pins (06b moved no eye), FA-230-A–D and the leg-owned bolts.

`source_poses` and `WorkshopContent.apply_source_poses` are removed. Their
rigid-motion code moves into the placeholder build step. The GLB node transform,
read through the part frame (§3.1), becomes the foot's only pose
representation. Placeholders keep their FA-01 blockout materials, so they look
unfinished.

**Who models what.** The briefs are in the Astra queue. The run order is 08a
Astra → 08a Opus → 08b Astra → 08b Opus.

| Brief | Ids | GLB |
| --- | --- | --- |
| 08a Astra (launching 2026-12-22) | FA-200, FA-201, FA-220 `__001/002/004` (A, B, D) | `foot-fa02-core.glb` |
| 08a Opus | FA-202–209 ×2 each, FA-221/222 `__001/002`, and the hardware of the 08a parts and the pin caps (32 fasteners) | `foot-fa02-hardware.glb` |
| 08b Astra | FA-220 `__003/005/006` (C, E, F), FA-230 ×6 | `foot-fa02-mounts.glb` |
| 08b Opus | FA-221/222 `__003–006`, the hardware of the 08b parts (44 fasteners) | `foot-fa02-hardware.glb` (extended) |
| none yet | H-36090 `__001–004`, W-36 `__021–024` (leg-owned) | stay in `pending.glb` until a later Opus pass |

**Model contract.** The briefs already say most of this; this list is what the
game relies on.
- Export the listed ids exactly.
- Hardware carries `owner`, `seat`, `axis` and shares its seat and axis with its
  washer.
- Parts carry a `holes` extra: 8 floats per bore, tap or land (point, axis, Ø,
  depth). They carry no `seat`, because `fit_check.py` treats `seat` as
  hardware.
- **Each node's origin lies inside its part.** If it doesn't, the sources step
  falls back to the FA-01 origin (§3.1). That keeps the build roots FA-200 and
  FA-201 framed as the game knows them.
- A model that changes a count (an extra bolt) takes ids from `__4001` up. That
  is a content change: the page counts change, and the brief must say so.

**When a model lands, it is not a pure drop-in.**
1. Accept it in one reviewed commit. Add its GLB name to
   `ACCEPTED_MODEL_GLBS` in `tools/fa02_identity_map.py`, then rerun
   `author_foot_sources.py`. A model run may commit its GLB to
   `models/foot-fa02/output/` before review. Until it is listed, the author
   and both `--check`s ignore it and print a one-line note.
2. The pending set is the map's pending ids minus the ids found in accepted
   model GLBs, so `pending.glb` shrinks. Slot ids, stock and saves stay.
3. Re-derive the data that depends on the new geometry:
   - **08a (Phase 2):**
     - FA-200 is the ring build's root: the prop pads and the `prep` and
       `pin_line` stops in `foot_jig()`, the ring home and its mesh context
       collision.
     - FA-201 is the adapter root: the stand sphere (Adapter + D within r 0.55
       m), the adapter home, and the leg's `foot` mount, posed on FA-201.
     - The ring-clevis and cradle `target_offset`s.
     - D01 upward (§4).
     - Restore a clevis and pin bore check.
   - **08b (Phase 5):** clevis C on the ring, FA-220-E on the Z440 boss, FA-220-F
     and the lever gate, the stop pages C03, K07 and H06, and their target
     offsets.
   - **Opus passes:** pin, keeper and cap aims and diagram offsets from the
     fastener `axis`.

## 3. Generator changes, file by file

New chain order (the README's list, with one step added first):
`author_foot_sources.py` → `author_workshop_blockout.py` →
`author_pitch_actuator.py` → `author_leg_prototype.py` → `author_foot_build.py`
→ `author_hip_build.py` → `author_orientation.py` → `author_visual_models.py`.
Each step keeps `--check`. `fa02_identity_map.py --check` runs as a routine
test, not as a chain step.

1. **`tools/author_foot_sources.py` (new; detailed tasks in Phase 0).**
   - Writes `assets/foot-fa02/sources.json`, one record per id. Every author below
     reads it in place of the FA-01 manifest and `foot-fa01.glb`.
   - **Part frame per id.** Use the node transform when its origin lies inside
     the part's bounds (554 of 619). Otherwise:
     - for same-id parts, use the FA-01 origin with the node basis. That keeps
       homes, crane data and the leg's FA-605-L and FA-201 data almost
       unchanged.
     - for other ids, use the bounds centre.
     - 65 FA-02 nodes need the fallback. Most sit at the foot origin with their
       mesh 0.1–2.4 m away: rails, crossmembers, FA-103-L, FA-104, FA-600,
       FA-605-L, soles, shells, nut plates, clips and harnesses. A few actuator
       parts sit just outside their mesh. FA-01 had none.
   - **Bench roots get an explicit basis.**
     - The roll and forefoot roots FA-513/510 `__002/__003` carry 32.5° and
       85.3° node rotations. They take FA-01's identity basis, so the current
       homes (`home_rotation_degrees`) stay valid.
     - The pitch root keeps its 6.2° tilt, as shipped today through
       `source_poses`.
   - **Data tables held in the step:**
     - the harness of each clip, from `wiring_fix.py` `ORDER`;
     - FA-103-L's two crane points, its post-top pads measured once from the
       mesh;
     - the bench-root bases.
   - **Each record holds:** frame (position and quaternion, Godot source
     space), node-to-frame offset, `part_id`, `part_name`, owner, seat, axis,
     stack partner, motion and merge groups, `bench_step`, harness, `holes`,
     bounds (frame-local and source space), and a pending flag.
   - **Placeholders.** Writes `pending.glb` (§2).
   - **In Phase 1**, it also copies the model GLBs to `assets/foot-fa02/`.
2. **`author_workshop_blockout.py`.**
   - `cradle_task` reads FA-103-L's frame and crane points from `sources.json`.
     Today they are FA-01 constants: `node`, `magnetic_points`, `rack_contacts`.
   - **`foot_jig()`:**
     - Leave the carriage's JOINED, BUILD and STOW stops alone.
       `foot_jig.forefoot_pose()` derives from the slot pose, and the toe jaw
       zone stays at Y 1650 on the FA-02 rails.
     - Move the rear jaws, toe jaws and beams outboard (§6).
     - Check STOW against the toe cap.
   - The sole support's end stops move to the FA-02 heel (§6).
   - The hall drawer columns' family keys follow §5's part numbers.
3. **`author_pitch_actuator.py`.**
   - Delete the FA-02 pose block: `Rigid`, `moves`, `quaternion` and
     `source_poses`.
   - Diagram offsets come from the FA-02 `axis`. Clip ranges already use the
     FA-02 base eye.
   - The 18 mounting `target_offset`s are re-measured on the framed sources: on
     the FA-02 holes for the pitch, on the placeholders for the clevis stack.
   - Part numbers and titles follow §5. Drop `context_storage_families`.
   - `source_connections.pitch_pairs` gives way to FA-02 owner stacks. The pitch
     ids are retained, so the slot graph must come out identical except for
     **two expected differences**:
     - The FA-524 kinds, titles and part numbers swap: slot `FA-524__001` is now
       the clearance half.
     - H-12040`__013/014` and W-12`__045/046` move from owner FA-517 to FA-518.
       They stay on the "Output rod" page, so the graph doesn't change.
   - **The heel-pad files need no id edits.** These are `assets/heel-pads.json`,
     the base scenario this step and `workshop_content.gd` read, and
     `assets/heel-pad.json`, the `state_test` fixture. Their ids all exist in
     FA-02 with the same pads: FA-302 `__001/002`, FA-305 `__001–008`, H-24120
     `__001–008` and W-24 `__035–042`. Only the sleeves' places within a pad
     change, and these files don't record places.
4. **`author_leg_prototype.py`.**
   - Swap the manifest for `sources.json`.
   - Re-derive the leg's `LG-V-INPUT-PLUG` source from FA-02's FA-605-L (in its
     part frame). The 07c route parks the shin plug along +Y at
     (343, 15…103, 1410).
   - The H-36090/W-36 flange slots are pending ids and do not change.
   - The R- right foot recipe follows through `author_right_leg.py`.
5. **`author_foot_build.py`.**
   - Swap `MANIFEST`, `BY_ID` and `NODES` for `sources.json`.
   - `part_number()` reads FA-02 `part_id`. The current rule stays only for the
     42 pending parts, with the CSV's FA-221-A/FA-222-A for the pitch pins and
     keepers. Delete `PAIRED` and the `ACT` suffixing.
   - **Strip `-L` wherever families are matched**: `fam()` users, `TWO_HAND` and
     `HAND` (they key on FA-401/403/404), and the loader's collider list.
   - Nut plates group by `part_id` (FA-107-A/B/C). `rail_for` uses the X sign.
     `member()` picks plates by Y station, not by instance number.
   - `sleeves_for(pad)` takes the sleeves on the pad's bolt holes, asserting four
     per pad.
   - `shell()` takes each collar from its screw stack.
   - `harness()` takes clips by harness: E02 pitch 001–003, E03 roll 004–006,
     E04 main 007–011, E05 forefoot 012.
   - `fixings(owner)` returns the FA-02 stacks. `BY_USE` goes, since every FA-02
     fastener has an owner.
   - `actuator_map(act)` becomes the FA-02 twin rule of §1. The prototype paired
     64/64 fasteners per actuator. Each cloned slot's page must equal the twin's
     FA-02 `bench_step` page (an assertion).
   - Kind keys `H-12050-C` → `S-12050`.
   - The asserts become set equality with `sources.json`, not hard-coded
     745/736 counts.
   - `right_context` drops the hidden-family filter in Phase 3.
   - Kit families and `images` use FA-02 ids and part numbers.
   - Emit `foot_glbs` for the loader.
6. **`workshop_world.load_foot`.**
   - Load `foot_glbs` and index nodes by bare id.
   - **Re-base each mesh into its part frame and give it kit materials**:
     `VisualModels.finished_mesh(mesh, frame⁻¹·node)`, then use the part frame
     as the source transform. Only the 65 fallback nodes lose mesh sharing.
   - Drop the context-storage hiding and the `apply_source_poses` call.
   - Fix the box collider for rotated frames:
     `col.position += col.basis * aabb.get_center()`.
   - `FOOT_COLLIDER_FAMILIES` matches the base family.
   - Assert the source ids equal `sources.json`.
7. **`author_visual_models.py`** (§7).
8. **`foot-fa01.glb` replacement.** Delete `assets/foot-fa01.glb` and its
   `.import` at the end of Phase 1. Also retire `merge_pitch_meshes.py`, and move
   `render_part_images.py`, `visual_model_bounds.gd`, `regression_support.py`
   fingerprints and the tests in §8 off it. `models/foot-fa01/` stays as history
   and as the map's input. `pending.glb` reads FA-01 meshes from
   `models/foot-fa01/output/foot-fa01-assembled.glb`.
9. **Part images and imports.**
   - `render_part_images.py` is pure Python and Pillow, with no editor or
     window. It reads `foot_glbs` through the part frames and re-bakes the images
     from FA-02 meshes.
   - No new image files appear (the kind keys stay), so no new part icons.
   - The agent runs the headless import (`./play.command --headless --editor
     --import --quit`) for the new GLBs and the re-baked PNGs. No user step is
     needed.

## 4. Build pages

The foot keeps its 101 steps and their order. Slots per definition stay: foot
393, ring 3, forefoot 47, adapter 3, junction box 24, roll 91, forefoot actuator
91 and pitch 91 (+18 mounting). Because every (owner, kind) count matches, **no
page's part list changes length.** The harness branches stay 3/3/5/1, so E04's
"Fit the five main-input clips along its route." stays true.

| Pages | Ids in the part list | What the player sees change |
| --- | --- | --- |
| F01–F07 | none | rails at FA-02 widths; jaws and beams further out (§6); carriage stops unchanged |
| F08–F15 | FA-107 renumbered; M36/M12 → 3001+ | aims and previews on FA-02 holes (plates at X ±395, not ±330) |
| C01, C02 | cradle M24s → 3001+ | crane points, pickup and landing from the FA-02 cradle |
| C03, K01–K11, D03 | pending, unchanged | none until 08a/08b |
| **D01** | unchanged | **Phase 2, with 08a's FA-220-A: the two M24s go up into the cradle pad from below** (seat Z610, centre (−540, 940), taps X −595/−485): aims, ghost and drawing from below. Until then it is as shipped: the FA-01 clevis rides the eye. |
| D02 | unchanged | pitch at the FA-02 eye, as today |
| D05–D08, H01–H06 | forefoot pending ids, unchanged | ghosts, clevises, pins and stops 140 mm forward; FA-220-E 34 mm under its boss until 08b |
| E01–E05 | clips by harness; clip screws → 3021+ | clips on the FA-02 route (0.09–0.36 m from the old clips) |
| P02–P09 | sleeves renumbered; sole bolts → 5001+ | FA-02 pad and carrier sizes |
| A01–A05 | S-12050/W-12 → 5001+; collars by screw stack | shells and screw lands as FA-02 |
| BP01–13 | unchanged | part numbers in titles, drawing titles and two texts (§5) |
| BR/BF01–07 | fasteners → 1001+/2001+; FA-524/529 swaps | FA-02 meshes only |
| Leg: ankle flange, shin disconnect | flange pending (unchanged); FA-605-L FA-02 | FA-605-L follows the 07c route |

- **Aims and previews.** A fastener's preview is its FA-02 node, and its aim
  comes from that source mesh. Both land on the FA-02 hole automatically. Only
  authored `target_offset`s (the 18 pitch mounting pieces) are re-derived from
  `axis`, on the head side.
- **D01 needs no new text.** The ghost and the drawing show the upward bolts. The
  goal "Bolt the cradle clevis to FA-103." stays.

## 5. Player-facing strings for approval

No new sentences. FA-02's `part_id`s correct some part numbers:
- the pitch parts gain -A, matching foot-components.csv and the roll/forefoot
  B/C numbering;
- the pitch collar halves and gaskets re-pair letter and name, as the design
  list has them.

That changes 40 player-visible strings. Each pitch drawing title and text also
has a copy in the right pitch actuator (`robot-definitions.json`); the copies
change with them. The diagram title "FA-524-A / FA-524-B • split collar" names
both halves and stays. Approving these closes the "FA-524/529 lettering kept on
the pitch parts" deviation in the
[checklist](robot-workshop-playtest-checklist.md#frame-up-foot-build--2026-12-20).

**Drawer and part titles (20)**

| Old | New |
| --- | --- |
| FA-510 · Barrel | FA-510-A · Barrel |
| FA-511 · Front cap | FA-511-A · Front cap |
| FA-512 · Rear cap | FA-512-A · Rear cap |
| FA-513 · Motor with encoder | FA-513-A · Motor with encoder |
| FA-514 · Reduction gearbox | FA-514-A · Reduction gearbox |
| FA-515 · Clamp coupling | FA-515-A · Clamp coupling |
| FA-516 · Lead screw | FA-516-A · Lead screw |
| FA-517 · Travelling nut | FA-517-A · Travelling nut |
| FA-518 · Hollow output rod | FA-518-A · Hollow output rod |
| FA-519 · Front guide bushing | FA-519-A · Front guide bushing |
| FA-520 · Rod wiper | FA-520-A · Rod wiper |
| FA-521 · Antirotation key | FA-521-A · Antirotation key |
| FA-522 · Thrust bearing cartridge | FA-522-A · Thrust bearing cartridge |
| FA-523 · Bearing retainer | FA-523-A · Bearing retainer |
| FA-526 · Spherical eye bearing | FA-526-A · Spherical eye bearing |
| FA-527 · Eye retaining ring | FA-527-A · Eye retaining ring |
| FA-221 · Eye pin | FA-221-A · Eye pin |
| FA-222 · Pin keeper | FA-222-A · Pin keeper |
| FA-524-A · Receiver collar half / FA-524-B · Clearance collar half | FA-524-B · Receiver collar half / FA-524-A · Clearance collar half |
| FA-529-A · Rear cap gasket / FA-529-B · Front cap gasket | FA-529-B · Rear cap gasket / FA-529-A · Front cap gasket |

The last two rows are pairs, so this table covers 22 strings.

**Manual drawing titles (16)**

| Old | New |
| --- | --- |
| FA-514 → FA-513 | FA-514-A → FA-513-A |
| FA-515 • output shaft | FA-515-A • output shaft |
| FA-522 • fixture position | FA-522-A • fixture position |
| FA-516 into FA-515 • two clamps | FA-516-A into FA-515-A • two clamps |
| FA-523 • bearing face | FA-523-A • bearing face |
| FA-517 onto FA-516 | FA-517-A onto FA-516-A |
| FA-518 → FA-517 • open screw pockets | FA-518-A → FA-517-A • open screw pockets |
| FA-513 • rear fastening | FA-513-A • rear fastening |
| FA-523 • external screws | FA-523-A • external screws |
| FA-521 • rod slot | FA-521-A • rod slot |
| FA-521 • housing ears | FA-521-A • housing ears |
| FA-519 / FA-520 | FA-519-A / FA-520-A |
| FA-529-A • rear gasket | FA-529-B • rear gasket |
| FA-512 • rear cap | FA-512-A • rear cap |
| FA-511 • front cap | FA-511-A • front cap |
| FA-526 / FA-527 | FA-526-A / FA-527-A |

**Manual text (2)**

| Old | New |
| --- | --- |
| Put FA-513 (motor) in the preparation C fixture and mount the gearbox on it. | Put FA-513-A (motor) in the preparation C fixture and mount the gearbox on it. |
| Leave FA-515 unclamped for now. | Leave FA-515-A unclamped for now. |

The hall's pitch drawer faces show the same numbers through their family keys.
`pockets_workshop_test` checks that manual ids match storage labels; it moves
with them.

## 6. Equipment and layout

**Changes FA-02 geometry forces, in Phase 1.** All are data in
`author_workshop_blockout.py`, read from `sources.json`.

- **Jig jaws and beams move outboard by about 0.06–0.10 m.**
  - In the jaw zones (Y −300, +1000, +1650; Z 240–440), the FA-02 rails' outer
    faces sit at |X| 0.650, and the forefoot rails at up to 0.683. FA-01's sat at
    0.590.
  - The rear and toe jaws' inner faces are at 0.61, so they overlap the rails by
    40–73 mm.
  - FA-300/301 reach |X| 0.685 against the beams' 0.68.
  - `foot_rig_test` gains a check that the closed jaws clear the rails.
- **Toe carriage stops: unchanged.** STOW's clearance to the toe cap at A03
  drops from about 0.39 m to roughly 0.06–0.13 m, because FA-02's toe reaches
  Y 2460 against FA-01's 2200. Check it. Below 0.10 m, lengthen the STOW offset
  within the room the roll head leaves.
- **Sole support.**
  - The heel contacts still fall under the FA-02 heel pads: X ±0.43 against pads
    at X 0.025–0.695.
  - The FA-02 heel reaches Y −850, 90 mm past FA-01's −760. The end stops sit at
    about Y −780, inside the FA-02 heel, and move about 90 mm rearward.
- **Sole pallets, store and rest pads: no move.**
  - The 3.5 × 1.6 m plate, centred 0.80 m forward of the ankle, covers the FA-02
    sole: Y −0.95…2.55 against −0.85…2.44, X ±0.80 against ±0.695.
  - The store and rest pads sit under the plate.
  - A routine assertion holds both checks.
- **Crane cradle trip (C01).**
  - The FA-02 cradle is 1.37 × 1.67 m (FA-01: 1.24 × 1.31).
  - Its frame is the FA-01 origin (§3.1), so the trip's node and pose data
    barely move.
  - The magnetic points move to the post-top pads in the sources step's table.
  - The rack posts and contacts re-space to its feet.
- **Coarse foot boxes** in `equipment_clearance_test` come from `sources.json`.

**Foot Bay tidy, in Phase 4.** This is the old-rigs bug. The frame-up commit did
remove the turning fixture and the heel-pad builds. What still stands is the old
Foot Bay's dressing about 20 m west of the jig:
- its FOOT sign, corner marks, floor pad and lights;
- the 0.3 m ankle cradle rack;
- Workbenches 1–2 (stands A–D), where only the pitch actuator starts;
- the FOOT RIG panel, whose base overlaps the kit table.

```
now     x: -12       -6        0         6        12        18        24
z -8      [hall FA shelves + foot drawers]                     [R-arm store]
z  0      [WB1 ][WB2: pitch]                         [jig head]   [WB3 ][WB4 ]
z  2                                        [kit tbl][  jig   ]   [foot kit racks]
z  5                                        [FOOT RIG panel ⨯ table]  [FOOT JIG]
z  7.5    [cradle rack]   <- old "FOOT" bay: sign, marks, floor pad
z 12      [pallet rest][R-foot store]                 [ Limb Bay ...

after   (option A; positions are candidates for the layout page)
z  0      [WB1 ][WB2: pitch]  beside its drawers     [jig head]   [WB3 ][WB4 ]
z  2                             [cradle rack][kit tbl][  jig   ] [foot kit racks]
z  6.5                              [FOOT RIG panel]
          "Foot Bay" sign, marks and floor move to the jig, x ≈9…25, z ≈−1…8
z 12      [pallet rest][R-foot store]   right-foot staging, no bay dressing
```

- **In every option:**
  - The cradle rack moves west of the kit table. That keeps it out of the jig
    sweep (x ≥ 12.85) and off the carrier route, so C01 becomes a short trip
    inside the Foot Bay. Its page text ("from the Foot Bay") stays true.
  - The FOOT RIG panel moves south, off the kit table.
  - Dead pad code goes: `active_build = "pad_1"`, `PAD_HOME`.
- **A (recommended):** keep both workbenches until the Next 5 storage choice.
- **B:** keep WB2 beside the pitch drawers. Remove WB1 and the idle stands now.
  The supplied right-foot pads and pitch, staged on stands A–C at load
  (`supplied_progress.gd`), then stage on WB2 or mount directly.
- **C:** remove both benches. Move the pitch build and its drawers to the jig.
  That grows the separate foot kit area the user wants folded into FA storage.
- **No storage moves in A or B.** The switch adds no part families, and the
  decision says new or moved storage joins the existing FA storage. Drawer moves
  wait for the Next 5 choice (A or B there).
- This changes accepted and placed equipment, so Phase 4 starts with a layout
  page for the user (question 2).

## 7. Visual models

The foot leaves the registry, because its sources now *are* the models.
- **Registry.** Remove `foot-frame-left`, `foot-pitch-actuator` and
  `foot-shells-left` from `SOURCES` and `ORDER`, and delete their robot-look
  copies.
- **`TRUST_IDS`** becomes `{"hip-cylinder"}`.
- **`CROSSED`** is deleted. The pitch collar halves pair by id now that the game
  uses the model's ids.
- **`DEFERRED`** is deleted. The roll and forefoot actuators are sources.
- **Code that goes with them:** the `"foot"` space default, the foot reasons and
  the deferred status.
- **Materials.** `load_foot` gives FA-02 meshes the kit materials as it re-bases
  them, so stock, ghosts and installed parts look as they do through the
  registry today.
- **Right foot.**
  - R- sources reflect the finished, framed FA-02 meshes
    (`mirrored_sources.gd`), so no registry mirror entries are needed.
  - Phase 3 adds FA-400–405 to `right_foot_context`, mirrored and visual-only,
    as FA-103-L already is. Their shell screws are already listed.
  - The right foot is context, not stock, so no -R part numbers are needed.
    `left_only_families` already exempts the `-L` families.
  - The shells get collision through the base-family match.
  - The spreader legs at |x| 0.875 already clear the 0.73 m shell width.
- **Considered and rejected:** keeping a registry that maps 1:1 over FA-02
  "blockout" copies. It loads the same meshes twice and adds a pairing step with
  nothing to pair.
- The hip and leg registry entries are unchanged.

## 8. Tests

**Changed, routine.**
- `foot_build_content_test`: ids, plus the set checks below.
- `foot_rig_test`: jaws, sole end stops, STOW clearance and the cradle trip.
- `leg_content_test`: FA-02 loader and washer-fit ids from the map, for example
  W-12`__001` → its 3001+ id. FA-605-L geometry in its part frame.
- `part_variants_test`: compare transformed geometry, because FA-02 copies share
  one mesh.
- `parts_hall_test`: loader; `source_poses` removed; W-12`__073` re-pointed;
  actuator motors resting on worktops.
- `visual_models_test`: the posed-pitch check goes; registry without the foot.
- `test_visual_model_rules`: drop the `CROSSED`/`DEFERRED` cases.
- **Tests that pin the old numbers:** `pitch_model_test`,
  `pockets_workshop_test` and `pitch_build_test`.
- `eye_bearing_access_test`: `sight_depth` re-tuned on the FA-02 housing box.
- `equipment_clearance_test`: foot boxes and jaws.
- `robot_content_test`: part numbers.
- `crane_policy_test`, `manual_objectives_test` and `manual_completion_test`:
  wherever they pin C01 data.
- `source_assets`: drop the FA-01 merge cases.
- No new save test is needed: `save_roundtrip_test` already rejects unknown
  identities.

**Retired.**
- `pitch_interface_test`. It checks FA-01 bores at the old eye and hashes
  `foot-fa01.glb`. An FA-02 clevis and pin bore check returns with 08a (Phase 2).
- `merge_pitch_meshes.py` and its `test_source_assets` cases.
- `pitch_visual_review.gd` and `build_pitch_review_gallery.py` (FA-01 review
  tools).

**Diagnostics** (loader updates only; run on request): `foot_render_test`,
`mirrored_leg_content_test` (Phase 3) and `stage_sequence_test`.

**New routine checks.**
1. **`tests/test_foot_sources.py`** (Python, about 1 s, classified ROUTINE in
   `tools/test_inventory.py`):
   - `fa02_identity_map.py --check` and `author_foot_sources.py --check`;
   - **every source origin lies within its part's bounds**;
   - every FA-02 instance is in exactly one GLB and is a game source, and every
     game foot source is an FA-02 instance or a pending id;
   - `pending.glb` equals the map's pending ids minus the model ids.
2. **`foot_build_content_test` additions:**
   - installed pose sources plus the leg-owned ids equal all foot sources (set
     equality);
   - every bolt and washer slot pair is one FA-02 stack;
   - page slot counts equal a snapshot taken from main before Phase 1.
3. **`workshop_smoke_test`:** the booted foot sources equal `sources.json`, and
   no content has `source_poses`.
4. **`foot_rig_test`:**
   - the closed jaws clear the rails;
   - the sole end stops clear the FA-02 heel;
   - STOW clears the toe cap;
   - the pallet plate covers every FA-02 pad.
5. **Phase 3:** the right-foot context holds the mirrored shells and collars,
   with shell collision (built in `workshop_smoke_test`).

## 9. Phases

Each phase merges on its own with the routine suite green
(`run_regressions.py`). Diagnostics run only when the user asks.

| Phase | Content | Agent time | Start / gate |
| --- | --- | ---: | --- |
| 0. Data and contracts | Task list below. New files only, plus one line in `test_inventory.py`; the game loads nothing new. | 1–1.5 d | Now. It touches no file that leg rig pass 2 touches. |
| 1. Identity switch | §3 authors and loader with part frames; part images and headless import; the forced equipment data (§6); foot registry removal; the §5 strings (after question 1); §8 test changes, retirements and new checks; `foot-fa01.glb` deleted. D01 stays as shipped, and the right foot gets no shells yet. | 4.5–5.5 d | **After leg rig pass 2 merges.** That branch edits `foot_carrier.gd`, the foot rig Next/Back, `author_leg_prototype.py`, `robot-definitions.json`, `foot_rig_test.gd` and the manual scripts, all of which this phase regenerates or edits. Rebase the test edits late over the test-speed work on main. |
| 2. 08a arrival, with D01 upward | §2's 08a data: ring and adapter roots, prop stops, adapter stand, ring-clevis offsets. D01 upward with the modelled FA-220-A and the 08a Opus bolts. The bore check returns. **No interim block.** | 1–1.5 d | When 08a Astra and Opus are accepted (Astra 08a launches 2026-12-22). Awaiting playtest. |
| 3. Right-foot shells | Mirrored FA-400–405 in the right-foot context; collision; spreader, pallet and store clearance. | 0.5 d | After Phase 1. Can ride with it. |
| 4. Foot Bay tidy | Layout page, then §6's moves for the chosen option, and the pad-code cleanup. | 1–1.5 d | After question 2 and leg rig pass 2. User approval (accepted equipment). |
| 5. 08b arrival | §2's 08b data. The identity test shrinks to the pending-id contract. | 0.5–1 d | When 08b Astra and Opus are accepted. Built 2026-12-23; awaiting playtest. |

Total: about 8.5–11.5 agent-days. Phases 0, 1, 3 and 4 are about 7–9; the two
arrivals add 1.5–2.5. The pose overlay was 4–5 days. The switch costs more
because every author and fixture changes, and the part frames add a step. It
leaves one identity and one pose representation.

**Phase 0 tasks** (one agent, one commit, routine suite green):
1. **`game/workshop/tools/fa02_identity_map.py [--check]`** writes
   `models/foot-fa02/identity-map.csv`.
   - **Inputs:** `models/foot-fa01/output/parts-manifest.json` (ids, owners,
     `paired_instance_id`, `assembled_position_m`, `hardware_use`, `actuator`)
     and the extras of `models/foot-fa02/output/foot-fa02-*.glb`.
   - **Rules:** §1, holes first.
   - **Columns:** §1, with `glb` pre-filled for pending ids from §2's table.
   - **Asserts:** §1's list. Cross-check its pending rows against the ids in
     the four ankle briefs.
   - Start from the reviewer's scratch `buildmap.py`, but pair by stack.
2. **`game/workshop/tools/author_foot_sources.py [--check]`** writes
   `game/workshop/assets/foot-fa02/sources.json` and `pending.glb`.
   - **Inputs:** `FOOT_GLBS` (the frame, shells and actuators GLBs; core, mounts
     and hardware once accepted, §2) and the map's pending ids.
   - **Part frames:** the §3.1 rule, with the bench-root bases and the
     origin-in-bounds assert.
   - **Data tables:** harness from `wiring_fix.py` `ORDER`; FA-103-L crane
     points measured once from the FA-02 mesh.
   - **`pending.glb`:** FA-01 meshes from
     `models/foot-fa01/output/foot-fa01-assembled.glb`, with the §2 rigid poses
     baked into node transforms. Nodes are named by bare id. Reuse the GLB
     reader and writer in `merge_pitch_meshes.py`.
   - **Overlap report:** pending parts against FA-02 parts, every overlap over 5
     mm. Printed only; it doesn't fail.
   - **Model copies wait for Phase 1.** The robot-look copies are already
     imported.
   - Run the headless import for `pending.glb`.
3. **`game/workshop/tests/test_foot_sources.py`** runs both `--check`s and
   asserts the origins lie inside their bounds. Classify it ROUTINE in
   `tools/test_inventory.py`.
4. Nothing else changes in Phase 0: no author, loader or content file.

**Phase 0 built (2026-12-22).** `tools/fa02_identity_map.py`,
`tools/author_foot_sources.py`, `models/foot-fa02/identity-map.csv`,
`assets/foot-fa02/sources.json` and `pending.glb` (imported), routine
`tests/test_foot_sources.py`, and the shared GLB reader and writer
`tools/glb_io.py`, which `merge_pitch_meshes.py` now imports, so Phase 1 can
retire that file freely. Where it differs from the tasks above:
- **Placeholder meshes** come from `assets/foot-fa01.glb`, not
  `foot-fa01-assembled.glb`. The assembled GLB is gitignored, and it predates
  the pitch interface revision of FA-200 and the pitch clevis stacks (18
  pending ids). After Phase 1 deletes `foot-fa01.glb`, the step rebuilds
  `pending.glb` from itself: each node keeps its FA-01 translation in its
  extras. `--check` proves the self-rebuild is byte-identical.
- **Crane points** are FA-103-L's two cheek-top pads, flat 122 × 142 at Z 1150
  over the pitch pins (X ±515). The four post tops at Z 1476 are open channel
  sections, not pads. Phase 1 confirms the choice.
- **Frames.** The origin test uses the part's own box in its frame basis. On
  that test 552 FA-02 nodes keep their origin, 22 take the FA-01 origin and 45
  the bounds centre. The 554 above used a looser world box.
- **Hole pairing.** Within an (owner, kind) group, holes pair by least total
  distance (0.1 mm steps). FA-02 turned several 4-bolt patterns 45°, and a
  greedy pass split them.
- **Heel-pad ids** stay `same` as §1 says, but FA-02 numbers each pad's holes
  in another order. For example, H-24120`__002` moves from FA-01's front-outer
  hole to FA-02's rear-inner one, and its sleeve follows.
- **Model GLBs count only once accepted.** `ACCEPTED_MODEL_GLBS` starts empty:
  none of core, mounts or hardware is accepted yet. Accepting one is the
  single reviewed commit in §2, step 1.
- **Placeholder clashes, expected until 08a and 08b land.** The FA-01
  placeholders sit where FA-01 put them, so these pairs show interpenetrating
  in game. 51 pairs reach more than 5 mm into each other (run
  `author_foot_sources.py --overlaps` for the list):

  | FA-02 part | Placeholders inside it | Pairs |
  | --- | --- | ---: |
  | FA-103-L cradle | clevis A, pitch pin caps ×2 and 4 cap bolts, stops A/B and 2 stop bolts, the A clevis bolts ×2, the A keeper bolt | 14 |
  | Roll actuator, base end (barrel, rear cap, motor, gearbox, eye housing, bearing, ring, gasket, 6 fasteners) | roll clevis C | 14 |
  | Roll eye housing FA-525`__004` | roll clevis D | 1 |
  | Forefoot actuator, base end (barrel, rear cap, motor, gearbox, eye housing, bearing, gasket, 9 fasteners) | forefoot clevis E, moved +140 mm | 16 |
  | FA-102 | stop E and 1 of its bolts, the E clevis bolts ×2 | 4 |
  | FA-106 | the F clevis bolts ×2 | 2 |

**Phase 1 built (2026-12-22), awaiting playtest.** The game's foot is FA-02:
every author reads `assets/foot-fa02/sources.json` (Python `tools/foot_sources.py`,
Godot `scripts/foot_sources.gd`), and `foot-fa01.glb` is deleted. Where it
differs from the tasks above, or adds to them:
- **Model copies.** `author_foot_sources.py` is the chain's first step. It copies
  the frame, shells and actuator GLBs byte for byte into `assets/foot-fa02/`
  (the `robot-look/foot-*.glb` files moved there by `git mv`), and `--check`
  rejects any stray GLB there. `pending.glb` now rebuilds from itself.
  Records also carry each actuator's letter (P/R/F) and its eyes.
- **Pitch.** Connections come from the FA-02 stacks by owner. FA-510's 6
  stacks split by axial station: the 4 at the base end hold the motor, the 2
  others the retainer. The slot graph is unchanged. The only differences from main are the
  §5 strings, the FA-524 Clearance/Receiver labels (now per FA-02), part
  families and instance order. `source_poses`, `apply_source_poses` and
  `context_storage_families` are gone. Diagram offsets follow each part's hole
  axis; all 54 are within 2 mm of the old ones.
- **Roll and forefoot twins** pair by role within each family, and their stacks
  by order (axial band, then angle), not by nearest hole: FA-02 holes sit 25–160
  mm off the pitch's. Every cloned slot is asserted onto its twin's page.
- **Page part lists** match a snapshot taken from main before the switch (now
  pinned in `foot_build_content_test`). Foot kit drawers keep their places; the
  letters on the roll and forefoot collar and eye drawers follow FA-02
  (FA-524/529 C–F), and S-12050 moves two drawers right, after H-36140.
- **FA-605-L** follows the 07c route, which the leg author reads from
  `wiring_fix.py` (`fa02_identity_map.harness_route`; the script is parsed,
  not run). The plug is parked at foot (343, 15…103, 1410) mm, looking
  rearward. The shin's socket follows it, and its stay now leaves the inboard
  side (`leg_content_test` found the old stay crossing the plug).
- **Equipment** (§6; `author_workshop_blockout.py` asserts each):
  - Rear jaws x 0.66 → 0.732: 12 mm off whatever reaches furthest out in
    their boxes while they are closed, measured on clipped meshes. At the
    forward station that is FA-102's end brackets (|x| 0.670 over Y 320–450),
    so the jaws stand 32 mm off the rails' outer faces (0.712 cut 5 mm into
    FA-102; review). Toe jaws 0.66 → 0.764 (12 mm off the FA-104 rails), toe
    carriage bar 1.56 → 1.585 m.
  - Clamp beams x 0.74 → 0.7525, width 0.12 → 0.095. Inner face 0.705 (10 mm
    off the sole parts), outer face 0.80, the sole pallet's edge. Moving them
    outboard whole put the beams in the path of the pallet's lift lugs when the
    sole support rises.
  - STOW 1.05 → 1.20 m. The toe cap clearance goes from 0.06 m to 0.21 m,
    and STOW still clears the roll head.
  - Sole support end stops 90 mm rearward (z 1.48 → 1.57), 10 mm behind the
    FA-02 heel, measured in each stop's own x band and height. There the heel
    pads end in one flat quad each (X 117–603 at Y −850), so a vertex-only
    measure misses it.
  - C01: the magnets moved from x −0.41 / +0.47, y 0.70 to the cheek-top pads
    at x −0.485 / +0.545, y 0.38 (cradle frame). The rack contacts moved under the four
    FA-02 feet (within 5 mm of the old ones). The ride lamps moved with the
    pads. The beam rides 0.17 m over the post tops, and the cables are 0.44 m
    clear of the posts. The lift and route heights are unchanged.
  - The pallet, store and rest pads don't move (asserted).
- **5 mm continuity** (`test_foot_sources.py`): build homes, the C01 receiver
  pose (14.07, 1.32, 4.926), the leg's foot dock (snap (0, 0.8, −0.7) on
  FA-201) and the frames that place them are unchanged (0 mm). The bench
  actuator roots rest on their worktops: pitch 1 mm over, roll 22 mm, forefoot
  13 mm (FA-01: 0, 16 and 22 mm).
- **Registry.** The foot is out of `visual-models.json`
  (`TRUST_IDS = {"hip-cylinder"}`; `CROSSED`/`DEFERRED` gone).
- **Part images.** 116 foot PNGs were re-rendered from the FA-02 meshes in
  their frames. A kind whose instance is still a placeholder draws a modelled
  FA-02 instance of the same kind when there is one, so the shared hardware
  drawers (H-12030, H-24060, H-24070, W-12, W-24) show FA-02 hardware. The
  pending parts' own images are unchanged.
- **Collision (review).** FA-104-A/B, FA-105 and FA-106 author `collision_shapes`:
  a few boxes each, every box the tight fit of the part's own surface inside a
  coarse region of its part frame (`foot_sources.fitted_box`). Their
  bounds-box fallback buried the F10, F14 and F15 aim points (0–3 of about
  450 viewpoints). The F14/F15 M36 × 140 bolts aim at their heads: their mesh
  centre is 59 mm down the shank, and on main they were already buried.
- **Heel pad sleeve targets** (`assembly-definitions.json`, mirrored into
  `right_heel_pad`) sit on their own FA-02 sleeves' bores. They are unused
  today.
- **Tests.** New: `foot_aim_visibility_test` (routine, staged from the foot
  boundary, about 8 s). It runs the four foot stages page by page, and before
  each connection is filled it samples 96 viewpoints through the real sight
  check; under 5 % fails. Before the collision fix it failed on exactly the
  review's 21 F10, F14 and F15 aim points. On main's FA-01 foot it fails only
  on the four F14 bolts. Known and listed: the FA-204 pitch-pin caps (FA-01
  placeholders inside FA-103-L, buried on main too; Phase 2). Changed:
  `foot_build_content_test` (set equality, stacks, page snapshot),
  `foot_rig_test` (jaws, beams, STOW, end stops, pallet; the closed rear jaws
  against every installed part's triangles at three points of the build),
  `workshop_smoke_test` (booted sources = `sources.json`, no pose overlay),
  `equipment_clearance_test` (coarse foot boxes hold every FA-02 source),
  `leg_content_test` (FA-02 washers, 43.2/23.5 mm across the flats of their
  polygonal rims, and FA-605-L in its frame), `part_variants_test` (part-frame
  geometry; the two FA-528 sensors differ in their routed cables and stay one
  part), `parts_hall_test`, `visual_models_test`, `manual_objectives_test`,
  `source_assets` and `test_foot_sources` (continuity, heel pad targets). Retired: `pitch_interface_test`, `merge_pitch_meshes.py`,
  `pitch_visual_review.gd`, `build_pitch_review_gallery.py` and
  `tools/pitch_review.gd`.
- **Not in Phase 1:** D01 upward (Phase 2), right-foot shells (Phase 3) and the
  Foot Bay tidy (Phase 4, option A). No new player strings beyond §5. Old
  saves are discarded.

**Phase 2 built (2026-12-22), awaiting playtest.** 08a (Astra core and Opus
hardware, accepted at 4 in review r2) is in the game. Where it differs from
§2 and §4, or adds to them:
- **Accepted.** `ACCEPTED_MODEL_GLBS` lists core and hardware: 57 ids, and
  `pending.glb` drops from 126 to 69. The map is unchanged. FA-200, FA-201
  and clevises A and B have their node origins at the foot origin, so they
  take the FA-01 origin and their frames don't move; D takes its bounds centre
  (101 mm from FA-01's). Homes, the C01 receiver and the leg's foot dock hold
  (continuity test). Part numbers and drawer images ask
  `foot_sources.placeholder()` (still drawn by `pending.glb`), not
  `pending()` (pending at the switch). The numbers come out the same.
- **Synced to the 08b simple parts** (c605995, Opus: re-exported frame, core
  and hardware). The accepted hardware GLB now also brings the 08b eye pins,
  keepers and fasteners: 109 pending ids are modelled. `pending.glb` holds 17
  placeholders: clevises C, E and F, the six stops, and the leg-owned flange
  washers and bolts (W-36, H-36090). `foot-fa02-mounts.glb` stays unaccepted,
  and no id is in both `pending.glb` and an accepted GLB (`test_foot_sources`).
- **Core prop.** The FA-02 cradle (since Phase 1) has two cross beams under the
  ring (|Y| 0.18–0.43, top Z642), and the rear rails' inner lugs reach
  |X| 0.325. The 0.7 m square pad crossed both and cut 9 mm into the roll stop
  bolts' placeholders at the pin line. The prop is now a 0.63 × 0.265 m plate
  on a 0.25 m column, with five posts:
  - two under the ring's side members (Z940);
  - two under the rear of its roll stop ears (Z820), clear of the stops that
    bolt under the ears' front;
  - one under FA-201's roll tab (Z756).

  The design asks for three ring pads; inside that opening the ring offers only
  those four spots, and the side posts are 20 mm wide. Pin line 1.268 → 1.49 m,
  PREP 1.74 m. `author_workshop_blockout.py` asserts the contacts and sweeps:
  from RETRACTED to the pin line, 10 mm off everything fitted while the prop
  stands; on to PREP, clear of the frame, cradle and pitch stops.
- **Adapter stand.** FA-201 and its bushings reach 0.541 m from the stand's
  centre (the FA-201 frame); D reaches 0.596 m. D stays at K11 (asserted). The
  design's BA01 puts D on the stand; 08a measured the fit as 539.67 mm of
  radius about the adapter's axis, not about the stand's centre.
- **Kit-table homes** (after Phase 4 put them back on the table): the ring and
  adapter now rest on its 0.80 m top, 1 mm over, from their FA-02 undersides.
  The ring moved 0.86 → 0.958 m (it had sunk 97 mm into the table, and FA-01's
  131 mm); the adapter 1.12 → 1.13 m (it was 9 mm into the table). Their
  frames are unchanged; `test_foot_sources` checks they rest on the table.
  The adapter also moves 0.15 m along the table (z 4.9 → 4.75). Its clevis D
  bracket reaches 0.34 m behind its frame (z 5.24, top 1.43 m), where C01's
  empty spreader bar steps down beside the jig (from z about 5.13, down to
  1.36 m): `crane_ride_clearance_test` stopped on it. Now 4 cm clear; the
  forefoot rail ends at z 4.11. Not changed: the forefoot rail's home (y 0.86)
  still sinks it 60 mm into the table (Phase 1/4 value).
- **D01.** Clevis A aims at its mesh centre. Its bolts and washers aim half
  their height up their hole axes, heads down. All 18 mounting aims now come
  from the models in `author_pitch_actuator.py`. The drawing looks up from
  inboard and behind, and the bolts back out downward. The goal text stays.
- **B rides in on the actuator.** The pitch bench gains a "Ring clevis" page
  after the rod eye: B, the rod pin, keeper, washer and screw. It is a patch on
  `pitch_actuator` in `foot-build-definitions.json` (`add_slots`,
  `manual_replace`, `manual_append` and the prepared milestone). The manual
  chapter puts it just before D02.
  - K08 keeps clevis C only ("Roll ring clevis").
  - D02: seat the actuator, bolt B down into the ring, then the base pin,
    keeper and screw through the Ø92 port.
  - The pitch mount no longer needs B first.
  - B's slot has four collision boxes inside the bench stand's 0.55 m sphere.
    Its bounds box reached 0.569 m; the boxes shave up to 7 mm off its
    chamfered land corner.
  - The prepared right foot keeps the old composition, because its recipe
    reflects the unpatched pitch actuator.
- **K03.** FA-103-L's bounds box filled the space between the cheeks and buried
  the bushings at PREP. The cradle now has 18 fitted collision boxes
  (`COLLISION_REGIONS`). `foot_aim_visibility_test` has no known exceptions.
- **Leg aims on the adapter (review fix).** The 08a FA-201's bounds box
  reaches 22–43 mm above its flange top, to its roll tab and centre boss. The
  prepared right foot's mirrored context built its colliders from mesh
  bounds, so the right leg's four W-36 seats (22 mm inside) and the parked
  FA-605 plug (24 mm inside) sat in `R-FA-201`. Their aims fell from 0.5–0.7
  of clear viewpoints to 0.02–0.07 ("Secure the ankle flange", "Connect the
  shin disconnect"). The left leg passed only because the foot is its
  receiving body, which the sight check sees through.
  - FA-201 has eight fitted boxes that hold every vertex (asserted).
  - `_mirror_foot_context` (`workshop_world.gd`) uses each left part's authored
    `collision_shapes`, reflected in X, so the right foot's FA-104, 105, 106
    and 201 get the left's fitted boxes. FA-103 and FA-200 keep their exact
    mesh colliders (`context_collision` "mesh"; commit 1e35d5e's message
    wrongly lists FA-103 among the fitted ones). Parts without authored shapes
    keep their mirrored bounds box: FA-100, 101, 102, 300, 301, 303 and 304.
    The review's audit of all 27 right-leg connections found none of them
    enclosing an aim.
  - New routine tests `leg_aim_visibility_test` (left leg, staged from
    `left_leg_build`) and `leg_aim_visibility_right_test` (right leg, staged
    from `right_leg_build`): the ankle washers and bolts and the plug, which
    must be seen from at least 5% of clear viewpoints and lie outside every
    foot solid. After the fix the right leg's W-36 seats score 0.51–0.68, its
    bolts 0.69–0.75 and the plug 0.65; the left leg's connections 0.83–0.96.
    Without the fix they fail on all ten washers and plugs, left and right.
- **Bore check** (`test_foot_sources.PitchMountBores`, routine):
  - each clevis's two Ø50 ear bores and its pin lie on one line through the
    eye, and the shank (r 24.9) runs in them;
  - the keeper screws sit on their Ø12.4 taps and keepers, the clevis bolts
    on their Ø26 holes, and B's bolts on FA-200's Ø24 taps.

  FA-103 carries no hole records, so A's bolts are checked only against A.
- **Placeholder clashes.** The 08a pairs are gone (clevis A, the caps and cap
  bolts, A's bolts and keeper bolt in FA-103-L; clevis D in FA-525`__004`).
  After the 08b simple-parts sync, 45 pairs remain
  (`author_foot_sources.py --overlaps`), each with one of the 17
  placeholders:
  - clevis C (16): the roll actuator's base end, FA-200 and C's keeper
    screw;
  - clevis E (17): the forefoot actuator's base end and E's keeper screw;
  - clevis F (3): its keeper screw and its two modelled bolts;
  - the stops (8): FA-103-L and FA-102, and the modelled stop bolts now in
    their FA-02 holes;
  - the leg-owned flange bolt H-36090`__003` in FA-201 (1): FA-02's tap is
    54 deep, and under that one hole the FA-01 M36 × 90 runs into solid
    adapter. It waits for the leg-owned Opus pass.

  Before the sync it was 44, with C's two bolts against FA-200 instead of
  the stop-bolt pairs.
- **Saves.** The foot and pitch actuator slots changed, so old saves are
  discarded by the existing check.
- **Player text, approved by the user 2026-12-22** (checklist): K08's title
  and goal, the bench page's title and goal, its drawing title, and D02's
  goal.

**Phase 3 built (2026-12-22), awaiting playtest.** The prepared right foot
wears the FA-02 shells (user, 2026-12-22: "mirror the shells"). Where it
differs from §7, or adds to it:
- **Content.** `author_foot_build.py` drops the hidden-family filter:
  `right_foot_context` now lists every foot source the right foot's own
  slots don't hold, 576 → 601 ids: FA-400, FA-401-L, FA-402, FA-403-L,
  FA-404-L and the 20 FA-405 collars (asserted). Their 20 S-12050 screws and
  washers were already listed. No -R numbers: context, not stock.
- **Look.** `_mirror_foot_context` needed no change: `MirroredSources`
  reflects each finished FA-02 mesh in X, reverses its winding (every LOD
  too) and keeps its kit surface materials. `workshop_smoke_test` checks
  that all 25 are shown, each the left mesh reflected, in the same finish,
  with its faces agreeing with their normals as on the left (no inside-out
  faces).
- **Collision.** The five shells take their mirrored bounds box
  (`FOOT_COLLIDER_FAMILIES`, no authored shapes); the collars none
  (smoke-tested). No shell box holds a right-leg aim point
  (`leg_aim_visibility_right_test`). The boxes cost viewpoints, mostly the
  ankle guards' (Y up to 1.6 at |X| 0.67–0.73) and the plate's: the W-36
  seats score 0.43–0.62 (0.51–0.68 before), the bolts 0.53–0.66
  (0.69–0.75), the plug 0.43 (0.65). The ankle brace handles stay at
  0.77–0.83 (0.79–0.84), the magnetic connectors and toe clamp controls are
  unchanged (scratch probe over every control and slot within 2.5 m, shells
  on and off).
- **Clearance** (scratch probe, grown-box ladder on the shell boxes; the
  left foot's installed shells, measured the same way on the foot rig, the
  leg rig seat, under the foot clamp and docked, give the same bands):
  - pallet #2 at its store and on the spreader: lugs over 0.10 m, plate,
    pins and stand over 0.20 m; lifted: nothing within 0.30 m;
  - spreader: its legs (0.025 m cables at |x| 0.875) are 0.13 m outside
    the shells' 0.73 m;
  - foot rig, then the leg rig seat: lugs over 0.10 m, the sole end stops
    over 0.20 m;
  - foot clamp in: the tailstock arms over 0.20 m;
  - docked (travel into the gantry, rise into the hip, lower front
    closed): no gantry or hip-side solid within 0.30 m.
  `crane_ride_clearance_test` still rides `right_foot` and `empty_pallet`.
- **Found, pre-existing, on both feet (checklist; corrected in review):**
  the engaged ankle braces' lower contact pads, elbows and crossarms sit up
  to 60 mm inside the FA-02 rear rails (FA-100, outer face 0.65) and
  FA-101, and the upright lock link (|x| 0.68 in the leg frame) passes
  through FA-103, the upper foot plate, the ankle guards and collar
  FA-405__016/020 with its screw. The left foot has done this since
  Phase 1. The user approved a resize (2026-12-22: pads out about 60 mm,
  link and handle out about 90 mm), built on its own branch.
- **Cost.** +26,128 triangles at LOD0 on the right foot (5 shells 21,008,
  20 collars 5,120; the collars share one reflected mesh), +25 mesh
  instances, batched with the rest of its context (`assembly_render_group`).
  The right foot's context goes from about 496k to 522k triangles.
- **Saves.** Context is not saved: no shape change, and old saves stay.
- **Strings:** none.

**Phase 4 built (2026-12-22), option A, awaiting playtest.** The user chose
option A without a separate layout page; the coordinates below are the
layout. All of it is data in `author_workshop_blockout.py`, which asserts
it (`foot_bay_audit`).
- **Foot Bay** (`FOOT_BAY`): floor pad, corner marks and roof light (one:
  `hangar_dressing` doubles a light only past 2.5:1) cover x 8.85–24.95, z
  1.15–7.7, between the bays around it: bulky to x 8.75, arm parking to z
  1.05, limb from z 7.8. The east edge runs 5 cm under the east crane
  column's base (x 24.9–25.7, z 0.6–1.4), and the last kit rack (x 24.4–25.0)
  overhangs it by 5 cm. Before, the pad was x −11.5…−3.5, z 5…16. No two bay
  pads overlap (asserted).
- **FOOT sign:** the cradle rack fills the bay's north-west corner, where the
  bay-sign rule (x0 + 0.9, z0 + 0.1, facing +z) would put the sign 0.3 m in
  front of the cradle. It stands instead on the rack's west face, facing west
  (layout signs take an optional `yaw`). The text is unchanged.
- **Cradle rack** (`CRADLE_PAD`, the FA-103-L frame): (−7.03, 7.3) → (9.55,
  2.2). Its footprint x 8.90–10.27, z 1.58–3.25 sits inside the bay, west of
  the jig sweep (x 12.85) and the carrier route, with 0.98 m to the kit
  table. C01's carry drops from 23.5 m to 7.2 m; the receiver is unchanged.
  The ride deck finds clear floor at the pickup, 0.5 m or more from the hip's
  heavy-part rack stands and 0.25 m or more from the loads on them (the lean
  cradle is 0.31 m away; asserted).
- **FOOT RIG panel:** z 5.3 → 6.255 (base z 5.43–7.08), in line with the
  kit table and 3 cm past its end, so no slot opens between them; its buttons
  still face west over the sole support. Review fix: at first it stood at z
  6.7, leaving a 0.475 m slot at the table's end (narrower than the 0.52 m
  player) and putting the walk round its south end to the tailstock's Foot
  clamp through the LIMB sign plate (z 7.9). Now that walk passes 0.8 m clear
  of the sign: 1.8 m from the panel's front to the clamp (1.5 m before Phase
  4). `foot_bay_audit` asserts every gap round the panels is closed (< 5 cm)
  or a 0.75 m walkway, signs included.
- **Kit-table homes:** `author_foot_build.py` places the ring, forefoot and
  adapter along the kit table from the layout (z 2.75, 3.85, 4.9). Revision
  3.2 had moved the table 1.70 m and left them at 4.45, 5.55 and 6.6, so the
  adapter fell to the floor and the forefoot rail hung over the end.
  `test_foot_sources` pins the new homes.
- **C01 ride fix** (route check; it predates Phase 4): the trip could not be
  ridden. The ride kept the prepared foot's deck_y −2.12, so the deck went
  0.64 m under the floor at the pickup. The fixed 0.80 m source height of
  routes without a rig clearance also rested the empty spreader on the post
  tops. Now the task has `rig_clearance` 0.5, so the beam rides 0.50 m over
  the pads, centred over them, at pickup and seat (0.88 m over the frame, as
  the receiver was). deck_y is −1.40, putting the deck 0.16 m up at the
  pickup and 0.80 m at the jig. Offset 3.9 keeps the landed deck 0.23 m off
  the panel and 0.25 m off the kit table. `crane_ride_clearance_test`
  (routine) rides it end to end, every free leg flown with swept moves.
- **Right foot and empty pallet rides** (review; pre-existing): both hung the
  platform 4.55 m east of the foot rig, into the fa-102/fa-106 kit bays (x
  17.63–18.19), so the empty pallet's pickup stalled and the right foot's
  seated deck stood in the shelves. The middle kit rows now stand back to
  back (x 20.7–21.3 and 21.3–21.9; they were 20.0–20.6 and 22.4–23.0, with a
  dead 1.8 m between their backs), which widens both kit aisles to 2.5 m
  (x 18.2–20.7 and 21.9–24.4; they were 1.8 and 1.4 m). Both rides hang the
  platform 5.35 m east, in the first aisle's middle, 0.45 m off each row
  (`right_foot_ride` asserts 0.4 m). Each was ridden once in its stage.
- **Ride clearance check** (review): `crane_ride_clearance_test` runs every
  ridden route's platform sweep at the end of the dock glide, the end of the
  landing glide and the seat, in the foot stage's world. It catches C01's
  old data, the empty pallet and the right foot. It also found pre-existing
  blocks outside the Foot Bay, listed in its KNOWN table and the checklist:
  the backpack and three head pickups under the hip gallery's east deck,
  hip_bearing and hip_lean over the socket stands, the head crown's landing,
  and four seats (shin, fork, right shin, head baseplate to fixture). Its
  other KNOWN entries are blocked only in this stage's world. The foot, leg
  and hip ones were fixed later the same day, each trip judged in its own
  stage ([checklist](robot-workshop-playtest-checklist.md#crane-ride-clearance-foot-legs-and-hip--2026-12-22)).
- **Dead pad code removed:** `active_build = "pad_1"` (`workshop.gd`,
  `supplied_progress.gd`) and `PAD_HOME` (`workshop_world.gd`).
- **Unchanged:** Workbenches 1–2, all storage, the right-foot store and the
  empty-pallet rest (right-foot staging, no bay dressing).
- **Strings:** none new. Two right-leg goals named the Foot Bay for places
  outside it. The user approved new ones (2026-12-22), now in the game:
  "Deliver the foot" reads "Crane the finished foot from its store onto the
  foot rig." and "Empty pallet" "Crane the empty pallet from the foot rig to
  its rest beside the right foot." C01's "from the Foot Bay" stays true.

**Phase 5 built (2026-12-23), awaiting playtest.** 08b (Astra mounts,
accepted at 4 in review r1; the Opus hardware came with the Phase 2 sync) is
in the game. Where it differs from §2 and §4, or adds to them:
- **Accepted.** `ACCEPTED_MODEL_GLBS` lists core, mounts and hardware: every
  model GLB. `pending.glb` drops from 17 to 8 placeholders, all leg-owned:
  W-36`__021–024` and H-36090`__001–004`, which wait for their own Opus pass.
  The map is unchanged.
- **Frames.** All nine 08b ids keep their node origins (inside their parts).
  The frames move 21–266 mm from the placeholders': stop E most (it now hangs
  under FA-102, below the axle), clevis E 157 mm (onto its Z440 boss). Part
  numbers and titles are unchanged (the design list's letters equal the
  models' `part_id`s). The nine part images are re-rendered from the models.
  No home, kit slot, crane datum or layout value moves: the layout and the
  other authors' outputs regenerate byte-identical, and `foot-build-content.json`
  only gains the mounts GLB in `foot_glbs`. The core prop's sweep assert, which
  runs against every part fitted while it stands, passes against the modelled
  roll stops and clevis C.
- **Identity test.** `fa02_identity_map.py --check` is the pending-id contract
  over the checked-in table: every id a FOOT_GLBS GLB supplies is in it once,
  in the GLB its row names, with its owner and stack partner; no row's id is
  missing from its GLB; and the ids no GLB supplies are exactly
  `STILL_PENDING`, drawn by `pending.glb`. It no longer reads the FA-01
  manifest. The full FA-01 → FA-02 rebuild and its §1 asserts stay as
  `--audit` (passes). `test_foot_sources` gains `PendingIdContract`: the
  listed set, and refusals for a renamed, dropped, newly modelled or moved id.
- **Pages** (the 08b doc fixes, a0ddfc6):
  - **H06:** FA-220-F carries no lever, and the stops bear on FA-106 (E under
    the axle, F on its pad at 30°). The stops no longer wait for the lever
    clevis (their `requires_state` and refusal are gone; the forefoot actuator
    keeps both at D06). `build-steps.csv` H06 follows H05 only (it listed
    H02). New goal for approval: "Bolt both forefoot stops to FA-102." (it
    said "against the lever"). Both stops bolt to FA-102: F on top, E under
    its ear.
  - **K07, K08:** the roll stops and clevis C bolt up from below. Their
    drawings look up from inboard and behind, as D01's does, with each washer
    and bolt backed out down its hole and the ring FA-200 faint above them.
    **H06**'s drawing looks in from inboard, almost level, with FA-102 faint
    between the stops: E's bolts back out downward, F's upward.
  - **D03, D06:** one view per eye, as D02 draws the pitch base, titled
    "Base • pin and keeper" and "Rod • pin and keeper" (the pitch pages'
    titles, reused; listed for approval). Each draws its pin set backed out
    toward the head, in fitting order (pin, keeper, washer, screw) along the
    keeper screw's axis, with the clevis and the actuator's eye housing faint
    around it. Seen from behind, across the pin, leaning toward the side it
    goes in from: C's reversed pin (review r1) from below, D's from above,
    E's and F's from the outer side. (The first version drew both sets in one
    view across eyes 0.5–0.6 m apart, with no clevis: the review found the
    keepers and screws 10 px blobs and the direction unreadable.)
  - Unchanged: C03, D05 and H02. D05's goal ("Bolt FA-220-E reaching back
    from FA-102.") was written for the placeholder; E sits on the boss at
    FA-102's rear end, so it is still roughly true. Aims stay at each part's mesh centre: `foot_aim_visibility_test`
    passes with no known exceptions (728 aim points). Its two NARROW notes,
    the FA-211 forefoot bushings at 5/51 and 7/54, are the same on main.
- **Placeholder clashes:** 1 pair (`author_foot_sources.py --overlaps`):
  the leg-owned flange bolt H-36090`__003` in FA-201 (FA-02's tap is 54
  deep; the FA-01 M36 × 90 runs into solid adapter). Before Phase 5: 45.
- **Saves:** no slot or identity changed, so old saves load.
- **Checked:** the routine suite and `stage_sequence_test` (46 checks).
  `workshop_surfaces_test` missed only its 5 s timing check under heavy load:
  6.2 s, the same as with main's foot assets in the same minute. After the
  review fix pass: the drawings K07, K08, H06, D03 and D06 were rendered at
  game size (600 × 420; 300 px per view on the two-view pages) in a windowed
  capture through `manual_diagram.gd`, and inspected by the agent (not the
  user).
- **Strings:** one changed goal for approval (H06, above); one refusal cut on
  the H06 stops ("Fit the lever clevis first.", kept at D06); two drawing
  titles reused from the pitch pages on D03 and D06, for approval.

## 10. Risks

- **Part frames.**
  - A wrong frame moves a build root, crane data or the leg's FA-201 dock.
    Phase 1 asserts that the homes, the C01 receiver pose and the leg `foot`
    snap keep their pre-switch values within 5 mm.
  - Every model arrival goes through the same rule.
- **Rotated, shared-mesh sources.**
  - Any cache keyed by mesh (part images, render groups, outlines) is audited in
    Phase 1.
  - Re-basing un-shares only the 65 fallback meshes.
- **Detailed meshes as gameplay sources.**
  - Aims, ghosts and box collision all read FA-02 meshes, and FA-103-L takes
    concave context collision.
  - FA-02 is about 584k triangles against FA-01's 1.26 M. Watch the routine
    budget.
  - FPS is measured only on request. The 5 FPS foot roll stays deferred to the
    merge pass.
- **Placeholders overlap FA-02 parts.** (Since Phase 5 only the leg-owned
  flange bolt H-36090`__003`, in FA-201.)
  - Pending FA-01 meshes sit where FA-01 put them: the stops near FA-02's new
    ears, the adapter near the rebuilt cradle, FA-220-E under its boss.
  - The Phase 0 report lists every overlap.
  - The `foot_rig_test` walk catches any that block a placement.
- **STOW clearance.** It drops to roughly 0.06–0.13 m. If lengthening the STOW
  offset finds no room before the roll head, the carriage needs a design change.
- **FA-605-L.** If the 07c parked plug can't reach the leg's LG-100 socket, the
  leg's shin-disconnect page needs a fix. Found in Phase 1 by
  `leg_content_test`.
- **Model re-exports.** A model re-export could drift ids. The map's `--check`
  fails on any id change. Count changes are content changes (§2).
- **Leg-owned bolts.** No brief covers H-36090/W-36 yet. `pending.glb` keeps
  them until one does.
- **Merge conflicts.** Leg rig pass 2 and the test-speed work on main, as
  above.

## 11. Questions for the user

**Answered by the user 2026-12-22:** 1. part numbers: **approved** (all 40 strings in §5). 2. old benches: **option A**.

1. **Part numbers (§5).** Approve the 40 string changes: the pitch -A numbers and
   the FA-524/529 A/B re-pairing. The alternative is to keep the game's old pitch
   numbers. Recommended: approve. They then match the models and the design
   list.
2. **Old benches (§6).** Choose A, B or C.
   - **A (recommended):** move the old Foot Bay dressing and the cradle rack to
     the jig, and keep Workbenches 1–2 (accepted 2026-12-19) until the Next 5
     storage choice.
   - **B:** as A, but remove WB1 and the idle stands now; WB2 stays beside the
     pitch drawers.
   - **C:** remove both benches, and move the pitch build and its drawers to the
     jig.
