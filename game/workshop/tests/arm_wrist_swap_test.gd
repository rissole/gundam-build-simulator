extends "res://tests/arm_wrist_rams_test.gd"

func run() -> void:
	await exercise("arm_wrist_rams",30,64,[56,62])

func fit(resume: bool) -> bool:
	if mast.job.step!=30:return await super.fit(resume)
	driver.stage_pose("swap",Vector3(23.67,.04,-2.54))
	await frames(4)
	expect(mast.job.block in mast.guide.lit and mast.job.current().mesh in mast.guide.lit,"two choices lit")
	if not await press(mast,"swap:ram","prepared outer ram","Swap"):return false
	expect(mast.job.step==56,"prepared ram still needs its lift")
	return mast.job.step==56
