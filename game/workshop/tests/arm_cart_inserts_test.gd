extends "res://tests/arm_cart_input_test.gd"

func run() -> void:
	game = await boot_workshop()
	expect(await game.run_stage("arm_mast")=="","standalone")
	driver = PlayerDriver.new(game)
	mast = game.equipment.get_equipment("arm_mast")
	game.save.path = "res://verification/inserts-%d.json"%OS.get_process_id()
	var parked: Dictionary = mast.HOME.duplicate()
	parked.merge({"height":3.0,"closed":true,"phase":1.0},true)
	mast.apply(parked)
	driver.stage_pose("behind returned cart",Vector3(17.74,.02,.22))
	await frames(5)
	await exchange(true)
	game.save.delete(game.save.path)
	finish("ARM_CART_INSERTS")

func approach(machine: Node, action: String, label: String) -> bool:
	var aimed := await super(machine,action,label)
	if aimed and action=="insert" and mast.guide.held:
		var g = mast.guide
		expect(g.goal.material.get_shader_parameter("glow_color")==g.Target.GHOST_READY_COLOR,"Fit is ready "+label)
		expect(game.manual_cue_marker.marker.color==game.manual_cue_marker.READY,"arrow ready "+label)
	return aimed

func exchange(interrupt: bool) -> void:
	await fit_inserts(interrupt,5)
	expect(mast.swap==5 and not mast.guide.goal.visible and not mast.guide.lit.is_empty() and mast.guide.active==mast.kit.parts.chain.grip,"all three inserts")

func fit_inserts(interrupt: bool, amount: int) -> void:
	await walk_to(18.65,.22)
	for i in amount:
		cued(mast.guide.pieces[i],"insert"+str(i)+"false")
		if i<2:await walk_to(18.65,-2.0 if i==0 else -1.05)
		else:await walk_to(18.65,-3.15)
		var label: String = mast.guide.NAMES[i]
		if not await press(mast,"insert",label,"Take"):break
		expect(game.hands.occupant()==label,"hands hold "+label)
		cued(mast.guide.pieces[i],"insert"+str(i)+"true")
		driver.look(game.camera.global_position+Vector3.UP*2+Vector3.FORWARD)
		await frames(2)
		expect(mast.guide.goal.material.get_shader_parameter("glow_color")==mast.guide.Target.GHOST_COLOR,"off target "+label)
		if i<2:
			await walk_to(18.65,-3.13)
			if i==0:await walk_to(17.90,-3.35)
		else:await walk_to(18.65,-1.9 if i!=3 else -.85)
		if not await press(mast,"insert",label,"Fit"):break
		expect(mast.swap==i+1 and not game.hands.occupied(),"fitted "+label)
		for mesh in [mast.guide.pieces[i]]+mast.guide.pieces[i].find_children("*","GeometryInstance3D",true,false):
			if mesh is GeometryInstance3D:expect(mesh.material_overlay==null,"released "+label)
		if i==0:await walk_to(18.65,-3.15)
		if interrupt and i==1:await reload_mast("trestles out")
		if interrupt and i==2:await reload_mast("V only")
