extends "res://tests/kit/head_hands.gd"

func run() -> void:
	await section(51,52,"head_skull_p10")
	driver.stage_pose("Clear of the hoist lane",Vector3(-9.95,0,-6.25))
	await frames(4)
	var hoist = game.equipment.get_equipment("floor_hoist")
	var blocked := []
	for cm in range(100,801):
		if hoist._depth(Transform3D(Basis.IDENTITY,Vector3(-7.5,0,cm*.01)))>0:blocked.append(cm)
	expect(blocked.is_empty(),"Empty hoist clears the skull at x = -7.5, blocked cm "+str(blocked.slice(0,3)))
	var limits = preload("res://tests/kit/layout_limits.gd")
	var plan = limits.measure(limits.obstacles(game))
	expect(plan.islands<=62 and plan.gaps.size()<=10,"Skull with crown inserts, islands %d gaps %d"%[plan.islands,plan.gaps.size()])
	finish("HEAD_SKULL_79")
