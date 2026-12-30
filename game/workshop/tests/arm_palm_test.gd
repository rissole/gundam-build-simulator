extends "res://tests/arm_joint_test.gd"

func exercise(stage: String, first: int, end: int, saves: Array) -> void:
	await start_job(stage)
	game.save.path = "user://hand-%d.json"%OS.get_process_id()
	if first:
		var state: Dictionary = mast.capture()
		state.job.step = first
		mast.apply(state)
	await frames(3)
	while mast.job.step<end:
		if not await fit(mast.job.step in saves):break
	expect(mast.job.step==end,"end of run")
	game.save.delete(game.save.path)
	finish(stage.to_upper())

func position_for_fit() -> void:
	var p: Vector3 = mast.job.entry().point
	var feet := Vector3(18.45,.04,p.z+.24)
	if p.x>21:feet = Vector3(23.29+(-1.16 if p.x<23.29 else 1.16),.04,p.z+.13)
	if p.z>.8 and p.x<22:feet = Vector3(p.x,.04,1.01)
	driver.stage_pose("hand",feet)
	await frames(4)

func run() -> void:
	await exercise("arm_palm",0,28,[2,16,21,27])
