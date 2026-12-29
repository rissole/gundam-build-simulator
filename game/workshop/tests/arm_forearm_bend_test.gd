extends "res://tests/arm_forearm_hold_test.gd"

func run() -> void:
	await setup_trip("release")
	await stand(1.30,1.95)
	check_step("release")
	if await press(mast,"release","release","Lower"):
		pace = 4
		await travel(120,func():return mast.trip.step=="bend")
		pace = 1
	await spin("bend",1.65,.35,2)
	await spin("level",1.65,.35,-2)
	if check_step("out"):
		await stand(0,2.48)
		await roll_cart(KEY_S,0)
	await spin("straight",1.65,.35,7)
	await move_grip("pin_R",1.55,0)
	await move_grip("open_R",1.40,.80)
	await move_grip("pin_L",-1.55,.36)
	await move_grip("open_L",-1.40,.80)
	await move_grip("home",1.50,.95)
	check_step("done")
	game.save.delete(game.save.path)
	finish("ARM_FOREARM_BEND")
