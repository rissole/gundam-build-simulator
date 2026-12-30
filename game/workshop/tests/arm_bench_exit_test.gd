extends "res://tests/hand_bench_input_test.gd"

func run() -> void:
	game = await boot_workshop()
	expect(await game.run_stage("arm_grip")=="","start")
	driver = PlayerDriver.new(game)
	mast = game.equipment.get_equipment("arm_mast")
	bench = game.equipment.get_equipment("hand_bench")
	var state: Dictionary = mast.capture()
	state.job.step = mast.job.release
	mast.apply(state)
	# Skipping the thumb trip leaves the hoist across the rails.
	# Verify the obstruction, then use its actual post-unhook stop.
	var h = mast.job.hoist
	var ignored: Array[RID] = [bench.body.get_rid(),game.player.get_rid()]
	await frames(3)
	expect(bench._depth(bench._at(1.5),ignored)>0,"pickup hoist blocks the rails")
	var parked: Dictionary = h.capture()
	parked.at = [25.1,4.97,0.0]
	parked.height = mast.job.hook_target().y
	h.apply(parked)
	await stand(0,5.95)
	expect(mast.guide.active==bench.model.parts.Bail,"bench lit")
	await push(KEY_S,2.3)
	await frames(3)
	expect(mast.guide.cue=="done","latched at home")
	for z in [3.48,.10,3.48]:
		expect(await driver.walk(Vector3(24.52,0,z),150,.09,4),"walk past parked column "+str(z))
	finish("ARM_BENCH_EXIT")
