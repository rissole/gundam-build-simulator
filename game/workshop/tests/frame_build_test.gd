extends "res://tests/chamber_bed_test.gd"
## The thrust frame on the engine cart by real input, from the floor round it: the fuel plug from its
## stand into the joint flange, the spring ring that holds it, the power plug and its screws, the round
## seal and the air way. The spring ring goes in squeezed and springs open.
const ENGINE := "booster_engine_1"
const PLUG := "booster_fuel_plug_1"
var cart: Node
var spec: Dictionary

func work_on(id: String) -> void:
	build = id
	if id == ENGINE:return
	station = game.runtime.definition(id).only_station
	bench = bench_of(station)

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("booster_flange"))
	cart = game.equipment.get_equipment("engine_cart")
	spec = game.runtime.definition(ENGINE).engine
	expect(tracked() == [ENGINE,1] and cart.way == 1.0 and cart.pins == 1.0,"the flange lies on the cart, held, and the plugs are next: "+str(tracked()))
	if await plugged() and await rows(1) and await rows(2):
		expect(game.model.milestone(ENGINE,"piped") and tracked() == [ENGINE,3],"the first pages are done and the first axle is next: "+str(tracked()))
		await kept("the thrust frame with its air way")
	expect(game.model.integrity_errors().is_empty(),"every piece is in one place: "+str(game.model.integrity_errors()))
	finish("FRAME_BUILD")

func turned(_title: String) -> bool:return false

## The floor close round the cart, the nearest side to `point` first.
func around(point: Vector3) -> Array:
	var mid: Vector3 = cart.global_position
	var result: Array = []
	for along in [0.0,-.4,.4]:
		for side in [Vector3.BACK,Vector3.FORWARD,Vector3.LEFT,Vector3.RIGHT]:result.append(mid+side*1.2+side.cross(Vector3.UP)*along+Vector3.UP*.025)
	result.sort_custom(func(a,b):return a.distance_squared_to(point) < b.distance_squared_to(point))
	return result

func plugged() -> bool:
	await frames(4)
	expect(game.manual_placement_guidance.sources.any(func(place):return place.get("pickup","") == PLUG),"the fuel plug is lit on its stand")
	work_on(PLUG)
	if not await grasped():return false
	await frames(6)
	expect(game.manual_placement_guidance.assembly_ghost.is_visible_in_tree(),"in the hands its place in the flange glows")
	work_on(ENGINE)
	var tried: Array = []
	var point: Vector3 = game.components.slot_point(ENGINE,"plug")
	for feet in around(point):
		await aim("beside the engine cart, at the fuel plug's place",point,feet)
		await caught_up(game.bodies[PLUG])
		if aimed("mount","build",PLUG):break
		tried.append("%s: %s"%[feet,told()])
	expect(aimed("mount","build",PLUG),"the flange offers its place: "+"; ".join(tried))
	click();await frames(3)
	expect(filled(ENGINE,"plug") and at(PLUG) == "parent","a click sets it in: "+at(PLUG)+" "+toast())
	return filled(ENGINE,"plug")

func rows(page: int) -> bool:
	for objective in game.runtime.definition(ENGINE).manual[page].objectives:
		if objective.op != "fit":continue
		var open: Array = objective.slots.filter(func(sid):return not filled(ENGINE,sid))
		while not open.is_empty():
			if not await taken(open[0]):return false
			var sid := await placed(open)
			if sid.is_empty():return false
			if sid == spec.ring:await sprung()
			open.erase(sid)
	expect(page_done(ENGINE,page),"page %d is done"%page)
	return page_done(ENGINE,page)

func placed(open: Array) -> String:
	var tried: Array = []
	for sid in open:
		var point: Vector3 = game.components.slot_point(ENGINE,sid)
		for feet in around(point):
			await aim("beside the engine cart, at "+sid,point,feet)
			if aimed("component","sid",sid):
				click();await frames(1)
				expect(filled(ENGINE,sid),sid+": a click fits it: "+told()+" "+toast())
				return sid if filled(ENGINE,sid) else ""
			tried.append("%s %s: %s"%[sid,feet,told()])
	expect(false,"a place is in sight and in reach from the floor beside the cart: "+"; ".join(tried.slice(0,12)))
	return ""

## In squeezed, from over its groove, then open in it.
func sprung() -> void:
	var ring: MeshInstance3D
	for child in game.runtime.node(ENGINE).get_children():
		if child is MeshInstance3D and child.get_meta("slot_id","") == spec.ring:ring = child
	var seat: Transform3D = game.runtime.node(ENGINE).global_transform*game.runtime.local_slot_pose(ENGINE,spec.ring)
	expect(ring.mesh == game.source[spec.ring+"__insertion"].mesh and ring.global_position.y > seat.origin.y+.005,"the spring ring goes in squeezed, from above: %.4f"%(ring.global_position.y-seat.origin.y))
	await frames(30)
	expect(ring.mesh == game.source[spec.ring].mesh and ring.global_position.distance_to(seat.origin) < .0001,"and springs open in its groove")

func kept(what: String) -> void:
	path = "user://frame-build-%d.json"%OS.get_process_id()
	game.save.path = path
	var error: String = game.save.save_now()
	var before: Dictionary = Roundtrip.state(game)
	var loaded: Node = await Roundtrip.boot_isolated(self,path)
	var differences: Array = Roundtrip.differences(before,Roundtrip.state(loaded))
	expect(error.is_empty() and loaded.restored_save and differences.is_empty(),what+" is the same after a load: "+error+" "+"; ".join(differences))
	expect(loaded.equipment.get_equipment("engine_cart").way == 1.0 and loaded.equipment.get_equipment("engine_cart").pins == 1.0,"and the cart holds it")
	expect(loaded.assembly_node(ENGINE).global_transform.is_equal_approx(game.assembly_node(ENGINE).global_transform),"where it lay: "+str(loaded.assembly_node(ENGINE).global_transform))
	loaded.get_parent().free()
	preload("res://scripts/workshop_save.gd").delete(path)
	await frames(2)
