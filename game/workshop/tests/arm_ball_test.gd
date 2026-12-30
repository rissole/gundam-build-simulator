extends "res://tests/arm_wrist_test.gd"

func run() -> void:
	await exercise("arm_ball",0,13,[0,5,12])

func fit(resume: bool) -> bool:
	if mast.job.verb()!="Rock":return await super.fit(resume)
	await position_for_fit()
	if not await press(mast,"fit","grip flange"):return false
	if not await approach(mast,"fit","rock flange"):return false
	expect(mast.guide.arrows.visible and mast.guide.goal.visible,"rock ghost and direction")
	driver.key(KEY_E)
	await frames(2)
	for i in 4:motion(Vector2(105,-105))
	expect(mast.job.tilt.length()<=mast.job.MAX_TRAVEL+.00001,"one tick of tilt")
	for i in 20:
		await frames(1)
		motion(Vector2(105,-105))
	await frames(2)
	expect(mast.job.tilt==Vector2(1,-1),"compound travel")
	await let_go()
	await reload_mast("compound tilt")
	var j = mast.job
	expect(j.tilt==Vector2(1,-1),"resume both axes")
	if not await approach(mast,"fit","resume flange"):return false
	driver.key(KEY_E)
	await frames(2)
	for i in 5:
		for k in 28:
			motion(j.direction()*230)
			await frames(1)
			if j.step==j.END or j.tilt==j.TARGETS[i]:break
		await frames(2)
		var t: Transform3D = j.rows[0].mesh.global_transform
		expect((t*j.BALL).distance_to(j.dock*j.BALL)<.001,"centre fixed")
		expect(j.rows[23].mesh.global_transform==t and j.rows[24].mesh.global_transform==t,"both pins follow flange")
		expect(j.rows[3].mesh.global_transform==j.dock,"key stays fixed")
		expect(j.tilt==j.TARGETS[i],"guided limit")
	await let_go()
	return j.step==j.END
