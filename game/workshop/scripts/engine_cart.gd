extends "res://scripts/pit_stand.gd"
## The engine cart (models/rigs/engine-stands): the thrust frame is built on it, upside down. It comes up
## out of the floor beside the service bed (models/rigs/engine-racks) once the first engine's axles and
## its fuel plug are finished, standing on its feet with the brakes on. Two pins come up into the joint
## flange as the crane lays it down, and hold it.
const LEAD := "booster_engine_1"
const NEXT := "booster_engine_2"
const PARK := 2.65
var travel := 0.0
var parked: StaticBody3D
var trolley: StaticBody3D
var engine: String:
	get:return NEXT if travel == PARK else LEAD

func _first() -> Array:
	var start := 3 if engine == NEXT else 1
	return ["booster_axle_%d"%start,"booster_axle_%d"%(start+1),"booster_fuel_plug_"+engine.right(1)]

func _closed() -> bool:
	if not game.model.assemblies.has(LEAD) or not game.model.milestone(LEAD,"ready"):return false
	var frame: Node = game.equipment.get_equipment("engine_frame")
	return frame != null and frame.manual_proves({"owner":LEAD,"turned":"studs"})

## Screwed down on its feet, the brakes trodden, the pins 20 mm up into the flange, their tips under its
## upper face, and spread there (WM5).
const FEET := .038
const BRAKE := 16.0
const PINS := .027
const SPREAD := .0002598
## How fast the pins come up, metres a second.
const PIN_SPEED := .06
var pads: StaticBody3D
var draws: Array = []
var collets: Array = []
var pins := 0.0
## The spring ring over the fuel plug goes in squeezed and springs open in its groove: seconds left, height it drops.
const SPRINGING := .27
const DROPS := .05
var ring_left := 0.0
## Other spring rings travel along a slot's own local axis. Multiple pins can be in flight.
var springs := {}
var star: Array = []
var driver_owner := ""
var next_screw := 0.0

func setup(workshop: Node, layout: Node) -> void:
	head = 1.9
	_pit(workshop,"engine_cart",layout.layout().workshop.engine_cart,"engine_cart_pit","engine cart")
	trolley = StaticBody3D.new()
	trolley.set_meta("player_name","engine cart")
	plate.add_child(trolley)
	_build()
	for box in data.solids:_solid(trolley,box)
	# What the flange lies on: the crane's sweeps pass it over (guided_receiver.gd).
	pads = StaticBody3D.new();pads.name = "Pads";pads.set_meta("player_name","engine cart")
	plate.add_child(pads)
	for box in data.pads:_solid(pads,box)
	hardware = [pads.get_rid()]
	pins = 1.0
	_show_pins()
	parked = trolley.duplicate()
	add_child(parked)
	for box in data.pads:_solid(parked,box)
	pins = 0.0
	_show_pins()
	_begin()
	_position_carts()

func _build() -> void:
	var at := func(node: String) -> Transform3D:return RigKit.at("engine_cart",node)
	var moved := func(node: String, motion: Transform3D) -> Node3D:return RigKit.add(trolley,"engine_cart",node,motion)
	moved.call("Chassis",at.call("Chassis"))
	for i in 4:
		moved.call("Caster%d"%i,at.call("Caster%d"%i))
		moved.call("Wheel%d"%i,at.call("Wheel%d"%i))
		moved.call("Brake%d"%i,at.call("Brake%d"%i)*Transform3D(Basis(Vector3.RIGHT,deg_to_rad(BRAKE))))
		moved.call("Foot%d"%i,at.call("Foot%d"%i).translated(Vector3.DOWN*FEET))
	for i in 2:
		draws.append({"node":moved.call("Draw%d"%i,at.call("Draw%d"%i)),"at":at.call("Draw%d"%i)})
		for j in 4:collets.append({"node":moved.call("Collet%d%d"%[i,j],at.call("Collet%d%d"%[i,j])),"at":at.call("Collet%d%d"%[i,j])})
	for piece in trolley.find_children("*","MeshInstance3D",true,false):piece.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON

func needed() -> bool:
	if not game.model.assemblies.has(engine):return false
	if engine == NEXT or game.model.assemblies[engine].location != "support:plate_rack_1" or _built():return true
	return str(game.manual_progress.tracked().get("owner","")) == engine if game.get("manual_progress") != null else false

func _finished(id: String) -> bool:
	var bench: Node = game.equipment.get_equipment("fuel_plug" if id == _first()[2] else "axle_nut") if game.equipment != null else null
	return game.model.assemblies.has(id) and game.model.milestone(id,"ready") and (bench == null or bench.finished(id))

func _built() -> bool:return _first().all(_finished)
func _laid() -> bool:return game.model.assemblies.has(engine) and game.model.assemblies[engine].location == ("support:engine_cart_2" if engine == NEXT else "support:engine_cart")

