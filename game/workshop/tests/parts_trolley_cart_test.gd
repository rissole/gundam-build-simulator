extends "res://tests/kit/rig_input_section.gd"
## A parts trolley left in the leg cart's way, the cart driven from its step by the
## player's own keys with the finished leg on it: it stops short, names the trolley, and
## goes on once that is moved. The table and foot clamp are supplied at the left hip.
const CLEAR:="Move the parts trolley clear."

func run() -> void:
	if not await begin("left_leg_dock"):finish("PARTS_TROLLEY_CART");return
	var trolley: Node=game.equipment.get_equipment("parts_trolley")
	await supply(rail,{"tailstock":"hold"});await supply(rail,{"index_x":float(rail.spec.lanes.left)})
	var there:=Vector3(float(rail.spec.lanes.left),0,24.0)
	trolley._stand(Transform3D(Basis.IDENTITY,there));await frames(3)
	expect(trolley._depth(trolley.global_transform,trolley._ignored())==0.0 and [-.6,.6].all(func(x):return trolley._floored(trolley.to_global(Vector3(x,0,0)),0.0)),"the trolley can stand on the leg cart's way")
	var from: float=rail.travel_z
	if not await take(rail,"cart","leg cart at the trolley","Drive"):finish("PARTS_TROLLEY_CART");return
	driver.key(KEY_W)
	for tick in 1200:
		await frames(1)
		if not rail.blocked_reason.is_empty():break
	var stopped: float=rail.travel_z
	expect(rail.blocked_reason==CLEAR and stopped>from+.2 and trolley.global_position.is_equal_approx(there) and trolley._depth(trolley.global_transform,trolley._ignored())<.005,"the leg cart stops short of it: %.2f m on, %s"%[stopped-from,rail.blocked_reason])
	trolley._stand(Transform3D(Basis.IDENTITY,Vector3(8.0,0,20.5)));await frames(60)
	expect(rail.travel_z>stopped+.1,"clear, it drives on (%.2f)"%(rail.travel_z-stopped))
	driver.key(KEY_W,false);await let_go();await frames(24)
	expect(not rail.moving,"let go, it stops")
	finish("PARTS_TROLLEY_CART")
