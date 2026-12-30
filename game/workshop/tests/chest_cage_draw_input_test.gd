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
		if wind._spot(key).y>ring.global_position.y:
			var hidden:=Vector3(-7.15,1.63,12.75)
			var clear:=Vector3(-8.78,1.63,12.45)
			expect(not wind._shows(hidden,key) and wind._shows(clear,key),"fork sight "+key)
			game.player.global_position=hidden-Vector3.UP*1.61
			await frames(4)
			driver.look(wind._spot(key));await frames(36)
			var path: Array=game.manual_control_guidance.floor_way.way
			expect(not path.is_empty() and wind._draw_view(path.back()+Vector3.UP*1.63,key),"walkable oblique view for "+key)
			driver.key(KEY_E);await frames(4);await driver.circle(.375)
			driver.key(KEY_E,false);await frames(4)
			expect(wind.home[key]==0,"no winding through fork")
			game.player.global_position=clear-Vector3.UP*1.61
			await frames(4)
		driver.look(wind._spot(key));await frames(4)
		driver.key(KEY_E);await frames(4);if sid==holds()[4]:
			await driver.circle(.375)
			driver.key(KEY_E,false);await frames(4)
			expect(wind.home[key]>.25 and wind.home[key]<.75,"part turn")
			await check_draw(start.z-.002*wind.home[key])
			driver.look(wind._spot(key));await frames(4)
			driver.key(KEY_E);await frames(4)
		await driver.circle(1.6)
		driver.key(KEY_E,false);await frames(4)
		expect(wind.home[key]==1.0,"tighten "+key)
	expect(is_equal_approx(start.z-ring.position.z,.008),"nuts pull the ring onto the spacers")
	expect(ride.release_error().is_empty(),"four nuts hold the ring")
	await check_draw(start.z-.008)
	await aboard()

func check_draw(z: float) -> void:
	var path:="user://ring-draw-%d.json"%OS.get_process_id()
	var error: String=RoundTrip.Save.new(game,path).write(game.save.snapshot())
	expect(error.is_empty(),"save ring: "+error)
	if not error.is_empty():return
	var twin: Node=await RoundTrip.boot_isolated(self,path)
	for workshop in [game,twin]:
		var ring: Node3D=workshop.runtime.node(load_id)
		expect(absf(ring.position.z-z)<.00001,"mounted ring at %s, got %s"%[z,ring.position.z])
	twin.get_parent().free()
	DirAccess.remove_absolute(path)
