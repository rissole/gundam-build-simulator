# Power core models: for the game

Eight GLBs in `models/power-core/output/`, checked by `models/power-core/src/accept_*.py`. Axes as in the [breakdown](breakdown.md): metres, X right, Y forward, Z up, origin on the core's axis. The files are Y-up, so (X, Y, Z) here is (X, Z, −Y) in Godot; on the rig add (3.25, 1.30, 13). Every piece is modelled in its finished place.

| File | Holds | Pieces, triangles | Placed |
| --- | --- | --- | --- |
| `06-shell.glb` | Rails, skins, rims, cradles, ribs: `PC-100`, `PC-110_1` near and `_2` far, `PC-112` lid, cover rubbers `PC-115` | 105, 124,000 | Once |
| `06b-nose-catches.glb` | Nose, plug and fork (`PC-100`), keepers (`PC-110_1`, `_2`), catches (`PC-112`, `PC-112.hook_1`, `_2`), cover (`PC-115`), the contact's nuts and springs (`PC-170`) | 51, 125,000 | Once. Same keys as the shell and ring: join by key, not by file |
| `07-ring.glb` | Quarters `PC-120_1` near, `_2` top, `_3` far (hinge), `_4` bottom; their bolts `PC-120.bolt_1` to `_4`; contact `PC-170`, `PC-170.pin`; pads `PC-160_1` near, `_2` far | 45, 45,000 | Once |
| `01-door.glb`, `03-latch.glb` | Door; lever, disc, eight latches: all `PC-150 …` | 75, 65,000; 64, 84,000 | Once, together |
| `heart.glb`, `heart-works.glb` | Case; what stands inside the glass: all `PC-140` | 27, 35,000; 40, 50,000 | Once, together |
| `coil.glb` | Front coil `PC-130`, its lead `PC-131`, earth cap `PC-321` | 31, 35,000 | Coil and lead four times: Y 0, −0.32, −0.64, −0.96 from the file. Cap once, at −0.96 |

**Materials the game lacks** (sRGB, metallic, roughness, no wear): `K.Copper` #AA6840, 1, 0.38. `K.CoreGlass` #F59A0A, 0, 0.25, 35% opaque: heart's tube and rear glass, door windows; it exports solid. `K.CoreGlow` #F59A0A, 0, 0.6, emission 0.6 of the same colour: arc tube.

## Motions

Right-handed about the axis given. `door` carries `lever`, `latch_k`, `latch_spring_k`, `hinge_pin_1` to `_4` and the struts with it: turn those about the hinge too. A `merge_group` is its sub-assembly and then the motion, as `PC-150 latch_3`, `PC-131 lock_1` or `PC-130 inner_turn_01`, unless the table above names it. Coil and lead are placed four times, so their names repeat: add the copy's number. "Lever" is 0 home to 112.5° straight up.

| `motion_group` | Pivot; axis | From as modelled |
| --- | --- | --- |
| `door` | (−0.42, −1.12, 0); (0, 0, −1) | 0 to 100° |
| `lever` | Core's axis; (0, −1, 0) | 0 to 112.5° |
| `latch_k`, k 1 to 8 | Along 22.5 + 45(k − 1)° | Inwards 50 mm × (lever − 12.5) / 100, never below 0 |
| `latch_spring_k` | Its origin; the same line | Stretch along it by (56 + the latch's mm) / 56 |
| `hinge_pin_1` to `_4`, top down | Along Z | 8 mm to the barrel's middle: −Z, +Z, −Z, +Z |
| Struts PC-542 to PC-544 (in `door`) | Two crank pins r 26 at 16.5° and 196.5° + lever; two dowels r 92 at 67.5 and 247.5° | Rod's eye stays on its crank pin, tube's on its dowel, both in line; the spring's length is the distance less 23.5 mm. Only while cover PC-545 is off |
| `lock_1`, `_2` (lead), `_3` (cap) | Plug's line, X = Z, Y 0.135, 0.385, 0.065; (0.7071, 0, 0.7071) | −90° (clockwise to the player) and 3 mm inwards: open |
| `catch_1` near, `catch_2` far | (±0.2252, Y, 0.3030); (0, 1, 0) | +8° near, −8° far: free of the keeper |
| `dock_bolt_1` to `_4` | Along Y | 0 to −0.020 m |
| `contact_pin` | Along Y | +6 mm once the heart is home |
| `heart` | Along Y | 0 to −0.845 m |
| `inner_turn_01` to `_12`, then `outer_turn_01` to `_12` | – | Shown one by one, as wound |

**Order:** quarters go on far, bottom, near, top, each inwards along its own middle. Hold the dock bolts at −0.020 m while the near panel (bolt 1 is in its way) or the lid (bolt 2) goes on or off. The door swings only with the lever up. Its struts are fitted with the lever up. A lead goes in and out along 45° with its locks open. Turn the catches while the lid goes on or off: unturned, they cut 4 mm into the keepers.

## Known gaps

- **Plain screws, washers and dowels are not modelled;** their holes are empty. The game has H-12030 ×20, H-12040 ×21, H-12050 ×10 and W-12 ×34. It has no model for PC-F12025 ×20, PC-H8020 ×38, PC-F8016 ×62, PC-H16030 ×11 and PC-D12025 ×38 ([sizes](interfaces.md#shared-hardware)). Where each goes: `pieces()` in `door_checks.py` and `heart_checks.py`, the briefs' hole positions for the rest.
- **Not made:** the copper strip and its reel; a thread finish (threads are plain cylinders).
- **Pressed on purpose, so they overlap:** door rubbers, cover gasket, the rubber buttons PC-218, and the earth tongue 4 mm into the near rim. Springs PC-235 are drawn at 25 mm, fitted.
- **Unproven:** how the glass and the glow look in the game's renderer.
