# PW2 • waist and catalogue pictures

## Done on swarm/PW1

- 0595a57f uses the loose model selected by Godot, including cuts, grouped nodes, mirrors and part poses. It reads the live FINISHES dictionary, including Machined bcbab4. The first registered copy wins if a kind mixes sources.
- 3b76546d turns two caps and uses the manual's rubber colour for fine dark lines.
- The hip, wiring, armour and other recipes call author_leg_prototype.catalogue_images. It used to flatten primitives into SVGs. Card printing separately shaded the blockout mesh. Both now use the same model picture, an embedded PNG at the existing SVG path. All import sidecars stayed byte-identical.
- 796 live kinds. All 691 registry instances matched across 158 kinds. W-12, W-24, H-12030, H-12040, H-12050, H-24070 and H-36140 already had model PNGs. 151 schematic kinds changed below. 49 live schematics have no registered replacement.
- The 596 model PNGs cover 139 pitch and foot kinds, 150 core, 166 chest, 68 calf engine and 73 booster. No chosen foot placeholder remained. Only 19 PNGs changed, refreshing older Machined, Cast and Milled finishes on B-20042, BP-151/160/162 and LG-454/601/602/607–614/616/619/628/639.

## Former schematic numbers

- H-24090 S-24090 S-36140 W-36
- LG-100-L LG-100-R LG-110 LG-120-L LG-120-R LG-125 LG-130 LG-135 LG-140 LG-150 LG-155
- LG-210-L LG-215-L LG-220-L LG-225-L LG-230 LG-240-L LG-242-L LG-244-L LG-250-L LG-255 LG-256 LG-265-L LG-266-L LG-270-L LG-271-L
- LG-310 LG-320-L LG-325-L LG-330 LG-341 LG-342 LG-343 LG-344 LG-345-A LG-345-B LG-346-A LG-346-B
- LG-347 LG-348 LG-349 LG-350 LG-351 LG-352 LG-353 LG-354 LG-355 LG-356 LG-357 LG-358 LG-359 LG-360 LG-361 LG-362 LG-363 LG-364 LG-365
- LG-410-L LG-415-L LG-420 LG-430 LG-440 LG-444 LG-460-A LG-460-B LG-461 LG-470 LG-480 LG-482-L LG-483-L
- LG-500 LG-501-L LG-502-A LG-502-B LG-503-L LG-504 LG-505 LG-506-A LG-506-B LG-510 LG-511 LG-512 LG-513 LG-520-A LG-520-B LG-520-C LG-521 LG-H12230 LG-H24100 LG-K95 LG-P95280
- PV-100 PV-102-L PV-102-R PV-103 PV-104 PV-105 PV-110-L PV-110-R PV-115 PV-201 PV-202 PV-203 PV-204 PV-205 PV-206 PV-207 PV-208 PV-209
- PV-300 PV-301 PV-302 PV-303 PV-310 PV-311 PV-312 PV-313 PV-314 PV-320 PV-321 PV-330 PV-401 PV-402 PV-403 PV-404
- PV-502 PV-505 PV-510-L PV-510-R PV-511 PV-520 PV-521-L PV-521-R PV-530-L PV-530-R PV-540 PV-541 PV-542-L PV-542-R PV-550 PV-551 PV-552-L PV-552-R PV-H24080 PV-H36160 PV-P40120 PV-P60220

## Pictures and checks

- The worktree-local PW2/changed.jpg pairs all 170 old and new images, old left, at 1600 × 1598. The requested $SWARM_SCRATCH/PW2 location was outside the permitted worktree.
- Compared with models/hip-pv01/output/waist/parts.jpg, the pinion teeth, bores and orange stops read clearly. The steel looks flatter, the cradle underside darker and thin wiring still faint. No player or browser assessment.
- Headless import succeeded. All 151 imported SVGs have visible pixels. render_part_images.py --check matched all 747 bakes byte for byte. author_hip_build.py --check passed.
- run_regressions.py --jobs 1 --only test_visual_model_rules visual_models_test manual_diagram_cache_test parts_hall_test pockets_model_test workshop_smoke_test passed all six.
- Manual check FAILED. A headless workshop probe called diagram_entries and show_parts on 18 pelvis, yaw and lean pages. All 16 populated views matched their slot sources and fit the camera bounds. All 25 highlighted waist instances used the source mesh instead of the registered model. Lean yoke and Lean cradle had empty highlight lists, omitting PV-310 and PV-320. No claim about occlusion.
- author_lettering.py --check FAILED at hip_1. Shipped sheets are outside the packet's asset list. A separate bake and check passed for 763 cards and 31 signs. Only 150 affected cells differed, including one fastener. All other pixels and regions matched.

## Next steps in order

1. With sheet scope, run author_lettering.py, import headless and check again. Commit only booster_engines, fasteners, hip_1, hip_2, leg_drives, legs and limbs_torso PNGs under assets/lettering.
2. In a manual packet resolve registered visuals in manual_diagram.gd and supply the child roots in the two empty authored views. Recheck all 27 against the camera using their model bounds.

## Questions

- May a follow-up change the seven physical sheets and the manual files? Both remain untouched here.
