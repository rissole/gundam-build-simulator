extends "res://tests/arm_joint_test.gd"

func run() -> void:
	await start_job("arm_rams")
	while mast.job.step<27:
		if not await fit(mast.job.step in [2,5,6,10,18,24,26]):break
	expect(mast.job.step==27 and mast.job.offer(),"inner ram suspended, second offered")
	game.save.delete(game.save.path)
	finish("ARM_RAM")
