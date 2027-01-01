extends "res://tests/chamber_injector_test.gd"
## The first chamber's rings from the floor: turned level on their stand with R held, then, the crane's
## trip supplied (chamber_turnover_test flies it), the sixteen screws driven up through the flare from
## round the low bed. No screw goes in while the crane is still down on the rings.
const RINGS := "booster_ring_1"
var latch: Node
var said := {}
## How often the arrow asked for a crouch.
var below := 0

func opened() -> Node:return await boot_workshop("booster_over")

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await opened())
	machine = game.equipment.get_equipment("chamber_build")
	latch = game.equipment.get_equipment("ring_catch")
	build = FIRST
	var ready:=true
	if test_part("level"):
		ready=await levelled()
	else:
		work.set_pose(game.runtime.definition(RINGS).only_station,Basis.IDENTITY)
		latch.physics(.02);await frames(4)
	if ready and await crane_off() and test_part("screws") and await screwed():
		expect(game.model.milestone(FIRST,"ready") and tracked() == ["booster_chamber_2",0],"the first chamber is finished: "+str(tracked()))
		await kept("the first chamber with its rings")
	expect(game.model.integrity_errors().is_empty(),"every piece is in one place: "+str(game.model.integrity_errors()))
	finish("CHAMBER_RINGS_ON")

## Their level place shows round them. Part way they aren't caught; near it they snap level and stay.
func levelled() -> bool:
	expect(tracked() == [FIRST,12],"the manual asks for the rings: "+str(tracked()))
	expect(game.assembly_node(FIRST).global_position.is_equal_approx(AssemblyRuntime.vec(game.equipment.get_equipment("service_crane").tasks.chamber_over_1.receiver_pose.position)),"loaded, the chamber stands on its guide vanes")
	var stand: String = game.runtime.definition(RINGS).only_station
	var crane: Node = game.equipment.get_equipment("service_crane")
	expect(crane._ready_error("rings_over_1") == "Turn the ring level","tilted, the crane can't fetch them: "+crane._ready_error("rings_over_1"))
	await aim("at the front of the bench, at the rings",middle(work.work_on(stand)),front(stand))
	await frames(6)
	expect(latch.ghost.is_visible_in_tree() and latch.goal == "lift","their level place shows: %s"%latch.goal)
	await pose_to(stand,Basis(Vector3.RIGHT,.5))
	expect(not latch.lifting(RINGS),"part way they aren't level")
	await pose_to(stand,Basis.IDENTITY)
	expect(latch.lifting(RINGS) and work.stands[stand].pose == Basis.IDENTITY and crane._ready_error("rings_over_1").is_empty(),"near enough they catch level, ready for the crane")
	expect(not latch.busy_reason("build:"+RINGS).is_empty() and not game.model.move_assembly(RINGS,"held").is_empty(),"Level rings wait for the crane, never hand clearance")
	await kept("the rings caught level")
	return latch.lifting(RINGS)

func crane_off() -> bool:
	var stages = preload("res://scripts/build_stages.gd").new(game)
	var error: String = stages._transfer("rings_over_1")
	expect(error.is_empty(),"setup: the crane lays them on the flare: "+error)
	expect(game.model.assemblies[RINGS].parent==FIRST and latch.busy_reason("build:"+RINGS).is_empty(),"The chamber owns the rings and the stand is free")
	var screw: String = open_screws()[0]
	expect("magnets" in game.equipment.placement_error(FIRST,screw),"no screw with the magnets on: "+game.equipment.placement_error(FIRST,screw))
	stages.supply_rig(game.equipment.get_equipment("service_crane"),false)
	expect("Raise the crane" in game.equipment.placement_error(FIRST,screw),"nor with the crane down: "+game.equipment.placement_error(FIRST,screw))
	error = stages._park()
	expect(error.is_empty() and game.equipment.placement_error(FIRST,screw).is_empty(),"its frame away, the screws go in: "+error)
	return error.is_empty()

func open_screws() -> Array:
	var screws: Array = []
	for objective in game.runtime.definition(FIRST).manual[12].objectives:
		if objective.op == "fit":screws += objective.slots.filter(func(sid):return not filled(FIRST,sid))
	return screws

