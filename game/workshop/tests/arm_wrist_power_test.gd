extends "res://tests/arm_wrist_test.gd"

func position_for_fit() -> void:
	var j = mast.job
	var p: Vector3 = j.entry().point
	var feet := Vector3(18.45,.04,p.z+.14)
	if p.x>24.8:feet = Vector3(24.70,.04,-2.42)
	elif p.x>21:feet = Vector3(22.08,.04,-2.13)
	if j.step in [18,19,20,21,22,23] and p.x>21:feet = Vector3(21.52,.04,-3.03)
	if j.step>=24:feet = Vector3(24.13,.04,-.71)
	if j.step==27:feet = Vector3(23.29,.04,-1.61)
	driver.stage_pose("work",feet)
	await frames(4)

func fit(resume: bool) -> bool:
	var j = mast.job
	if j.driving():
		await stand(0,2.48)
		await roll_cart(KEY_S,9.0)
		await reload_mast("clear the heel")
		await roll_cart(KEY_S,0)
		return mast.cart.parked()
	if j.step not in [20,21]:return await super.fit(resume)
	await position_for_fit()
	if not await press(mast,"fit","test lever"):return false
	if not await approach(mast,"fit","stroke"):return false
	expect(mast.guide.goal.visible and mast.guide.arrows.visible,"test ghost and direction")
	var start: int = j.step
	driver.key(KEY_E)
	await frames(2)
	var angles := []
	for i in (6 if start==20 else 3):
		var d: Vector2 = j.direction()
		motion(d*8)
		await frames(2)
		if i==1:
			await let_go()
			var pose: Vector3 = j.drive()
			await reload_mast("under pressure")
			j = mast.job
			expect(j.drive().distance_to(pose)<.0001,"same axis after reload")
			if not await approach(mast,"fit","resume drive"):return false
			driver.key(KEY_E)
			await frames(2)
		for tick in 8:
			motion(d*65)
			await frames(1)
			if j.step!=start or j.direction()!=d:break
		await frames(1)
		angles.append(j.drive())
		for k in 4:
			expect(absf(j.hoses[k].length-j.Hose.CUTS[k])<.0001,"cut length follows motion")
			expect(j.pair.rows[j.COILS[k]].mesh.is_visible_in_tree(),"same line")
		for side in 2:
			var head: Transform3D = j.pair.rows[side*52+5].mesh.global_transform
			var rod: Transform3D = j.pair.rows[side*52].mesh.global_transform
			var span := head.origin.distance_to(rod*(Vector3.UP*1.010))
			expect(span>=1.010 and span<=1.52,"rod in travel")
	await let_go()
	expect(angles[-1]==Vector3.ZERO,"centred")
	for axis in ([0,1] if start==20 else [2]):
		var offset: int = axis%2*3
		expect(is_equal_approx(angles[offset][axis],PI/4) and is_equal_approx(angles[offset+1][axis],-PI/4),"opposed stops")
	return j.step==start+1

func run() -> void:
	await exercise("arm_wrist_power",0,11,[1,4,7,10])
