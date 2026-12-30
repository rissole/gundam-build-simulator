extends "res://tests/arm_elbow_test.gd"

func stand() -> void:
	var p: Vector3 = mast.job.entry().point
	if p.x>21:
		await super.stand()
		return
	var feet := Vector3(18.48,.04,-1.66)
	if p.z< -3:feet = Vector3(18.31,.04,-3.37)
	elif p.x<17.74:feet = Vector3(16.73,.04,p.z)
	driver.stage_pose("frame",feet)
	await frames(3)

func run() -> void:
	await prepare("arm_frame")
	expect(mast.height==4.5 and mast.guide.cue=="inserts","loaded mast and bare cart")
	while mast.job.step<47:
		if not await fit(mast.job.step in [0,2,9,14,23,30,35,37,45]):break
		expect(mast.cart.locked and mast.cart.parked(),"brake holds")
	expect(mast.job.step==47 and mast.guide.cue=="done","both cooler lips seated")
	for r in mast.job.rows:expect(r.mesh.global_transform.is_equal_approx(mast.job.seated(r)),r.uid+" seated")
	game.save.delete(game.save.path)
	finish("ARM_FRAME")