## Standing, most holes show from beside the bed or a pace along it. Those at the end that don't are told
## what to do, by the prompt and by a click: C, once, and the rest go in.
func screwed() -> bool:
	sides.clear()
	expect(open_screws().size() == 16,"sixteen screws: "+str(open_screws().size()))
	if not await taken(open_screws()[0]):return false
	for sid in open_screws():
		if not await stood_at(sid):continue
		click();await frames(3)
		expect(filled(FIRST,sid),sid+": a click fits it: "+told()+" "+toast())
	var hidden := open_screws()
	expect(hidden.size() <= 5,"standing, most of them go in: %d left"%hidden.size())
	said.clear()
	for sid in hidden:
		var point: Vector3 = game.components.slot_point(FIRST,sid)
		for z in [NORTH-.45,SOUTH+.45]:
			await aim("beside the low bed, standing at "+sid,point,Vector3(point.x,.025,z))
			if target().get("sid","") != sid:continue
			var words := refusal()
			said[words] = sid
			if words == "Crouch":
				await from_below(sid)
				await aim("beside the low bed, standing at "+sid,point,Vector3(point.x,.025,z))
			game.hud.toast_time = 0
			click();await frames(3)
			expect(toast() == words and not filled(FIRST,sid),sid+": a click there says the same: '%s' '%s'"%[words,toast()])
	expect(hidden.is_empty() or said.has("Crouch") and said.keys().all(func(words):return words in ["Crouch","Can't see from here"]),"the holes left say to crouch: "+str(said))
	expect(below > 0,"the arrow has asked for a crouch: %d times"%below)
	driver.tap(KEY_C);await frames(20)
	expect(game.crouched,"C crouches")
	while not open_screws().is_empty():
		if not await taken(open_screws()[0]) or (await placed(open_screws())).is_empty():return false
	expect(page_done(FIRST,12),"the page is done")
	return page_done(FIRST,12)

## Refused, the arrow is on that hole. Not aimed at (the prompt out of the way), it points up at a
## hole that only a crouch shows from here, and down at any other.
func from_below(sid: String) -> void:
	var marker: Node3D = game.manual_cue_marker
	var cue: Node = game.manual_placement_guidance
	var point: Vector3 = game.components.slot_point(FIRST,sid)
	await frames(6)
	expect(marker.pointed is Vector3 and marker.pointed.is_equal_approx(point),sid+": the arrow is on it: %s"%marker.pointed)
	points_up(sid,"refused, ")
	driver.look(point+Vector3(0,.25,0));await frames(60)
	var on: Array = open_screws().filter(func(id):return marker.pointed is Vector3 and marker.pointed.is_equal_approx(game.components.slot_point(FIRST,id)))
	if on.is_empty() or not marker.marker.visible:expect(false,sid+": looked past, the arrow is on a hole left: %s"%marker.pointed);return
	var eye: Vector3 = game.camera.global_position
	var shows: Array = [eye,eye+Vector3.DOWN*.7].map(func(from):return game.targeting.can_see.callv(cue._look_at({"point":marker.pointed,"for":{"owner":FIRST,"sid":on[0]}})+[from]))
	var up: bool = is_equal_approx(marker.marker.rotation,Vector2.UP.angle())
	expect(up == (shows == [false,true]),"%s: the arrow points %s at %s, standing and crouched it shows: %s"%[sid,"up" if up else "down",on[0],shows])
	if up:below += 1
	# Crouched, the same.
	driver.tap(KEY_C);await frames(20)
	driver.look(point);await frames(6)
	points_up(sid,"crouched, ")
	driver.tap(KEY_C);await frames(20)

## At the hole aimed at the arrow points up, whatever the prompt covers, and stands clear of that.
func points_up(sid: String, how: String) -> void:
	var cue: Node3D = game.manual_cue_marker
	var prompt: Rect2 = cue._hud_box("target_panel")
	expect(cue.marker.visible and is_equal_approx(cue.marker.rotation,Vector2.UP.angle()) and not prompt.intersects(cue.marker.covers()),sid+": "+how+"the arrow points up, beside the prompt: %s %.2f %s %s"%[cue.marker.visible,cue.marker.rotation,cue.marker.covers(),prompt])

func refusal() -> String:return shown().replace("\n"," | ").get_slice(" | ",1)

## Whether the hole takes its screw from either long side of the bed, or a pace or two along it.
func stood_at(sid: String) -> bool:
	var point: Vector3 = game.components.slot_point(FIRST,sid)
	for x in [0.0,-.5,.5,-.9,.9]:
		for z in [NORTH-.45,SOUTH+.45]:
			await aim("beside the low bed, standing at "+sid,point,Vector3(point.x+x,.025,z))
			if aimed("component","sid",sid) and refusal().is_empty():return true
	return false
