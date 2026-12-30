extends "res://tests/arm_mast_input_test.gd"

func run() -> void:
	game = await boot_workshop()
	expect(await game.run_stage("arm_mast")=="","mast stage")
	driver = PlayerDriver.new(game)
	mast = game.equipment.get_equipment("arm_mast")
	var scratch := OS.get_environment("SWARM_SCRATCH")
	game.save.path = (scratch+"/AL3/" if scratch!="" else "res://verification/")+"fixture-%d.json"%OS.get_process_id()
	for bone in [false,true]:
		var s: Dictionary = mast.HOME.duplicate()
		s.merge({"height":3.0,"phase":1.0,"closed":true},true)
		if bone:s.bone = {"count":165,"turn":4,"held":false,"stroke":0}
		mast.apply(s)
		for i in 2:
			driver.stage_pose("cart",Vector3(18.62,.04,-2 if i==0 else -1.05))
			await frames(4)
			if not await press(mast,"insert","trestle","Take"):break
			driver.stage_pose("aisle",Vector3(18.65,.04,-3.12))
			await frames(4)
			await reload_mast("trestle "+str(i))
			var g = mast.guide
			expect(g.held and g.goal.visible and g.entry().verb=="Fit","keep fixture and Fit cue")
			expect(mast.cart.body.get_child(3+i).disabled,"trestle off bed")
			expect(g.pieces[i].to_global(g.CENTRES[i]).distance_to(game.camera.global_position)<1.4,"in hand")
			if not g.held:g.use()
			if i==0:driver.stage_pose("shelf",Vector3(17.90,.04,-3.35))
			await frames(3)
			if not await press(mast,"insert","trestle","Fit"):break
	var book = JSON.parse_string(FileAccess.get_file_as_string("res://assets/manual-chapters.json"))
	expect(book.standalone.arm_bone.pages[33].goal.ends_with("Pull to pause, reconnect to finish."),"bench pause and resume")
	driver.stage_pose("vise",Vector3(18.45,.04,-2.04))
	for k in [1,2]:
		var s: Dictionary = mast.motor.HOME.duplicate()
		s.copy = k
		s.count = 1
		mast.motor.restore(s)
		await frames(4)
		await reload_mast("bare block")
		var m = mast.motor
		if not await approach(mast,"swap:motor","swap"):break
		await frames(3,false)
		expect(game.manual_cue_marker.pointed.distance_to(m.VISE)<.01,"swap arrow on block")
		if k==2:
			await press(mast,"swap:motor","swap","Swap")
			expect(m.hanging(),"finished repeat")
		else:
			if not await press(mast,"motor","bearing","Take"):break
			await approach(mast,"motor","bearing")
			var axis: Vector3 = m.frame_at().basis * -m.vec(m.current().way[0])
			var screen: Vector3 = game.camera.global_basis.inverse()*axis
			expect(m.direction().dot(Vector2(screen.x,-screen.y).normalized())>.99,"press follows bearing")
			expect(not m.offer(),"loose build")
	game.save.delete(game.save.path)
	finish("SHOULDER_RESUME")
