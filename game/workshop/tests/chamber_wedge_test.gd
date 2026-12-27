extends "res://tests/kit/chamber_bench.gd"
## The ridden case checks the controls from the crane. Work on the landing
## and both stands from the floor here, including the optional second catch.
func run() -> void:
	started = Time.get_ticks_msec()
	adopt_ring(await boot_workshop("booster_rings"))
	work_on(FIRST)
	await hang_ring()
	if await seat_and_bolt():await swap_catch()
	finish("CHAMBER_WEDGE")

func seat_and_bolt() -> bool:
	var stages := Stages.new(game)
	for sid in game.runtime.definition(build).manual[0].slots:stages._fill(build,[sid])
	latch.pull(build,1.0)
	latch.physics(.2)
	var error := stages._transfer(latch.rings[build].task)
	expect(error.is_empty(),"deliver the wedge: "+error)
	if not error.is_empty():return false
	var first: String = latch.rings[build].groups["H-12035@track"][0]
	expect(latch.placement_error(build,first)==latch.RELEASE,"no bolts under the magnets")
	error=stages._park()
	expect(error.is_empty(),"clear the crane: "+error)
	if not error.is_empty():return false
	game.manual_progress.pin(build,1)
	await frames(4)
	await turn(Vector2(0,.5))
	expect(not work.action_error("turn:"+station).is_empty() and work.stands[station].turn==0.0,"keep the pilot level while unbolted")
	await round_trip(1)
	if not await drive_screws():return false
	expect(page_done(build,1) and game.model.milestone(build,"ready"),"the four bolts secure the wedge")
	await turn(Vector2(.7,.5))
	expect(is_equal_approx(work.stands[station].turn,.5) and is_equal_approx(work.stands[station].tilt,.7),"turn and tilt the secured wedge")
	expect(not latch.busy_reason("build:"+build).is_empty(),"park on stand G")
	return true

## The unbolted wedge sits on the dowel by weight. Walk around the
## bench for the far heads. Neither dial may turn with the wedge loose.
func drive_screws() -> bool:
	# Seat both near screws first. Otherwise aim assist can select the
	# near one instead of the blocked far one behind it.
	var screws: Array = latch.rings[build].groups["H-12035@track"].duplicate()
	screws.reverse()
	for sid in screws:
		if not await taken(sid):return false
		var point: Vector3 = game.components.slot_point(build,sid)
		var mid: Vector3 = game.stations[station].global_position
		if sid==latch.rings[build].groups["H-12035@track"][0]:
			await aim("far screw from the front",point,Vector3(point.x,.025,float(bench.z1)+.6))
			var blocked: bool = target().get("sid","")==sid and game.automation.access_error().begins_with("Walk around")
			expect(blocked,"the locked stand gives a route to "+sid+": "+told())
			if not blocked:return false
			click()
			await frames(2)
			expect(not filled(build,sid),"no fastening through the wedge")
		var z: float = bench.z0-.63 if point.z<mid.z else bench.z1+.63
		for x in [point.x,mid.x,point.x-.4,point.x+.4]:
			await aim("above the bolt head",point,Vector3(x,.025,z))
			if aimed("component","sid",sid):break
		expect(aimed("component","sid",sid) and game.player.is_on_floor(),"reachable bolt "+sid+": "+told())
		if not aimed("component","sid",sid):return false
		click()
		await frames(3)
		expect(filled(build,sid),"seat "+sid+": "+toast())
		if not filled(build,sid):return false
	return true

func swap_catch() -> void:
	work_on(SECOND)
	await hang_ring()
	var selected := false
	for control in latch.controls():
		if control.action!="swap:"+build:continue
		await aim("second screw ring",control.point,front(station))
		selected = aimed("equipment","action",control.action)
	expect(selected,"Swap from H: "+told()+" "+shown())
	if not selected:return
	driver.tap(KEY_E)
	await frames(5)
	expect(page_done(build,0) and not page_done(build,1),"swap the seven catch and pilot pieces only")
	expect(not filled(build,latch.rings[build].wedge) and game.model.integrity_errors().is_empty(),"the second wedge stays in stock")
	await round_trip(1)
