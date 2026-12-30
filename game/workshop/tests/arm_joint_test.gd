extends "res://tests/arm_forearm_hold_test.gd"

func start_job(stage := "arm_joint") -> void:
	game = await boot_workshop()
	expect(await game.run_stage(stage)=="",stage+" starts")
	driver = PlayerDriver.new(game)
	mast = game.equipment.get_equipment("arm_mast")
	var scratch := OS.get_environment("ARM_TEST_DIR")
	game.save.path = (scratch+"/" if scratch!="" else "user://")+stage+"-%d.json"%OS.get_process_id()
	await frames(4)

func position_for_fit() -> void:
	var p: Vector3 = mast.job.entry().point
	var feet := Vector3(18.48,.04,-1.66)
	if p.x<18.3:feet = Vector3(16.68,.04,p.z)
	if p.x>21:feet = Vector3(23.29+(-1.18 if p.x<23.29 else 1.18),.04,p.z+.13)
	if p.x>21 and mast.job.book()=="arm_rams" and mast.job.step>=58:feet.z = -4.02
	if mast.job.book()=="arm_joint" and mast.job.side_lift():feet = mast.job.lift_stand()
	driver.stage_pose("work",feet)
	await frames(4)

func motion(v: Vector2) -> void:
	var event := InputEventMouseMotion.new()
	event.relative = v
	game.automation.send(event)

