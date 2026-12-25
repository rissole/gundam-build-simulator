# Model briefs: what every one shares

Each brief carries the text below in full, so a run opens nothing else.

- **Opening line:** "This brief is self-contained. Don't open AGENTS.md skills, workshop state or other docs unless named here. Work from the repository root. Size: M, about 50 steps, at most 2 render-compare-fix rounds."
- **Kit:** `models/kit/kit.blend` (materials `K.*`). Finish each mesh with `skin(o)` from `models/kit/src/skin.py`, last and before pieces share it: shading, `Detail` UVs, `COLOR_0` wear masks. Add no wear of your own. Its `material(name)` makes what the kit lacks: `K.Copper`, `K.CoreGlass` (clear amber), `K.CoreGlow` (lit).
- **Sides:** at least 24 on anything round, or its facets wear like broken edges. Glass you see through is `K.CoreGlass`; only the arc tube is `K.CoreGlow`.
- **Axes:** metres, Z up, X right, Y forward; origin on the core's axis. Every piece in its finished place. Angles from behind (from −Y), anticlockwise from +X. r is the distance from the axis.
- **Objects:** one top-level object per piece, `<part_id>__001` and up, origin on its pivot (or its middle), pieces of one number sharing one mesh. Child objects only for what the player never separates. Extras: `instance_id`, `part_id`, `part_name` and `finish` read in code from
  the CSV, `merge_group`, `motion_group` where it moves, `armor` and `provisional` false. Plain screws, washers and dowels are not modelled: leave their holes.
- **Threads:** a plain cylinder at the outer size; no helix.
- **Export:** `/opt/homebrew/bin/blender --background FILE.blend --python models/tools/blender_export.py -- --collection NAME --out models/power-core/output/NAME.glb --parts design/torso/core/core-components.csv --subset`; it must print PASS.
- **Working rules:** Blender in the foreground: start exec with `// @exec: {"yield_time_ms": 600000}`. Never poll. Trim output with `| tail -20`. Run shared scripts, unread. Rewrite `models/power-core/work/NAME/CHECKPOINT.md` each round, at most 15 lines. At 180k context, write it and finish the round.
  If numbers conflict, keep the mating size, change form, and report it. End with at most 10 lines: files, checks, triangles, deviations.
- **Files:** `models/power-core/NAME.blend`, script `models/power-core/src/NAME.py`, output `models/power-core/output/`. One montage a round, at most 1600 px, viewed once.
- **Form section** with real surface direction, a **triangle budget,** a **check list** the run's own script prints, and an **evidence list** of at most five views. Under 10 KB.

## The runs

Independent of each other, one `.blend` and one collection each. This order shows the door and the glow first. Triangles count one of each piece.

| Order | Brief | Builds | Triangles |
| --- | --- | --- | --- |
| 1 | `03-latch` | Lever, boss, shaft, disc, one latch placed eight times | 35,000 |
| 2 | `01-door` | Plate, rim blocks, hinges, windows, seals, snatch springs | 45,000 |
| 3 | `04-heart` | Ends, glass, tie bars, hoops, contacts, grab bar | 25,000 |
| 4 | `08-heart-works` | Everything that stands inside the glass | 25,000 |
| 5 | `05-coil` | One coil with its 24 turns, one lead, earth cap | 32,000 |
| 6 | `06-shell` | Rails, skins, rims, cradles, ribs | 40,000 |
| 7 | `06b-nose-catches` | Nose disc, plug, cover, lid catches | 25,000 |
| 8 | `07-ring` | Ring quarter, front contact, pads | 30,000 |
| any time | `02-core-rig` | Workshop hardware: the core's clamps, the crane's yoke and bridge. Depends on none of the above | 15,000 |

Plain screws, washers and dowels (`H-*`, `W-12`, `PC-F*`, `PC-H*`, `PC-D12X25`) and the winding's reel are simple shapes made without Astra; only the captive dock bolt, PC-H16-CAPTIVE, is modelled, in `07-ring`. These are the models' names: the part numbers are PC-F8016, PC-F12025, PC-H8020, PC-H16030, PC-D12025 and PC-H16 (`part_numbers.py`).
