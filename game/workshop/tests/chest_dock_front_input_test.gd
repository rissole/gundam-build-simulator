extends "res://tests/chest_dock_plug_input_test.gd"

func pages() -> Array:return ["Front sockets"]
func named() -> String:return "CHEST_DOCK_FRONT_INPUT"

## Work down onto the front band from the mobile deck. Supply the platform
## beside the pit, then use the same hand and sight checks as on foot.
func aim_from_floor(label: String, point: Callable, seen: Callable, places: Array = []) -> bool:
	var spot: Vector3 = point.call()
	if spot.z > 10 or spot.y < 2.43:return await super(label,point,seen,places)
	var lift: Node = game.equipment.get_equipment("mobile_platform")
	var parked: Dictionary = lift.capture()
	var x := -7.4+3.05*signf(spot.x+7.4)
	lift.apply(parked.merged({"position":[x,0,9.48],"yaw":0.0,"height":1.78},true))
	await frames(4)
	var deck: Array = []
	for dz in [0.0,.35,-.35,.68,-.68]:
		deck.append(Vector3(x,1.82,9.48+dz))
	stand = Vector3.ZERO
	return await super(label,point,seen,deck)

func span() -> Vector2i:return Vector2i(0,7)
