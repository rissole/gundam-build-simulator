extends "res://tests/kit/mount_bench.gd"

func work_on(id: String) -> void:
	build = id
	station = game.runtime.definition(id).get("only_station",station if station in ["prep9","prep10"] else "prep9")
	bench = bench_of(station)

func begin() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("foot"))
	work_on("head_eye")
	var core = preload("res://scripts/core_parts.gd")
	var stock: Dictionary = core.data(core.EYE)
	var optics := {}
	for record in stock.sources.values():
		if record.sub in ["camera","range"]:optics[stock.models[record.model]] = true
	expect(not optics.is_empty() and not core._models.keys().any(func(f):return optics.has(f)),"Camera models stay closed until the drawer or manual is used")
	latch = game.equipment.get_equipment("eye_drive")
	for chapter in game.manual_progress._data.chapters:
		if chapter.id == build:chapter.after = []
	await frames(12)

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("head_sensors"))
	expect(Stages.new(game).complete("head_sensors").is_empty(),"Finish the crown without a supplied eye start")
	expect(Stages.new(game).complete("head_frame").is_empty(),"Finish the frame on the stand")
	expect(Stages.new(game).complete("head_signals").is_empty(),"Finish the box and keepers")
	await frames(4)
	latch = game.equipment.get_equipment("eye_drive")
	var guide: Node = game.manual_placement_guidance
	# The booster chambers took their rings off Workbench 4 by crane, so nothing has to be cleared.
	var free: String = guide._free_station("head_eye")
	expect(not free.is_empty(),"A free stand after the keepers")
	for id in ["booster_ring_1","booster_ring_2"]:expect(at(id)=="parent",id+" is on its chamber: "+at(id))
	var lit: Array = guide.placements()
	expect(lit.size()==1 and lit[0].get("pickup")=="head_eye","Only the camera foot glows: "+str(lit))
	expect(at("booster_band_1")=="station:bench_2_span" and at("booster_band_2")=="station:bench_1_span","Both bands stay on their spans")
	if not free.is_empty():
		work_on("head_eye")
		station = free;bench = bench_of(free)
		if await hung("head_eye"):await fit_pages(0,1)
	finish("EYE_BENCH")

## The nearest workbench stand with nothing on it and nothing against it, worked out here and not asked of the cue.
func nearest_empty() -> String:
	var empty: Array = game.stations.keys().filter(func(id):
		return id.begins_with("prep") and game.station_accepts(id,build) and game.station_error(id,build).is_empty() and not game.model.assemblies.values().any(func(state):return state.location=="station:"+id))
	var eye: Vector3 = game.camera.global_position
	empty.sort_custom(func(a,b):return eye.distance_to(game.stations[a].global_position)<eye.distance_to(game.stations[b].global_position))
	return "" if empty.is_empty() else empty[0]

## The first finished engine has its fuel pump, so Workbench 3 has an empty stand besides Workbench 4's two.
func set_on_bench() -> bool:
	station = nearest_empty()
	expect(not station.is_empty(),"A stand is empty for "+build)
	if station.is_empty():return false
	bench = bench_of(station)
	var places: Array = game.manual_placement_guidance.placements()
	expect(places.size()==1 and places[0].get("station")==station,"Only the nearest free stand glows: "+str(places))
	return await super()

func taken(sid: String) -> bool:
	if sid.begins_with("HD-603__"):await pose_to(station,Basis(Vector3.RIGHT,deg_to_rad(-98)))
	if sid.begins_with("HD-633__") or sid.begins_with("HD-640__") or sid.begins_with("HD-641__"):await pose_to(station,Basis(Vector3.UP,PI))
	if sid.begins_with("HD-648__"):await pose_to(station,Basis.IDENTITY)
	if sid.begins_with("H-06016__") and int(sid.right(3))>=3:await pose_to(station,Basis(Vector3.UP,PI/2))
	if sid.begins_with("HD-657__") or sid.begins_with("OR-169__"):await pose_to(station,Basis(Vector3.UP,PI))
	return await super(sid)

## Read the displayed middle chevron before any mouse-down. Both the
## direction and anchor must follow camera motion independently of dragging.
func arrow_way() -> Vector2:
	var middle_arrow: Node3D = latch.arrows.get_child(1)
	var tip := middle_arrow.global_basis.x.normalized()
	var view: Basis = game.camera.global_basis
	return Vector2(tip.dot(view.x),-tip.dot(view.y))

func at_hand(hand: String) -> bool:
	if not await super(hand):return false
	if hand=="run":return true
	var entry: Dictionary = latch.controls()[0]
	expect(latch.arrows.visible and latch.arrows.get_child_count()==3,hand+" shows three arrows before a drag")
	if not latch.arrows.visible:return false
	var offset: Vector3 = latch.arrows.get_child(1).global_position-entry.point
	var linear: bool = latch.direction(hand)!=Vector3.ZERO
	var way: Vector2 = latch.screen_axis(hand) if linear else Vector2.RIGHT*latch.winding_sign(hand)
	expect(arrow_way().is_equal_approx(way) and offset.normalized().dot(game.camera.global_basis*(Vector3(way.x,-way.y,0) if linear else Vector3.UP))>.99999,hand+" arrows stay on the grip and face the drag")
	return true

