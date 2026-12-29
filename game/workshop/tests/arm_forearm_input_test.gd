extends "res://tests/arm_cart_input_test.gd"

func setup_trip(step := "raise") -> void:
	game = await boot_workshop()
	expect(await game.run_stage("arm_mast")=="","standalone")
	driver = PlayerDriver.new(game)
	mast = game.equipment.get_equipment("arm_mast")
	game.save.path = "res://verification/forearm-%d.json"%OS.get_process_id()
	var state: Dictionary = mast.HOME.duplicate()
	state.merge({"height":3.0 if step=="raise" else 4.5,"phase":1.0,"closed":true,"swap":5,
		"travel":0.0 if step in ["raise","in"] else mast.Cart.END},true)
	mast.trip.step = step
	mast.apply(state)
	await frames(4)

func stand(x: float, f: float) -> void:
	driver.stage_pose("working place",mast.to_global(Vector3(x,.035,-f)))
	await frames(4)

func check_step(id: String) -> bool:
	var g = mast.guide
	expect(mast.trip.step==id and g.cue==id and (id=="done" or (g.active!=null and g.goal.visible and game.manual_cue_marker.pointed is Vector3)),
		"step "+id+" got "+mast.trip.step+" cue "+g.cue+" "+mast.trip.reason)
	return mast.trip.step==id

func run() -> void:
	await setup_trip()
	await stand(2.24,-1.9)
	check_step("raise")
	await haul_to(4.5)
	check_step("in")
	await stand(5.55,5.0)
	await roll_cart(KEY_W,mast.Cart.END)
	if check_step("pump"):
		await stand(.45,2.75)
		if await take(mast,"pump","pump","Pump"):
			for i in 6:
				await heave(210,5)
				await heave(-210,5)
				expect(mast.trip.step=="catch_top" if i==5 else is_equal_approx(mast.trip.progress,(i+1)/6.0),"stroke "+str(i+1)+" "+str(mast.trip.progress))
			await let_go()
		check_step("catch_top")
		var heel = mast.guide.pieces[3].find_child("Heel_Pad",true,false)
		var block = mast.trip.frame.find_child("AR-332*",true,false)
		var pad: AABB = heel.global_transform*heel.mesh.get_aabb()
		var seat: AABB = block.global_transform*block.mesh.get_aabb()
		expect(absf(pad.end.y-seat.position.y)<.001,"heel contact "+str(pad)+" "+str(seat))
	game.save.delete(game.save.path)
	finish("ARM_FOREARM_INPUT")
