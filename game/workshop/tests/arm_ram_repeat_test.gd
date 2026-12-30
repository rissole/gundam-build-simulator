extends "res://tests/arm_joint_test.gd"

func second() -> void:
	await start_job("arm_rams")
	var s: Dictionary = mast.capture()
	s.job.step = 27
	mast.apply(s)
	await frames(4)
	expect(mast.job.offer(),"choice at second rod")

func run() -> void:
	await second()
	while mast.job.step<54:
		if not await fit(mast.job.step in [33,43,53]):break
	expect(mast.job.step==54,"outer ram built by hand")
	game.save.delete(game.save.path)
	finish("ARM_RAM_REPEAT")
