extends "res://scripts/pit_stand.gd"
## The engines' service bed with the axle block as its end piece (models/rigs/engine-stands), one machine
## on a plate in the floor. It comes up once both chambers are finished, or as soon as an axle is wanted.
## A turned chamber stands on its four shoes. The rider slides them in under it with the bar on the
## crane's platform while it still hangs on the magnets; then their soles rise and take it. On its way
## to the pump the same bar pulls them out again, once the magnets have it.
const RigShape = preload("res://scripts/rig_kit_shape.gd")
const RigTarget = preload("res://scripts/rig_target.gd")
const WayArrows = preload("res://scripts/way_arrows.gd")
const Marker = preload("res://scripts/manual_cue_marker.gd")
const CHAMBERS := ["booster_chamber_1","booster_chamber_2"]
const AXLES := ["booster_axle_1","booster_axle_2","booster_axle_3","booster_axle_4"]
const SEAT := "support:service_bed"
const TRIPS := ["service_1","joined_1","service_2","joined_2"]
const BAR := "shoes"
const OUT := "shoes_out"
const LABELS := {"shoes":"Push the shoes in","shoes_out":"Pull the shoes out"}
const GUIDES := ["A0","A1","B0","B1"]
## The bar on the platform's inboard rail, and how far it goes over it.
const BAR_AT := Vector3(-.50,1.17,.22)
const RAIL := Vector3(-.72,1.15,.22)
const PUSH := .174
## Half a shoe's way in is its slide's, half its ram's on it; then its sole rises, clear of the flare's screw heads until then.
const REACH := .087
const LIFT := .014
const PRESS := .5
## So near its end the bar goes home by itself.
const HOME := .985
var kit: RigControls
var ride: Node3D
var shoes: Array = []
var lamps: Array = []
## How far in the shoes are, and how hard their soles press.
var pushed := 0.0
var pressed := 0.0
var ghost: RigTarget
var arrows: WayArrows

func setup(workshop: Node, crane: Node) -> void:
	_pit(workshop,"engine_bed",Layout.layout().workshop.engine_bed,"bed_pit","axle block")
	var own := ["Contact","Slide","Ram","Sole"]
	var drawn: Array = RigKit.parts("service_bed").filter(func(node):return not own.any(func(part):return node.begins_with(part)))
	# Folded in the frame of the first: the spine's is the bed's own.
	drawn.erase("Spine");drawn.push_front("Spine")
	for model in [["service_bed",drawn,Vector3.ZERO],["axle_block",["AxleBlock"],AssemblyRuntime.vec(data.block)]]:
		RigKit.add(plate,model[0],model[1],Transform3D(Basis.IDENTITY,model[2])).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	for box in data.solids:_solid(plate,box)
	# What the axles stand on: the crane's sweeps pass it over (guided_receiver.gd).
	var block := StaticBody3D.new();block.name = "Block";block.set_meta("player_name","axle block")
	plate.add_child(block)
	for box in data.rests:_solid(block,box)
	hardware = [block.get_rid()]
	for index in AXLES.size():
		if game.model.assemblies.has(AXLES[index]):_place(AXLES[index],AssemblyRuntime.vec(data.shoulders[index]))
	_build_shoes()
	if crane != null and crane.ride != null and game.model.assemblies.has(CHAMBERS[0]):_build_bar(crane)
	_begin()

## The shoulder of the block an axle stands on.
func _place(build: String, at: Vector3) -> void:
	var place := Node3D.new()
	var station: String = game.runtime.definition(build).only_station
	place.name = station.to_pascal_case()
	place.set_meta("player_name","axle block")
	add_child(place)
	place.global_position = at
	place.set_meta("accepts_builds",[build])
	place.set_meta("work_volume",Vector3.ONE*3.0);place.set_meta("work_radius",1.5)
	place.set_meta("station_error",func(_build: String) -> String:return "" if way == 1.0 else Refusal.MOVING)
	game.stations[station] = place

# ------------------------------------------------------------------ the shoes
func _build_shoes() -> void:
	for id in GUIDES:
		var shoe := {"at":{}}
		var under: Node3D = plate;var from := Transform3D.IDENTITY
		for part in ["Slide","Ram","Sole"]:
			var at: Transform3D = RigKit.at("service_bed",part+id)
			under = RigKit.add(under,"service_bed",part+id,from.affine_inverse()*at)
			under.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
			shoe[part] = under;shoe.at[part] = under.transform;from = at
		shoes.append(shoe)
		lamps.append(RigKit.lens(plate,"service_bed","Contact"+id,RigKit.at("service_bed","Contact"+id)))

func _build_bar(crane: Node) -> void:
	ride = crane.ride
	kit = RigControls.new();add_child(kit);kit.setup(game,self)
	kit.add({"id":BAR,"type":"grab","form":"tbar","label":"Shoes","mount":ride.platform,"at":BAR_AT,"path":[Vector3.ZERO,Vector3.LEFT*PUSH],"weight":"medium",
		"radius":.13,"stand_on_mount":true,"stand_offset":Vector3(.60,0,-.10),"allowed":[ride.body],"allow_body_hit":true})
	var rail := RigShape.new()
	rail.box(Transform3D(Basis.IDENTITY,RAIL-BAR_AT),Vector3(.05,.12,.10),"slate")
	rail.commit(kit.parts[BAR].root,"Rail")
	ghost = RigTarget.new(game.runtime);game.add_child(ghost)
	arrows = WayArrows.new();add_child(arrows);arrows.setup(game.runtime)
	crane.changed.connect(_show_bar)
	_show_bar()

