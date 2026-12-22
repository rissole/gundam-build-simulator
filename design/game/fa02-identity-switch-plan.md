# FA-02 foot: identity switch plan

Plan only, 2026-12-22. Nothing here is built. It carries out the user's
[decisions of 2026-12-22](fa02-game-foot-scope.md#decisions-user-2026-12-22):
FA-02 ids and meshes become the foot's sources now. It replaces the scope doc's
"Proposed generator changes" (the pose overlay).

**End state.** The foot's sources are the three FA-02 GLBs plus one placeholder
GLB. Every foot slot, stock item, part image, kit rack entry and test uses FA-02
ids. `foot-fa01.glb`, `source_poses` and the foot entries in the visual-model
registry are gone. Old saves are discarded by the existing notice. FA-02
geometry was authored in the FA-01 GLB source space, so `FOOT_CENTER` and the
foot frame do not change.

The counts below were measured on 2026-12-22 against the committed GLBs, with a
throwaway script. Phase 0 turns that script into the real generator.

## 1. Identity map

The FA-01 foot has 745 sources. FA-02 has 619 instances: 187 parts and 432
fasteners. The other 126 have no FA-02 model yet. They keep their FA-01 ids as
their FA-02 ids (§2).

| Group | Rule | Count |
| --- | --- | ---: |
| Same id, same part | Frame, shells, actuator parts; pitch fasteners (64); heel-pad H-24120 `__001–008` and W-24 `__035–042` (16) | 108 + 80 |
| Renumbered parts | **FA-107** nut plates by position (FA-02 numbers A 001–004, B 005–006, C 007–010): 002→005, 004→007, 005→009, 006→002, 007→006, 008→004, 009→008; 001, 003 and 010 keep their ids. **FA-305** sleeves: same four-per-pad groups, renumbered within each pad by nearest. **FA-405** collars: by the FA-02 `owner` shell, then nearest. **FA-607** clips by harness branch: main 001–005→007–011, pitch 006–008→001–003, roll 009–011→004–006, forefoot 012→012. Each clip's branch is its nearest harness mesh; 005 and 012 are assigned by elimination, and Phase 0's `harness` extra confirms them. | 66 |
| Letter swaps | FA-524 001↔002, 003↔004, 005↔006 (paired by function: clearance or threaded half). FA-529 003↔004, 005↔006. Pitch FA-529 keeps its ids; only its A/B part numbers swap (§5). | 10 |
| Renamed shells | FA-401/403/404`__001` → `FA-401-L__001`, `FA-403-L__001`, `FA-404-L__001` | 3 |
| Fasteners by owner | Same owner (after the renumbering above) and kind (H-12050-C → S-12050), then nearest seat. They become frame 3001+, soles and shells 5001+, and the 32 owned roll/forefoot actuator fasteners 1001+/2001+. FA-01's roll and forefoot nut-to-rod screws are owned by FA-517. In FA-02 they are owned by FA-518. | 256 |
| Actuator fasteners by pitch twin | FA-01's ownerless roll/forefoot fasteners (by use and rank) are matched to their pitch twin, whose id is the same in FA-02. That pitch fastener's FA-02 owner and hole then give the roll or forefoot twin. | 96 |
| Pending, ids kept | 42 parts (FA-200–209, FA-220 ×6, FA-221/222 ×6, FA-230 ×6), 76 fasteners (H-24070/W-24 ×24 each on the clevises and stops, H-24060/W-24 ×8 each on the pin caps, H-12030/W-12 ×6 each on the keepers) and the 8 leg-owned H-36090 `__001–004` and W-36 `__021–024` | 126 |

Hardware residuals are large: median 165 mm, maximum 672 mm on the upper-plate
screws. That is FA-02's new hole layout, not a pairing error. Distance only
orders fasteners within one owner. No owner gains or loses a fastener of any
kind.

**File and checks.**
- `models/foot-fa02/identity-map.csv` (checked in) has the columns `fa01_uid,
  fa02_id, rule, owner, glb, residual_mm`. It lives beside NOTES.md because model
  runs must use its pending ids.
- `game/workshop/tools/fa02_identity_map.py [--check]` builds it from the
  FA-01 manifest and the FA-02 GLB extras. It asserts:
  - a bijection of 745 ↔ 745, where every FA-02 instance appears once and the
    pending rows are exactly the families above;
  - the normalised family is the same on both sides;
  - for hardware, the mapped FA-01 owner equals the FA-02 owner;
  - the count per (owner, kind) is equal on both sides;
  - no pending id appears in any model GLB.
- A model GLB may provide a pending id. Its `glb` column then changes and the id
  does not.
- A model GLB that adds an id not in the map fails `--check`. Adding one takes a
  deliberate map change (§2).

The generators don't read the map. They build from FA-02 data (§3). The map is
the transition audit, the guide for updating test fixtures, and the model runs'
id contract.

## 2. Placeholders, and how models replace them

**Why the 126 ids stay as they are.** FA-02 uses none of them, and they are
already in FA-02 form (`family__NNN`). Keeping them leaves the `pitch/…`,
`roll_drive/…` and `toe_drive/…` slot ids, the leg's flange slots and their
fixtures unchanged, both now and when the models land. The alternative is to
renumber the 84 fasteners into an FA-02 range now. That changes fixtures twice
for no player gain.

**Placeholder GLB.** `author_foot_sources.py` (§3) writes
`assets/foot-fa02/pending.glb`. It uses the FA-01 mesh for each pending id and
names each node by its bare id. Each part's pose is baked into its node
transform, using the rigid-group motions the pose overlay would have applied:

- **Forefoot group, +140 mm Y with H** (dimensions.md): FA-220-E/F, FA-230-E/F,
  FA-221/222 `__005/006` and their fasteners.
  - FA-220-E then holds the FA-02 base eye (0, 790, 520). Its seat stays 34 mm
    under the Z440 boss until 08b, as in actuators.blend's stale context.
- **Pitch cradle eye stack**: moves by FA-02 eye − FA-01 eye, as it does today.
  Phase 2 replaces it.
- **Unchanged**: the ankle core, the ring clevis (FA-220-B), the roll clevises
  and pins (06b moved no eye), FA-230-A–D and the leg-owned bolts.

`source_poses` and `WorkshopContent.apply_source_poses` are removed. Their
rigid-motion code moves into the placeholder build step. The GLB node transform
becomes the foot's only pose representation, so nothing is applied at load.
Placeholders keep their FA-01 blockout materials, so they look unfinished.

**When a model lands** (Astra 08a/08b, Opus parts):
1. Its GLB is added to `FOOT_GLBS` in `author_foot_sources.py`, then the chain
   is regenerated.
2. The pending set is the map's pending ids minus the ids found in model GLBs,
   so `pending.glb` shrinks.
3. Slot ids, stock and saves are unchanged. Poses, aims and drawings follow the
   new nodes and their `seat`/`axis` extras.

**Brief contract** (08a, 08b and the Opus brief):
- Export the listed ids exactly, from the map's pending rows.
- Use the same extras as the FA-02 GLBs: `instance_id, part_id, part_name,
  owner, seat, axis, motion_group, merge_group, bench_step, finish`.
- Use the same GLB space, with one GLB per run: `foot-fa02-core.glb` (08a),
  `foot-fa02-mounts.glb` (08b), `foot-fa02-hardware.glb` (Opus).
- Astra exports a `seat`/`axis` for every hole on its parts. Opus places the
  fasteners on those holes, so the Opus placement runs after 08a/08b.
- A model that changes a count (an extra bolt) takes ids from `__4001` up. That
  is a content change: the page counts change, and the brief must say so.

## 3. Generator changes, file by file

New chain order (the README's list, with one step added first):
`author_foot_sources.py` → `author_workshop_blockout.py` →
`author_pitch_actuator.py` → `author_leg_prototype.py` → `author_foot_build.py`
→ `author_hip_build.py` → `author_orientation.py` → `author_visual_models.py`.
Each step keeps `--check`. `fa02_identity_map.py --check` runs as a routine
test, not as a chain step.

1. **`tools/author_foot_sources.py` (new).**
   - Copies the three FA-02 GLBs to `assets/foot-fa02/{frame,shells,actuators}.glb`
     and writes `pending.glb` (§2).
   - Writes `assets/foot-fa02/sources.json`. Each id gets its GLB and node,
     `part_id`, owner, seat, axis, motion and merge groups, `bench_step`,
     harness, a pending flag, and its centre and size in source space.
   - The centre and size are computed with the node rotation. FA-02 nodes carry
     rotations and share meshes: the frame GLB has 44 meshes for 181 nodes.
     `bounds_of` and `glb_nodes` assume translation only today.
   - `sources.json` replaces `models/foot-fa01/output/parts-manifest.json` and
     `foot-fa01.glb` as the input of every author below.
2. **`author_workshop_blockout.py`.**
   - `cradle_task` reads FA-103-L's node, crane points and rack contacts from
     `sources.json`. Today they are FA-01 constants: `node`, `magnetic_points`,
     `rack_contacts`.
   - `foot_jig()` takes `carriage.z_joined` from FA-104`__001`'s FA-02 transform,
     not the 5.35 constant.
   - The sole support's end stops move to the FA-02 heel (§6).
   - The hall drawer columns' family keys follow §5's part numbers.
3. **`author_pitch_actuator.py`.**
   - Delete the FA-02 pose block: `Rigid`, `moves`, `quaternion` and
     `source_poses`.
   - Diagram offsets come from the FA-02 `axis`. Clip ranges already use the
     FA-02 base eye.
   - The 18 mounting `target_offset`s are re-measured on the posed sources: on
     the FA-02 holes for the pitch, on the placeholders for the clevis stack.
   - Part numbers come from FA-02 `part_id` (§5). Drop `context_storage_families`.
   - `source_connections.pitch_pairs` gives way to FA-02 owner and hole stacks.
     The pitch ids are retained, so the slot graph must come out identical apart
     from part numbers. This is the step's self-check.
4. **`author_leg_prototype.py`.**
   - Swap the manifest for `sources.json`.
   - Re-derive the leg's `LG-V-INPUT-PLUG` source from FA-02's FA-605-L. The 07c
     route parks the shin plug along +Y at (343, 15…103, 1410).
   - The H-36090/W-36 flange slots are pending ids and do not change.
   - The R- right foot recipe follows through `author_right_leg.py`.
5. **`author_foot_build.py`.**
   - Swap `MANIFEST`, `BY_ID` and `NODES` for `sources.json`.
   - `part_number()` reads FA-02 `part_id`. The current rule stays only for the
     42 pending parts. Delete `PAIRED` and the `ACT` suffixing.
   - Nut plates group by `part_id` (FA-107-A/B/C). `rail_for` uses the X sign.
     `member()` picks plates by Y station, not by instance number.
   - `sleeves_for(pad)`: the sleeves under the pad's footprint, asserting four
     per pad.
   - `shell()` takes collars by FA-02 `owner`; the label-prefix match goes.
   - `harness()` takes clips by the new `harness` extra: E02 pitch 001–003, E03
     roll 004–006, E04 main 007–011, E05 forefoot 012.
   - `BY_OWNER` and `BY_USE` become FA-02 owner and hole stacks: bolt and washer
     on one seat and axis, the logic of `author_visual_models.stacks`.
     Every FA-02 fastener has an owner, so `BY_USE` goes.
   - `actuator_map(act)` becomes the FA-02 twin: parts by family and base/rod
     role, fasteners by owner twin and hole. The prototype paired 64/64 per
     actuator. Each cloned slot's page must equal the twin's FA-02 `bench_step`
     page (an assertion).
   - Kind keys `H-12050-C` → `S-12050`.
   - The asserts become set equality with `sources.json`, not hard-coded
     745/736 counts.
   - `right_context` drops the hidden-family filter in Phase 3.
   - Kit families and `images` use FA-02 ids and part numbers.
   - Emit `foot_glbs` for the loader.
6. **`workshop_world.load_foot`.**
   - Load `foot_glbs` from content and index nodes by bare id.
   - Run each FA-02 mesh through `VisualModels.finished_mesh` once, so it gets
     kit materials.
   - Drop the context-storage hiding and the `apply_source_poses` call.
   - Fix the box collider for rotated nodes:
     `col.position += col.basis * aabb.get_center()`.
   - `FOOT_COLLIDER_FAMILIES` matches the base family (strip `-L`).
   - Assert the source ids equal `sources.json`.
7. **`author_visual_models.py`** (§7).
8. **`foot-fa01.glb` replacement.** Delete `assets/foot-fa01.glb` and its
   `.import` at the end of Phase 1. Also retire `merge_pitch_meshes.py`, and move
   `render_part_images.py`, `visual_model_bounds.gd`, `regression_support.py`
   fingerprints and the tests in §8 off it. `models/foot-fa01/` stays as history
   and as the map's input.
9. **Part images.**
   - `render_part_images.py` reads `foot_glbs` and applies node rotation.
   - The images re-bake from FA-02 meshes.
   - Per the process rule, the user runs
     `./play.command --headless --editor --import --quit` once the new GLBs and
     images are in.

## 4. Build pages

The foot keeps its 101 steps and their order. Slots per definition stay: foot
393, ring 3, forefoot 47, adapter 3, junction box 24, roll 91, forefoot actuator
91 and pitch 91 (+18 mounting). Because every (owner, kind) count matches, **no
page's part list changes length.** Clip branches stay 3/3/5/1, so E04's "Fit
the five main-input clips along its route." stays true.

| Pages | Ids in the part list | What the player sees change |
| --- | --- | --- |
| F01–F07 | none | F03/F06: forefoot rails at the FA-02 place; carriage stops moved (§6) |
| F08–F15 | FA-107 renumbered; M36/M12 → 3001+ | aims and previews on FA-02 holes (plates at X ±395, not ±330) |
| C01, C02 | cradle M24s → 3001+ | crane points, pickup and landing from the FA-02 cradle |
| C03, K01–K11, D03 | pending, unchanged | none |
| **D01** | unchanged | **Phase 2: the hanging FA-220-A's two M24s go up into the cradle pad from below** (seat Z610, centre (−540, 940), taps X −595/−485): aims, ghost and drawing from below. Until then it is as shipped (the FA-01 clevis rides the eye). |
| D02 | unchanged | pitch at the FA-02 eye, as today |
| D05–D08, H01–H06 | forefoot pending ids, unchanged | ghosts, clevises, pins and stops all 140 mm forward; FA-220-E 34 mm under its boss until 08b |
| E01–E05 | clips by branch; clip screws → 3021+ | clips on the FA-02 route (0.09–0.36 m from the old clips) |
| P02–P09 | sleeves renumbered; sole bolts → 5001+ | FA-02 pad and carrier sizes |
| A01–A05 | S-12050/W-12 → 5001+; collars by owner | shells and screw lands as FA-02 |
| BP01–13 | unchanged | part numbers only (§5) |
| BR/BF01–07 | fasteners → 1001+/2001+; FA-524/529 swaps | FA-02 meshes only |
| Leg: ankle flange, shin disconnect | flange pending (unchanged); FA-605-L FA-02 | FA-605-L follows the 07c route |

- **Aims and previews.** A fastener's preview is its FA-02 node, and its aim
  comes from that source mesh. Both land on the FA-02 hole automatically. Only
  authored `target_offset`s (the 18 pitch mounting pieces) are re-derived from
  `axis`, on the head side.
- **D01 needs no new text.** The ghost and the drawing show the upward bolts. The
  goal "Bolt the cradle clevis to FA-103." stays.

## 5. Player-facing strings for approval

No new sentences. FA-02's `part_id`s correct some part numbers. They are
player-visible (drawer labels, titles, one drawing title), so they need a yes:

- **Pitch parts gain -A** to match foot-components.csv and the roll/forefoot B/C
  numbering:
  - FA-510 … FA-523 (14 families), FA-526 and FA-527, for example "FA-510-A ·
    Barrel";
  - the pending pitch pins and keepers FA-221 and FA-222 → FA-221-A and
    FA-222-A.
  - The titles stay.
- **Pitch collar halves and gaskets re-pair number and name**, as the design list
  has them:
  - "FA-524-A · Clearance collar half" and "FA-524-B · Receiver collar half";
  - "FA-529-A · Front cap gasket" and "FA-529-B · Rear cap gasket";
  - drawing title "FA-529-A • rear gasket" → "FA-529-B • rear gasket".
  - This closes the "FA-524/529 lettering kept on the pitch parts" deviation in
    the [checklist](robot-workshop-playtest-checklist.md#frame-up-foot-build--2026-12-20).

## 6. Equipment and layout

**Changes FA-02 poses force, in Phase 1.** All are data in
`author_workshop_blockout.py`, read from `sources.json`.

- **Jig toe carriage.**
  - JOINED follows FA-104`__001`. FA-02's rails sit 160–235 mm further toward
    the toe, and H is +140.
  - BUILD +0.30 and STOW +1.05 stay as offsets. 07b checked BUILD +300.
  - FA-02's toe cap reaches Y 2460 against FA-01's 2200, so it is 0.26 m nearer
    the roll head. Check that STOW clears the toe cap at A03 and that the roll
    sweep clears the head.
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
  - The magnetic points move to its post-top pads, from a new `crane_points`
    extra (Phase 0).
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

after   (recommended; positions are candidates for the layout page)
z  0      [WB1 ][WB2: pitch]  beside its drawers     [jig head]   [WB3 ][WB4 ]
z  2                             [cradle rack][kit tbl][  jig   ] [foot kit racks]
z  6.5                              [FOOT RIG panel]
          "Foot Bay" sign, marks and floor move to the jig, x ≈9…25, z ≈−1…8
z 12      [pallet rest][R-foot store]   right-foot staging, no bay dressing
```

- The cradle rack moves west of the kit table. That keeps it out of the jig
  sweep (x ≥ 12.85) and off the carrier route, so C01 becomes a short trip
  inside the Foot Bay. Its page text ("from the Foot Bay") stays true.
- The FOOT RIG panel moves south, off the kit table.
- Dead pad code goes: `active_build = "pad_1"`, `PAD_HOME`.
- **No storage moves.** The switch adds no part families. The decision says new
  or moved storage joins the existing FA storage, so the pitch keeps its hall
  bench beside its hall drawers. Drawer moves wait for the Next 5 choice (A or
  B).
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
- **Materials.** `load_foot` finishes FA-02 meshes with the kit materials, so
  stock, ghosts and installed parts look as they do through the registry today.
- **Right foot.**
  - R- sources reflect the finished FA-02 meshes (`mirrored_sources.gd`), so no
    registry mirror entries are needed.
  - Phase 3 adds FA-400–405 to `right_foot_context`, mirrored and visual-only,
    as FA-103-L already is. Their shell screws are already listed.
  - The right foot is context, not stock, so no -R part numbers are needed.
    `left_only_families` already exempts the `-L` families.
  - The shells get collision through the base-family match (§3.6).
  - The spreader legs at |x| 0.875 already clear the 0.73 m shell width.
- **Considered and rejected:** keeping a registry that maps 1:1 over FA-02
  "blockout" copies. It loads the same meshes twice and adds a pairing step with
  nothing to pair.
- The hip and leg registry entries are unchanged.

## 8. Tests

**Changed, routine.**
- `foot_build_content_test`: ids, plus the set checks below.
- `foot_rig_test`: carriage stops, sole end stops and the cradle trip.
- `leg_content_test`: FA-02 loader and washer-fit ids from the map, for example
  W-12`__001` → its 3001+ id. FA-605-L geometry.
- `part_variants_test`: compare transformed geometry, because FA-02 copies share
  one mesh.
- `parts_hall_test`: loader; `source_poses` removed; W-12`__073` re-pointed;
  actuator motors resting on worktops.
- `visual_models_test`: the posed-pitch check goes; registry without the foot.
- `test_visual_model_rules`: drop the `CROSSED`/`DEFERRED` cases.
- `pitch_model_test` and `eye_bearing_access_test`: part numbers;
  `sight_depth` re-tuned on the FA-02 housing box.
- `equipment_clearance_test`: foot boxes.
- `robot_content_test`: part numbers.
- `crane_policy_test`, `manual_objectives_test` and `manual_completion_test`:
  wherever they pin C01 data.
- `save_roundtrip_test`: a pre-switch save is rejected with the notice.
- `source_assets`: drop the FA-01 merge cases.

**Retired.**
- `pitch_interface_test`. It checks FA-01 bores at the old eye and hashes
  `foot-fa01.glb`. Reinstate an FA-02 clevis and pin bore check when 08b lands;
  until then the clevises are FA-01 placeholders.
- `merge_pitch_meshes.py` and its `test_source_assets` cases.
- `pitch_visual_review.gd` and `build_pitch_review_gallery.py` (FA-01 review
  tools).

**Diagnostics** (loader updates only; run on request): `foot_render_test`,
`mirrored_leg_content_test` (Phase 3) and `stage_sequence_test`.

**New routine checks.**
1. **`test_foot_sources.py`** (Python, about 1 s):
   - `fa02_identity_map.py --check` and `author_foot_sources.py --check`;
   - every FA-02 instance is in exactly one GLB and is a game source, and every
     game foot source is an FA-02 instance or a pending id;
   - `pending.glb` equals the map's pending ids minus the model ids;
   - the GLB copies are current.
2. **`foot_build_content_test` additions:**
   - installed pose sources plus the leg-owned ids equal all foot sources (set
     equality);
   - every bolt and washer slot pair sits on one FA-02 hole (seat and axis within
     0.5 mm);
   - page slot counts equal a snapshot taken from main before Phase 1.
3. **`workshop_smoke_test`:** the booted foot sources equal `sources.json`, and
   no content has `source_poses`.
4. **`foot_rig_test`:** JOINED seats FA-104 at its FA-02 slot pose; the sole end
   stops clear the FA-02 heel; the pallet plate covers every FA-02 pad.
5. **Phase 3:** the right-foot context holds the mirrored shells, collars and
   screws, with shell collision.

## 9. Phases

Each phase merges on its own with the routine suite green
(`run_regressions.py`). Diagnostics run only when the user asks.

| Phase | Content | Agent time | Start / gate |
| --- | --- | ---: | --- |
| 0. Data and contracts | <ul><li>Frame GLB extras, extras-only re-export (Opus, Blender): `harness` on the 12 FA-607 clips, `crane_points` on FA-103-L. Fallback: a table in the sources step, checked against nearest-harness geometry.</li><li>Identity map, script and test.</li><li>`author_foot_sources.py`, `pending.glb`, `sources.json`. Written, not loaded yet.</li><li>Pending ids go into the 08a/08b/Opus briefs.</li></ul> | 1 d | Now. It touches no file that leg rig pass 2 touches. |
| 1. Identity switch | §3 authors and loader; part images; the forced equipment data (§6); foot registry removal; §8 test changes, retirements and new checks; `foot-fa01.glb` deleted. D01 stays as shipped, and the right foot gets no shells yet. | 3–4 d | **After leg rig pass 2 merges.** That branch edits `foot_carrier.gd`, the foot rig Next/Back, `author_leg_prototype.py`, `robot-definitions.json`, `foot_rig_test.gd` and the manual scripts, all of which this phase regenerates or edits. Rebase the test edits late over the test-speed work on main. The user runs one editor import. |
| 2. D01 upward | <ul><li>An interim hanging FA-220-A in `pending.glb`: a coarse block sized from the FA-02 pad and eye, with the two M24 bores.</li><li>H-24070`__013/014` and W-24`__023/024` vertical, heads down.</li><li>D01 aims, ghost, target offsets and drawing view from below.</li><li>08b's FA-220-A replaces the block by id.</li></ul> | 0.5–1 d | After Phase 1. Awaiting playtest. |
| 3. Right-foot shells | Mirrored FA-400–405 in the right-foot context; collision; spreader, pallet and store clearance. | 0.5 d | After Phase 1. Can ride with it. |
| 4. Foot Bay tidy | Layout page, then §6's moves and the pad-code cleanup. | 1–1.5 d | After question 2 and leg rig pass 2. User approval (accepted equipment). |
| 5. Model arrivals | Per GLB (08a, 08b, Opus): add to `FOOT_GLBS` and regenerate. 08b re-fits D01, FA-220-E sits on the Z440 boss, and the bore check returns. | 0.25–0.5 d each | As the models land. |

Total: about 6.5–8.5 agent-days, plus arrivals. The pose overlay was 4–5 days.
The switch costs more because every author and fixture changes. It leaves one
identity and one pose representation.

## 10. Risks

- **Rotated, shared-mesh sources.**
  - The Python authors assume translation-only nodes; `sources.json` carries the
    rotated bounds.
  - The `load_foot` collider offset is fixed (§3.6).
  - Any cache keyed by mesh (part images, render groups, outlines) is audited in
    Phase 1.
- **Detailed meshes as gameplay sources.**
  - Aims, ghosts and box collision all read FA-02 meshes, and FA-103-L takes
    concave context collision.
  - FA-02 is about 584k triangles against FA-01's 1.26 M. Watch the routine
    budget.
  - FPS is measured only on request. The 5 FPS foot roll stays deferred to the
    merge pass.
- **Placeholders overlap FA-02 parts.**
  - Pending FA-01 meshes sit where FA-01 put them: the stops near FA-02's new
    ears, the adapter near the rebuilt cradle, FA-220-E under its boss.
  - `author_foot_sources.py` reports every overlap over 5 mm.
  - The `foot_rig_test` walk catches any that block a placement.
- **FA-605-L.** If the 07c parked plug can't reach the leg's LG-100 socket, the
  leg's shin-disconnect page needs a fix. Found in Phase 1 by
  `leg_content_test`.
- **Saves.** Slot ids change. The pre-switch save test proves they are rejected
  with the notice, not half-loaded.
- **Model re-exports.** A model re-export could drift ids. The map's `--check`
  fails on any id change. Count changes are content changes (§2).
- **Merge conflicts.** Leg rig pass 2 and the test-speed work on main, as
  above.

## 11. Questions for the user

1. **Part-number corrections (§5).** Approve the pitch -A numbers and the
   FA-524/529 A/B re-pairing, or keep the game's old pitch numbers? Recommended:
   approve. They then match the models and the design list.
2. **Old benches (§6).** The leftovers are the old Foot Bay dressing with the
   cradle rack, and Workbenches 1–2 (accepted 2026-12-19). The benches now hold
   only the pitch actuator's start, beside its hall drawers.
   - Recommended: move the bay dressing and the cradle rack to the jig, and keep
     Workbenches 1–2 until the Next 5 storage choice.
   - Alternative: remove the benches now and move the pitch build and its drawers
     to the jig. That grows the separate foot kit area.
