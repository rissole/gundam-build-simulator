extends "res://tests/engine_covers_test.gd"
## The last spin's turbine shows only from low before its window. From the other sides of the cart the arrow leads there
## over the floor, and where crouching is enough it points up.
const Controller = preload("res://scripts/player_controller.gd")
var pump: Node
var guide: Node

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("booster_armoured"))
	cart = game.equipment.get_equipment("engine_cart")
	pump = game.equipment.get_equipment("pump_drive")
	guide = game.manual_control_guidance
	work_on(ENGINE)
	var led := 0
	# Where the last dowel is tapped in, then all round the cart.
	for feet in [Vector3(-.63,.025,17.32)]+around(pump._last(PUMP).point):
		if await leads_from(feet):led += 1
	expect(led >= 6,"it leads the way from most sides: %d"%led)
	finish("TURBINE_WAY")

func shows(up: float) -> bool:
	var entry: Dictionary = pump._last(PUMP)
	return game.targeting.can_see(entry.point,entry.allowed,false,entry.sight_depth,game.player.global_position+Vector3.UP*up)

## Whether it had to lead them.
func leads_from(feet: Vector3) -> bool:
	var from := "from (%.2f, %.2f)"%[feet.x,feet.z]
	await driver.stage_aim(from,pump._last(PUMP).point,feet)
	await frames(60)
	var hidden: bool = not shows(Controller.EYE) and not shows(Controller.CROUCHED_EYE)
	expect((guide.floor_way.way.size() > 0) == hidden,from+": hidden even crouched %s, a way round %s"%[hidden,guide.floor_way.way])
	var steps := 0
	while guide.floor_way.way.size() > 0 and steps < 12:
		var spot: Vector3 = guide.floor_way.way[guide.floor_way._at]
		expect(game.manual_cue_marker.pointed is Vector3 and game.manual_cue_marker.pointed.is_equal_approx(spot),"%s, step %d: the arrow is on the way"%[from,steps])
		if not await driver.walk(spot,400,.12):
			expect(false,"%s, step %d: they can walk there"%[from,steps]);return hidden
		driver.look(pump._last(PUMP).point)
		await frames(40)
		steps += 1
	expect(shows(Controller.CROUCHED_EYE) and game.manual_cue_marker.pointed == pump._last(PUMP).point,"%s: after %d steps the arrow points up at the turbine"%[from,steps])
	driver.tap(KEY_C);await frames(20)
	driver.look(pump._last(PUMP).point);await frames(3)
	expect(aimed("equipment","action","last:"+PUMP) and key_line() == "Drag Spin",from+": and crouched there it spins: "+told()+" '"+key_line()+"'")
	driver.tap(KEY_C);await frames(20)
	return hidden
