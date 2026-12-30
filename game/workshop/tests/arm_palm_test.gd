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

func fit(resume: bool) -> bool:
	var j = mast.job
	if j.book()=="arm_palm":
		var m = j.bench.model
		if j.step in [0,1]:
			var plate = j.rows[0].mesh
			var edge: Vector3 = plate.global_transform*Vector3(.2,-5.812,.55)
			var seat: Vector3 = m.parts.Shoe_621_R.to_global(Vector3.UP*.012)
			expect(seat.distance_to(edge)<.0001,"plate on moving shoe")
		if j.step in range(16,21):
			for i in range(42,46):
				var face: Vector3 = j.rows[i].mesh.global_transform*Vector3(.06,-6.448,.42-.28*(i-42))
				var plug: Node3D = m.parts["Plug_628_"+str(i-41)]
				expect(plug.global_position.distance_to(face)<.0001,"plug in pocket "+str(i))
	return await super.fit(resume)

func run() -> void:
	await exercise("arm_palm",0,28,[2,16,21,27])
