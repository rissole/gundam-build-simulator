extends "res://tests/kit/harness.gd"
## The power core's bench work by real input (the coil winder's suites): aim, E,
## clicks and drags from real floor at a workbench's front (z1 + 0.7), and in
## front of wherever a build or part is found. Each suite starts from the core_coils stage's staged
## save; supplied progress is only ever setup, never what a suite checks.
const World = preload("res://scripts/workshop_world.gd")
const Stands = preload("res://scripts/work_stands.gd")
const Rack = preload("res://scripts/waiting_rack.gd")
const Layout = preload("res://scripts/hangar_layout.gd")
const LETTERS = {"prep":"A","prep2":"B","prep3":"C","prep4":"D"}
## Where along the bench the player stands, from the stand's own middle.
const ALONG = [0.0,-.45,.45]
var game: Node
var driver: PlayerDriver
var winder: Node
var work: Node
var started := 0

func begin() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("core_coils"))

func adopt(workshop: Node) -> void:
	game = workshop
	driver = PlayerDriver.new(game)
	winder = game.equipment.get_equipment("coil_winder")
	work = game.equipment.get_equipment("work_stands")

func finish(name: String) -> void:
	var failed := checks.filter(func(check):return not check.passed).size()
	print(name," ","PASS " if failed == 0 else "FAIL ",checks.size()," checks, %.1f s"%((Time.get_ticks_msec()-started)/1000.0))
	game.free()
	quit(1 if failed else 0)

## The prompt and the toast as the player reads them.
func shown() -> String:return game.hud.target_label.text if game.hud.target_panel.visible else ""
func toast() -> String:return game.hud.toast_label.text if game.hud.toast_time > 0 else ""

func target() -> Dictionary:return game.automation.refresh_target()

func click() -> void:
	driver.click()
	driver.click(MOUSE_BUTTON_LEFT,false,false)

func bench_of(station: String) -> Dictionary:
	for bench in World.benches():
		if bench.stations.any(func(spec):return spec.id == station):return bench
	return {}

## A standing place on the floor at the front of `station`'s bench.
func front(station: String, along := 0.0) -> Vector3:
	var bench: Dictionary = bench_of(station)
	var x: float = bench.stations.filter(func(spec):return spec.id == station)[0].x
	return Vector3(x+along,.025,float(bench.z1)+.7)

func aim(label: String, point: Vector3, feet: Vector3) -> void:
	await driver.stage_aim(label,point,feet)
	await frames(2)
	# Feet settle on the floor after the pose; a player's aim follows.
	driver.look(point)
	await frames(2)
	await bring_carried()
	game.hud.refresh()

func filled(build: String, sid: String) -> bool:
	return not str(game.model.assemblies[build].slots[sid]).is_empty()

func at(build: String) -> String:return game.model.assemblies[build].location

func middle(build: String) -> Vector3:
	var body: Node3D = game.bodies[build]
	return body.global_transform*SolidHandling.bounds(body).get_center()

## A carried part comes along, as on a walk: posing the player would leave it
## snagged behind the shelves it was taken from.
func bring_carried() -> void:
	var carried: WorkshopPart = game.components.held_body
	if not is_instance_valid(carried) or carried.global_position.distance_to(carried.carry_target) < .05:return
	carried.global_position = carried.carry_target
	await frames(6)

## A carried build catches up with the player, as on a walk.
func caught_up(body: WorkshopPart) -> void:
	for tick in 90:
		await frames(1)
		if body.global_position.distance_to(body.carry_target) < .02:return

## Stands in front of wherever `build` is until it is aimed at.
func aim_build(build: String) -> bool:
	var point := middle(build)
	for reach in [1.3,.9]:
		for side in [Vector3.FORWARD,Vector3.BACK,Vector3.LEFT,Vector3.RIGHT]:
			await aim("in front of "+build,point,Vector3(point.x+side.x*reach,.025,point.z+side.z*reach))
			if target().get("build","") == build and game.automation.access_error().is_empty():return true
	return false

