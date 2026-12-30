extends "res://tests/barrel_test.gd"
## The closed barrel's twelve big screws and their washers by real input from the floor beside the engine
## cart; the chamber is still on the crane.
func run() -> void:
	open_on(await boot_workshop("booster_barrelled"))
	expect(tracked() == [ENGINE,JOIN+2],"the barrel is closed and the big screws are next: "+str(tracked()))
	if await driven():
		expect(game.model.milestone(ENGINE,"bolted"),"the barrel holds the chamber")
		await kept("the thrust frame with its barrel")
	ended("BARREL_SCREWS")

func driven() -> bool:
	for objective in game.runtime.definition(ENGINE).manual[JOIN+2].objectives:
		if objective.op == "fit" and not await fitted_in_order(objective.slots.duplicate()):return false
	return true
