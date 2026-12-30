extends "res://tests/arm_press_test.gd"

func crank(id: String) -> void:
	await stand(2.01,1.61)
	if not check_step(id):return
	if not await take(mast,"elbow",id,"Turn"):return
	var sense := -1 if id=="level" else 1
	await turn(mast,"elbow",sense*.45,24)
	var pause: float = mast.trip.value("elbow")
	await frames(18)
	expect(absf(mast.trip.value("elbow")-pause)<.0005,"wheel follows the stopped hand")
	await let_go()
	expect(mast.trip.step==id and mast.trip.progress>0 and mast.trip.progress<.25,"loaded stroke "+id)
	await checkpoint("partial "+id)
	if not await take(mast,"elbow",id,"Turn"):return
	var seen := true
	var meshed := true
	for i in 30:
		await turn(mast,"elbow",sense*.5,18)
		var t = mast.trip
		var angle: float = t.frame.basis.get_euler().x
		var upper: Vector3 = t.fixed.global_transform*Vector3(0,-2.75,-.2)
		var lower: Vector3 = t.frame.global_transform*Vector3(0,-3.25,-.2)
		meshed = meshed and absf(upper.distance_to(lower)-.5)<.0001 and absf(2*t.links.basis.get_euler().x-angle)<.001
		if id!="straight":
			seen = seen and game.camera.is_position_in_frustum(upper) and game.camera.is_position_in_frustum(lower)
		if t.step!=id:break
	expect(meshed,id+" half speed and 500 mm centres")
	expect(seen,id+" gear pair visible while circling")
	expect(mast.trip.step!=id,id+" reaches stop "+str(mast.trip.progress)+" "+mast.trip.reason)
	await let_go()

func run() -> void:
	await resume_at(33,18.66)
	await move_grip("draw",1.30,.10)
	await move_grip("close_R",1.55,.36)
	await move_grip("close_L",-1.55,.36)
	await stand(1.30,1.95)
	if check_step("release") and await press(mast,"release","release","Lower"):
		pace = 4
		await travel(120,func():return mast.trip.step=="bend")
		pace = 1
	await crank("bend")
	await crank("level")
	while mast.job.step in range(39,43):
		if not await fit(mast.job.step==39):break
	if check_step("out"):
		await stand(0,2.48)
		await roll_cart(KEY_S,0)
	await crank("straight")
	expect(mast.job.step==45 and mast.guide.cue=="done" and mast.cart.parked(),"both shoes pinned straight")
	game.save.delete(game.save.path)
	finish("ARM_BEND")