## A standing place on the floor in front of the waiting rack, opposite `build`'s place.
func rack_front(build: String) -> Vector3:
	var rack: Dictionary = Layout.layout().workshop.core_rack
	return Vector3(float(rack.position[0])+float(rack.size[0])/2+1.0,.025,float(Rack.places()[build].position[2]))

## E on `build` where it stands on the rack, from the floor in front of it.
func take_from_rack(build: String) -> void:
	await aim("in front of the rack, at "+build,middle(build),rack_front(build))
	expect(game.player.is_on_floor() and target().get("build","") == build and game.automation.access_error().is_empty(),build+": aimed at on the rack from the floor: "+str(target().get("type",""))+" "+str(target().get("build",""))+" "+shown())
	driver.tap(KEY_E)
	await frames(3)
	expect(at(build) == "held",build+": E takes it off the rack "+toast())
	await caught_up(game.bodies[build])

## Looks into `build`'s own place on the rack, from the floor in front, at the
## middle of what stands there or would.
func aim_place(build: String) -> void:
	var box: AABB = winder._look(build,winder.offered() == build).get_aabb()
	await aim("in front of the rack, at the place of "+build,Rack.stand(build,box)*box.get_center(),rack_front(build))
	expect(game.player.is_on_floor(),build+": the player stands on the floor in front of the rack")

## The prompt's key and action, as the player reads them: "E Swap", "Click Place".
func key_line() -> String:
	if not game.hud.target_panel.visible or not game.hud.target_key.visible:return ""
	return game.hud.target_key.get_child(0).text+" "+game.hud.target_action_label.text

## The rack's offers among the winder's controls right now.
func rack_offers() -> Array:
	return winder.controls().map(func(entry):return str(entry.action)).filter(func(action):return action.begins_with("swap:") or action.begins_with("put:"))

## Carried with no finished one to swap for: its place offers only to take it back.
func expect_no_swap(build: String, why: String) -> void:
	await frames(2)
	await aim_place(build)
	expect(winder.offered().is_empty() and rack_offers() == ["put:"+build],why+": "+str(rack_offers())+" "+shown())

## Parts of `build` still to fit, by kind.
func needs(build: String) -> Dictionary:
	var slots: Dictionary = game.model.definitions.assemblies[game.model.assemblies[build].definition].slots
	var result := {}
	for sid in slots:
		if not filled(build,sid):result[slots[sid].accepts] = result.get(slots[sid].accepts,0)+1
	return result

## Free pieces of `kinds`: on the shelves, in pockets, on the floor and on the trolley.
func in_stock(kinds: Array) -> Dictionary:
	var result := {}
	for kind in kinds:result[kind] = ["bin","pocket","loose","trolley"].reduce(func(total,location):return total+game.model.count_at(kind,location),0)
	return result

## The meshes a build draws in its own slots.
func drawn(build: String) -> Array:
	return game.bodies[build].get_children().filter(func(child):return child is MeshInstance3D and child.has_meta("slot_id") and child.visible)

## The carried bare `build`: a finished one stands in its place, and E on it
## fills the carried one from the shelves, and from the floor what they are short of.
func swap(build: String, label: String) -> void:
	await frames(3)
	var needed := needs(build)
	var before := in_stock(needed.keys())
	await aim_place(build)
	var piece: MeshInstance3D = winder.rack_piece
	var box: AABB = piece.global_transform*piece.mesh.get_aabb()
	expect(winder.offered() == build and piece.visible and piece.material_override == null and absf(box.position.y-float(Rack.places()[build].position[1])) < .002,build+": a finished one stands solid on the floor of its empty place")
	expect(rack_offers() == ["swap:"+build] and target().get("action","") == "swap:"+build,build+": only the Swap is offered: "+str(rack_offers()))
	expect(shown() == label and key_line() == "E Swap",build+": the prompt names it with E Swap: "+shown().replace("\n"," | ")+" / "+key_line())
	driver.tap(KEY_E)
	await frames(4)
	expect(at(build) == "held" and winder.finished(build) and game.hands.occupant() == build,build+" is in the hands, finished: "+at(build)+" "+toast())
	var after := in_stock(needed.keys())
	var wrong: Array = needed.keys().filter(func(kind):return before[kind]-after[kind] != needed[kind])
	expect(wrong.is_empty() and needs(build).is_empty(),build+": exactly its parts were taken "+str(wrong))
	expect(game.loose.keys().all(func(uid):return game.model.items[uid].location == "loose"),build+": no piece is left lying as well as fitted")
	expect(winder.offered().is_empty() and rack_offers().all(func(action):return action == "put:"+build),build+": the Swap is gone "+str(rack_offers()))

