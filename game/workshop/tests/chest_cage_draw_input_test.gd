extends "res://tests/chest_cage_hang_input_test.gd"
## Supply the flight through the same pickup, engagement and landing as the cue walk.
func named() -> String:return "CHEST_CAGE_DRAW_INPUT"

func fly(key: String) -> void:
	var walk:=preload("res://tests/kit/manual_walk.gd").new(game)
	walk.stages=stages
	for command in ["ride_call","ride_pickup","ride_engage","ride_carry","ride_seat"]:
		var error:=await walk._ride(crane,command)
		expect(error.is_empty(),key+" "+command+" "+error)
		if not error.is_empty():return
	expect(crane._installed() and crane.attached_count()>0,"ring hangs on the rods")
	await on_magnets()

func on_magnets() -> void:
	var wind: Node=game.equipment.get_equipment("thread_wind")
	var ring: Node3D=game.runtime.node(load_id)
	var start:=ring.position
	for sid in holds():
		expect(not ride.release_error().is_empty(),"retain the ring before "+sid)
		await fasten(sid)
		if game.model.assemblies[BASE].slots[sid].is_empty():return
		if not sid.begins_with("N-"):continue
		expect(not ride.release_error().is_empty(),"tighten "+sid+" first")
		var key: String=BASE+"."+sid
		driver.look(wind._spot(key));await frames(4)
		driver.key(KEY_E);await frames(4);await driver.circle(1.6)
		driver.key(KEY_E,false);await frames(4)
		expect(wind.home[key]==1.0,"tighten "+key)
	expect(is_equal_approx(start.z-ring.position.z,.008),"nuts pull the ring onto the spacers")
	expect(ride.release_error().is_empty(),"four nuts hold the ring")
	await aboard()
