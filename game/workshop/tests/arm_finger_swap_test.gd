extends "res://tests/arm_fingers_test.gd"

func run() -> void:
	await exercise("arm_fingers",3,162,[106,159])

func fit(resume: bool) -> bool:
	var j = mast.job
	if not j.offer():return await super.fit(resume)
	driver.stage_pose("swap",Vector3(23.64,.04,1.12))
	await frames(4)
	expect(j.post in mast.guide.lit and j.current().mesh in mast.guide.lit,"both choices")
	if not await press(mast,"swap:ram","finished finger","Swap"):return false
	expect(j.verb()=="Push","the player still fits the finger")
	return j.verb()=="Push"