func fit(resume: bool) -> bool:
	var j = mast.job
	var n: int = j.step
	var label: String = str(n)+" "+j.current().name
	expect(preload("res://tests/kit/arm_stock.gd").overlap(j)=="",label+" separate stock")
	var page: Dictionary = game.manual_progress.tracked()
	expect(not page.is_empty() and mast.guide.cue in page.definition.cues,label+" tracked")
	expect(not mast.guide.lit.is_empty() and mast.guide.active.is_visible_in_tree(),label+" lit")
	await position_for_fit()
	if not await press(mast,"fit",label):return false
	expect(j.held and mast.guide.goal.visible,label+" ghost")
	await position_for_fit()
	if not await approach(mast,"fit",label):return false
	await frames(2,false)
	expect(mast.guide.arrows.visible,label+" direction")
	driver.key(KEY_E)
	await frames(2)
	motion(-j.direction()*40)
	await frames(1)
	expect(j.stroke==0,label+" wrong direction")
	motion(j.direction()*35)
	await frames(1)
	expect(j.stroke>0 and j.stroke<1,label+" partial")
	if resume:
		await let_go()
		await reload_mast(label)
		j = mast.job
		expect(preload("res://tests/kit/arm_stock.gd").overlap(j)=="",label+" stock after restore")
		if not await approach(mast,"fit",label):return false
		driver.key(KEY_E)
		await frames(2)
	if j.book()=="arm_rams" and j.lifting():
		var saved_stroke: float = j.stroke
		var side := int(j.step>=27)
		var faces := PackedVector3Array()
		for i in 46:
			if i not in [43,45]:faces.append_array(j.rows[side*46+i].mesh.mesh.get_faces())
		var load_mesh := TriangleMesh.new()
		load_mesh.create_from_faces(faces)
		for k in 101:
			j.stroke = .01*k
			j.follow()
			var sling: Vector3 = j.straps[side].to_global(j.PICKUP)
			var rope: Node3D = j.mast.build.rope
			var local: Transform3D = j.rows[side*46].mesh.global_transform.affine_inverse()
			for box in [j.mast.build.head,j.mast.build.jib.get_child(0)]:
				var bounds: AABB = box.get_aabb()
				var t: Transform3D = local*box.global_transform
				for edge in 8:
					for bit in [1,2,4]:
						if edge&bit:continue
						expect(not load_mesh.intersect_segment(t*bounds.get_endpoint(edge),t*bounds.get_endpoint(edge+bit)),"ram clear of "+box.name+" "+str(k))
			for line in [rope,j.return_line]:
				if not line.visible:continue
				var t: Transform3D = local*line.global_transform
				for i in 8:
					var rim := Vector3.RIGHT.rotated(Vector3.UP,TAU*i/8)*.012
					expect(not load_mesh.intersect_segment(t*rim,t*(rim+Vector3.DOWN)),"ram clear of fall "+str(k))
			var tip := rope.to_global(Vector3.DOWN)
			if j.return_line.visible:
				for segment in j.reeving.wrap:
					expect(tip.distance_to(segment.global_position)<.001,"continuous fall over beam")
					expect(absf(tip.distance_to(j.SHEAVE)-j.Lift.RADIUS)<.00001,"groove radius")
					expect(absf((tip-j.SHEAVE).dot(j.reeving.wheel.global_basis.z))<.00001,"between cheeks")
					tip = segment.to_global(Vector3.DOWN)
				expect(tip.distance_to(j.return_line.global_position)<.001,"continuous exit")
				expect(absf((tip-j.SHEAVE).dot(j.return_line.global_basis.y.normalized()))<.00001,"tangent exit")
				expect(absf((j.reeving.entry-j.SHEAVE).dot(rope.global_basis.y.normalized()))<.00001,"tangent entry")
				tip = j.return_line.to_global(Vector3.DOWN)
			expect(tip.distance_to(sling)<.001,"sling supported "+str(k))
		j.stroke = saved_stroke
		j.demand = saved_stroke
		j.follow()
	if j.book()=="arm_shells" and j.supported(j.current()):
		motion(j.direction()*530)
		await frames(4)
		expect(j.stroke<.25,label+" load resists flick")
		await travel(320,func():return j.step!=n)
	elif j.book()=="arm_cooler" and j.verb() in ["Turn","Spin"]:
		motion(j.direction()*650)
		await frames(2)
		expect(j.step==n and j.stroke<.5,label+" single flick cannot skip turn")
		await travel(140,func():return j.step!=n)
	elif j.book()=="arm_rams" and (j.glide() or j.lifting()):
		var trial: bool = j.glide()
		motion(j.direction()*530)
		await frames(4)
		expect(j.stroke<.25,label+" load resists flick")
		if not trial:
			await travel(240,func():return j.stroke>.58 or j.blocked)
			await let_go()
			expect(not j.blocked and j.stroke>.58,"crossing behind carrier")
			await reload_mast("suspended crossing")
			j = mast.job
			if not await approach(mast,"fit",label):return false
			driver.key(KEY_E)
			await frames(2)
			motion(j.direction()*530)
		await travel(340,func():return j.step!=n or (trial and j.stroke==.5))
		if trial:
			expect(j.step==n and j.stroke==.5,label+" reversal")
			motion(j.direction()*530)
			await travel(150,func():return j.step!=n)
	else:
		for i in 18:
			motion(j.direction()*65)
			await frames(1)
			if j.step!=n or (j.ops[n].verb=="Pulse" and j.stroke==.5):break
	await let_go()
	await frames(2)
	expect(j.step==n+1,label+" complete")
	return j.step==n+1

func run() -> void:
	await start_job()
	while mast.job.step<4:
		if not await fit(mast.job.step==0):break
	driver.stage_pose("bar",Vector3(17.74,.04,.43))
	await frames(4)
	if check_step("in"):
		await roll_cart(KEY_W,8.0)
		await checkpoint("crossing")
		await roll_cart(KEY_W,mast.cart.END)
	if check_step("pump"):
		await stand(.45,2.75)
		if await take(mast,"pump","pump","Pump"):
			for i in 6:
				await heave(210,5)
				if i==2:
					await let_go()
					await checkpoint("third downstroke")
					if not await take(mast,"pump","resume","Pump"):break
				await heave(-210,5)
			await let_go()
	while mast.job.step in range(6,15):
		if not await fit(mast.job.step in [10,14]):break
	expect(mast.job.step==15,"guides secure")
	game.save.delete(game.save.path)
	finish("ARM_JOINT")
