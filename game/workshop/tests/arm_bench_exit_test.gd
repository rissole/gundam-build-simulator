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
	await stand(0,5.95)
	expect(mast.guide.active==bench.model.parts.Bail,"bench lit")
	await push(KEY_S,2.3)
	await frames(3)
	expect(mast.guide.cue=="done","latched at home")
	finish("ARM_BENCH_EXIT")
