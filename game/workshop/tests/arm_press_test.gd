extends "res://tests/arm_joint_test.gd"

func resume_at(n: int, travel: float) -> void:
	await start_job()
	var state: Dictionary = mast.capture()
	state.job.step = n
	state.trip.step = mast.job.STOPS[n]
	state.travel = travel
	mast.apply(state)
	await frames(4)

func checkpoint(label: String) -> void:
	await super(label)
	var t = mast.trip
	if t.wheel()!="press":return
	var j = mast.job
	var i := int(t.step=="press_low")
	var axle: Dictionary = j.rows[30+i]
	var nose: Vector3 = axle.mesh.global_transform*(axle.at+Vector3.LEFT*.60)
	var face: Vector3 = j.pilots[i].global_transform*(Vector3.RIGHT*.41)
	expect(nose.distance_to(face)<.0001,label+" thread against pilot")
	expect(j.slings[i].visible or t.progress>=.36,label+" slung until supported")

func run() -> void:
	await resume_at(15,18.66)
	for end in ["top","low"]:
		await move_grip("catch_"+end,-1.30,1.28)
		await move_grip("screw_"+end,1.95,-.80)
		await spin("press_"+end,2.25,.38,5)
	while mast.job.step in range(21,33):
		if not await fit(mast.job.step in [21,25,29]):break
	expect(mast.job.step==33,"drums secured")
	game.save.delete(game.save.path)
	finish("ARM_PRESS")
