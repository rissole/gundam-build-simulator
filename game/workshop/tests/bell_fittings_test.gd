extends "res://tests/kit/leg_engine_bench.gd"
## One complete roller, the bolt sweep and the plate lock, from the floor.
## Supply the crane rides and repeated roller hardware.
const BELL := "booster_bell_1"
var frame: Node
var centre: Vector3

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("booster_bell"))
	build = BELL
	frame = game.equipment.get_equipment("engine_frame")
	centre = game.assembly_node(BELL).global_position
	var stages := Stages.new(game)
	if await land(stages,"bell_neck_1") and await roller():
		var neck: Array = game.runtime.definition(BELL).milestones.sealed
		stages._fill(BELL,neck.slice(0,-2))
		if await fit_one(neck[-2]) and await fit_one(neck[-1]) and await land(stages,"bell_upper_1"):
			await plate()
	expect(game.model.integrity_errors().is_empty(),"Each piece has one location")
	finish("BELL_FITTINGS")

func land(stages: RefCounted, trip: String) -> bool:
	var error: String = stages._transfer(trip)
	if error.is_empty():error = stages._park()
	expect(error.is_empty(),"Supply "+trip+" "+error)
	await frames(4)
	centre = game.assembly_node(BELL).global_position
	centre.y = .025
	return error.is_empty()

func reach(sid: String, tool := false) -> bool:
	var action: String = frame._action(BELL,sid) if tool else sid
	var type := "equipment" if tool else "component"
	var field := "action" if tool else "sid"
	var point: Vector3 = frame._spot(BELL,sid) if tool else game.components.slot_point(BELL,sid)
	var distance := 1.09 if game.model.held_item().is_empty() else 1.50
	var side := (point-centre).slide(Vector3.UP).normalized()
	if sid.begins_with("BP-253"):side = -side # Pin head inside the neck
	for angle in [0.0,.4,-.4,PI]:
		await aim("at the bell turntable",point,centre+side.rotated(Vector3.UP,angle)*distance)
		if aimed(type,field,action):return true
	expect(false,"Reach "+action+" from the floor "+told())
	return false

func fit_one(sid: String) -> bool:
	if not await taken(sid) or not await reach(sid):return false
	click()
	await frames(2)
	expect(filled(BELL,sid),"Fit "+sid+" "+toast())
	return filled(BELL,sid)

func roller() -> bool:
	var eye := "BP-252__001"
	if not await fit_one(eye):return false
	expect(not frame.placement_error(BELL,"BP-255__001").is_empty(),"Press the eye before the sleeve")
	if not await reach(eye,true):return false
	driver.key(KEY_E)
	await frames(36)
	driver.key(KEY_E,false)
	await frames(3)
	expect(frame.engines[BELL].drawn[eye]==1.0,"The catch eye presses home")
	if not await fit_one("BP-253__001") or not await fit_one("BP-254__001"):return false
	var spring := "R-16__BP001"
	if not await fit_one(spring):return false
	var ring: MeshInstance3D = frame._mesh(BELL,spring)
	var seat: Transform3D = game.runtime.local_slot_pose(BELL,spring)
	expect(ring.mesh==game.source[spring+"__insertion"].mesh and ring.position.x>seat.origin.x,"Expanded ring slides over the pin")
	await frames(24)
	expect(ring.mesh==game.source[spring].mesh and ring.transform.is_equal_approx(seat),"The ring snaps into the groove")
	return true

func plate() -> void:
	var screws: Array = game.runtime.definition(BELL).screw_stars[0]
	if not await fit_one(screws[0]):return
	await frames(80)
	expect(screws.all(func(sid):return filled(BELL,sid)),"One click drives all twelve screws")
	var page: Dictionary = game.runtime.definition(BELL).manual[3]
	for sid in page.slots.slice(0,3):
		if not await fit_one(sid):return
	var pin: String = page.slots[3]
	var lock: String = page.slots[4]
	if not await fit_one(pin):return
	expect(not frame.placement_error(BELL,lock).is_empty(),"No plate ring before the dowel")
	if not await reach(pin,true):return
	for tap in frame.TAPS:
		driver.tap(KEY_E)
		await frames(30)
	expect(frame.engines[BELL].drawn[pin]==1.0,"Three taps set the dowel")
	if not await fit_one(lock):return
	var ring: MeshInstance3D = frame._mesh(BELL,lock)
	expect(ring.scale.x<1.0,"The plate ring closes to pass the rim")
	await frames(24)
	expect(ring.transform.is_equal_approx(game.runtime.local_slot_pose(BELL,lock)),"The ring opens in its groove")
	if await fit_one(page.slots[-1]):
		expect(game.model.milestone(BELL,"plated"),"All 38 pieces are on the turntable")
