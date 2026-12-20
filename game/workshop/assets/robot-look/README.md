# Robot look models

Detailed Blender exports (one glTF node per physical instance, glTF extras
`instance_id`, `part_id`, `merge_group`, ...) and `visual-models.json`, which
says where the game shows them. `scripts/visual_models.gd` reads it.

- `sources`: id → GLB `path`. GLB space should match the game's source space for
  that assembly (the leg models share `leg-prototype-content.json` leg-local metres).
- `parts`: part number (definition `family`, e.g. `LG-120-L`) → `{source, node, frame}`.
  `instances` does the same per source id (`LG-120__001`) and wins over `parts`.
  `node` is the GLB instance id. `frame: "source"` re-bases the GLB coordinates
  onto the part's source pose; `"local"` uses the node's mesh as authored about
  the part origin. Item identity, collision, slot poses and authored aim points
  still come from the blockout source; see the open items below for what the
  rendered mesh still feeds. Unlisted parts, and entries whose node is missing,
  keep their blockout.
- `attachments`: visual-only groups with no game parts yet. Shown on `assembly`'s
  `slot` once it is filled, `milestone` (if given) is met and the assembly is
  mounted in a `parent_assembly` (if given); `frame: "source"` (default) places
  the GLB in the assembly's source space through that slot, `"slot"` at the slot
  pose. Optional `nodes` / `merge_groups` select a subset. No collision, outline,
  crane ghost or aim refinement. Rendered as one merged mesh per `merge_group`,
  cached for the session (the first build shows the pieces until the merge lands).

What the loader keeps (checked 2026-12-20 with Godot 4.7.2 GLTFDocument on
`hip-pv01-cylinder.glb`): only nodes with a mesh are indexed. A mesh-less node
(an empty) contributes its transform to the meshes below it and nothing else;
its extras are dropped. Extra keys the game doesn't use, such as
`pivot_origin` / `pivot_axis` on PV-310, PV-313, PV-320, PV-503 and PV-511,
stay in each node's `extras` and are ignored, so they are harmless. Split parts
(`blender_export.py --split`) are the exception: their instance node is an empty,
so the game indexes the pieces under Godot's sanitised names
(`PV-207__001_rod`, with `.` turned into `_`), with only `merge_group`,
`motion_group` and `render_frame` and no `instance_id` or `part_id`. A `parts`
or `instances` entry whose `node` is `PV-207__001` therefore finds nothing and
keeps the blockout. Before mapping a split part, make `source_nodes()` give a
piece without `instance_id` its parent's extras (the piece's own keys win) and
key it as `<instance_id>.<piece>`.

Kit materials (`K.Ivory`, `K.Frame`, ...) are bound as surface materials on the
imported meshes, in place (anything else loading the GLB gets them too), so
assembly render groups merge them. Adding a model is data only: export the GLB
here, import, add an entry. `tests/visual_models_test.gd` checks the registry
resolves against the assembly definitions.

Current: the left thigh armour (round 8, from `models/leg-3d02/output/
leg-3d02-thigh-armour.glb`) shows on the left leg's spar once the leg is mounted
on the pelvis, and on the hangar look-review stand. It is not yet buildable parts.

Open before the first `parts` / `instances` entry (from review, 2026-12-20):
- The rendered mesh still feeds pickup aim triangles, assembly ghosts and shelf
  display bounds; component ghosts and manual diagrams use the blockout.
- `frame: "source"` re-bases synchronously on the main thread at a model's first spawn.
- An `R-` mirrored part mapped to a left GLB node would render inside-out.
- `workshop._part_numbers` is filled once and never invalidated.
- `instances` lookups use the slot's `pose_source`, so a loose `__002` takes
  `__001`'s model once installed.
- Render-group merge groups bypass the 16-member cap, so a large replaced-part
  group reads back every member in one main-thread frame.
- Attachments refresh on model changes; one completed only by a non-model event
  would wait for the next change.
