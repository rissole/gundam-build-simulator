extends "res://tests/arm_wrist_power_test.gd"

func run() -> void:
	await exercise("arm_wrist_power",23,29,[23,24,26,27])

func fit(resume: bool) -> bool:
	var j = mast.job
	if j.step==26:
		var seated: Transform3D = j.motion(j.rows[19],.8)
		expect(seated.is_equal_approx(j.dock),"lip seats before the form opens")
		var state: Dictionary = mast.capture()
		for fraction in [.8,.9]:
			var split := state.duplicate(true)
			split.job.held = true
			split.job.stroke = fraction
			mast.apply(split)
			var gap: float = j.form[0].position.distance_to(j.form[1].position)
			expect(is_equal_approx(gap,0.0 if fraction==.8 else .22),"split form restores at the lip stroke")
			expect(j.rows[19].mesh.global_transform.is_equal_approx(seated),"opening leaves the lip seated")
		mast.apply(state)
	if j.step>=27:
		expect(j.form.all(func(half):return not half.visible),"no split form left on the arm")
	return await super.fit(resume)
