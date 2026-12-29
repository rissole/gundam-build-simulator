extends "res://tests/kit/chamber_bench.gd"
## The second ring built by hand on stand H beside the finished first one: its own catch, the
## levelling and the four screws, from the floor. The crane trip between is supplied (chamber_ride_test).
func run() -> void:
	started = Time.get_ticks_msec()
	adopt_ring(await boot_workshop("booster_rings"))
	if supply_first():await second_ring()
	finish("CHAMBER_SECOND")

func supply_first() -> bool:
	work_on(FIRST)
	var stages := Stages.new(game)
	var error: String = game.automation.suspend_at_station(build,station)
	if error.is_empty():
		for sid in game.runtime.definition(build).manual[0].slots:stages._fill(build,[sid])
		latch.pull(build,1.0)
		latch.physics(.2)
		error = stages._transfer(latch.rings[build].task)
	if error.is_empty():error = stages._park()
	if error.is_empty():stages._fill(build,latch.rings[build].groups["H-12035@track"])
	expect(error.is_empty() and game.model.milestone(build,"ready"),"the first pair is finished on stand G: "+error)
	return error.is_empty()

func second_ring() -> void:
	work_on(SECOND)
	await hang_ring()
	await pose_to(station,Basis(Vector3.UP,-3*PI/4))
	for group in ["BP-152","BP-153","BP-154","H-06016@catch","BP-155"]:
		if not await fit_group(group):return
	if not await stroke(true):return
	if not await fit_group("D-10030"):return
	expect(page_done(build,0),"the second catch is built and tried by hand")
	game.manual_progress.pin(build,1)
	await frames(4)
	expect(guide_at("level",false),"its level place shows on stand H")
	await aim("workbench, at the second screw ring",middle(build),front(station))
	await turning.look_at_work(station)
	await turning.to(station,Basis(Vector3.UP,-.2))
	expect(latch.rings[build].made.has("level") and work.stands[station].pose==Basis.IDENTITY,"it catches level")
	var stages := Stages.new(game)
	var error := stages._transfer(latch.rings[build].task)
	if error.is_empty():error = stages._park()
	expect(error.is_empty(),"deliver the second wedge ring: "+error)
	if not error.is_empty():return
	game.manual_progress.pin(build,1)
	await frames(4)
	if not await drive_screws():return
	expect(page_done(build,1) and game.model.milestone(build,"ready") and game.model.milestone(FIRST,"ready"),"both pairs are finished side by side")
