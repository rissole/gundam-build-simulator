extends "res://tests/shoulder_motor_test.gd"

func run() -> void:
	await prepare(112)
	mast.motor.run = mast.motor.CYCLE
	mast.motor.refresh()
	await frames(3)
	expect(await hang_motor(0),"motor hung")
	expect(mast.motor.copy==1 and mast.motor.count==0,"second tray")
	game.save.delete(game.save.path)
	finish("SHOULDER_HANG")

func hang_motor(k: int) -> bool:
	driver.stage_pose("vise",Vector3(18.45,.04,-2.04))
	await frames(3)
	if not await press(mast,"motor","Shoulder motor","Take"):return false
	expect(game.hands.occupant()=="Shoulder motor","motor carried")
	var feet: Vector3 = [Vector3(22.42,.04,-3.95),Vector3(24.40,.04,-4.66),Vector3(24.44,.54,-5.73)][k]
	if k==0:
		for at in [Vector2(18.55,.35),Vector2(21.2,.35),Vector2(21.2,-1.8),Vector2(22.42,-1.8),Vector2(feet.x,feet.z)]:
			if not await walk_to(at.x,at.y):return false
	else:driver.stage_pose("fork",feet)
	await frames(4)
	for i in 8:
		var m = mast.motor
		var label := str(k)+" step "+str(i)
		expect(mast.guide.cue=="seat"+str(100+80*k) and mast.guide.active.material_overlay!=null,label+" lit")
		if not await approach(mast,"motor",label):return false
		await frames(2,false)
		expect(mast.guide.arrows.visible,label+" arrows")
		driver.key(KEY_E)
		await frames(2)
		move_mouse(m.direction()*65)
		await frames(1)
		expect(m.stroke>0 and m.stroke<1,label+" part way")
		if m.stroke==0:return false
		if i==4 or i==5 and k==0:
			await let_go()
			await reload_mast(label)
			m = mast.motor
			if not await approach(mast,"motor",label):return false
			driver.key(KEY_E)
			await frames(2)
		move_mouse(m.direction()*360)
		await let_go()
		await frames(2)
		if i<7 and m.step!=i+1:return false
		if i==4:
			var p: Vector3 = m.rows[111].mesh.transform*m.rows[111].at
			var pin: Dictionary = mast.build.rows[77+k]
			expect(p.distance_to(mast.cart.bone.global_transform*pin.at)<.00001,"eye centred on pin")
			expect(absf(m.rows[111].mesh.basis.x.dot(mast.cart.bone.global_basis*m.vec(pin.way[0]).normalized()))>.9999,"aligned bore")
	for index in [77,80,83]:
		var r: Dictionary = mast.build.rows[index+k]
		expect(r.mesh.visible and r.mesh.global_transform.is_equal_approx(mast.cart.bone.global_transform*r.seat),"reused "+r.uid)
	return true
