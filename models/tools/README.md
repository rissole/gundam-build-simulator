# Model tools

Shared scripts for modelling runs. Run them by name; don't copy or re-read them.
Each prints a short report and exits 1 on failure. Use `--help` for every option.

| Script | Runs in | Use |
| --- | --- | --- |
| `blender_export.py` | Blender | Export one collection as a robot-look GLB, checking the finish contract first |
| `glb_audit.py` | Plain `python3` | Audit any exported GLB (export runs it too) |
| `fit_check.py` | Blender | Solids, seated contacts, straight removal paths and clearance in a saved scene |
| `codex_run_stats.py` | Plain `python3` | Astra quota and per-run token stats |
| `claude_run_stats.py` | Plain `python3` | Claude agents' context sizes now, and token spend per role |

```sh
B=/opt/homebrew/bin/blender
$B --background SCENE.blend --python models/tools/blender_export.py -- \
   --collection knee --out models/RUN/output/NAME.glb --csv models/RUN/output/NAME/triangles.csv \
   [--parts design/legs/leg-components-detailed.csv --where subassembly=knee-joint,knee-armor]
python3 models/tools/glb_audit.py OUT.glb [--parts CSV --where 'col=a,b&col2~text' --per N] \
   [--subset] [--hardware-totals] [--nodes]
$B --background SCENE.blend --python models/tools/fit_check.py -- \
   --parts knee --context thigh_armour context --sequence LG-300 LG-330 ... \
   [--order bench_step] [--kit] [--release-mm 59] [--allow-contact LG-155 LG-100-L] \
   [--clearance thigh_armour "LG-340..." 10] [--json fit.json]
```

**Export** never saves the `.blend`, refuses objects that break the contract
(mesh, det 1 transform, `instance_id` = name, UV0 `Detail`, active colour
`COLOR_0`, required extras typed, `K.*` materials), writes beside `--out` and
moves the file into place only on PASS. `--split PART_ID --piece-motion rod=GROUP`
exports a part's vertex groups as child pieces under the instance node.

**Moving pieces with their own pivots** are child objects: parented straight to the
instance, in the same collection, named `<instance>.<piece>`, origin on the pivot, with
their own `motion_group` and `merge_group` and no `instance_id`. One level deep. Pieces may
share a mesh. The export reads each pivot back from the file.

**Kit materials** export as plain values: viewport colour, metallic and roughness. Only
`K.CoreGlow` also keeps its emission (plain colour and strength on its Principled node), and
both tools refuse it without any. `K.Copper`, `K.CoreGlow` and the clear `K.CoreGlass` came with
the power core and are made by `models/kit/src/skin.py`; the game's `robot_kit_finish.gd` has no
finish for them yet, and glass exports opaque: the game sets how clear it is.

**Before committing a `.blend`** run `blend_clean.py -- FILE.blend`: it takes home paths out
(the kit's texture path and the file browser's last folder). Strip PNGs with `magick -strip`.

**Audit** checks one root node per instance, unique names, required extras and
types (`instance_id part_id part_name finish merge_group` str, `armor provisional`
bool; `motion_group render_frame owner` str when present; `--require KEY` adds),
kit materials, triangles with `COLOR_0` and `TEXCOORD_0`, no `merge_group`
across `motion_group`/`render_frame`, and optional counts, names and finishes
against a part CSV. Shared meshes per part id are a warning.

**Partial deliveries.** A run that builds part of an assembly can still check
counts. `--subset` checks only the part ids present in the GLB and lets each
count be at most the CSV quantity (parts the run hasn't built are ignored, and
so are assembly rows with no object, such as LG-340 and LG-450). Add
`--hardware-totals` where hardware rows (category `hardware`, `bolt` or
`washer`) are totals for the whole assembly rather than per use, as in
`hip-components.csv`: those rows then ignore `--where`, so `--where` can select
the run's structural parts by subassembly. A part id that isn't in the CSV at
all and whose instances are all `provisional` is a warning, not a failure. Per-use
foot rows such as `M24 x 60 bolt - Ankle pin caps` also accept `part_name`
`Ankle pin caps`. Export takes the same flags. Typical calls:

| Delivery | Flags |
| --- | --- |
| Leg run, part of a subassembly | `--parts design/legs/leg-components-detailed.csv --where subassembly=... --subset` |
| Foot run | `--parts design/legs/foot-and-ankle/foot-components.csv --where subassembly=... --where 'subassembly=foot-hardware&name~<use>,<use>' --subset` |
| Hip run | `--parts design/torso/hip-components.csv --where subassembly=... --hardware-totals --subset` |
| Finished assembly | drop `--subset` so every count must match exactly |

**Fit** reads per-object extras: `withdrawal` (unit vector, world), `owner`,
`category`/`seat` (fasteners), `captive` and `release_mm`. Fasteners come out
before their owner; captive ones retract `release_mm` then leave with it. Without
`--sequence`/`--order` each part is tested with everything else in place.
Straight paths only: doglegs, rotations, hinges and multi-piece parts still need
a short run-specific check.

Verified 2026-12-20 on `models/leg-3d02`: export of `knee` and `thigh_armour`
reproduces the committed GLBs and triangle CSVs byte for byte (hip `pv200` with
`--split PV-207 PV-P60220 --piece-motion rod=pv200_rod` too); fit reproduces
`detail/fit.json` clearances (18.16 / 101.16 mm) and 97 seated contacts, and the
knee's remaining failures are exactly `knee_fit.py`'s special cases (S14 spar,
LG-310 dogleg, LG-155 unload).
Rechecked 2026-12-25 with child pieces and the two materials added: the same three exports are
still byte for byte the committed files, and all 129 GLBs in the repository audit as before.