func capture() -> Dictionary:return {"travel":travel}

func validate(data: Variant, candidate: AssemblyModel = null, world: Dictionary = {}) -> Array[String]:
	var bad: Array[String] = ["Invalid engine cart position."]
	if not data is Dictionary or not data.get("travel") is float:return bad
	var distance: float = data.travel
	if not is_finite(distance) or distance < 0.0 or distance > PARK:return bad
	if candidate != null and candidate.assemblies.has(NEXT):
		if distance < PARK and candidate.assemblies[NEXT].location != "support:plate_rack_3":return bad
		if distance > 0.0:
			if not candidate.milestone(LEAD,"ready") or candidate.assemblies[LEAD].location != "support:engine_cart":return bad
			var frame: Dictionary = world.get("equipment",{}).get("engine_frame",{}).get(LEAD,{})
			if not frame.is_empty() and game.runtime.definition(LEAD).engine.moves.studs.pieces.any(func(sid):return frame.get(sid,0.0) != 1.0):return bad
	return []

func apply(saved: Dictionary) -> void:
	springs.clear()
	star.clear()
	travel = saved.travel
	_restore()

## The finished engine makes way once the next one's first axle is taken, and then goes all the way.
func _called() -> bool:return travel > 0.0 or game.model.assemblies.booster_axle_3.location != "loose"

func settle() -> void:
	travel = PARK if _closed() and _called() else 0.0
	_restore()

func _restore() -> void:
	super.settle()
	lay(game,"flange_1","receiver")
	lay(game,"flange_2","receiver")
	_position_carts()
	pins = 1.0 if _laid() else 0.0
	_show_pins()

## Keep the draw pins engaged. The loaded cart vacates the well before its twin rises.
func _position_carts() -> void:
	parked.visible = travel > 0.0
	parked.collision_layer = PhysicsLayers.WORLD if parked.visible else 0
	parked.position = Vector3.FORWARD*travel
	parked.force_update_transform()
	if parked.visible:
		# Lift the feet and release the wheel brakes for travel. The pins stay up.
		for i in 4:
			for piece in ["Brake%d"%i,"Foot%d"%i]:
				parked.get_node(piece).transform = trolley.get_node(piece).transform if travel == PARK else RigKit.at("engine_cart",piece)
	trolley.visible = travel == 0.0 or travel == PARK
	trolley.collision_layer = PhysicsLayers.WORLD if trolley.visible and way == 1.0 else 0
	pads.collision_layer = trolley.collision_layer
	if travel > 0.0:
		var body: Node3D = game.assembly_node(LEAD)
		body.global_transform = Layout.authored_pose(Layout.layout().crane.tasks.flange_1.receiver_pose).translated(parked.position)
		body.force_update_transform()

func _lane_error() -> String:
	var query := PhysicsShapeQueryParameters3D.new()
	query.shape = BoxShape3D.new()
	query.shape.size = Vector3(1.9,2.85,PARK-travel+1.5)
	query.transform.origin = global_position+Vector3(0,1.45,-(travel+PARK)*.5)
	query.collision_mask = PhysicsLayers.ALL
	var own: Array[RID] = []
	MotionSweep.collect_rids(self,own)
	MotionSweep.collect_rids(game.assembly_node(LEAD),own)
	query.exclude = own
	for hit in get_world_3d().direct_space_state.intersect_shape(query,16):
		if hit.collider == game.player:return Refusal.STEP_BACK
		var obstacle: String = Names.obstacle(game.model,hit.collider)
		return Refusal.IN_THE_WAY if obstacle.is_empty() else Refusal.move(Names.brief(obstacle))
	return ""

func physics(delta: float) -> void:
	if game.paused:return
	# Before the cart's own trip, which returns early: the first axle calls it, and its screws are driven meanwhile.
	_drive(delta)
	if travel < PARK and _closed() and _called():
		blocked_reason = _lane_error()
		if not blocked_reason.is_empty():return
		travel = move_toward(travel,PARK,.65*delta)
		if travel == PARK:
			_move(0.0)
			pins = 0.0
			_show_pins()
		_position_carts()
		return
	var previous := way
	super(delta)
	if way != previous:_position_carts()
	for sid in springs.keys():
		var spring: Dictionary = springs[sid]
		spring.left = maxf(0.0,spring.left-delta)
		_show_spring(spring.owner,sid,spring.left)
		if spring.left == 0.0:springs.erase(sid)
	if ring_left > 0.0:
		ring_left = maxf(0.0,ring_left-delta)
		_show_ring()
	var goal := 1.0 if _laid() else 0.0
	if pins == goal:return
	pins = move_toward(pins,goal,PIN_SPEED*delta/PINS)
	_show_pins()

