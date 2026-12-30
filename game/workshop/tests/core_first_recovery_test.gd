extends "res://tests/core_clamps_input_test.gd"
## Return to the completed rig and exercise every lift refusal.
func run() -> void:
	if not await begin("core"):return
	supports=game.equipment.get_equipment("module_supports")
	lid=game.equipment.get_equipment("core_clamps")
	crane=game.equipment.get_equipment("service_crane")
	await refused(lid,"kit:down",Clamps.OVER_FIRST,"Down with the arms aside",true)
	await swing_over()
	await with_the_core()
	finish_clamps()
