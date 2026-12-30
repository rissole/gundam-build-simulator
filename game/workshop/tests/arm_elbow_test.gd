extends "res://tests/arm_cart_input_test.gd"

const Stock = preload("res://tests/kit/arm_stock.gd")

func check_stock() -> void:
	var why := Stock.overlap(mast.job)
	expect(why=="","separate stock "+why)

func prepare(stage: String) -> void:
	game = await boot_workshop()
	expect(await game.run_stage(stage)=="",stage+" starts")
	driver = PlayerDriver.new(game)
	mast = game.equipment.get_equipment("arm_mast")
	var scratch := OS.get_environment("SWARM_SCRATCH")
	game.save.path = (OS.get_environment("ARM_TEST_DIR")+"/" if OS.get_environment("ARM_TEST_DIR")!="" else scratch+"/AL4/" if scratch!="" else "user://")+stage+"-%d.json"%OS.get_process_id()
	await frames(4)

func motion(v: Vector2) -> void:
	var event := InputEventMouseMotion.new()
	event.relative = v
	game.automation.send(event)

func stand() -> void:
	var p: Vector3 = mast.job.entry().point
	var side := -1 if p.x<23.29 else 1
	var feet := Vector3(23.29+side*1.04,.04,p.z+.12)
	if p.x<20:feet = Vector3(18.46,.04,-1.98)
	driver.stage_pose("work",feet)
	await frames(3)

func drag_to(j: Node, n: int, target: float) -> void:
	for i in 18:
		if j.step!=n or j.stroke>=target:break
		motion(j.direction()*65)
		await frames(1)

func fit(resume: bool) -> bool:
	var j = mast.job
	check_stock()
	var n: int = j.step
	var label: String = str(n)+" "+j.current().name
	var page: Dictionary = game.manual_progress.tracked()
	expect(not page.is_empty() and mast.guide.cue in page.definition.cues,label+" tracked")
	expect(not mast.guide.lit.is_empty() and mast.guide.lit[0].material_overlay!=null and mast.guide.active.is_visible_in_tree(),label+" lit")
	await stand()
	if not await press(mast,"fit",label):return false
	expect(j.held and mast.guide.goal.visible,label+" ghost")
	await stand()
	if not await approach(mast,"fit",label):return false
	await frames(2,false)
	expect(mast.guide.arrows.visible,label+" direction")
	driver.key(KEY_E)
	await frames(2)
	motion(-j.direction()*40)
	await frames(1)
	expect(j.stroke==0,label+" wrong direction")
	motion(j.direction()*90)
	await frames(1)
	expect(j.stroke>0 and j.stroke<1,label+" partial")
	if resume:
		await let_go()
		await reload_mast(label)
		j = mast.job
		check_stock()
		if not await approach(mast,"fit",label):return false
		driver.key(KEY_E)
		await frames(2)
	if j.ops[n].verb=="Tap" or (j.book()=="arm_frame" and n==37):
		await drag_to(j,n,.5)
		expect(j.stroke==.5,label+" first stop")
		if n==37:
			await drag_to(j,n,.8)
			expect(j.stroke==.8,label+" aligned with dowels")
	await drag_to(j,n,1)
	await let_go()
	await frames(2)
	expect(j.step==n+1,label+" complete")
	return j.step==n+1

func run() -> void:
	await prepare("arm_elbow")
	expect(mast.height==4.5 and mast.ring.step==141 and mast.guide.cue=="jack","raised and pinned")
	check_stock()
	await roll_cart(KEY_W,mast.cart.END)
	expect(mast.job.step==1 and mast.cart.locked,"cart caught")
	while mast.job.step in range(1,18):
		if not await fit(mast.job.step in [2,3,7,14]):break
		if mast.job.step==2:
			for pad in mast.ring.pads:
				expect(absf(pad[1].global_position.y+.014-2.74)<.001,"plate supported")
				var pad_box: AABB = pad[1].global_transform*pad[1].get_aabb()
				for i in range(1,9):
					var screw: Vector3 = mast.cart.bone.global_transform*mast.job.rows[i].at
					screw.y = pad_box.get_center().y
					expect(not pad_box.grow(.014).has_point(screw),"driver clears split pad "+str(i))
		if mast.job.step==6:expect(not mast.job.lift.visible,"jack released")
	expect(mast.job.step==18,"both wheels fixed")
	if mast.job.step==18:
		expect(mast.guide.goal.material.get_shader_parameter("glow_color")==mast.guide.Target.GHOST_COLOR,"cyan return")
		driver.stage_pose("behind bar",Vector3(23.29,.04,-1.72))
		await frames(4)
		await roll_cart(KEY_S,0)
		expect(mast.guide.cue=="done","cart back")
		for r in mast.job.rows:expect(r.mesh.global_transform.is_equal_approx(mast.cart.bone.global_transform),r.uid+" seated")
	game.save.delete(game.save.path)
	finish("ARM_ELBOW")
