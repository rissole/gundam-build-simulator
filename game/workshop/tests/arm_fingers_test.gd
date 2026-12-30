extends "res://tests/arm_palm_test.gd"

func run() -> void:
	await exercise("arm_fingers",0,3,[0])

func position_for_fit() -> void:
	var j = mast.job
	if j.verb()=="Push" and (j.held or j.step==0):
		driver.stage_pose("push",Vector3(22.06,.04,-.46))
		await frames(4)
	else:await super.position_for_fit()