## The carried finished `build`: its ghost stands in its place and a click sets it there.
func set_on_rack(build: String) -> void:
	await caught_up(game.bodies[build])
	await aim_place(build)
	var piece: MeshInstance3D = winder.rack_piece
	var ghost: Material = piece.material_override
	expect(piece.visible and ghost != null and ghost.albedo_color.is_equal_approx(game.SNAP_READY_COLOR) and piece.global_transform.is_equal_approx(Rack.pose(game,build)),build+": its place shows its green ghost")
	expect(rack_offers() == ["put:"+build] and target().get("action","") == "put:"+build,build+": only the place is offered: "+str(rack_offers())+" "+str(target().get("action","")))
	expect(shown() == game.build_label(build) and key_line() == "Click Place",build+": the prompt names it with a click: "+shown().replace("\n"," | ")+" / "+key_line())
	click()
	await frames(4)
	expect(Rack.holds(game,build) and game.held_build().is_empty(),build+": a click sets it in its place: "+at(build)+" "+toast())
	expect(not piece.visible and rack_offers().is_empty(),build+": the ghost is gone")

## A finished one set on the rack, lifted off again by E and put back.
func on_and_off_the_rack(build: String) -> void:
	await set_on_rack(build)
	await frames(3)
	await take_from_rack(build)
	await set_on_rack(build)

## A dropped part back on its shelf (setup: nothing in play does that).
func tidy(uid: String) -> void:
	game.model.set_item_location(uid,"bin")
	var body: Node3D = game.loose.get(uid)
	game.loose.erase(uid)
	if body != null:body.queue_free()
	game.model.changed.emit()
	await frames(2)

## Takes `kind` off its shelf and drops it with Q. Returns the item.
func leave_on_floor(kind: String) -> String:
	if not await fetch(kind):return ""
	var uid: String = game.model.held_item()
	driver.tap(KEY_Q)
	await frames(30)
	expect(game.model.items[uid].location == "loose" and game.loose.has(uid),"Q leaves the "+kind+" lying on the floor")
	return uid

func take_home(build: String) -> void:
	expect(await aim_build(build),build+": aimed at where it stands: "+str(target().get("type",""))+" "+str(target().get("build","")))
	driver.tap(KEY_E)
	await frames(3)
	expect(at(build) == "held",build+": E takes the bare one into the hands "+toast())
	await caught_up(game.bodies[build])

## Aims at the place that glows for the carried `build` off the rack, from the floor beside
## it, until a click would set it down there. Returns the place.
func aim_set_down(build: String) -> Transform3D:
	var place: Transform3D = game.components.set_down_pose(build)
	var middle_of: Vector3 = place*SolidHandling.bounds(game.bodies[build]).get_center()
	for away in [Vector3(-1.3,0,0),Vector3(1.3,0,0),Vector3(0,0,1.3),Vector3(0,0,-1.3)]:
		await aim("on the floor in front of the place",middle_of,Vector3(middle_of.x+away.x,.025,middle_of.z+away.z))
		if target().get("action","") == "put:"+build and key_line() == "Click Place":break
	expect(game.player.is_on_floor() and target().get("action","") == "put:"+build and key_line() == "Click Place","aimed at, its place takes it: "+str(target().get("action",target().get("type","")))+" "+shown().replace("\n"," | ")+" / "+key_line())
	return place

## The carried build hung on `station` by a click from the bench's front.
func hang(build: String, station: String) -> void:
	await aim("at the front of the bench, at stand "+LETTERS.get(station,station),game.stations[station].global_position,front(station))
	await caught_up(game.bodies[build])
	click()
	await frames(3)
	expect(at(build) == "station:"+station,build+": a click hangs it on "+station+": "+at(build)+" "+toast())

