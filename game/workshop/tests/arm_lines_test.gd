extends "res://tests/arm_joint_test.gd"

func prepare(n: int, stage := "arm_lines") -> void:
	game = await boot_workshop()
	expect(await game.run_stage(stage)=="",stage+" starts")
	driver = PlayerDriver.new(game)
	mast = game.equipment.get_equipment("arm_mast")
	var scratch := OS.get_environment("SWARM_SCRATCH")
	game.save.path = (scratch+"/AL6/" if scratch!="" else "user://")+stage+"-%d.json"%OS.get_process_id()
	if n:
		var state: Dictionary = mast.capture()
		state.job.step = n
		mast.apply(state)
	await frames(4)

func position_for_fit() -> void:
	var j = mast.job
	if j.shells and j.held and j.supported(j.current()):
		await stand(1.66 if j.entry().point.x<23.29 else -1.66,.54)
	else:await super.position_for_fit()

func operate() -> bool:
	var j = mast.job
	var n: int = j.step
	var label := str(n)+" "+str(j.ops[n].title)
	expect(not mast.guide.lit.is_empty(),label+" lit")
	expect(mast.guide.cue in game.manual_progress.tracked().definition.cues,label+" tracked")
	if n in [52,53]:await stand(2.45,-1.63)
	elif n==49:await stand(2.45,-2)
	elif n in [51,54]:await stand(1.78,.95)
	else:await position_for_fit()
	if not await approach(mast,"operate",label):return false
	driver.key(KEY_E)
	await frames(6)
	expect(j.stroke>0 and j.stroke<1,label+" started")
	if n==52:
		await travel(310,func():return j.degrees()>50)
		expect(j.bearing() and j.degrees()>50 and j.degrees()<55,"first stroke held under oil")
		var high: Vector3 = j.rows[2].mesh.global_transform*j.rows[2].at
		expect((j.arm.frame.to_local(high)).x<.4,"high pin drawn in")
	if n in [39,49,52,55]:
		await let_go()
		await reload_mast(label)
		j = mast.job
		if not await approach(mast,"operate",label):return false
		driver.key(KEY_E)
	await travel(650 if n==52 else 120,func():return j.step!=n)
	await let_go()
	expect(j.step==n+1,label+" complete "+j.reason)
	if n==49:expect(j.bearing(),"both rams carry load")
	if n==52:expect(is_equal_approx(j.degrees(),100),"100 degree stop")
	if n==53:expect(is_equal_approx(j.degrees(),90),"90 degree return")
	if n==58:
		var pad = mast.guide.pieces[3].find_child("Heel_Pad",true,false)
		var top: AABB = pad.global_transform*pad.get_aabb()
		expect(absf(top.end.y-.896447)<.001,"heel contact height "+str(top))
		expect(mast.cart.docked() and mast.cart.locked and mast.cart.bar.rotation.x< -1.34,"deck locked and grip folded")
	return j.step==n+1

func thread_line() -> bool:
	var j = mast.job
	var n: int = j.step
	var label: String = j.current().name
	expect(mast.guide.cue in game.manual_progress.tracked().definition.cues,label+" tracked")
	expect(not mast.guide.lit.is_empty(),label+" lit")
	await position_for_fit()
	if not await press(mast,"fit",label):return false
	for k in range(-1,5):
		if k==2:
			await position_for_fit()
			await refused(mast,"groove","Wrong groove",label+" neighbouring shoe",true)
		expect(j.held and j.section()==k and mast.guide.goal.visible,label+" next seat "+str(k))
		await position_for_fit()
		if not await approach(mast,"fit",label):return false
		await frames(2,false)
		expect(mast.guide.arrows.visible,label+" direction")
		driver.key(KEY_E)
		await frames(2)
		var before: float = j.stroke
		motion(-j.direction()*30)
		await frames(2)
		expect(j.stroke==before,label+" stays on previous groove")
		if k==2 or (k==-1 and n==36):
			motion(j.direction()*10)
			await frames(2)
			expect(j.stroke>before and j.section()==k,label+" partial")
			await let_go()
			if k==-1:await refused(mast,"short_cut","Too short","cutter before mark",true)
			await reload_mast(label)
			j = mast.job
			if not await approach(mast,"fit",label):return false
			driver.key(KEY_E)
			await frames(2)
		for event in 4:
			motion(j.direction()*65)
			await frames(1)
			if j.step!=n or j.section()!=k:break
		await let_go()
		await frames(2)
	expect(j.step==n+1,label+" home")
	return j.step==n+1

func section(first: int, end: int, stage := "arm_lines") -> void:
	await prepare(first,stage)
	while mast.job.step<end:
		var j = mast.job
		if j.driving():
			driver.stage_pose("bar",Vector3(17.74,.04,.43))
			await frames(4)
			await roll_cart(KEY_W,8.0)
			await reload_mast("deck crossing")
			await roll_cart(KEY_W,mast.cart.END)
			if mast.job.driving():break
		elif stage=="arm_lines" and j.step in [36,37,38]:
			if not await thread_line():break
		elif j.direct():
			if not await operate():break
		elif not await fit(j.step in [0,4,11,28,41]):break
	expect(mast.job.step==end,stage+" reached "+str(end))
	game.save.delete(game.save.path)
	finish(stage.to_upper()+"_"+str(first))

func run() -> void:
	await section(0,28)
