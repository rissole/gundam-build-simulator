extends "res://tests/arm_cart_input_test.gd"

func prepare_ring(n := 0) -> void:
	game = await boot_workshop()
	expect(await game.run_stage("arm_ring")=="","Roll ring stage")
	driver = PlayerDriver.new(game)
	mast = game.equipment.get_equipment("arm_mast")
	var scratch := OS.get_environment("SWARM_SCRATCH")
	game.save.path = (scratch+"/AL3/" if scratch!="" else "res://verification/")+"ring-%d.json"%OS.get_process_id()
	if n>0:
		var s: Dictionary = mast.capture()
		s.ring.step = n
		if n<=mast.ring.CLEAR:s.travel = mast.cart.END
		mast.apply(s)
	await frames(4)

func move_mouse(delta: Vector2) -> void:
	var motion := InputEventMouseMotion.new()
	motion.relative = delta
	game.automation.send(motion)

func stand() -> void:
	var p: Vector3 = mast.ring.entry().point
	var side := -1 if p.x<23.29 else 1
	var feet := Vector3(18.46,.04,-1.98) if p.x<20 else Vector3(23.29+side*1.04,.04,-4.64)
	if p.z< -6:feet = Vector3(21.36,.04,-6.44)
	elif mast.ring.bar_step():feet = mast.ring.walk.feet(mast.ring.walk.angle,1)+Vector3.UP*.04
	driver.stage_pose("work",feet)
	await frames(3)

func fit() -> bool:
	var m = mast.ring
	var n: int = m.step
	var label: String = str(n)+" "+m.current().name
	var page: Dictionary = game.manual_progress.tracked()
	expect(not page.is_empty() and mast.guide.cue in page.definition.cues,label+" tracked")
	expect(not mast.guide.lit.is_empty() and mast.guide.lit[0].material_overlay!=null and mast.guide.active.is_visible_in_tree(),label+" lit")
	if not m.direct():
		await stand()
		if not await press(mast,"ring",label,"Take"):return false
		expect(m.held and mast.guide.goal.visible,label+" held and ghost")
	await stand()
	if not await approach(mast,"ring",label):return false
	await frames(2,false)
	expect(mast.guide.arrows.visible,label+" direction")
	driver.key(KEY_E)
	await frames(2)
	move_mouse(m.direction()*55)
	await frames(1)
	expect(m.stroke>0 and m.stroke<1,label+" mid stroke")
	if m.stroke==0:return false
	if n in [1,21,43]:
		await let_go()
		await reload_mast(label)
		m = mast.ring
		if not await approach(mast,"ring",label):return false
		driver.key(KEY_E)
		await frames(2)
	move_mouse(m.direction()*600)
	if n==21:
		await frames(2)
		expect(m.stroke==.5 and m.direction()==Vector2.RIGHT,"pin lifted")
		move_mouse(Vector2.RIGHT*200)
	await let_go()
	await frames(2)
	expect(m.step==n+1,label+" fitted")
	return m.step==n+1

func run() -> void:
	await prepare_ring()
	expect(mast.motor.done() and mast.height==3 and mast.guide.cue=="pad","three motors, pad first")
	await roll_cart(KEY_W,mast.cart.END)
	expect(mast.ring.step==1 and mast.cart.locked,"pad caught")
	while mast.ring.step in range(1,44):
		if not await fit():break
	expect(mast.ring.step==44,"collar bolted")
	if mast.ring.step==44:
		driver.stage_pose("behind bar",Vector3(23.29,.04,-1.72))
		await frames(4)
		await roll_cart(KEY_S,0)
		expect(mast.ring.step==45 and mast.cart.parked(),"cart away")
		await reload_mast("collar carries wheel")
		for i in 41:
			var r: Dictionary = mast.ring.rows[i]
			expect(r.mesh.visible and r.mesh.transform.is_equal_approx(mast.ring.base(i)),r.uid+" seated")
	game.save.delete(game.save.path)
	finish("ARM_RING_POST")