func tried(command: String) -> bool:
	await frames(4)
	if command=="shelve":return await shelve()
	if not await at_hand(command):return false
	if command=="run":
		driver.tap(KEY_E)
		await frames(3)
		expect(latch.running and latch.light.visible,"The ring lights on power")
		await frames(78)
		expect(latch.amount>.32 and latch.amount<.52,"Iris cycle in progress")
		check_solids()
		var leaf: Node3D = latch._mesh(latch.seats["HD-624"][0])
		var narrow := leaf.transform
		await frames(135)
		expect(latch.made.has("run") and latch.light.visible,"The eye stays on")
		expect(not narrow.is_equal_approx(leaf.transform),"Iris opens again")
		await tracking()
		return latch.made.has(command)
	expect(latch.arrows.visible,command+" direction before touching")
	if command == "lift":
		expect(latch.screen_axis("lift").y>0,"With the foot turned over, lift points down")
		var way := arrow_way()
		await stroke("lift",game.camera.global_basis*Vector3(way.x,-way.y,0))
	else:
		driver.click()
		await frames(2)
		for tick in 140:
			var event := InputEventMouseMotion.new()
			event.relative = arrow_way().rotated(tick*PI/6)*12
			game.automation.send(event)
			await frames(1)
			if latch.amount>=1:break
		await let_go()
	expect(latch.made.has(command),command+" by hand")
	return latch.made.has(command)

func aim(label: String, point: Vector3, feet: Vector3) -> void:
	await driver.stage_aim(label,point,feet,2)
	driver.look(point)
	await bring_carried()
	game.hud.refresh()

func section(first: int, last: int) -> void:
	await begin()
	await supply_bench_pages(first)
	await fit_pages(first,last)
	finish("EYE_SECTION")

func supply_bench_pages(first: int) -> void:
	var error: String = game.automation.suspend_at_station(build,station)
	expect(error.is_empty(),"Hang "+build+" "+error)
	for page in pages().slice(0,first):
		for row in page.objectives:
			if row.op=="operate":latch.work(build,row.command)
			else:Stages.new(game)._fill(build,row.slots)
	game.refresh_assembly_collision(build)
	await frames(4)

func turned(title: String) -> bool:
	if moved.has(title):return false
	moved[title] = true
	await pose_to(station,Basis(Vector3.UP,PI) if work.stands[station].pose.is_equal_approx(Basis.IDENTITY) else Basis.IDENTITY)
	return true

func shelve() -> bool:
	if not await grasped():return false
	expect(not latch.light.visible,"Lifting the eye disconnects the test power")
	if not await put_away(build):return false
	expect(latch.stored(),"The finished eye stands in aisle six")
	return latch.stored()

func put_away(id: String) -> bool:
	var pose: Variant = game.components.set_down_pose(id)
	if pose==null:
		expect(false,"No place for "+id)
		return false
	var point: Vector3 = pose*SolidHandling.bounds(game.bodies[id]).get_center()
	await aim("at the glowing place for "+id,point,Vector3(point.x+1.2,.025,point.z))
	await frames(3)
	expect(aimed("equipment","action","put:"+id),"Place "+id+" at "+str(point)+" "+told())
	click()
	await frames(4)
	expect(at(id)=="loose","Set down "+id+" "+toast())
	return at(id)=="loose"

func check_solids() -> void:
	var body: Node3D = game.bodies[build]
	var before := Roundtrip._solids(body)
	body.remove_meta("solids_made")
	game.refresh_assembly_collision(build)
	var after := Roundtrip._solids(body)
	expect(before.size()>0 and before.size()==after.size() and range(before.size()).all(func(i):
		return before[i][0]==after[i][0] and before[i][2].is_equal_approx(after[i][2])
	),"Moving solids match a fresh compound")

func tracking() -> void:
	var body: Node3D = game.bodies[build]
	await pose_to(station,Basis.IDENTITY)
	var old: Transform3D = game.camera.global_transform
	for side in [-1.0,1.0]:
		game.camera.global_position = body.to_global(latch.AXIS+Vector3(2*side,2*side,-1))
		latch.physics(1.0)
		check_solids()
		expect(is_equal_approx(latch.gaze,-side*PI/6) and is_equal_approx(latch.pitch,side*PI/6),"Gaze follows both axes to the stops")
		var saved: Dictionary = latch.capture()
		var guide: Node3D = latch._mesh(latch.seats["HD-653"][0])
		var cue = game.manual_placement_guidance
		cue._show_assembly({"pickup":build,"build":build},cue.material)
		var copies: Array = cue.assembly_ghost.get_children().filter(func(piece):return piece.get_meta("body_visual")==guide)
		expect(copies.size()==1 and copies[0].transform.is_equal_approx(guide.transform),"Pickup glow follows the gaze")
		var before := guide.transform
		game.camera.global_transform = old
		latch.apply(saved)
		expect(guide.transform.is_equal_approx(before),"Restoring the gaze does not sample the spawn camera")
		game.interaction_outline.focus(body)
		expect(not game.interaction_outline.copies.has(latch.light.get_instance_id()),"Aiming at the lit eye excludes its halo")
	await frames(4)
