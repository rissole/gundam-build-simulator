# Model briefs: what every one shares

Each brief carries the text below in full, so a run opens nothing else.

- **Opening line:** "This brief is self-contained. Don't open AGENTS.md skills, workshop state or other docs unless named here. Work from the repository root. Size: M, about 50 steps, at most 2 render-compare-fix rounds."
- **Kit:** `models/kit/kit.blend` (materials `K.*`); `finish(mesh)` in `models/kit/src/finish.py` writes the `Detail` UVs and `COLOR_0` masks. Copy `skin()` from `models/leg-3d03/src/knee_build.py`: sharp edges from 0.53 rad before weighted normals, no edge wear on long facets of round parts.
- **Axes:** metres, Z up, X right, Y forward; origin on the core's axis. Every piece in its finished place. Angles from behind (from −Y), anticlockwise from +X. r is the distance from the axis.
- **Objects:** one top-level object per piece, `<part_id>__001` and up, origin on its pivot (or its middle), pieces of one number sharing one mesh. Child objects only for what the player never separates. Extras: `instance_id`, `part_id`, `part_name` and `finish` read in code from
  the CSV, `merge_group`, `motion_group` where it moves, `armor` and `provisional` false. Plain screws, washers and dowels are not modelled: leave their holes.
- **Threads:** a plain cylinder at the outer size; no helix.
- **Export:** `/opt/homebrew/bin/blender --background FILE.blend --python models/tools/blender_export.py -- --collection NAME --out models/power-core/output/NAME.glb --parts design/torso/core/core-components.csv --subset`; it must print PASS.
- **Working rules:** Blender in the foreground: start exec with `// @exec: {"yield_time_ms": 600000}`. Never poll. Trim output with `| tail -20`. Run shared scripts, unread. Rewrite `models/power-core/work/NAME/CHECKPOINT.md` each round, at most 15 lines. At 180k context, write it and finish the round.
  If numbers conflict, keep the mating size, change form, and report it. End with at most 10 lines: files, checks, triangles, deviations.
- **Files:** `models/power-core/NAME.blend`, script `models/power-core/src/NAME.py`, output `models/power-core/output/`. One montage a round, at most 1600 px, viewed once.
- **Form section** with real surface direction, a **triangle budget,** a **check list** the run's own script prints, and an **evidence list** of at most five views. Under 10 KB.
- **Names:** `01-door` 45,000 triangles, `03-latch` 35,000 (one latch unit counted once), `04-heart` 50,000, `05-coil` 25,000 (one coil, one lead), `06-shell` 40,000, `07-ring` 30,000 (one quarter, front contact, nose cover, pad). `02-core-rig` is workshop hardware.
