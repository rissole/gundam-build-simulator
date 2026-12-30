extends "res://tests/arm_joint_test.gd"

func bench_start(stage: String, first: int) -> void:
	game = await boot_workshop()
	expect(await game.run_stage(stage)=="",stage+" starts")
	driver = PlayerDriver.new(game)
	mast = game.equipment.get_equipment("arm_mast")
	var scratch := OS.get_environment("SWARM_SCRATCH")
	game.save.path = (scratch+"/AL7/" if scratch!="" else "user://")+stage+"-%d.json"%OS.get_process_id()
	if first:
		var state: Dictionary = mast.capture()
		state.job.step = first
		mast.apply(state)
	await frames(4)

func position_for_fit() -> void:
	var p: Vector3 = mast.job.entry().point
	var feet := Vector3(18.45,.04,p.z+.14)
	if p.x>22.5:feet = Vector3(22.32,.04,-2.86)
	elif p.x>20:feet = Vector3(20.35,.04,p.z+.14)
	driver.stage_pose("work",feet)
	await frames(4)

func exercise(stage: String, first: int, end: int, saves: Array) -> void:
	await bench_start(stage,first)
	var j = mast.job
	expect(j.ops.size()==j.END,"operation count")
	print(stage," ",j.dock)
	while mast.job.step<end:
		print(mast.job.step," ",mast.guide.cue)
		if not await fit(mast.job.step in saves):break
	expect(mast.job.step==end,"end of bench run")
	game.save.delete(game.save.path)
	finish(stage.to_upper())

func run() -> void:
	await exercise("arm_tray",0,15,[4])
