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
	if n in [49,52,53]:await stand(2.45,-2)
	elif n in [51,54]:await stand(1.78,.95)
	else:await position_for_fit()
	if not await approach(mast,"operate",label):return false
	driver.key(KEY_E)
	await frames(6)
	expect(j.stroke>0 and j.stroke<1,label+" started")
	if n in [39,49,52,55]:
		await let_go()
		await reload_mast(label)
		j = mast.job
		if not await approach(mast,"operate",label):return false
		driver.key(KEY_E)
	await travel(650 if n==52 else 120,func():return j.step!=n)
	await let_go()
	expect(j.step==n+1,label+" complete "+j.reason)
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
		elif j.direct():
			if not await operate():break
		elif not await fit(j.step in [0,4,11,28,36,37,38,41]):break
	expect(mast.job.step==end,stage+" reached "+str(end))
	game.save.delete(game.save.path)
	finish(stage.to_upper()+"_"+str(first))

func run() -> void:
	await section(0,28)