## E on the hung build from the bench's front, aimed where the build itself is
## the target: a lock knob aimed at takes the aim from it.
func lift(build: String) -> void:
	var station: String = at(build).trim_prefix("station:")
	var size: Vector3 = (game.bodies[build].global_transform*SolidHandling.bounds(game.bodies[build])).size
	for offset in [Vector3.ZERO,Vector3(.4,0,0),Vector3(-.4,0,0),Vector3(0,.4,0),Vector3(0,-.4,0)]:
		await aim("at the front of the bench, at "+build,middle(build)+size*offset,front(station))
		if target().get("type","") == "assembly" and target().get("build","") == build:break
	driver.tap(KEY_E)
	await frames(3)

## The part of `kind` in hand or in the selected pocket: from the pocket it is
## already in, else by E at its place on the core shelves.
func fetch(kind: String) -> bool:
	if game.model.definitions.parts[kind].carry_class == "pocket" and driver.select_kind(kind):
		await frames(2)
		return true
	var bin: Node3D = game.bins.get(kind)
	if bin == null:
		expect(false,kind+" has a shelf place")
		return false
	# Z sets a carried part down in front of its shelf, which is then empty.
	if game.model.count_at(kind,"bin") == 0:
		for uid in game.loose:
			if game.loose[uid].kind == kind:return await fetch_lying(uid)
	var point: Vector3 = game.storage.aim_point(bin)
	# The drawers are close set: stand then crouch, straight on then to a side,
	# until the prompt names this one.
	var seen: Array = []
	for crouch in [false,true]:
		for place in [[1.2,0.0],[.8,0.0],[1.6,0.0],[1.0,.4],[1.0,-.4]]:
			await stand_up()
			var feet: Vector3 = point+bin.global_basis.z*place[0]+bin.global_basis.x*place[1]
			feet.y = .025
			await aim("in front of the "+kind+" shelf",point,feet)
			if crouch:
				driver.tap(KEY_C)
				await frames(20)
				driver.look(point)
				await frames(2)
				game.hud.refresh()
			seen.append(shown())
			if names(kind):break
		if names(kind):break
	if not names(kind):print("never aimed at ",kind," in ",bin.global_position,": ",seen)
	driver.tap(KEY_E)
	await frames(3)
	await stand_up()
	var got: bool = game.model.pocket_for(kind) >= 0 or (not game.model.held_item().is_empty() and game.model.items[game.model.held_item()].kind == kind)
	expect(got,"E at the shelf takes "+kind+": "+shown()+" "+toast())
	return got

## The loose part `uid` taken by E from the floor beside it, where it glows.
func fetch_lying(uid: String) -> bool:
	var body: Node3D = game.loose[uid]
	await frames(30)
	expect(game.manual_placement_guidance.pickup_sources().any(func(row):return row.get("loose","") == uid),uid+": lying on the floor it glows "+str(game.manual_placement_guidance.pickup_sources()).left(200))
	var point := func():return (body.global_transform*SolidHandling.bounds(body)).get_center()
	for away in [Vector3(0,0,1.2),Vector3(0,0,-1.2),Vector3(1.2,0,0),Vector3(-1.2,0,0),Vector3(.9,0,.9),Vector3(-.9,0,.9)]:
		await aim("on the floor beside "+uid,point.call(),Vector3(point.call().x+away.x,.025,point.call().z+away.z))
		if target().get("uid","") == uid and not shown().is_empty():break
	expect(target().get("uid","") == uid,uid+": aimed at where it lies "+str(point.call())+" "+str(target()).left(200))
	driver.tap(KEY_E)
	await frames(3)
	var got: bool = game.model.held_item() == uid
	expect(got,"E takes "+uid+" off the floor: "+shown()+" "+toast())
	return got

## Whether the prompt is `kind`'s shelf or drawer.
func names(kind: String) -> bool:return shown().to_lower().get_slice("\n",0).get_slice(" ",0) == str(game.model.definitions.parts[kind].get("family",kind)).to_lower()

func stand_up() -> void:
	if not game.crouched:return
	driver.tap(KEY_C)
	await frames(20)