func _show_bar() -> void:kit.parts[BAR].root.visible = ride.visible and ride.crane.task in TRIPS

func _pose_shoes() -> void:
	for shoe in shoes:
		for part in ["Slide","Ram"]:shoe[part].transform = shoe.at[part].translated_local(Vector3.LEFT*REACH*pushed)
		shoe.Sole.transform = shoe.at.Sole.translated_local(Vector3.DOWN*LIFT*(1.0-pressed))
	for lamp in lamps:lamp.material_override = game.material(RigControls.GREEN if pressed == 1.0 else RigControls.LAMP_OFF,0,pressed == 1.0)

func _occupant() -> String:
	for id in CHAMBERS:
		if game.model.assemblies.has(id) and game.model.assemblies[id].location == SEAT:return id
	return ""

func _laid() -> bool:return not _occupant().is_empty()
## It stands on them, or still hangs over them on the magnets.
func _hung() -> bool:return ride != null and _laid() and _crane().uid == _occupant() and _crane().attached_count() > 0 and not _crane().raised and _crane().motion.is_empty()
## Hanging there, and the head's fingers have closed on it: only then may the shoes go.
func _gripped() -> bool:return _hung() and game.equipment.get_equipment("engine_head").grip == 1.0

## The crane fetches the chamber, so the shoes come out.
func _leaves() -> bool:return ride != null and ride.crane.task in [TRIPS[1],TRIPS[3]]

func settle() -> void:
	super()
	for task in [TRIPS[0],TRIPS[2]]:lay(game,task,"receiver")
	if not _laid() or not _hung():pushed = float(_laid())
	pressed = floorf(pushed)
	_pose_shoes()

## The shoes in under a chamber that has just been supplied, or out for its way to the pump.
func supply(under := true) -> void:
	pushed = float(under and _laid());pressed = pushed
	_pose_shoes()

func physics(delta: float) -> void:
	super(delta)
	if game.paused:return
	_show_way()
	if not _laid() and pushed > 0.0 and way == 1.0:pushed = 0.0;pressed = 0.0;_pose_shoes()
	var goal := 1.0 if _laid() and pushed == 1.0 and not _pulled() else 0.0
	if pressed == goal:return
	pressed = move_toward(pressed,goal,delta/PRESS)
	_pose_shoes()

func _pulled() -> bool:return kit != null and kit.held_id() == BAR and float(kit.grab.get("want",1.0)) < .9

## The bar's way over the rail, while no hand is on it, and where it ends.
func _show_way() -> void:
	if kit == null:return
	var end := 0.0 if _leaves() else 1.0
	if pushed == end or not kit_error(BAR,1 if end == 1.0 else -1).is_empty():
		arrows.clear();ghost.clear()
		return
	var at: Node3D = kit.parts[BAR].root
	var from := 1.0-end
	if kit.held_id() == BAR:arrows.clear()
	else:arrows.along([.2,.55,.9,1.25].map(func(share):return at.global_transform*(Vector3.LEFT*PUSH*lerpf(from,end,share)+Vector3.UP*.07)),game.camera.global_position,.6)
	ghost.show_node(kit.parts[BAR].grip,BAR,at.global_transform.translated_local(Vector3.LEFT*PUSH*end))
	RigTarget.show_ready(ghost.material,false)

func kit_value(_id: String) -> float:return pushed
## Half way it goes on the way this trip needs.
func kit_verb(_id: String) -> String:return "Push" if pushed == 0.0 or pushed < 1.0 and not _leaves() else "Pull"
func kit_lamp(_id: String) -> int:return int(pressed)
func kit_at_end(_id: String, direction: int) -> bool:return pushed == 1.0 if direction > 0 else pushed == 0.0

func kit_goal(_id: String, value: float) -> void:
	# The soles let go before the shoes come out.
	if value < pushed and pressed > 0.0:return
	pushed = 1.0 if value >= HOME else value
	_pose_shoes()

func kit_error(_id: String, direction: int) -> String:
	if game.paused:return Refusal.PAUSED
	if direction != 0 and kit_at_end(BAR,direction):return ""
	if not _laid():return Refusal.to("service_crane","ride:operate",Refusal.LOWER_CRANE)
	if not _hung():return Refusal.to("service_crane","ride:magnets","Engage the magnets")
	if not _gripped():return game.equipment.get_equipment("engine_head")._wait()
	return Refusal.HANDS_FULL if game.model.hands_occupied() else ""

func controls() -> Array[Dictionary]:
	return kit.controls() if kit != null and kit.parts[BAR].root.visible else ([] as Array[Dictionary])

func action_error(action: String) -> String:
	return kit_error(BAR,0) if action == "kit:"+BAR and kit != null else super(action)

