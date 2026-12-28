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
	var crane: Node = game.equipment.get_equipment("service_crane")
	expect(latch.placement_error(build,first)==latch.Refusal.MAGNETS_OFF or crane.attached_count()==0 and latch.placement_error(build,first)==latch.Refusal.RAISE_CRANE,"no screws under the crane: "+latch.placement_error(build,first))
	expect(work.freedom(station)==null,"and the ring holds still under it")
	error=stages._park()
	expect(error.is_empty(),"clear the crane: "+error)
	if not error.is_empty():return false
	game.manual_progress.pin(build,1)
	await frames(4)
	await aim("workbench, at the wedge ring",middle(build),front(station))
	await turning.look_at_work(station)
	await turning.held(Vector2(60,80))
	var spun: Basis = work.stands[station].pose
	expect(spun.y==Vector3.UP and spun.get_euler().y>.2,"the loose wedge ring spins with the screw ring and never tips: "+str(spun.get_euler()))
	await round_trip(1)
	if not await drive_screws(2):return false
	expect(page_done(build,1) and game.model.milestone(build,"ready"),"the four bolts secure the wedge")
	var tipped := Basis(Vector3.RIGHT,.7)*Basis(Vector3.UP,.5)
	await pose_to(station,tipped)
	expect(work.freedom(station)==Vector3.ZERO,"bolted, it turns any way")
	expect(not latch.busy_reason("build:"+build).is_empty(),"park on stand G")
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
