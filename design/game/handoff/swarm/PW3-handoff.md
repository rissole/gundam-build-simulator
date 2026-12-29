# PW3 • Manual part pictures on swarm/PW1

## Done

- c416bcdc (inherited) unified the catalogue drawing. render_part_images.py --check passed for 151 registered pictures and 603 source-mesh bakes.
- 0f4dbce0 regenerated lettering. The later redraw reached 12 sheets, including chest, core and foot beyond PW2's seven. All 702 changed cards differed only within the thumbnail strip. Other cells, gutters, type, signs and regions stayed identical. Headless import and author_lettering.py --check passed for 770 cards and 31 signs.
- 46455134 supplied the child root for PV-310, PV-320, both socket lifts and the keel. All five had empty pictures.
- 212b3114 uses the workshop's cached loose models and source poses for highlights and context. Camera framing projects individual bounds. Rubber and context use instance overrides. The booster seal drawing and one-shot cache remain.
- e9def8b5 separates distant fastening sites, faces the mounting sides and checks every page. The four generated build files changed only in diagram_views.
- d70cfbb1 added six manual-open places. look_shots.py check reached all six headless.

## Checks

- The completed manual_diagram_models_test failed against the old drawing with 936 errors. It now passes 576 pages, 787 registered highlights and 117 registered context instances. Mesh identity and pose matched. Each registered highlight fits the frame and spans at least 2% on one axis.
- Passed manual_diagram_cache_test, test_visual_model_rules, visual_models_test, workshop_smoke_test, manual_panel_test, manual_progress_test, manual_objectives_test, hip_build_content_test, leg_content_test and leg_armour_test.
- Ran cases directly by name to keep logs in $SWARM_SCRATCH/PW3. Scratch copies redirected the leg content and manual objectives evidence paths. No speed study.

## Pictures and next steps in order

1. Run look.yml with only set to `manual-bearing manual-yoke manual-cradle manual-thigh manual-knee manual-calf`. Headless Godot here cannot draw these. The following are expected artifact paths.
2. Inspect the manual-open pictures in order.
   - `pictures/manual-bearing.png` shows the waist bearing and bore.
   - `pictures/manual-yoke.png` shows PV-310 on the formerly blank page.
   - `pictures/manual-cradle.png` shows PV-320 on the formerly blank page.
   - `pictures/manual-thigh.png` shows the inner thigh plate against its support.
   - `pictures/manual-knee.png` separates the two knee bearing covers and bolt stacks.
   - `pictures/manual-calf.png` faces the outside of the outer calf shell.
3. If context obscures a seat, trim the affected recipe's context and rerun the page check. The prior accepted catalogue comparison is at `$SWARM_SCRATCH/PW3/catalogue.jpg`.

## Questions

- Do faint inner surfaces obscure holes or small hardware at actual display size? Authored context clipping stays in place. Bounds cannot prove visibility through other parts.
- Are the long waist bands clear turned vertically in paired panels? No rendered manual review or player judgement here.
