# Robot look models

Detailed Blender exports (one glTF node per physical instance, glTF extras
`instance_id`, `part_id`, `merge_group`, ...) and `visual-models.json`, which
says where the game shows them. `scripts/visual_models.gd` reads it.
`tools/author_visual_models.py` writes it (see Authoring below); don't hand-edit.

- `sources`: id → GLB `path`. GLB space should match the game's source space for
  that assembly (the leg models share `leg-prototype-content.json` leg-local metres).
  Optional `offset` `[x, y, z]` moves GLB coordinates into that space (the hip
  armour is in robot metres; pelvis-local is `[X, Z-9.2, -Y]`, so `[0, -9.2, 0]`).
  Optional `frame_offsets` `{render_frame: [x, y, z]}` replaces it for nodes of
  a child assembly authored in its own frame (the moving band, `hip_lean`, sits in
  the lean cradle's frame at pelvis y 1.70, so `[0, -10.9, 0]`; the hip frame's
  sockets sit at pelvis x ∓1.1 and its keel at (0, 0.15, -0.1)).
  Optional `installed: {source, in}`: a part whose assembly is mounted, at any
  depth, in an assembly of definition `in` shows the same node from `source`
  instead (the PV-200 cartridge's authored LOD1 in the pelvis; loose and on the
  cylinder jig it shows the full mesh). `space` and `status` are notes.
- `parts`: part number (definition `family`) → `{source, node, frame}`. Unused:
  families such as `W-24` are shared across the robot, and mirrored `R-` sources
  share left families. `instances` maps one source uid (`FA-300__001`) and wins
  over `parts`. `node` is the GLB instance id. `frame: "source"` re-bases the GLB
  coordinates onto the part's source pose; `"local"` uses the node's mesh as
  authored about the part origin (the PV-P60220 pins). `mirror: true` (on `R-`
  sources only) shows the node reflected across X: the right leg, right foot and
  right-side pins use their left originals' models. Item identity, collision,
  slot poses and authored aim points still come from the blockout source; see the
  open items below for what the rendered mesh still feeds. Unlisted parts, and
  entries whose node is missing, keep their blockout.
- `attachments`: visual-only groups with no game parts yet. Shown on `assembly`'s
  `slot` once it is filled, `milestone` (if given) is met and the assembly is
  mounted in a `parent_assembly` (if given); `frame: "source"` (default) places
  the GLB in the assembly's source space through that slot, `"slot"` at the slot
  pose. Optional `nodes` / `merge_groups` select a subset; `mirror: true` reflects
  them across X (the right leg's copies of the left leg's). No collision, outline,
  crane ghost or aim refinement. Rendered as one merged mesh per `merge_group`,
  cached for the session (the first build shows the pieces until the merge lands).
- `unmapped`: source → instance → why it isn't shown (data only; the test checks
  every instance is mapped, attached or listed here, exactly once).

Mirroring works like the game's `R-` blockouts (`scripts/mirrored_sources.gd`):
the reflection is baked into the vertices (normals and tangents reflected,
triangle winding and the imported LOD indices reversed) and the node pose is
conjugated, so every transform stays a rotation and Godot never sees a negative
determinant: culling, normals and the authored LOD1 (an `R-` pin in the pelvis)
behave as on the left. A reflection is kept only where it is the shown mesh
(local-frame pins; attachment pieces until their merge lands, then dropped); a
re-based part keeps only its re-based copy. Mirrored attachments merge under
their own cache key. The kit shader has no
textures or tangent-space maps (screen-derivative grain only), and no registered
GLB carries text, decals or images, so nothing reads backwards.

