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
	await driver.stage_aim("coil bench",j.entry().point,Vector3(21.52,.04,-2.21))
	await frames(2,false)
	expect(game.manual_cue_marker.pointed.is_equal_approx(j.DRIVE_STAND),"aisle before the lever")
	expect(mast.controls().is_empty() and game.target.get("action")!="fit","no blind grip")
	# The jib column and the low rack leave less than a player width
	# on the diagonal. Walk around the east end from the coil bench.
	if not await walk_to(22.08,-2.12):return false
	if not await walk_to(22.06,-3.48):return false
	if not await walk_to(j.DRIVE_STAND.x,j.DRIVE_STAND.z):return false
	await frames(2,false)
	expect(game.manual_cue_marker.pointed.is_equal_approx(j.entry().point),"lever from side aisle")
	if not await press(mast,"fit","test lever"):return false
	if not await approach(mast,"fit","stroke"):return false
	await frames(2,false)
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
		var view: Transform3D = game.camera.global_transform.affine_inverse()
		var grip: Vector3 = view*j.lever.to_global(Vector3.UP*.16)
		var ball: Node3D = j.pair.supplied["AR-472__AR001"]
		var flange := view*ball.to_global(Vector3.DOWN*5.80)
		expect(flange.z<0 and absf(flange.x)<-flange.z and absf(flange.y)<-.7*flange.z,"flange beside lever")
		var tip: Vector3 = grip-view*j.lever.global_position
		if i in [0,1] and start==20:
			expect(tip.y>.14 if i==0 else tip.y<.04,"pitch moves grip vertically")
		elif i%3!=2:
			expect(tip.x*signf(j.drive().y+j.drive().z)>.04,"side stroke moves grip sideways")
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
