# LG-01-3D-02 · Left thigh armour

Look demo 0c, stage 1 · 2026-12-20 · Blender 5.2.3, background only

[Editable scene](leg-3d02.blend) · [Comparison board](output/silhouette/comparison.jpg) · [Outline overlays](output/silhouette/round-1/summary.jpg) · [Neutral fit](output/silhouette/fit.json)

**The five shells clear the retained structure and the three neutral hip cartridge envelopes. The inherited internals obstruct all three cartridge axes.** Resolve the conflicts below before treating the complete hip mechanism as buildable. No joint or lug datum moved. Surface work awaits kit approval.

## Source and tracing

The Blender file is the working source. Leg-local metres start on the ground below the ankle, with +X inward, +Y forward and +Z up. Plate transforms are identity with vertices in assembled coordinates, as on the LG-01 thigh. Select only `thigh_armour` for a future export. The five separate objects retain their CSV identities, left suffix where handed, off-white finish and `thigh_armour_shell` merge group.

I ran [trace_setup.py](../reference/src/trace_setup.py) on an empty scene and verified the packed crops and camera projections with the reference preview check. The three cameras and empties live in `presentation/Tracing references`. The [exploded sheet](../../design/legs/images/lg01-armor-v3.jpg) establishes ownership of the wrap, cheeks and rear split. The [calibration](../reference/README.md) sets the projection of each assembled trace. The side view looks down −X, toe to the right. It supplies one flank profile for both sides. Their separate back edges and cylinder reliefs distinguish the two.

| Object | Intersected views | Main landmarks | Evaluated triangles |
| --- | --- | --- | ---: |
| LG-200__001 | Front × side | Broad centre, angled shoulders, two lower wings and knee cutout | 948 |
| LG-210-L__001 | Side × back left | Slanted front edge, outer cartridge relief, cutaway over outer drive | 452 |
| LG-215-L__001 | Side × back right | Inner shoulder, inner drive cutaway | 444 |
| LG-220-L__001 | Back left × side | Outer service edge and tapered foot | 284 |
| LG-225-L__001 | Back right × side | Inner service edge and tapered foot | 284 |
| **Five plates** | | | **2,412** |

[context.py](src/context.py) appended nine LG-01 meshes. The original fork's two transport faces, backing blocks and diagonal stays would protrude through the taper. A reversible Mask modifier removes just those six loose solids from the evaluated LG-110 copy. Its base mesh is intact. Both side skins continue over the former pad sites without pad windows. Both LG-340s are complete so their actual upper eyes, hard lines and barrels can be checked. The context collection and all its objects carry `exclude_from_export`. The reference collection is separately flagged.

[trace.py](src/trace.py) extruded each closed crop trace four metres along its sightline and retained the exact Boolean intersection. The five original solids remain as unlinked mesh data named `<part_id> | traced intersection` with fake users and the crop vertices in `crop_outlines_px`. Each plate points to its source via `trace_mesh`. These solids add no scene objects. [fold.py](src/fold.py) records the subsequent edits. Sections through the common volumes supplied the edges for the new facet strips. I refit the corners, crown and knee by hand, folded the front hems and rear channel edges, then stepped the side tongues behind the adjoining skins. The dark backing belongs to the tongues. The live modifiers give 32 mm nominal walls, 3 mm edge breaks and weighted normals. The shoulder and leading face chamfers are modelled in the control mesh. No applied surface detail.

## Size and fit