What the loader keeps (Godot 4.7.2 GLTFDocument): only nodes with a mesh are
indexed; a mesh-less node contributes its transform to the meshes below it. Extra
keys the game doesn't use (`pivot_origin`, `withdrawal`, ...) are ignored. Split
parts (`blender_export.py --split`) have an empty instance node whose extras Godot
keeps as metadata; its pieces (`PV-207__001_rod` in Godot) inherit those extras
(the piece's own keys win) and are indexed as `<instance_id>.<piece>`
(`PV-207__001.rod`). An entry whose `node` is the instance id (`PV-207__001`)
gets all its pieces merged into one mesh, about the first piece's pose.

Kit materials (`K.Ivory`, `K.Frame`, ...) are bound as surface materials on the
imported meshes, in place (anything else loading the GLB gets them too), so
assembly render groups merge them. Mapped parts carry their GLB `merge_group`;
slot-authored merge groups override it, so finished subassemblies (foot sole,
frame and actuator groups, cartridge `barrel`/`rod`, pelvis groups) still merge.
The left leg has no render groups; its knee parts stay separate meshes and its
attachments merge per GLB group. `tests/visual_models_test.gd` checks the
registry, the split pieces, offsets, the installed LOD and the local pins.

## Authoring

`python3 game/workshop/tools/author_visual_models.py` copies each model GLB from
`models/` here, dumps blockout and model bounds headlessly
(`tools/visual_model_bounds.gd`) and pairs them. `--check` fails if a copy or the
registry is stale. Import after new GLBs (`./play.command --headless --editor
--import --quit`). Rules, in the script's docstring: a model instance maps onto a
stock item in the same assembly space when the part number or the instance id
matches and the bounds agree (centre within half the blockout's longest side,
3–30 cm, or half-overlapping boxes for parts ≥ 0.2 m). In the hip the node's
`render_frame` must be the source's child assembly, and `R-` sources pair
directly (the hip models carry both hands: the right socket is the authored
PV-110-R). Elsewhere an `R-` source with no direct pair shows its original's
node mirrored, except a definition's context source that
`workshop_world.make_leg_context` draws itself (steel override, its own
placement); one the prepared right foot's mirrored context already shows
(`R-FA-300__001`) is drawn there only, so it mirrors. The script's blockout-box
comparison holds by construction (the bounds dump makes `R-` sources the way the
workshop does) and only guards against an `R-` source authored directly; where
the booted workshop puts `R-` visuals and right-leg attachments was checked once
by hand at `chest` (2026-12-22). Hip frame
only: a bolt and washer on one hole (`seat`/`axis` extras) map together or not
at all, and a shelved part whose true-size model can't stand on its 0.54 m
hip-kit shelf keeps its blockout.
The pitch actuator and the PV-200 cartridge keep the game's instance ids by
design, so there a same-id instance maps within 0.35 m. New parts of the leg
models (no game part) become left-leg attachments with the hardware they own;
the hip's front guards become a pelvis attachment (see below).

## Registered (2026-12-22)

Mapped parts and visual-only count model instances; `R-` mirrored counts game
sources showing a mirrored model, and visual-only mirrored the nodes repeated on
the right leg.

| Model (source GLB) | Mapped parts | `R-` mirrored | Visual-only | Visual-only mirrored | Unmapped |
| --- | ---: | ---: | ---: | ---: | ---: |
| `foot-pitch-actuator` (FA-02 06a pitch + 06b roll and forefoot, `foot-fa02-actuators.glb`) | 91 (pitch, on the FA-02 eye) | 91 | 0 | 0 | 182 (06b, deferred) |
| `foot-frame-left` (07a rear + 07b forefoot frame + 07c junction box and wiring) | 36 | 36 | 0 | 0 | 145 |
| `foot-shells-left` (FA-02 armour) | 25 | 20 | 0 | 0 | 140 |
| `hip-cylinder` + `hip-cylinder-lod1` (PV-200) | 10 cartridge + 6 pins | 6 pins | 0 | 0 | 1 |
| `hip-armour-front` | 41 (PV-502 ×4, PV-505, PV-510-L/R, PV-511 ×2 and their hardware) | 0 | 22 (front guards) | 0 | 0 |
| `hip-armour-rear` | 85 (every panel and screw) | 0 | 0 | 0 | 0 |
| `hip-frame` (11a-1 frame and keel, 11a-2 sockets and services) | 23 (PV-100, PV-102-L/R, PV-103, PV-104 ×4, PV-105, PV-110-L, PV-110-R, PV-115 ×2, PV-401 ×2, 4 outrigger bolt stacks) | 0 (both hands authored) | 0 | 0 | 136 |
| `knee-left` (3D-02 knee r8) | 14 (LG-130, LG-135, LG-140, LG-150, fork bolts and washers) | 14 | 56 | 56 | 5 |
| `thigh-armour-left` (r13) | 0 | 0 | 99 | 99 | 0 |
| `calf-armour-left` (r3) | 0 | 0 | 63 | 63 | 0 |

The hip build (`tools/author_hip_build.py`) uses the PV-01 armour layout since
2026-12-22: brackets, hinges, caps, plates, skirts and both bands at the models'
positions, and the gantry-side PV-521-L/R side skirts (captive screws) and
PV-510-L/R outer plates are game parts on the dock pages (HL-19/20, HR-19/20).

Visual-only attachments: on the left leg once it is mounted on the pelvis
(`structural_ready`), thigh armour on `spar`, calf armour on `shin`, and the
knee's new parts split by motion group (LG-155, LG-320-L, LG-325-L, LG-330 on
`spar`; LG-300, LG-310 on `shin`). On the pelvis (`frame`) once the right leg is
docked (`right_leg_secured`): the front guards PV-500-L/R with their PV-501 top
panels, screws and the PV-503 hinge pins, in their neutral pose. The guards are
craned on in the design (HG-*); that stage, its guard racks and ridden route
don't exist yet. The right leg shows the same attachments mirrored once it is
mounted on the pelvis (`thigh-armour-right`, `calf-armour-right`,
`knee-right-thigh`, `knee-right-shin`), and every `R-` source whose original is
mapped shows that model mirrored: the right pitch actuator, the prepared right
foot's FA-02 frame and heel parts, the right knee and the six right-side pelvis
pins (the LOD1 pin once in the pelvis). Handed parts mirrored: FA-605-L shows as
the game's FA-605-R; FA-103-L mirrors into the prepared right foot's context,
which has no FA-103-R part (by design: `left_only_families`). The visual-only
handed armour (LG-210/215/220/225/265/266/270/271-L, LG-320/325-L,
LG-410/415-L) mirrors with no right-hand part number anywhere yet; the leg model
notes reserve LG-265/266/270/271-R, and LG-200's traced wrap is asymmetric, so a
mirrored LG-200 is really a right-hand variant. Not mirrored: the FA-02 upper
shells FA-400…404, which have no `R-` source (the right foot context has no
armour). The game's pitch sources take the
FA-02 model's poses (`source_poses` in `pitch-workshop.json`, written by
`tools/author_pitch_actuator.py`: base eye (−540, 850, 540) mm, the rod 4.38 mm
in, BP08 screws heads-out, the 07c socket and sensor re-clock). Their node
origins agree with the models within 0.001 mm. By whole-mesh box,
`visual_models_test` holds the rest within 5 mm, except seven parts whose
FA-02 meshes were re-made: FA-528 ×2 at 78–130 mm (captive wiring), FA-521 at
20 mm and FA-516–519 at 5–9 mm. The pitch collar halves map crosswise
(`CROSSED`): the model's FA-524__001 is the clearance half, the game's the
receiver half. The roll and
forefoot actuators are built from FA-01 copies and keep their blockout: their
06b models share the actuator GLB but stay unmapped (`DEFERRED` in the
authoring script) because the game's parts aren't where 06b puts them
([scope](../../../../design/game/fa02-game-foot-scope.md)). The hangar
look-review stand shows the r13 thigh.

