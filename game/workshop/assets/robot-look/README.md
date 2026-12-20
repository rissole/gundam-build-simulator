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
  the part origin. Only the rendered mesh changes: item identity, collision,
  slot poses, aim points and ghosts still come from the blockout source.
  Unlisted parts, and entries whose node is missing, keep their blockout.
- `attachments`: visual-only groups with no game parts yet. Shown on `assembly`'s
  `slot` once it is filled (and `milestone`, if given, is met); `frame: "source"`
  places the GLB in the assembly's source space through that slot. Optional
  `nodes` / `merge_groups` select a subset. No collision or aim refinement.

Kit materials (`K.Ivory`, `K.Frame`, ...) are bound as surface materials, so
assembly render groups merge them; members sharing a `merge_group` merge as one
batch. Adding a model is data only: export the GLB here, import, add an entry.
`tests/visual_models_test.gd` checks the registry resolves.

Current: the left thigh armour (round 7) shows on the left leg's spar once the
leg is structurally ready, and on the hangar look-review stand. It is not yet a
set of buildable parts, and the leg rig is still sized for the old envelope.
