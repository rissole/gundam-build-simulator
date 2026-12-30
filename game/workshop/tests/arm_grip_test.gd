extends "res://tests/arm_palm_test.gd"

func position_for_fit() -> void:
	var j = mast.job
	var p: Vector3 = j.entry().point
	if p.x<21 or (p.z>.8 and p.x<22):
		await super.position_for_fit()
		return
	var feet := Vector3(22.03,.04,p.z+.09)
	if j.on_glove():feet = Vector3(25.48,.04,-.27)
	elif j.verb() in ["Wind","Thread"]:feet.z = -.72
	elif j.step==60:feet = Vector3(22.79,.04,.99)
	elif p.x>23.29 and j.step not in [51,52,53,54,59]:feet.x = 24.67
	feet.y = .04
	driver.stage_pose("thumb",feet)
	await frames(4)

func run() -> void:
	game = await boot_workshop()
	expect(await game.run_stage("arm_grip")=="","start")
	driver = PlayerDriver.new(game)
	mast = game.equipment.get_equipment("arm_mast")
	game.save.path = "user://glove-%d.json"%OS.get_process_id()
	var state: Dictionary = mast.capture()
	state.job.step = mast.job.close
	mast.apply(state)
	var bench = mast.job.bench
	var away = bench.capture()
	away.away = 2.3
	bench.apply(away)
	await position_for_fit()
	if await grasp():
		await draw(Vector2.DOWN,6)
		var j = mast.job
		expect(j.stroke>.2 and j.stroke<.625,"partially closed")
		var first: Transform3D = j.fingers[3][102].mesh.global_transform
		await let_go()
		await reload_mast("partial grip")
		j = mast.job
		expect(first.is_equal_approx(j.fingers[3][102].mesh.global_transform),"same little finger")
		if await grasp():
			await draw(Vector2.DOWN,10)
			expect(j.stroke==.625 and j.direction()==Vector2.RIGHT,"fist before thumb")
			await draw(Vector2.RIGHT,10)
			expect(j.step==j.close+1 and j.direction()==Vector2.LEFT,"thumb across")
			await draw(Vector2.LEFT,10)
			expect(j.stroke==.375 and j.direction()==Vector2.UP,"thumb clear")
			await draw(Vector2.UP,14)
			await let_go()
			await frames(26)
			expect(j.step==j.close+2 and j.glove.global_transform.is_equal_approx(j.rest),"open and back in cradle")
	game.save.delete(game.save.path)
	finish("ARM_GRIP")

func grasp() -> bool:
	if not await approach(mast,"fit","control glove"):return false
	driver.key(KEY_E)
	await frames(26)
	var j = mast.job
	expect(j.dragging and j.wear==1,"lifted")
	expect(mast.guide.goal.visible and mast.guide.arrows.visible,"pose and direction")
	for p in [j.glove.global_position,j.dock*Vector3(0,-6,0),j.dock*Vector3(0,-7.8,0)]:
		expect(game.camera.is_position_in_frustum(p),"in view "+str(p))
	return j.dragging

func draw(d: Vector2, count: int) -> void:
	for i in count:
		if mast.job.step==mast.job.close+2 or mast.job.direction()!=d:return
		motion(d*54)
		await frames(1)
