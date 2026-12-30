extends "res://tests/core_clamps_input_test.gd"

func run() -> void:
	if not await begin("core_close"):return
	supports=game.equipment.get_equipment("module_supports")
	lid=game.equipment.get_equipment("core_clamps")
	crane=game.equipment.get_equipment("service_crane")
	var error: String = stages.finish_lid(21)
	expect(error.is_empty(),"lay the lid "+error)
	lid.pressed=false
	game.equipment.get_equipment("core_controls")._queue()
	game.manual_progress.mark_dirty()
	await frames(8)
	await swing_over()
	await buttons()
	expect(lid.pressed,"the clamps press the real lid")
	await haul_bar(false,1.0)
	expect(lid.clear() and game.model.assemblies.power_core.slots.lid=="core_lid","both arms park and the lid stays")
	finish_clamps()
