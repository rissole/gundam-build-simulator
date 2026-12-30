extends "res://tests/shoulder_motor_test.gd"

func run() -> void:
	await prepare(61)
	while mast.motor.count<112:
		if not await fit():break
	expect(mast.motor.testing(),"ready for bench run")
	if mast.motor.testing():
		await plug_test()
	game.save.delete(game.save.path)
	finish("SHOULDER_RUN")

func plug_test() -> void:
	if not await press(mast,"motor","Bench plug","Connect"):return
	pace = 4
	await travel(120,func():return mast.motor.run>=.14)
	pace = 1
	if not await press(mast,"motor","Bench plug","Pull"):return
	var stop: float = mast.motor.run
	expect(stop>.13 and stop<.18,"pulled halfway")
	await frames(5)
	expect(mast.motor.run==stop and not mast.motor.powered,"brake holds")
	await reload_mast("plug out")
	if not await press(mast,"motor","Bench plug","Connect"):return
	pace = 4
	await travel(128,func():return mast.motor.run>=.29)
	var m = mast.motor
	expect(m.rows[111].mesh.position.distance_to(m.frame_at().origin)>.28,"rod extends")
	await travel(240,func():return m.hanging())
	pace = 1
	expect(m.hanging() and m.rows[111].mesh.transform.is_equal_approx(m.frame_at()),"back home "+str(m.run))
