extends "res://tests/arm_mast_input_test.gd"

func run() -> void:
	var scratch := OS.get_environment("SWARM_SCRATCH")
	var path := (scratch+"/AL2/" if scratch!="" else "res://verification/")+"resume-%d.json"%OS.get_process_id()
	game = await boot_workshop()
	expect(await game.run_stage("arm_bone")=="","bone")
	driver = PlayerDriver.new(game)
	mast = game.equipment.get_equipment("arm_mast")
	var b = mast.build
	var book = JSON.parse_string(FileAccess.get_file_as_string("res://assets/manual-chapters.json")).standalone.arm_bone.pages
	expect("drive pins down" in book[0].goal,"neck pin verb")
	expect("Slide in the key" in book[9].goal and "drive the pins" in book[9].goal,"ball key before pins")
	b.restore({"count":45,"turn":4,"held":false,"stroke":0})
	expect(b.bridge.visible,"foot supported before flange")
	b.restore({"count":46,"turn":4,"held":false,"stroke":0})
	expect(not b.bridge.visible and b.rows[46].part=="D-12040" and b.rows[47].part=="D-12040" and b.rows[48].part=="C-12040","pin before torque")
	for pair in [[98,98],[98,105],[25,27],[25,28]]:
		b.restore({"count":pair[0],"turn":4 if pair[0]>37 else 0,"held":false,"stroke":0})
		var target: Vector3 = b.rows[pair[1]].home
		driver.stage_pose("screws",Vector3(-6.52,.04,target.z))
		await frames(2)
		driver.look(target)
		await frames(3)
		driver.tap(KEY_E)
		await frames(2)
		expect(b.held and b.count==pair[0] and mast.guide.goal.visible,"take group from "+str(pair[1]))
	for spec in [[0,0,false,0],[3,0,true,.25],[37,.597217,false,0],[86,4,true,.414286],[157,4,true,.4]]:
		var state := {"count":spec[0],"turn":spec[1],"held":spec[2],"stroke":spec[3]}
		mast.build.restore(state)
		driver.stage_pose("cart",Vector3(18.53,.04,-1.84))
		await frames(2)
		game.save.path = path
		expect(game.save.save_now()=="","save "+str(spec))
		game.free()
		await frames(2)
		game = await boot_workshop("",8,{"save_path":path})
		driver = PlayerDriver.new(game)
		mast = game.equipment.get_equipment("arm_mast")
		b = mast.build
		expect(game.restored_save and b.count==spec[0] and b.turn==spec[1] and b.held==spec[2] and is_equal_approx(b.stroke,spec[3]),"fresh workshop "+str(spec))
		expect(not mast.guide.lit.is_empty() and mast.guide.goal.visible==b.held,"restored glow and destination "+str(spec))
		if b.held and await approach(mast,"bone",str(spec)):
			expect(prompt().key=="Hold E","resume on first hold")
			driver.key(KEY_E)
			await frames(2)
			var motion := InputEventMouseMotion.new()
			motion.relative = b.direction()*30
			game.automation.send(motion)
			await let_go()
			expect(b.stroke>spec[3],"first stroke advances "+str(spec))
	game.save.delete(path)
	finish("ARM_BONE_RESUME")
