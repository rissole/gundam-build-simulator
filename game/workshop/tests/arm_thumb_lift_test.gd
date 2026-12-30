extends "res://tests/arm_grip_test.gd"

func run() -> void:
	await exercise("arm_grip",51,65,[53])

func fit(resume: bool) -> bool:
	var j = mast.job
	if j.step in [56,58]:
		var before: bool = j.step==56
		expect(j.bench.state.open==float(not before),"withdraw pilots between pairs")
		for i in j.ops[j.step].members:
			var seat: Vector3 = j.dock*j.rows[i].at
			var pilot: Vector3 = j.bench.model.parts.Pilot_FL.global_position
			expect((absf(pilot.x-seat.x)>.3)==before,"start the two free screws")
	return await super.fit(resume)
