extends "res://tests/arm_mast_input_test.gd"

func prepare(n: int) -> void:
	game = await boot_workshop()
	expect(await game.run_stage("arm_bone")=="","bone stage")
	driver = PlayerDriver.new(game)
	mast = game.equipment.get_equipment("arm_mast")
	var scratch := OS.get_environment("SWARM_SCRATCH")
	game.save.path = (scratch+"/AL2/" if scratch!="" else "res://verification/")+"motor-%d.json"%OS.get_process_id()
	var state: Dictionary = mast.capture()
	state.merge({"height":3.0,"closed":true,"phase":1.0,"swap":2,
		"bone":{"count":165,"turn":4,"held":false,"stroke":0},
		"motor":{"count":n,"held":false,"stroke":0,"trial":false,"run":0.0,"powered":false,"copy":0,"step":0}},true)
	mast.apply(state)
	driver.stage_pose("vise",Vector3(18.45,.04,-2.04))
	await frames(4)

func run() -> void:
	await prepare(0)
	while mast.motor.count<61 or mast.motor.trial:
		if not await fit():break
	expect(mast.motor.count==61 and not mast.motor.trial,"brake locked")
	game.save.delete(game.save.path)
	finish("SHOULDER_MOTOR")

func move_mouse(delta: Vector2) -> void:
	var motion := InputEventMouseMotion.new()
	motion.relative = delta
	game.automation.send(motion)

func fit() -> bool:
	var m = mast.motor
	var n: int = m.count
	var test: bool = m.trial
	var label: String = str(n)+" "+m.current().name
	var page: Dictionary = game.manual_progress.tracked()
	expect(not page.is_empty() and mast.guide.cue in page.definition.cues,label+" tracked")
	expect(mast.guide.active.material_overlay!=null and mast.guide.active.visible,label+" lit")
	if not test:
		if not await approach(mast,"motor",label):return false
		driver.tap(KEY_E)
		await frames(2)
		expect(m.held and mast.guide.goal.visible,label+" held and ghost")
		if not m.held:return false
	if not await approach(mast,"motor",label):return false
	await frames(2,false)
	expect(mast.guide.arrows.visible,label+" direction")
	driver.key(KEY_E)
	await frames(2)
	var axis: Vector2 = m.direction()
	move_mouse(axis*55)
	await frames(1)
	expect(m.stroke>0 and m.stroke<1,label+" mid stroke")
	if m.stroke==0:return false
	if test:
		for j in [4,14,15,16,36]:
			if j>=n:continue
			var r: Dictionary = m.rows[j]
			expect((r.mesh.transform*r.at).distance_to(m.frame_at()*r.at)<.00001,label+" captive")
			expect(r.mesh.transform.is_equal_approx(m.frame_at())==(n==61),label+" brake "+str(j))
	if n in [1,29,71,72,111] or (test and n==20):
		await let_go()
		await reload_mast(label)
		m = mast.motor
		if not await approach(mast,"motor",label):return false
		driver.key(KEY_E)
		await frames(2)
	move_mouse(axis*600)
	if n in [71,111]:
		await frames(2)
		expect(m.stroke==.5 and m.direction()==Vector2.RIGHT,"ball edge in")
		move_mouse(Vector2.RIGHT*120)
	await let_go()
	await frames(2)
	var ok: bool = m.count==(n if test else n+1) and (not test or not m.trial)
	expect(ok,label+" fitted")
	return ok
