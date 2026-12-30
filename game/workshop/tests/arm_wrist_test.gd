extends "res://tests/arm_joint_test.gd"

func position_for_fit() -> void:
	var p: Vector3 = mast.job.entry().point
	var feet := Vector3(18.45,.04,p.z+.14)
	if p.x>21:feet = Vector3(24.13,.04,p.z+.35)
	driver.stage_pose("work",feet)
	await frames(4)

func exercise(stage: String, first: int, end: int, saves: Array) -> void:
	game = await boot_workshop()
	expect(await game.run_stage(stage)=="",stage+" starts")
	driver = PlayerDriver.new(game)
	mast = game.equipment.get_equipment("arm_mast")
	var scratch := OS.get_environment("SWARM_SCRATCH")
	game.save.path = (scratch+"/AL8/" if scratch!="" else "user://")+stage+"-%d.json"%OS.get_process_id()
	if first:
		var state: Dictionary = mast.capture()
		state.job.step = first
		mast.apply(state)
	await frames(4)
	while mast.job.step<end:
		if not await fit(mast.job.step in saves):break
	expect(mast.job.step==end,"end of run")
	game.save.delete(game.save.path)
	finish(stage.to_upper())

func run() -> void:
	await exercise("arm_wrist",0,24,[13,20,23])

func let_go() -> void:
	var j = mast.job
	if j.held and j.stroke>0:
		if j.verb()=="Turn" and j.book()=="arm_wrist":
			var rotor: Basis = j.dock.basis.inverse()*j.rows[24].mesh.global_basis
			expect(rotor.is_equal_approx(Basis(Vector3.UP,PI*j.stroke)),"rotor follows hand")
			expect(j.rows[24].mesh.global_basis==j.rows[25].mesh.global_basis,"vane follows rotor")
		if j.get("hook")!=null and j.supported(j.current()) and j.hook.visible:
			var tip: Vector3 = j.line.to_global(Vector3.DOWN)
			expect(tip.distance_to(j.hook.to_global(Vector3.UP*.55))<.001,"rope reaches clamps")
			expect(j.hook.position.distance_to(j.current().mesh.global_transform*j.current().box.get_center())<.001,"load stays centred")
			var feet: Vector3 = game.player.global_position
			game.player.global_position = Vector3(j.pick.x,.02,j.pick.z)
			expect(j.path_blocked() and mast.action_error("fit")=="Path blocked","load brakes at player")
			game.player.global_position = feet
			expect(not j.path_blocked(),"load can resume")
	await super.let_go()
