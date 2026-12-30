extends "res://tests/chest_cup_saddle_input_test.gd"
## Bring the bowl from the trestles. The crown keeps the load through screw three.
func run() -> void:
	if not await start("chest_cup"):finish_as("CUP_INSIDE");return
	bind()
	driver=PlayerDriver.new(game)
	task="socket_crown"
	expect(stages.cup_saddle().is_empty(),"bolted saddle")
	game.equipment.get_equipment("socket_fork").work(JOINT,"cup_up")
	game.manual_progress.pin(JOINT,23)
	fasteners=game.runtime.definition(JOINT).manual[24].slots
	await frames(8)
	await flight()
	expect(game.model.milestone(JOINT,"cup_set"),"four M20s inside")
	finish_as("CUP_INSIDE")
