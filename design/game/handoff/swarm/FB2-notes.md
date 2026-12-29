# FB2 — light pairing on workshop teardown

The Metal Forward+ log contains only the header, 22 instance_set_scenario errors
then 22 instance_set_base errors. Godot checks each light's leftover geometry
list on removal and again on destruction. That fits workshop reload or quit.
No timestamps, action markers or node names distinguish those exits.

The strongest source is part_storage._cull_stock. Camera motion switched
already drawn ShelfPart meshes between layers 1 and 0 without withdrawing them
(Godot #121989). Stock refresh changes visibility and keeps the same shelf nodes.
A temporary headless foot-stage probe found 227 eligible props and 45 visible
local lights accepting layer 1. Moving the camera from (-6,3,-1.6) to (5,1.64,10)
switched 119 visible props to zero. Their world boxes intersected 22 light boxes.
That matches both counts but bounds cannot prove renderer pairings.
Assembly frames already guarded reparenting. No scene mask overrides found.
Crane and annex visibility, setup ranges, teleporter energy and the single
temporary fill's removal showed no comparable group of live mask changes.

- render_masks.gd extracts assembly_render_group.gd's synchronous withdrawal,
  mask write and visibility restore for visuals and lights. Child visibility stays intact.
- part_storage.gd protects stock changes and sets contact and strip masks before entry.
- hangar_dressing.gd, hangar_shell.gd and gantry_dressing.gd protect existing roofs,
  glass and rear walks. Batches and hip spots get their final masks before entry.
- workshop_world.gd, mobile_work_platform.gd, rig_kit.gd and chest_lift.gd set
  sun shadow, paint and lift masks before attachment.
- test_inventory.py registers render_masks_test (15 call-order and visibility checks)
  and test_render_masks (source guard). Both passed. A planted mesh.layers = 0
  in a temporary production script failed the guard, which passed after removal.

Serial routine passes (names omit _test) include assembly_render_lifecycle,
render_separation, interaction_outline, core_storage, shelf_storage, shelf_aim,
chest_storage, leg_engine_storage, gantry_dressing, hangar_shell_clear,
mobile_platform and workshop_smoke. deep_aisles_input and chest_lift_input
timed out initially and passed on retry. Runs exceeded the 60 s warning budget.
Extra workshop_paint_test failed timing only (465 meshes in 10,570 ms vs
10,000 ms, zero shared faces). A uniform-colour shortcut did not reliably help
and was removed. No limits changed.
Headless tests cannot reproduce Metal errors or establish visual parity.
The player's Forward+ console after moving past shelves and reloading or
quitting remains the final check.