## Drags a stand's TURN dial or TILT wheel to `goal` radians, from the front.
func turn_to(station: String, axis: String, goal: float) -> void:
	var delta: float = wrapf(goal-float(work.stands[station][axis]),-PI,PI)
	if absf(delta) < .02:return
	var node: Node3D = work.stands[station].dial if axis == "turn" else work.stands[station].wheel
	await aim("at the front of the bench, at the stand "+axis,node.global_position,front(station))
	expect(target().get("action","") == axis+":"+station,"the "+axis+" control of "+station+" is aimed at: "+str(target().get("action","")))
	var motion: float = delta/Stands.SENSITIVITY
	await driver.drag(Vector2(motion,0) if axis == "turn" else Vector2(0,motion),6)

## The TURN angle that brings `point` round to the player's side, at this TILT.
func facing(station: String, point: Vector3) -> float:
	var offset: Vector3 = point-game.stations[station].global_position
	var about: float = work.turn_axis(station).y
	if absf(about) < .3 or Vector2(offset.x,offset.z).length() < .03:return work.stands[station].turn
	return wrapf(float(work.stands[station].turn)-atan2(offset.x,offset.z)*signf(about),-PI,PI)

## Poses `station` and looks from the bench's front until `seen` says the point
## `of` is under the crosshair and usable. Tries the pose as it is first, then
## TILT and TURN; returns what it saw when nothing worked, else "".
func find_view(station: String, of: Callable, seen: Callable, label: String) -> String:
	var tried: Array = []
	for tilt in [null,PI,0.0,PI/2,-PI/2]:
		if tilt != null:await turn_to(station,"tilt",tilt)
		var turned: Array = [null] if tilt == null else ([facing(station,of.call()),facing(station,of.call())+PI/2,facing(station,of.call())-PI/2] if not winder.holds(station) else [null])
		for turn in turned:
			if turn != null:
				if winder.holds(station):continue
				await turn_to(station,"turn",wrapf(turn,-PI,PI))
			for along in ALONG:
				await aim(label,of.call(),front(station,along))
				if seen.call():return ""
				var found := target()
				tried.append("%s %s %s"%[found.get("type",""),found.get("sid",found.get("action","")),game.automation.access_error()])
	return "; ".join(tried.slice(-6))

## A connection's prompt and click with the part in hand, without fitting it.
func refused(build: String, sid: String, reason: String) -> void:
	var station: String = at(build).trim_prefix("station:")
	var error := await find_view(station,func():return game.components.slot_point(build,sid),
		func():return target().get("type","") == "component" and target().get("sid","") == sid and shown().contains(reason),
		"at the front of the bench, at the refused "+sid)
	expect(error.is_empty(),sid+": the prompt says \""+reason+"\" ("+shown()+" / "+error+")")
	click()
	await frames(2)
	expect(toast() == reason and not filled(build,sid),sid+": a click is refused with the same words ("+toast()+")")

## One connection fitted by hand: the part fetched, the stand posed, the ghost
## green, a click.
func fit(build: String, sid: String) -> void:
	var kind: String = game.model.slot_definition(build,sid).accepts
	var held: String = game.model.held_item()
	if held.is_empty() or game.model.items[held].kind != kind:
		if not await fetch(kind):return
	var station: String = at(build).trim_prefix("station:")
	var error := await find_view(station,func():return game.components.slot_point(build,sid),func():
		var found := target()
		return found.get("type","") == "component" and found.get("owner","") == build and found.get("sid","") == sid and game.automation.access_error().is_empty(),
		"at the front of the bench, at "+build+" "+sid)
	expect(error.is_empty(),build+" "+sid+": in sight and in reach from the bench's front ("+error+")")
	if not error.is_empty():return
	await frames(1)
	expect(game.ghost.visible and game.ghost_material.albedo_color.is_equal_approx(game.SNAP_READY_COLOR),build+" "+sid+": its ghost is green")
	click()
	await frames(3)
	expect(filled(build,sid),build+" "+sid+": a click fits the "+kind+" "+toast())

## Aims at `station`'s TURN dial from the bench's front, stepping along the bench
## if a connection on the build is in the way.
func at_dial(station: String) -> void:
	var dial: Node3D = work.stands[station].dial
	for along in ALONG:
		await aim("at the front of the bench, at the stand's TURN",dial.global_position,front(station,along))
		if str(target().get("action","")).ends_with(":"+station):return

