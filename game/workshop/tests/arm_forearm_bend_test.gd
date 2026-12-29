extends "res://tests/arm_forearm_hold_test.gd"

func run() -> void:
	await setup_trip("release")
	await stand(1.30,1.95)
	await checkpoint("release")
	if await press(mast,"release","release","Lower"):
		pace = 4
		await travel(120,func():return mast.trip.progress>=.5)
		pace = 1
		await checkpoint("posts folding")
		await press(mast,"release","finish lowering","Lower")
		pace = 4
		await travel(120,func():return mast.trip.step=="bend")
		pace = 1
	await spin("bend",1.65,.35,2)
	await spin("level",1.65,.35,-2)
	if check_step("out"):
		await checkpoint("out")
		await stand(0,2.48)
		await roll_cart(KEY_S,9.0)
		await checkpoint("return crossing")
		await roll_cart(KEY_S,0)
	await guard_wrist()
	await spin("straight",1.65,.35,7)
	await move_grip("pin_R",1.55,0)
	await move_grip("open_R",1.40,.80)
	await move_grip("pin_L",-1.55,.36)
	await move_grip("open_L",-1.40,.80)
	await move_grip("home",1.78,.95)
	await checkpoint("done")
	check_step("done")
	game.save.delete(game.save.path)
	finish("ARM_FOREARM_BEND")

func guard_wrist() -> void:
	await stand(1.65,.35)
	var block := StaticBody3D.new()
	var col := CollisionShape3D.new()
	col.shape = BoxShape3D.new()
	col.shape.size = Vector3(.15,.12,.15)
	block.add_child(col)
	mast.add_child(block)
	block.position = Vector3(0,.53,-1.42)
	await frames(3)
	if await take(mast,"elbow","blocked wrist","Turn"):
		await turn(mast,"elbow",1.0,20)
		expect(mast.trip.reason=="Path blocked" and mast.trip.step=="straight","wrist stops before block")
		await let_go()
		var stopped: float = mast.trip.progress
		block.free()
		await frames(4)
		expect(mast.trip.progress==stopped and mast.trip.reason=="","new grip after clearing")
	else:block.free()