## A click starts at the chosen hole and takes the remaining screws from the same pocket.
## Only installed identities persist. Another click resumes a short or interrupted sweep.
func _drive(delta: float) -> void:
	if star.is_empty():return
	next_screw -= delta
	if next_screw > 0.0:return
	var kind: String = game.model.slot_definition(driver_owner,star[0]).accepts
	var uid: String = game.model.find_item(kind,"pocket")
	if uid.is_empty() or game.selected_kind != kind:
		star.clear()
		return
	# A hole still short of its washer is no mistake of the player's: it waits for its own click.
	while not star.is_empty() and not _takes(star[0],uid):star.pop_front()
	if star.is_empty():return
	game.model.install(driver_owner,star.pop_front(),uid)
	game.components.sync(driver_owner)
	next_screw = .075

func _takes(sid: String, uid: String) -> bool:
	return game.equipment.placement_error(driver_owner,sid).is_empty() and game.model.placement_error(driver_owner,sid,uid).is_empty()

func fitted(id: String, sid: String) -> void:
	star.clear()
	for holes in game.runtime.definition(id).get("screw_stars",[]):
		var start: int = holes.find(sid)
		if start < 0:continue
		driver_owner = id
		for i in range(1,holes.size()):
			var hole: String = holes[(start+i)%holes.size()]
			if game.model.assemblies[id].slots[hole].is_empty():star.append(hole)
		next_screw = .075
		return
	if game.model.slot_definition(id,sid).has("spring_travel"):
		springs[sid] = {"owner":id,"left":SPRINGING}
		_show_spring(id,sid,SPRINGING)
		return
	if id != engine or sid != _ring():return
	ring_left = SPRINGING
	_show_ring()

func _show_spring(owner: String, sid: String, left: float) -> void:
	var slot: Dictionary = game.model.slot_definition(owner,sid)
	var seat: Transform3D = game.runtime.local_slot_pose(owner,sid)
	var scale_xz := float(slot.get("spring_scale",1.0)) if left > 0.0 else 1.0
	for mesh in game.runtime.node(owner).get_children():
		if mesh is MeshInstance3D and mesh.get_meta("slot_id","") == sid:
			var spread := sid+"__insertion"
			mesh.mesh = game.source[spread if left > 0.0 and game.source.has(spread) else sid].mesh
			mesh.transform = seat.translated_local(AssemblyRuntime.vec(slot.spring_travel)*left/SPRINGING).scaled_local(Vector3(scale_xz,1,scale_xz))
			break

func _ring() -> String:return str(game.runtime.definition(engine).engine.ring)

func _show_ring() -> void:
	for mesh in game.runtime.node(engine).get_children():
		if mesh is MeshInstance3D and mesh.get_meta("slot_id","") == _ring():
			mesh.mesh = game.source[_ring()+"__insertion" if ring_left > 0.0 else _ring()].mesh
			mesh.transform = game.runtime.local_slot_pose(engine,_ring()).translated(Vector3.DOWN*DROPS*ring_left/SPRINGING)

func _show_pins() -> void:
	for draw in draws:draw.node.transform = draw.at.translated(Vector3.UP*PINS*pins)
	for collet in collets:collet.node.transform = collet.at.translated(Vector3.UP*PINS*pins).translated_local(Vector3.RIGHT*SPREAD*pins)

# ------------------------------------------------------------------ where the crane lays the plates
## Why the crane doesn't start a plate's trip yet.
func start_error(_uid: String = "") -> String:
	if _uid == NEXT and engine != NEXT:
		# The cart rolls away only once the first engine's covers are screwed on.
		if travel == 0.0 and not _closed():return "Finish the first engine"
		return blocked_reason if not blocked_reason.is_empty() else Refusal.MOVING
	if not _built():return "Finish the fuel plug" if _first().slice(0,2).all(_finished) else "Finish the axles"
	return receiving_error()

func receiving_error(_uid: String = "", _destination: String = "") -> String:
	return "" if way == 1.0 else blocked_reason if not blocked_reason.is_empty() else Refusal.MOVING

## The chamber stands on the pump's two ports: the magnets keep it until the barrel does.
func seat_holds(uid: String = "") -> bool:return support_secured(uid)
func retention_error(uid: String = "") -> String:
	if uid != "booster_chamber_"+engine.right(1):return ""
	var screws: String = game.equipment.get_equipment("engine_frame").undone(engine,"screws")
	if not screws.is_empty():return screws
	if not game.model.milestone(engine,"met"):return "Drive the corner screw"
	return "Drive the big screws" if game.model.milestone(engine,"barrelled") else "Finish the barrel"
func support_secured(uid: String = "", model: AssemblyModel = null, _state: Dictionary = {}) -> bool:
	return not uid.begins_with("booster_chamber_") or (game.model if model == null else model).milestone("booster_engine_"+uid.right(1),"bolted")
