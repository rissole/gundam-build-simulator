extends "res://tests/eye_bench_test.gd"

func run() -> void:
	await begin()
	for pump in ["booster_pump_1","booster_pump_2"]:
		for sid in game.runtime.definition(pump).slots:
			var uid: String = game.model.slot_definition(pump,sid).pose_source
			if not uid.begins_with("OR-218") and not uid.begins_with("OR-072"):continue
			var seat: Mesh = game.components.preview_mesh(uid)
			expect(seat==game.source[uid].mesh and game.components.seat_box(pump,sid)[1]==seat.get_aabb(),pump+" uses the exact seal seat "+uid)
	var error: String = Stages.new(game)._supply_eye()
	expect(error.is_empty() and latch.stored() and latch.made.has("shelve"),"Supplied eye goes to the head aisle "+error)
	await frames(8)
	expect(latch.stored() and work.work_on(station)=="","The shelf supports the eye and the stand is empty")
	game.save.path = path
	expect(game.save.save_now().is_empty(),"Save the supplied eye")
	var loaded: Node = await Roundtrip.boot_isolated(self,path)
	var drive: Node = loaded.equipment.get_equipment("eye_drive")
	expect(loaded.restored_save and drive.stored(),"Reload the eye on its bay "+str(loaded.bodies[build].global_position))
	var reader := PlayerDriver.new(loaded)
	var point: Vector3 = loaded.bodies[build].global_transform*SolidHandling.bounds(loaded.bodies[build]).get_center()
	await reader.stage_aim("aisle six, at the upper deck",point,Vector3(point.x+1.35,.025,point.z),3)
	reader.look(point)
	await frames(2)
	reader.tap(KEY_E)
	await frames(4)
	expect(loaded.held_build()==build,"E carries the eye from the open shelf after reload")
	loaded.get_parent().free()
	preload("res://scripts/workshop_save.gd").delete(path)
	finish("EYE_STORAGE")
