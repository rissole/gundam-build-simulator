extends "res://tests/chamber_injector_test.gd"
## A hole hidden from the side of the low bed they stand on ("Can't see from here"): the arrow leaves it
## and leads over the floor, round the bed, to where it shows. Followed step by step, it is reached.
## The last of the ring's sixteen screws, from both long sides, for every hole that asks for it.
const RINGS := "booster_ring_1"
var cue: Node
var led := 0

func opened() -> Node:return await boot_workshop("booster_over")

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await opened())
	machine = game.equipment.get_equipment("chamber_build")
	cue = game.manual_placement_guidance
	build = FIRST
	var stages = preload("res://scripts/build_stages.gd").new(game)
	game.equipment.get_equipment("ring_catch").rings[RINGS].made["lift"] = true
	var stand: String = game.runtime.definition(RINGS).only_station
	work.set_pose(stand,Basis.IDENTITY)
	var error: String = stages._transfer("rings_over_1")
	stages.supply_rig(game.equipment.get_equipment("service_crane"),false)
	error += stages._park()
	expect(error.is_empty(),"setup: the crane has laid the rings on the flare: "+error)
	var screws: Array = []
	for objective in game.runtime.definition(FIRST).manual[12].objectives:
		if objective.op == "fit":screws += objective.slots
	expect(screws.size() == 16,"sixteen screws: %d"%screws.size())
	var last: String = screws.filter(func(sid):return sid.ends_with("BP017"))[0]
	stages._fill(FIRST,screws.filter(func(sid):return sid != last))
	if await taken(last):
		var point: Vector3 = game.components.slot_point(FIRST,last)
		# All round the bed, half a metre apart: wherever it neither shows nor would from a crouch, they are led.
		for spot in around():
			if spot.distance_to(Vector3(point.x,spot.y,point.z)) > cue.AROUND-.4 or not work.stands_free(spot):continue
			await driver.stage_aim("round the low bed",point,spot)
			if hidden(last) and not below(last):await from_spot(last,spot)
			if led == 4:break
		expect(led > 1,"from some places it is hidden, and the arrow led round: %d"%led)
	expect(game.model.integrity_errors().is_empty(),"every piece is in one place: "+str(game.model.integrity_errors()))
	finish("FLOOR_WAY")

func hidden(sid: String) -> bool:return not cue._comes_to({"point":game.components.slot_point(FIRST,sid),"for":{"owner":FIRST,"sid":sid}})

func below(sid: String) -> bool:return cue._from_below({"key":"looked at %s"%game.player.global_position,"point":game.components.slot_point(FIRST,sid),"for":{"owner":FIRST,"sid":sid}},true)

func around() -> Array[Vector3]:
	var result: Array[Vector3] = []
	for z in [SOUTH+.45,NORTH-.45]:
		for n in 13:result.append(Vector3(-.5+n*.5,.025,z))
	for x in [-.6,5.4]:
		for z in [NORTH,(NORTH+SOUTH)/2,SOUTH]:result.append(Vector3(x,.025,z))
	return result

func from_spot(sid: String, spot_: Vector3) -> void:
	var point: Vector3 = game.components.slot_point(FIRST,sid)
	var side := "from (%.1f, %.1f)"%[spot_.x,spot_.z]
	await frames(60)
	print("FLOOR_WAY %s: refused '%s', hidden %s, way %s"%[side,shown().replace("\n"," | "),hidden(sid),cue.floor_way.way])
	if cue.floor_way.way.is_empty():
		expect(false,side+": it is led round")
		return
	led += 1
	var steps := 0
	while hidden(sid) and not below(sid) and steps < 12 and not cue.floor_way.way.is_empty():
		var spot: Vector3 = cue.floor_way.way[cue.floor_way._at]
		var at: Vector2 = game.camera.unproject_position(spot)
		var arrow: Node = game.manual_cue_marker
		expect(arrow.marker.visible and arrow.pointed is Vector3 and arrow.pointed.is_equal_approx(spot) or arrow.edge_arrow.visible,"%s, step %d: the arrow is on the way: %s at %s"%[side,steps,spot,at])
		expect(await driver.walk(spot,400,.12),"%s, step %d: they can walk there"%[side,steps])
		await frames(6)
		steps += 1
	expect(not hidden(sid) or below(sid),"%s: after %d steps it shows"%[side,steps])
	if hidden(sid):
		driver.tap(KEY_C);await frames(20)
	driver.look(point);await frames(8)
	expect(target().get("sid","") == sid and shown().replace("\n"," | ").get_slice(" | ",1).is_empty(),"%s: and can be aimed at: %s"%[side,shown().replace("\n"," | ")])
	if game.crouched:driver.tap(KEY_C);await frames(20)
