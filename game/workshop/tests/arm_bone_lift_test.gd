extends "res://tests/arm_cart_input_test.gd"

func run() -> void:
	game = await boot_workshop()
	var error: String = await game.run_stage("arm_bone")
	expect(error.is_empty(),"stage "+error)
	driver = PlayerDriver.new(game)
	mast = game.equipment.get_equipment("arm_mast")
	var scratch := OS.get_environment("SWARM_SCRATCH")
	if scratch!="":game.save.path = scratch+"/AL1/lift.json"
	else:game.save.path = "res://verification/bone-lift-%d.json"%OS.get_process_id()
	mast.build.restore({"count":165,"turn":4,"held":false,"stroke":0})
	await frames(5)
	var limits = preload("res://tests/kit/layout_limits.gd")
	var floor_check = limits.check(game)
	expect(floor_check[0],floor_check[1])
	cued(mast.cart.bar,"dock")
	await walk_to(18.52,.43)
	await walk_to(17.74,.43)
	await first_lift()
	if mast.height==3:
		await reload_mast("first stop")
		expect(mast.guide.cue=="done" and game.manual_progress.complete(),"manual ends at 3 m")
		expect(mast.controls().is_empty(),"stop before cart return")
		for row in mast.build.rows:
			expect(row.mesh.is_visible_in_tree() and row.mesh.global_transform.is_equal_approx(mast.cart.bone.global_transform*row.seat),row.uid+" on head")
	game.save.delete(game.save.path)
	finish("ARM_BONE_LIFT")
