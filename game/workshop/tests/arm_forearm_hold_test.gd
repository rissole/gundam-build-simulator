extends "res://tests/arm_forearm_input_test.gd"

func move_grip(id: String, x: float, f: float) -> void:
	await stand(x,f)
	if not check_step(id):return
	await checkpoint(id)
	if not await take(mast,id,id,"Lift" if id.begins_with("catch") else ""):return
	if id in ["draw","home"]:
		driver.look(game.camera.global_position+Vector3.FORWARD*5)
		var key := KEY_S if id=="draw" else KEY_W
		driver.key(key)
		await travel(28,func():return mast.trip.progress>=.42)
		driver.key(key,false)
		await let_go()
		await frames(8)
		expect(mast.trip.progress>.35 and mast.trip.progress<.7,"partial "+id)
		await checkpoint("partial "+id)
		if not await take(mast,id,id):return
	if id.begins_with("catch") or id.begins_with("screw"):
		driver.look(game.camera.global_position+Vector3.UP*6-game.camera.global_basis.z*.5)
		await travel(20,func():return mast.trip.progress>.32)
		await let_go()
		expect(mast.trip.step==id and mast.trip.progress>.3,"lift interrupted "+id)
		await checkpoint("partial "+id)
		if not await take(mast,id,id):return
	var spec: Dictionary = mast.trip.handles[id]
	var axis: Vector3 = mast.global_basis*spec.axis
	var walking := id in ["draw","home"]
	if walking:
		driver.look(game.camera.global_position+Vector3.FORWARD*5)
		driver.key(KEY_S if id=="draw" else KEY_W)
	else:driver.look(game.camera.global_position+axis*6.0-game.camera.global_basis.z*.5)
	pace = 2 if walking else 4
	await travel(100,func():return mast.trip.held=="" or mast.trip.reason!="",
		func(ticks):
			if walking and ticks>=38:driver.key(KEY_S if id=="draw" else KEY_W,false))
	pace = 1
	if walking:driver.key(KEY_S if id=="draw" else KEY_W,false)
	expect(mast.trip.step!=id,id+" reaches stop "+str(mast.trip.progress)+" "+mast.trip.reason)
	await let_go()

func spin(id: String, x: float, f: float, turns: float) -> void:
	await stand(x,f)
	if not check_step(id):return
	await checkpoint(id)
	var wheel: String = mast.trip.wheel()
	if not await take(mast,wheel,id,"Turn"):return
	var part := .23 if id in ["level","bend"] else (.82 if wheel=="press" else 1.05)
	await turn(mast,wheel,part*signf(turns),24)
	await let_go()
	expect(mast.trip.step==id and mast.trip.progress>0 and mast.trip.progress<1,"part turn "+id+" "+str(mast.trip.progress))
	await checkpoint("partial "+id)
	if not await take(mast,wheel,id,"Turn"):return
	for i in ceili(absf(turns)):
		await turn(mast,wheel,signf(turns),16)
		if mast.trip.step!=id:break
	expect(mast.trip.step!=id,id+" reaches stop "+str(mast.trip.progress)+" "+mast.trip.reason)
	await let_go()

func run() -> void:
	await setup_trip("catch_top")
	for end in ["top","low"]:
		await move_grip("catch_"+end,-1.30,1.28)
		await move_grip("screw_"+end,1.95,-.80)
		await spin("press_"+end,2.25,.38,5)
	await move_grip("draw",1.30,.10)
	await move_grip("close_R",1.55,.36)
	await move_grip("close_L",-1.55,.36)
	check_step("release")
	game.save.delete(game.save.path)
	finish("ARM_FOREARM_HOLD")