## Why the magnets keep the chamber: on the bed they do until all of it stands on the shoes, coming or going.
func release_error(uid: String = "") -> String:return shoes_error() if uid in CHAMBERS and _laid() else ""
func shoes_error() -> String:return "" if pressed == 1.0 else Refusal.MOVING if pushed == 1.0 else ask("kit:"+BAR,"Push the shoes in")

# ------------------------------------------------------------------ where the crane brings the chamber
func start_error(uid: String = "") -> String:
	if uid in CHAMBERS and not game.model.milestone("booster_engine_"+uid.right(1),"loomed"):return "Finish the wiring loom"
	return receiving_error(uid)
func receiving_error(_uid: String = "", _destination: String = "") -> String:
	return "" if way == 1.0 else blocked_reason if not blocked_reason.is_empty() else Refusal.MOVING
func support_secured(uid: String = "", _model: AssemblyModel = null, _state: Dictionary = {}) -> bool:return uid not in CHAMBERS or pressed == 1.0
func seat_holds(uid: String = "") -> bool:return support_secured(uid)

## Nothing is hung in it before the hook is off it.
func placement_error(owner: String, sid: String) -> String:
	if owner not in CHAMBERS or not sid in game.runtime.definition(owner).milestones.hung or sid in game.runtime.definition(owner).milestones.ready:return ""
	if game.model.assemblies[owner].location != SEAT:return Refusal.use("crane")
	if _hung():return Refusal.crane(Refusal.MAGNETS_OFF)
	return Refusal.crane(Refusal.RAISE_CRANE) if ride != null and _crane().uid == _occupant() and _crane().station == "receiver" and not _crane().raised else ""

# ------------------------------------------------------------------ the manual
func manual_commands() -> Array:return LABELS.keys()
func command_label(action: String, _task: String = "") -> String:return LABELS.get(action,"")
func manual_effect(_objective: Dictionary) -> Dictionary:return {"unproven":true}
func manual_proves(condition: Dictionary) -> bool:
	var chamber := "booster_chamber_"+str(condition.get("owner","")).right(1)
	if chamber not in CHAMBERS or not game.model.assemblies.has(chamber):return false
	if not game.model.assemblies[chamber].parent.is_empty():return true
	if ride == null or ride.crane.uid != chamber:return condition.get("turned") == BAR and game.model.assemblies[chamber].location == SEAT and pressed == 1.0
	match condition.get("turned",""):
		BAR:return _leaves() or _laid() and pressed == 1.0
		OUT:return _leaves() and pushed == 0.0 and pressed == 0.0
	return false
func manual_control_entries(objective: Dictionary) -> Array[Dictionary]:
	if ride == null:return []
	if _hung():return controls() if _gripped() and not game.model.hands_occupied() else ([] as Array[Dictionary])
	return ride.manual_control_entries("ride_engage" if objective.command == OUT else "ride_land") if not ride.out_of_reach() else _crane().console_entries()
func manual_target(_objective: Dictionary) -> Variant:return Marker.bounds_of(ghost) if ghost != null and ghost.visible else null

# ------------------------------------------------------------------ the save
func capture() -> Dictionary:return {"pushed":pushed}
func validate(data: Variant, candidate: AssemblyModel = null, world: Dictionary = {}) -> Array[String]:
	if not (data is Dictionary and data.size() == 1 and data.get("pushed") is float and data.pushed >= 0.0 and data.pushed <= 1.0):return ["Invalid service bed state."]
	# Off its shoes it only ever hangs on the crane.
	var laid: String = candidate.support_occupant("service_bed") if candidate != null else ""
	return ["Chamber on neither shoes nor crane."] if not laid.is_empty() and data.pushed < 1.0 and world.has("equipment") and not _crane_has_it(world.equipment.service_crane,laid) else []
func _crane_has_it(crane: Dictionary, chamber: String) -> bool:return crane.task in TRIPS and crane.task.right(1) == chamber.right(1) and crane.endpoints.values().all(func(end):return end.state == "attached")
func apply(saved: Dictionary) -> void:
	pushed = float(saved.pushed)
	super(saved)

# ------------------------------------------------------------------ where the crane takes the axles
func source_error(_uid: String = "") -> String:return "" if way == 1.0 else Refusal.MOVING
## Nothing is gripped or lifted before the crane's head is down round it, and no chamber on the magnets
## goes up before its shoes are out.
func lift_error(uid: String = "") -> String:
	var error: String = game.equipment.get_equipment("engine_head").frame_error()
	return error if not error.is_empty() or uid not in CHAMBERS or pushed == 0.0 or _crane().attached_count() == 0 else ask("kit:"+BAR,LABELS[OUT])

## Wanted from the end of the chambers on, and by whoever begins with an axle.
func needed() -> bool:
	if AXLES.any(func(id):return game.model.assemblies.has(id) and game.model.assemblies[id].location != "loose"):return true
	if CHAMBERS.all(func(id):return game.model.assemblies.has(id) and game.model.milestone(id,"ready")):return true
	return str(game.manual_progress.tracked().get("owner","")) in AXLES if game.get("manual_progress") != null else false
