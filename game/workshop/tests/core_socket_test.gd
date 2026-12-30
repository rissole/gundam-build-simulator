extends "res://tests/core_heart_input_test.gd"
## The long hold rolls about the bore. Follow the floor arrow to its end.
func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("core_heart"))
	var error := Stages.new(game).finish_heart(12)
	expect(error.is_empty(),"starter socket page "+error)
	await frames(6)
	work.set_pose("bench_1_span",Basis(Vector3.RIGHT,PI/2))
	await frames(3)
	if error.is_empty() and await fetch("pc-425"):
		var sid := "PC-425__001"
		var point: Vector3 = game.components.slot_point(HEART,sid)
		await aim("middle of the bench",point,front("bench_1_span"))
		var way: Dictionary = work.shown_instead()
		expect(way.has("spot") and game.manual_cue_marker.pointed.is_equal_approx(way.spot),"a floor arrow leads to the socket")
		if way.has("spot"):
			expect(work.walks_to(game.player.global_position,way.spot),"clear walk along the bench")
			await aim("at the arrow",point,way.spot)
			expect(target().get("sid")==sid and game.automation.access_error().is_empty(),"seal in sight "+shown())
			click()
			await frames(4)
			expect(filled(HEART,sid),"the socket seal fits")
	finish("CORE_SOCKET")
