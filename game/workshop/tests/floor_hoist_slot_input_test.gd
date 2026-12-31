extends "res://tests/kit/floor_hoist_fetch.gd"
## The floor hoist at the back's rack: a tunnel wall, taller than the player, lifted out of its slot and driven off east.
func run() -> void:
	if not await begin("front_tunnel"):finish("FLOOR_HOIST_SLOT");return
	hoist=game.equipment.get_equipment("floor_hoist");await frames(5)
	await fetched("CH-919-B__001",Vector3.BACK)
	expect(game.model.integrity_errors().is_empty(),"the model holds")
	finish("FLOOR_HOIST_SLOT")

func out() -> void:
	await moves(KEY_S,1.6,"drawn back out of its slot")
	await turns(KEY_D,.6,"turned off the rack")
