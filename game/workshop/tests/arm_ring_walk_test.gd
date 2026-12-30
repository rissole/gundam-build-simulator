extends "res://tests/arm_ring_post_test.gd"

func walk(flank: int, interrupt: bool) -> bool:
	var w = mast.ring.walk
	var n: int = mast.ring.step
	var back := n==72
	var forward := back==(flank<0)
	var key := KEY_W if forward else KEY_S
	driver.stage_pose("grip",w.feet(w.angle,flank)+Vector3.UP*.04)
	await frames(4)
	if not await take(mast,"walk","bar"):return false
	await frames(3,false)
	expect(prompt().key==("W" if forward else "S") and prompt().verb==("Push" if forward else "Pull"),"flank prompt "+_said(prompt()))
	expect(mast.guide.arrows.visible,"walking arrow")
	var wrong := KEY_S if forward else KEY_W
	driver.key(wrong)
	await frames(4)
	expect(w.reason=="Other way" and w.speed==0,"stop refuses wrong way")
	driver.key(wrong,false)
	driver.key(key)
	if interrupt:
		await frames(110)
		driver.key(key,false)
		await let_go()
		expect(w.angle>0 and w.angle<60,"part way "+str(w.angle)+" "+w.reason)
		await reload_mast("capstan")
		w = mast.ring.walk
		if not await take(mast,"walk","bar again"):return false
		driver.key(key)
	await travel(300,func():return mast.ring.step!=n or w.reason=="Path blocked")
	var stopped: Vector3 = game.player.global_position
	await frames(32)
	expect(stopped.distance_to(game.player.global_position)<.01,"key held at stop "+str(n))
	driver.key(key,false)
	await let_go()
	expect(mast.ring.step==n+1,"walk stop "+str(w.angle)+" feet "+str(game.player.global_position))
	driver.look(w.socket(w.angle)*Vector3(.95,0,0))
	# A fresh press after releasing both keys must walk away from the bar.
	driver.key(KEY_S)
	await frames(5)
	driver.key(KEY_S,false)
	expect(stopped.distance_to(game.player.global_position)>.07,"fresh walk after release")
	return mast.ring.step==n+1

func contact() -> void:
	var w = mast.ring.walk
	mast.ring.restore({"step":73,"held":false,"angle":0.0,"stroke":0.0})
	var t: Transform3D = w.socket(0)
	for flank in [-1,1]:
		for x in [.49,.95]:
			var start: Vector3 = t*Vector3(x,-1.30,.59*flank)
			driver.stage_pose("beside bar",start)
			await frames(3)
			var across: Vector3 = t*Vector3(x,-1.34,-.59*flank)
			expect(not await driver.walk(across,25),"bar blocks crossing "+str([x,flank]))
			var local: Vector3 = t.affine_inverse()*game.player.global_position
			expect(local.z*flank>.28,"shaft clearance "+str(local))
			expect(await driver.walk(start,50),"free exit "+str([x,flank]))
	mast.ring.restore({"step":70,"held":false,"angle":-20.0,"stroke":0.0})
	driver.stage_pose("reverse grip",w.feet(-20,-1)+Vector3.UP*.04)
	await frames(3)
	expect(w.entry_for("walk").verb=="Pull","reverse flank pulls to far stop")
	for n in [0,44,70,72,140]:
		mast.guide.Target.show_ready(mast.guide.goal.material,true)
		mast.ring.restore({"step":n,"held":false,"angle":60.0 if n==72 else -20.0 if n<=70 else 0.0,"stroke":0.0})
		expect(mast.guide.goal.material.get_shader_parameter("glow_color")==mast.guide.Target.GHOST_COLOR,"destination cyan on arrival "+str(n))
	mast.ring.restore({"step":73,"held":false,"angle":0.0,"stroke":0.0})
	# An older save can put the player in the newly solid grip.
	var inside: Vector3 = t*Vector3(.90,-1.24,0)
	game.player.global_position = inside
	game.equipment.steady_player = game.player.global_transform
	var saved: Array = game.save.snapshot().player
	expect(Vector3(saved[0],saved[1],saved[2]).is_equal_approx(inside),"saved inside grip")
	expect(game.save.save_now()=="","legacy grip save")
	driver.stage_pose("clear spawn",w.feet(0,1)+Vector3.UP*.04)
	mast.free()
	expect(game.save.load_saved(),"legacy bar read")
	mast = game.equipment.get_equipment("arm_mast")
	game.save.place_player()
	expect(absf((t.affine_inverse()*game.player.global_position).z)>.28,"loaded clear of bar")
	mast.ring.restore({"step":45,"held":false,"angle":-20.0,"stroke":0.0})

func run() -> void:
	await prepare_ring(45,"AL4")
	await contact()
	await frames(4)
	while mast.ring.step<70:
		if not await fit():break
	expect(mast.ring.step==70,"rim closed and bar inserted")
	if mast.ring.step==70:
		for side in [1,-1]:
			if side==-1:mast.ring.restore({"step":70,"held":false,"angle":-20.0,"stroke":0.0})
			if not await walk(side,side==1):break
			if not await fit():break
			if not await walk(side,false):break
			expect(mast.ring.rows[16].mesh.transform.is_equal_approx(mast.cart.bone.global_transform),"peg down")
	if mast.ring.step==73:
		await fit()
		expect(mast.ring.walk.bar.global_transform.is_equal_approx(mast.ring.walk.hook),"bar on hook")
	expect(mast.ring.step==74,"both walks complete")
	game.save.delete(game.save.path)
	finish("ARM_RING_WALK")
