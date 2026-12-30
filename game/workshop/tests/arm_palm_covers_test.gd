extends "res://tests/arm_grip_test.gd"

func run() -> void:
	await exercise("arm_grip",70,85,[72,80])

func fit(resume: bool) -> bool:
	var j = mast.job
	if j.step==70:
		# The thumb trip ends with the empty hoist backed down the east
		# aisle. Its pickup position would straddle the bench rails.
		var parked: Dictionary = j.hoist.capture()
		parked.at = [25.1,4.97,0.0]
		parked.height = j.hook_target().y
		j.hoist.apply(parked)
		var data: Dictionary = j.bench.capture()
		data.away = 2.3
		j.bench.apply(data)
	if j.step!=j.return_bench:return await super.fit(resume)
	var bar: Dictionary = j.entry()
	await driver.stage_aim("parked",bar.point,Vector3(23.29,.04,3.47))
	driver.key(KEY_E)
	await frames(3)
	driver.key(KEY_W)
	await travel(420,func():return j.step!=j.return_bench)
	driver.key(KEY_W,false)
	await let_go()
	expect(j.bench.state.away==0 and j.step==j.return_bench+1,"back for guard")
	return j.step==j.return_bench+1