[Proportions](../../design/proportions.md#legs-and-feet) govern the span. The front concept peaks at about 1.70 m while the side trace exceeds 2 m depth. I broadened the shoulders, pulled the front and rear extremities back to Y ±0.900 and tucked the lower cheeks inward. The assembled armour measures **1.8007 m wide × 1.8000 m deep**, within the 50 mm allowance. The lowest 300 mm span 1.3067 m against 1.32 m. The toe of LG-200 reaches Z5.720. The shoulder peaks at Z8.518, above LG-01's Z8.230 top, to follow the sheet while keeping the upper paths open. The ball centre stays at Z9.20 and the knee axis at Z5.10. Hip guard and socket motion past the raised shoulders remains open.

[fit.py](src/fit.py) checked the evaluated triangles, CSV properties, assembled transforms, bounds and winding. Each plate is closed with positive signed volume, no non-manifold edges and no detected non-adjacent self-intersections. There are no detected plate-to-plate or plate-to-context crossings. The closest adjacent skins are 23.95 mm apart. The smallest structure gap is **12.59 mm** between LG-210-L and the retained fork. Minimum gaps to LG-340 are **48.87 mm outer** and **47.08 mm inner**, both at the lower rear covers. The side plates clear the same drives by 77.52 and 88.57 mm. The measurements use triangle intersection, vertex-to-face and edge-to-edge checks. For distant pairs the JSON marks conservative axis separation bounds.

### Hip cartridge conflicts

The [settled eyes](../../design/legs/thigh-and-hip.md) use the left-leg neutral endpoints from the [LG-01 check](../leg-lg01/src/verify_envelopes.py). Measured spare is the closest distance from the finite eye-to-eye segment to any evaluated armour triangle less 80 mm. This encloses the cartridge with a conservative rounded end at each eye. A separate centreline cast through the inherited meshes excluded the intended carrier itself.

| Lower eye at Z7.400, X / Y | Upper eye at Z8.600, X / Y | Spare to armour | Existing axis intersections, XYZ in metres |
| --- | --- | ---: | --- |
| LG-240 −.339 / +.339 | −.780 / 0 | 13.06 mm to LG-200 | LG-120 (−.467, +.241, 7.747) |
| LG-242 +.464 / +.124 | +.390 / +.6755 | 67.41 mm to LG-200 | LG-120 (+.444, +.269, 7.716) and LG-250 (+.412, +.510, 8.240) |
| LG-244 −.124 / −.464 | +.390 / −.6755 | 35.46 mm to LG-225-L | LG-230 (−.060, −.490, 7.550) |

LG-01's cartridge test scopes its rays to armour. The extra context casts explain why that pass can coexist with these obstructions. The spar fittings, service block and guard need engineering review. Keep the plate work separate from any relocation decision. This is neutral clearance only. Continuous joint motion, pin tools, service withdrawal, fitting the omitted hip hardware and installation order remain unverified.

## Outline and rendered inspection

[Round 1 report](output/silhouette/round-1/report.json) uses the same **Z5.90–9.30** interval as the [baseline](../reference/baseline/thigh/report.json). This includes the ball region and leaves the very bottom of the knee cutout to the full renders and slab check. The pilot includes the five plates and nine context meshes. The baseline used all 813 meshes. Missing neighbours within that band still count. Worst p95 is the larger of the two directional boundary distances.

| View | Baseline IoU / p95 mm | Proposed minimum IoU / maximum p95 mm | Round 1 IoU / worst p95 mm |
| --- | ---: | ---: | ---: |
| [Side](output/silhouette/round-1/leg_side_overlay.png) | .839 / 418 | .82 / 440 | .875920 / 305.03 |
| [Front](output/silhouette/round-1/leg_front_overlay.png) | .839 / 363 | .82 / 380 | .913097 / 292.42 |
| [Back](output/silhouette/round-1/leg_back_overlay.png) | .870 / 356 | .85 / 380 | .925545 / 278.06 |

Both thresholds passed in every view. Silhouette work stopped after round 1.

I inspected the [front](output/silhouette/front.png), [side](output/silhouette/side.png), [back](output/silhouette/back.png) and [exploded](output/silhouette/exploded.png) comparisons on the board. The centre facet tapers into the knee opening. The split covers reveal the guard. The side relief exposes more of the real drive than the drawing shows. The largest remaining differences include the bare ball and neck, the flat upper edges beside the cartridge relief and the absent knee shield. The calibrated images retain unequal horizontal and vertical scales, so the ball projects as an ellipse. The exploded view uses square pixels and temporary rotations and offsets to expose the individual plates. These observations are separate from independent look review and user approval.

## Evidence and tools

The three authoring scripts record the initial session in order, context → trace → fold. Continue editing the saved scene. The projection check, fit and render commands below run from this directory. The render rig is temporary. [boards.py](src/boards.py) pairs the captures with reference crops. [outline.py](src/outline.py) invokes the shared checker with local scratch and refuses to replace a completed round. The scoring command already used was `$p src/outline.py 1`.

```sh
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/work"
b=/opt/homebrew/bin/blender
p=../reference/work/env/bin/python
"$b" --background leg-3d02.blend --python-exit-code 1 --python ../reference/src/preview.py -- --check-only
"$b" --background leg-3d02.blend --python-exit-code 1 --python src/fit.py
"$b" --background leg-3d02.blend --python-exit-code 1 --python src/render.py
"$p" src/boards.py
shasum -a 256 -c output/silhouette/SHA256SUMS
```

[Hashes](output/silhouette/SHA256SUMS) describe the delivered files before any later edits or recaptures. The LG-01 source SHA-1 remained `07bd2e34fb5aa5d7bbce5c4aa953487f5592feba`. No Godot run, gameplay change or commit.
