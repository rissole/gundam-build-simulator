extends "res://tests/kit/leg_engine_bench.gd"

func run() -> void:
	adopt(await boot_workshop("cockpit_ride"))
	expect(game.model.assemblies.chest_base.location=="support:chest_lift_bed" and game.equipment.get_equipment("chest_lift").manual_state().lowered,"The chest is on the lowered lift for the ride")
	expect(game.model.assemblies.cockpit_frame.location=="station:floor_track","The cockpit starts on its track")
	var work: Node = game.equipment.get_equipment("cockpit_work")
	var ride = work.ride
	var entries: Array = work.controls().filter(func(e):return e.action=="ride")
	expect(entries.size()==1,"seat available")
	if entries.is_empty():
		finish("COCKPIT_RIDE")
		return
	await aim("ride",entries[0].point,work.track.global_position+Vector3(1.12,-.23,-.61))
	expect(aimed("equipment","action","ride"),"aim through the empty window "+told())
	driver.key(KEY_E)
	driver.key(KEY_E,false)
	await frames(3)
	expect(ride.sitting,"seated "+ride.ready_error())
	if not ride.sitting:
		finish("COCKPIT_RIDE")
		return
	var tyre := work._mesh("drive_1","CH-414") as MeshInstance3D
	var start := tyre.global_basis
	driver.key(KEY_S)
	await frames(18)
	var look := InputEventMouseMotion.new()
	look.relative = Vector2(250,-80)
	game.automation.send(look)
	driver.key(KEY_S,false)
	await frames(2)
	var stop: float = ride.distance
	expect(stop>0 and not tyre.global_basis.is_equal_approx(start),"drive turns "+ride.obstruction)
	expect(ride.yaw<-.4,"independent look")
	await frames(4)
	expect(ride.distance==stop,"release stops")
	driver.key(KEY_W)
	await frames(6)
	driver.key(KEY_W,false)
	expect(ride.distance<stop,"reverse")
	var saved: Dictionary = work.capture()
	expect(work.validate(saved).is_empty(),"partial ride can save")
	work.apply(saved)
	await frames(2)
	expect(ride.sitting and ride.distance==saved.ride.distance,"resume seated")
	driver.key(KEY_S)
	for tick in 320:
		if work.made.has("ride") or ride.obstruction!="":break
		await frames(1)
	driver.key(KEY_S,false)
	await frames(22)
	expect(work.made.has("ride"),"latch "+ride.obstruction)
	expect(work.track.global_position.is_equal_approx(Vector3(-7.4,.204,10.8)),"all wheels down")
	driver.key(KEY_W)
	await frames(4)
	driver.key(KEY_W,false)
	expect(ride.distance==ride.TRAVEL,"retained")
	driver.key(KEY_E)
	driver.key(KEY_E,false)
	await frames(3)
	expect(not ride.sitting,"exit on floor")
	finish("COCKPIT_RIDE")
