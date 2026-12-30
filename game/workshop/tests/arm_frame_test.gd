extends "res://tests/arm_elbow_test.gd"

func stand() -> void:
	var p: Vector3 = mast.job.entry().point
	if p.x>21:
		await super.stand()
		return
	var feet := Vector3(18.48,.04,-1.66)
	if mast.job.held and mast.job.supported(mast.job.current()):feet = Vector3(16.68,.04,-1.66)
	elif p.z< -3:feet = Vector3(18.31,.04,-3.37)
	elif p.x<17.74:feet = Vector3(16.73,.04,p.z)
	driver.stage_pose("frame",feet)
	await frames(3)

func check_lift() -> void:
	var j = mast.job
	var r: Dictionary = j.current()
	if not j.supported(r):return
	var why := Stock.transfer(j,Vector3(16.68,.04,-1.66))
	expect(why=="",r.uid+" crossing "+why)
	var limits: AABB = mast.build.jib.get_node("Jib").get_aabb()
	var on_beam := true
	var attached := true
	for i in 41:
		var t: Transform3D = j.motion(r,i/40.0)
		var trolley: AABB = mast.build.head.transform*mast.build.head.get_aabb()
		on_beam = on_beam and trolley.end.x<=limits.end.x and trolley.position.x>=limits.position.x
		if j.step!=37 or i<20:
			var tip: Vector3 = mast.build.rope.global_transform*Vector3.DOWN
			attached = attached and tip.distance_to(t*r.at)<.001
		else:
			attached = attached and j.end_jack(i/40.0).origin.distance_to(t*r.at)<.001
	expect(on_beam,r.uid+" trolley on beam")
	expect(attached,r.uid+" fall or end jack on load")
	j.jack_pose()

func run() -> void:
	await prepare("arm_frame")
	expect(mast.height==4.5 and mast.guide.cue=="inserts","loaded mast and bare cart")
	while mast.job.step<47:
		check_lift()
		if mast.job.step==8:expect(mast.job.clamps.all(func(c):return c.visible),"both rails clamped")
		if not await fit(mast.job.step in [0,2,9,14,23,30,35,37,45]):break
		expect(mast.cart.locked and mast.cart.parked(),"brake holds")
	expect(mast.job.step==47 and mast.guide.cue=="done","both cooler lips seated")
	for r in mast.job.rows:expect(r.mesh.global_transform.is_equal_approx(mast.job.seated(r)),r.uid+" seated")
	game.save.delete(game.save.path)
	finish("ARM_FRAME")