### Unmapped (reasons)

Per instance in `visual-models.json` → `unmapped`. By part number:

- **foot-pitch-actuator**: all 182 instances of the 06b roll (FA-500-R) and
  forefoot (FA-500-F) actuators, deferred: roll internals and fasteners sit at
  other stations than the FA-01 roll parts (mapped, its motor floats 9.5 mm over
  the worktop); the forefoot drive is on the FA-02 forefoot line, 140 mm forward
  of the game's.
- **foot-frame-left**: FA-607 clips ×12, FA-107 ×6, FA-211 ×2, FA-212 ×2,
  FA-604 ×1: game keeps its FA-01 parts and routing, 0.04–0.36 m from the
  model's. Hardware H-12030 ×32, H-12040 ×12, H-36140 ×10, H-24060 ×2, W-12 ×44,
  W-24 ×2, W-36 ×20: FA-01 hole layout.
- **foot-shells-left**: FA-305 sleeves ×20 and FA-405 collars ×20 (FA-02
  renumbered them heel then plate): game keeps its FA-01 parts, 0.08–3.1 m away.
  Hardware H-24070 ×10, H-24120 ×20, S-12050 ×20 (game `H-12050-C` sources),
  W-12 ×20, W-24 ×30: FA-01 hole layout.
- **hip-cylinder**: `PV-P60220__002`, the second pin node (the six game pins all
  use `__001`'s mesh, and the six `R-` pins mirror it).
- **hip-frame**: PV-101 pedestal, PV-111 liners ×2 and PV-400 manifold: the
  true-size models are 0.79–1.04 m deep on their 0.54 m hip-kit shelves, so they
  keep the blockout. PV-115 catches ×4: game catches 7–8 cm away, beyond their 6 cm match
  distance (one catch per socket maps). Hardware: the
  game's hip hole layout differs from 11a's: socket H-12040/W-12 ×16 each at
  0.15 m (another bolt circle), PV-H36120 ×16 and W-36 ×16 at 0.05–0.18 m (12
  bolts would match but not their washers), PV-H24080 ×32 and W-24 ×32 at
  0.07–0.5 m or with no game fastener near (outriggers, pedestal, baseplate).
- **knee-left**: LG-110-L fork: renamed id (game LG-110, 0.16 m away), kept
  blockout. Cap screw hardware H-12050 ×2, W-12 ×2 (game `LG-H12050`/`LG-W12`):
  game instances nearby.

Known issues of what is mapped:

- Hip: the accepted frame (`hip-frame`) now shows on the crossbeam, braces,
  baseplate, outriggers, keel housing, both socket housings and the service
  blocks; the pedestal, liners and manifold keep their blockout (shelf depth),
  and most frame fasteners stay at the game's own holes. The models are true
  size, with centres up to 0.13 m off their blockout boxes (keel and socket
  housings; the rear outriggers pair with the game's long PV-104 boxes by
  overlap), so collision, ghosts and pickup still use the coarse parts. Coarse visual lugs on
  the housing carry the PV-502 brackets and PV-511 hinge, and coarse stand-off
  columns on the crossbeam's back face sit under the PV-520 and PV-521 screw
  columns (visual only; the crossbeam's collision is unchanged). The socket caps'
  crown posts are not modelled.

- Foot: FA-02 is about 12% larger than FA-01. Mapped FA-02 parts render where
  FA-02 puts them (up to 0.21 m from the FA-01 blockout that still gives
  collision, slot ghosts and pickup), while unmapped hardware stays at FA-01 holes.
- Pitch actuator: the GLB has the old base eye (−540, 800, 480) mm, the same as
  the game's install data today. The eye moves to (−540, 850, 540) (commit
  c7a3d4e); after the 06a/07a re-exports, rerun the authoring script. The
  installed actuator's pose then changes with the game's pitch install data.
- `foot-frame-left` now carries 07a and 07b (07b accepted 2026-12-22); rerun the authoring script after further foot re-exports.
- PV-200: PV-203, PV-207, PV-208 and PV-402 extend up to 0.32 m beyond their
  simplified blockout, so a loose one in hand shows offset from its pickup box.

Open (from review, 2026-12-20):
- The rendered mesh still feeds pickup aim triangles, assembly ghosts and shelf
  display bounds; component ghosts and manual diagrams use the blockout.
- `frame: "source"` re-bases synchronously on the main thread at a model's first
  spawn (measured 2026-12-21: 111 meshes, 0.22 s in all, at a foot stage boot).
- Mirrored `R-` parts re-base on the main thread at first spawn, like the left
  ones, plus a reflection each.
- `workshop._part_numbers` is filled once and never invalidated.
- `instances` lookups use the slot's `pose_source`, so a loose `__002` takes
  `__001`'s model once installed.
- Render-group merge groups bypass the 16-member cap, so a large replaced-part
  group reads back every member in one main-thread frame.
- Attachments refresh on model changes; one completed only by a non-model event
  would wait for the next change.
