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

func regrip(cmd: String, action: String) -> bool:
	check_lip()
	var restored := await super(cmd,action)
	check_lip()
	return restored

func check_lip() -> void:
	var uid: String = machine.strokes.shell_221.load
	var shift: Vector3 = machine.pose(uid).origin-machine.Core.seat(uid).origin
	var jaws: Node3D = machine.brow_clamp
	expect(jaws.visible,"Grip the brow through the slide")
	for i in 2:
		var pad: MeshInstance3D = jaws.get_child(i)
		var contact: Vector3 = jaws.transform*(pad.position-Vector3.BACK*signf(pad.position.z)*.006)-shift
		# Outer face in drawing coordinates, and the parallel face 14 mm behind.
		var plane := .08*contact.x+.30*(contact.y-1.1)-contact.z
		expect(absf(plane-(1.0 if i==0 else .986))<.0001 and contact.y>1.43 and contact.y<1.47,
			"Jaw bears on folded sheet "+str(i))

func row_of_parts(ids: Array) -> bool:
	if ids[0].begins_with("L-10030"):
		check_lip()
		var slots: Dictionary = game.model.assemblies[build].slots
		var observe := func():
			if not slots[ids[0]].is_empty():
				expect(machine.brow_clamp.visible==slots[ids[1]].is_empty(),"Release on second brow screw")
		game.model.changed.connect(observe)
		var result := await super(ids)
		game.model.changed.disconnect(observe)
		expect(not machine.brow_clamp.visible,"Brow secured without the clamp")
		return result
	return await super(ids)
