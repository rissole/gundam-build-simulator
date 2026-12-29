extends "res://tests/arm_cart_inserts_test.gd"

func setup_trip(step := "raise") -> void:
	game = await boot_workshop()
	expect(await game.run_stage("arm_mast")=="","standalone")
	driver = PlayerDriver.new(game)
	mast = game.equipment.get_equipment("arm_mast")
	game.save.path = "res://verification/forearm-%d.json"%OS.get_process_id()
	var state: Dictionary = mast.HOME.duplicate()
	state.merge({"height":3.0 if step=="raise" else 4.5,"phase":1.0,"closed":true,"swap":5,
		"travel":0.0 if step in ["raise","in"] else mast.Cart.END},true)
	state.trip = {"step":step,"progress":0.0}
	mast.apply(state)
	await frames(4)

func stand(x: float, f: float) -> void:
	driver.stage_pose("working place",mast.to_global(Vector3(x,.035,-f)))
	await frames(4)

func check_step(id: String) -> bool:
	var g = mast.guide
	expect(mast.trip.step==id and g.cue==id and (id=="done" or (g.active!=null and not g.goal.visible and g.goal.get_child_count()>0 and not g.lit.is_empty() and game.manual_cue_marker.pointed is Vector3)),
		"step "+id+" got "+mast.trip.step+" cue "+g.cue+" "+mast.trip.reason)
	return mast.trip.step==id

func checkpoint(label: String) -> void:
	var before: Array[Transform3D] = []
	for node in witnesses():before.append(node.global_transform)
	var step: String = mast.trip.step
	await reload_mast(label)
	var parts := witnesses()
	for i in parts.size():
		expect(parts[i].global_transform.is_equal_approx(before[i]),label+" "+parts[i].name+" restored")
	expect(mast.trip.held=="" and not mast.trip.sinking and mast.kit.held_id()=="",label+" inputs released")
	check_step(step)

func witnesses() -> Array:
	var t = mast.trip
	return [mast.cart.bar,t.frame,t.table,t.holds.R.Carrier,t.holds.L.Shoe,t.catcher,t.screw]

func run() -> void:
	await setup_trip()
	await stand(2.24,-1.9)
	await checkpoint("raise")
	for bad in [{"step":"level","progress":.5},{"step":"raise","progress":1.0},{"step":"missing","progress":0.0}]:
		var invalid: Dictionary = JSON.parse_string(JSON.stringify(mast.capture()))
		invalid.trip = bad
		expect(not mast.valid(invalid),"reject inconsistent state "+str(bad))
	if await take(mast,"chain","second lift","Haul"):
		await frames(2)
		expect(prompt().key=="S" and prompt().verb=="Haul","held chain names S")
		driver.key(KEY_S)
		pace = 4
		await travel(150,func():return mast.height>=3.75)
		pace = 1
		driver.key(KEY_S,false)
		await let_go()
		expect(mast.height>3.6 and mast.height<4.0,"lift interrupted")
		await checkpoint("second lift")
	await haul_to(4.5)
	await checkpoint("in")
	await stand(5.55,5.0)
	await roll_cart(KEY_W,5.147059)
	await resume_crossing()
	await roll_cart(KEY_W,8.0)
	await checkpoint("crossing")
	await roll_cart(KEY_W,mast.Cart.END)
	if check_step("pump"):
		await checkpoint("pump")
		await stand(1.3,1.95)
		await refused(mast,"release","Close both shoes","loaded posts",true)
		await stand(.45,2.75)
		if await take(mast,"pump","pump","Pump"):
			for i in 6:
				await heave(210,5)
				await frames(1)
				expect(mast.guide.arrows.visible and mast.guide.arrows.get_child(1).global_basis.x==Vector3.UP,"show return stroke")
				if i==2:
					await let_go()
					await checkpoint("third downstroke")
					if not await take(mast,"pump","resume","Pump"):break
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

# Player reload goes through a new workshop, never load_saved() on an
# already running scene. Recreate the reported stop down to the micrometre.
func resume_crossing() -> void:
	var state: Dictionary = mast.capture()
	state.travel = 5.147059
	mast.apply(state)
	var feet := Vector3(19.53205,-.009123,-.189991)
	game.player.global_position = feet
	await frames(2) # Let the registry record the standing player.
	var slot: String = game.save.path
	expect(game.save.save_now()=="","save inside the second crossing")
	game.free()
	game = await boot_workshop("",8,{"save_path":slot})
	mast = game.equipment.get_equipment("arm_mast")
	driver = PlayerDriver.new(game)
	expect(game.restored_save and mast.cart.travel==state.travel and game.player.global_position.distance_to(feet)<.08,"fresh workshop resumes at 5.147059")
