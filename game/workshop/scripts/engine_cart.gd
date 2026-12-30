extends "res://scripts/pit_stand.gd"
## The engine cart (models/rigs/engine-stands): the thrust frame is built on it, upside down. It comes up
## out of the floor beside the service bed (models/rigs/engine-racks) once the first engine's axles and
## its fuel plug are finished, standing on its feet with the brakes on. Two pins come up into the joint
## flange as the crane lays it down, and hold it.
const ENGINE := "booster_engine_1"
const CHAMBER := "booster_chamber_1"
const FIRST := ["booster_axle_1","booster_axle_2","booster_fuel_plug_1"]
const SEAT := "support:engine_cart"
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

func setup(workshop: Node, layout: Node) -> void:
	head = 1.9
	_pit(workshop,"engine_cart",layout.layout().workshop.engine_cart,"engine_cart_pit","engine cart")
	_build()
	for box in data.solids:_solid(plate,box)
	# What the flange lies on: the crane's sweeps pass it over (guided_receiver.gd).
	pads = StaticBody3D.new();pads.name = "Pads";pads.set_meta("player_name","engine cart")
	plate.add_child(pads)
	for box in data.pads:_solid(pads,box)
	hardware = [pads.get_rid()]
	_begin()

func _build() -> void:
	var at := func(node: String) -> Transform3D:return RigKit.at("engine_cart",node)
	var moved := func(node: String, motion: Transform3D) -> Node3D:return RigKit.add(plate,"engine_cart",node,motion)
	moved.call("Chassis",at.call("Chassis"))
	for i in 4:
		moved.call("Caster%d"%i,at.call("Caster%d"%i))
		moved.call("Wheel%d"%i,at.call("Wheel%d"%i))
		moved.call("Brake%d"%i,at.call("Brake%d"%i)*Transform3D(Basis(Vector3.RIGHT,deg_to_rad(BRAKE))))
		moved.call("Foot%d"%i,at.call("Foot%d"%i).translated(Vector3.DOWN*FEET))
	for i in 2:
		draws.append({"node":moved.call("Draw%d"%i,at.call("Draw%d"%i)),"at":at.call("Draw%d"%i)})
		for j in 4:collets.append({"node":moved.call("Collet%d%d"%[i,j],at.call("Collet%d%d"%[i,j])),"at":at.call("Collet%d%d"%[i,j])})
	for piece in plate.find_children("*","MeshInstance3D",true,false):piece.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON

func needed() -> bool:
	if not game.model.assemblies.has(ENGINE):return false
	if game.model.assemblies[ENGINE].location != "support:plate_rack_1" or _built():return true
	return str(game.manual_progress.tracked().get("owner","")) == ENGINE if game.get("manual_progress") != null else false

func _finished(id: String) -> bool:
	var bench: Node = game.equipment.get_equipment("fuel_plug" if id == FIRST[2] else "axle_nut") if game.equipment != null else null
	return game.model.assemblies.has(id) and game.model.milestone(id,"ready") and (bench == null or bench.finished(id))

func _built() -> bool:return FIRST.all(_finished)
func _laid() -> bool:return game.model.assemblies.has(ENGINE) and game.model.assemblies[ENGINE].location == SEAT

func settle() -> void:
	super()
	lay(game,"flange_1","receiver")
	pins = 1.0 if _laid() else 0.0
	_show_pins()

func physics(delta: float) -> void:
	super(delta)
	if game.paused:return
	if ring_left > 0.0:
		ring_left = maxf(0.0,ring_left-delta)
		_show_ring()
	var goal := 1.0 if _laid() else 0.0
	if pins == goal:return
	pins = move_toward(pins,goal,PIN_SPEED*delta/PINS)
	_show_pins()

func fitted(id: String, sid: String) -> void:
	if id != ENGINE or sid != _ring():return
	ring_left = SPRINGING
	_show_ring()

func _ring() -> String:return str(game.runtime.definition(ENGINE).engine.ring)

func _show_ring() -> void:
	for mesh in game.runtime.node(ENGINE).get_children():
		if mesh is MeshInstance3D and mesh.get_meta("slot_id","") == _ring():
			mesh.mesh = game.source[_ring()+"__insertion" if ring_left > 0.0 else _ring()].mesh
			mesh.transform = game.runtime.local_slot_pose(ENGINE,_ring()).translated(Vector3.DOWN*DROPS*ring_left/SPRINGING)

func _show_pins() -> void:
	for draw in draws:draw.node.transform = draw.at.translated(Vector3.UP*PINS*pins)
	for collet in collets:collet.node.transform = collet.at.translated(Vector3.UP*PINS*pins).translated_local(Vector3.RIGHT*SPREAD*pins)

# ------------------------------------------------------------------ where the crane lays the plates
## Why the crane doesn't start a plate's trip yet.
func start_error(_uid: String = "") -> String:
	if not _built():return "Finish the fuel plug" if FIRST.slice(0,2).all(_finished) else "Finish the axles"
	return receiving_error()

func receiving_error(_uid: String = "", _destination: String = "") -> String:
	return "" if way == 1.0 else blocked_reason if not blocked_reason.is_empty() else Refusal.MOVING

## The chamber stands on the pump's two ports: the magnets keep it until the barrel does.
func seat_holds(uid: String = "") -> bool:return support_secured(uid)
func retention_error(uid: String = "") -> String:
	if uid != CHAMBER:return ""
	var screws: String = game.equipment.get_equipment("engine_frame").undone(ENGINE,"screws")
	if not screws.is_empty():return screws
	if not game.model.milestone(ENGINE,"met"):return "Drive the corner screw"
	return "Drive the big screws" if game.model.milestone(ENGINE,"barrelled") else "Finish the barrel"
func support_secured(uid: String = "", model: AssemblyModel = null, _state: Dictionary = {}) -> bool:
	return uid != CHAMBER or (game.model if model == null else model).milestone(ENGINE,"bolted")