## Holds E on the dial until `layer` has `turns` turns, then lets go unless
## `keep`. Returns the physics ticks it took.
func wind(build: String, layer: String, turns: float, keep := false) -> int:
	driver.key(KEY_E)
	var ticks := 0
	while winder.turns_of(build,layer) < turns and ticks < 1600:
		await frames(1)
		ticks += 1
	if not keep:driver.key(KEY_E,false)
	await frames(1)
	return ticks

## Turns of `layer` drawn one by one; 0 once the layer is its own mesh again.
func turns_drawn(build: String, layer: String) -> int:
	var holder: Node = game.bodies[build].get_node_or_null("Turns_"+layer)
	return 0 if holder == null else holder.get_children().filter(func(turn):return turn.visible).size()

func layer_mesh(build: String, layer: String) -> MeshInstance3D:
	return winder._slot_mesh(build,winder.coils[build][layer])

## The page's slots of `build`, in page order.
func page_slots(build: String, page: int) -> Array:
	return game.runtime.definition(build).manual[page].slots

func page_done(build: String, page: int) -> bool:
	return game.manual_progress.status(build,page) == "done"

## Setup only: `build` hung on `station` with the parts of its first `pages`
## pages supplied.
func supply(build: String, station: String, pages: int) -> void:
	var permitted: Array = []
	for page in pages:permitted.append_array(page_slots(build,page))
	var error: String = game.automation.suspend_at_station(build,station)
	expect(error.is_empty(),"setup: "+build+" on "+station+" "+error)
	Staging.fill(game,build,permitted)
	game.refresh_assembly_collision(build)
	await frames(4)

## A coil's strip clipped on by hand on stand A, front end up, from two supplied
## pages: where winding its inner layer starts.
func clip_strip(build: String) -> void:
	await supply(build,"prep",2)
	await turn_to("prep","tilt",PI)
	await fit(build,page_slots(build,2)[0])
	await frames(3)
	expect(winder.reel_stand(build) == "prep2" and turns_drawn(build,"inner") == 0,"setup: the strip is clipped on, the reel on stand B, no turn yet")

func knobs(build: String) -> Array:return winder.locked[build]

## Whether the rod and knob of `lock` are drawn exactly as modelled (shut).
func as_modelled(build: String, lock: Dictionary) -> bool:
	return [lock.rod,lock.knob].all(func(sid):return winder._slot_mesh(build,sid).transform.is_equal_approx(game.runtime.local_slot_pose(build,sid)))

## Poses the stand until the knob's drag is under the crosshair.
func aim_knob(build: String, lock: Dictionary) -> void:
	var station: String = at(build).trim_prefix("station:")
	var action: String = "lock:%s/%s"%[build,lock.name]
	var error := await find_view(station,func():
		var knob: MeshInstance3D = winder._slot_mesh(build,lock.knob)
		return knob.global_transform*knob.mesh.get_aabb().get_center(),
		func():return target().get("action","") == action and game.automation.access_error().is_empty(),
		"at the front of the bench, at "+action)
	expect(error.is_empty(),action+": the knob is in sight and in reach from the bench's front ("+error+")")
	await frames(2)

func open_pose(build: String, lock: Dictionary) -> void:
	var rod: MeshInstance3D = winder._slot_mesh(build,lock.rod)
	var knob: MeshInstance3D = winder._slot_mesh(build,lock.knob)
	var seat: Transform3D = game.runtime.local_slot_pose(build,lock.knob)
	var drawn: float = knob.transform.origin.distance_to(seat.origin)
	var turned: float = (knob.transform.basis*seat.basis.inverse()).get_rotation_quaternion().get_angle()
	expect(absf(turned-PI/2) < .01 and drawn > .001 and drawn < .006,"%s %s open: a quarter turn back and drawn in (%.0f deg, %.1f mm)"%[build,lock.name,rad_to_deg(turned),drawn*1000])
	expect(not rod.transform.is_equal_approx(game.runtime.local_slot_pose(build,lock.rod)),"and its rod with it")
