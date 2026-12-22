# Foot/ankle precedent and source map

Paths are repository-relative. This describes the inspected proof of concept on
2026-10-21; verify current files before reusing details. Foot counts, mechanisms,
filenames and revision IDs are examples, not templates for every body component.

## What the existing pipeline accomplished

| Stage | Evidence and reusable decision |
| --- | --- |
| Component overview | `design/legs/foot-and-ankle.md` captures confirmed form, articulation and neighbor ownership; links to shared rules/proportions and a focused detail packet. Other component starting points already exist under `design/legs/`, `design/arms/` and `design/torso/`. |
| Detail design | `design/legs/foot-and-ankle/{dimensions,actuators,parts,assembly-and-review}.md` and `hardware.csv` resolve datums, individual interfaces, module boundaries, hardware counts, sequence and access. `review_geometry.py`/`review-results.json` provide bounded numerical checks. |
| Exploded/concept references | `design/legs/foot-and-ankle/images/README.md` indexes assembled, structural, and armor/sole/services sheets, exact prompts, superseded iterations and drawing mistakes. These were generated for review and are explicitly not user-approved. Written dimensions/counts govern. |
| Separate 3D source | `models/foot-fa01/src/build.py`, `geometry.py`, `frame_parts.py`, `actuator_parts.py`, `finish_parts.py` generate physical instances, animation and exports. `output/parts-manifest.json` maps IDs and source metadata. `MODELING_NOTES.md` records dimensional refinements discovered during layout. |
| Model validation/presentation | `verify_scene.py`, `verify_exports.py`, preview/inspection/film scripts and package audits distinguish scene inventory, export contents and visual presentation. Full construction/explosion film is an existing deliverable, not mandatory for every recipe edit. |
| Playable selection | `design/game/foot-prototype-plan.md`, `GAME_DESIGN.md` and `game/workshop/README.md` define the collection/manual loop, child preparation, parent mounting and incremental expansion. Start from a complete small playable branch. |
| Recipe/scenario authoring | `game/workshop/assets/assembly-definitions.json` supplies shared pad/parent definitions; `tools/author_pitch_actuator.py` generates the pitch overlay and scenario from source identities. Definitions describe types/slots/manuals; scenario data describes actual stock/build instances and starting locations. |
| Runtime projection | `scripts/assembly_model.gd` owns gameplay state; `component_interaction.gd`/`workshop.gd` project geometry and input. `hud.gd`, `manual_diagram.gd` and `part_storage.gd` expose the same types and instructions. `tools/render_part_images.py` builds catalogue images. |
| Implemented review | `.agents/skills/gundam-assembly-review/references/project-map.md` locates current commands, test runners and capture support. Historical pitch review outcomes are summarized in `design/game/pitch-interface-repair.md`; inspected images and input hashes are no longer kept in Git. |

## What should not be mistaken for complete gameplay

The detailed reference and original 3D package contain 745 physical objects for
one foot. The playable workshop exposes 135 source identities across two heel pads
and one pitch actuator with parent installation hardware; other pieces remain
context/staged parts. An assembly container adds no physical inventory. Verify
current quantities from the manifest/definitions before stating them.

The standalone-foot proposal reserves the shin interface for later leg assembly.
Do not duplicate foot-owned adapter or connection hardware when moving to the
shin; confirm the scenario boundary from current design and stock allocation.

The repaired FA-01 pitch branch had its own interface revision
(`design/game/pitch-interface-repair.md`). Since the FA-02 identity switch
(`design/game/fa02-identity-switch-plan.md`) the game's foot sources are the
FA-02 model GLBs, copied into `game/workshop/assets/foot-fa02/` with one part
frame per id by `game/workshop/tools/author_foot_sources.py`; parts FA-02 has
not modelled yet stay FA-01 placeholders in `pending.glb` until their models
are accepted. The FA-01 merge tool and `foot-fa01.glb` are gone. A new FA-02
model GLB counts only once a reviewed commit lists it in
`fa02_identity_map.py` `ACCEPTED_MODEL_GLBS`; the roll and forefoot actuators'
installed poses follow the FA-02 model, and none of them inherits the pitch
branch's old visual approval.

At inspection time the pitch review covered the child build and parent
installation; remaining default-workshop/pad rendered review and save/resume were
still separate work. Historical audit totals do not validate a new change.
The accepted images and hashes are no longer kept in Git; capture and inspect
the affected scope again before claiming visual approval.

## Compatibility lesson from the prototype

The pitch generator originally used each numbered `FA-` instance as an inventory
type. This made matching eye bearings, retaining rings, sensors, pins and keepers
reject equivalent copies. Conversely, eye housings, gaskets, collar halves and
clevis brackets include real fit differences. The reusable rule is to classify
physical interchangeability explicitly, then use descriptive variant names.
Do not infer compatibility from the foot family prefix, instance number or mesh
object count. The same family can contain multiple sizes across other actuators.
