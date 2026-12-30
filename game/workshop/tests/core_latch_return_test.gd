extends "res://tests/core_door_input_test.gd"
## A finished latch from the first dowel page, back on the long rack from 1 m.
func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("core_door"))
	var id := "core_latch_1"
	var error := Stages.new(game).finish_door(17)
	if error.is_empty():error = game.automation.suspend_at_station(id,"prep3")
	expect(error.is_empty(),"finished latch on the bench "+error)
	if error.is_empty():
		await frames(6)
		await lift(id)
		await set_on_rack(id)
	finish("CORE_LATCH_RETURN")
