extends "res://tests/kit/floor_hoist_fetch.gd"
## The floor hoist at the roof's rack (tools/chest_racks.py): a plate hooked off its stack with the next stack 100 mm away,
## pulled straight out, turned north and driven on past the engine's cart.
func run() -> void:
	if not await begin("front_tunnel"):finish("FLOOR_HOIST_ROOF");return
	hoist=game.equipment.get_equipment("floor_hoist");await frames(5)
	await fetched("CH-930-R__001",Vector3.LEFT)
	expect(game.model.integrity_errors().is_empty(),"the model holds")
	finish("FLOOR_HOIST_ROOF")

func out() -> void:
	await moves(KEY_S,1.6,"pulled straight out")
	await turns(KEY_D,1.2,"turned north in the open bay")
	await moves(KEY_W,1.0,"driven on past the engine's cart")
