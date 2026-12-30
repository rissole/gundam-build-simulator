extends WorkshopEquipment
## The power core built by hand on the heavy module rig's core supports. Its narrow
## keel rail is set on the saddles by hand and can be taken off again while it lies
## there alone; with a second piece on, the rig holds the shell.
const Layout = preload("res://scripts/hangar_layout.gd")
const CoreParts = preload("res://scripts/core_parts.gd")
const BUILD := "power_core"
const INSERT := "core"
const ROOT := "PC-201__001"
const RIG := "core_saddles"
const LOAD := "load"
const MANUAL_COMMANDS := [LOAD]
const INSERT_FIRST := "Press INSERT"
const LOWER_FIRST := "Lower the heavy module rig"
const CORE_FIRST := "Power core first"
const RAIL_FIRST := "Move the keel rail"
var supports: Node3D
## Place -> where the shell's first rail lies there.
var places: Dictionary = {}

func setup(workshop: Node3D, heavy_rig: Node3D) -> void:
	game = workshop;equipment_id = RIG;supports = heavy_rig
	places = {RIG:Layout.authored_pose(Layout.layout().crane.tasks.core.source_pose)}
	var station := Node3D.new();station.name = "CoreSaddles";add_child(station)
	station.global_transform = places[RIG]
	station.set_meta("accepts_builds",[BUILD])
	station.set_meta("station_error",station_error)
	station.set_meta("work_volume",Vector3.ONE*3.0);station.set_meta("work_radius",1.5)
	game.stations[RIG] = station
	game.model.changed.connect(_model_changed)
func _location(id: String = BUILD) -> String:return str(game.model.assemblies[id].location)
func lies_loose() -> bool:return _location() == "station:"+RIG
func on_rig() -> bool:return _location() in ["station:"+RIG,"support:"+RIG]

func station_error(_build: String = "") -> String:
	if supports.template != INSERT:return ask("insert",INSERT_FIRST)
	if supports.moving or supports.height != 0:return LOWER_FIRST
	return ""

func clearance_error() -> String:
	if lies_loose():return RAIL_FIRST
	return CORE_FIRST if game.model.milestone(BUILD,"ready") else "Finish the core shell"

## The rig holds the shell once the second rail is on.
func _model_changed() -> void:
	var bare: bool = game.model.assemblies[BUILD].history.is_empty()
	if lies_loose() and not bare:game.model.station_to_support(BUILD,RIG,RIG)
	elif bare and _location() == "support:"+RIG:game.model.support_to_station(BUILD,RIG,RIG)
	else:_sync()

func physics(_delta: float) -> void:
	if not game.paused:_sync()

func _sync() -> void:
	if _location()!="support:"+RIG:return
	var here := RIG
	var body: Node3D = game.runtime.node(BUILD)
	if is_instance_valid(body) and not (body.freeze and body.global_transform.is_equal_approx(places[here])):_place(body,places[here])

func _place(body: Node3D, pose: Transform3D) -> void:
	if body.get_parent() != game.stations[RIG]:body.reparent(game.stations[RIG])
	body.held = false
	body.freeze_mode = RigidBody3D.FREEZE_MODE_STATIC;body.freeze = true
	body.global_transform = pose
	body.force_update_transform()
	PhysicsServer3D.body_set_state(body.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM,pose)

func manual_commands() -> Array:return MANUAL_COMMANDS
func manual_subject(_objective: Dictionary) -> String:return "Heavy module rig"
func command_label(_action: String, _task: String = "") -> String:return "Set the narrow keel rail on the saddles"
func manual_state() -> Dictionary:return {"loaded":_location().trim_prefix("station:").trim_prefix("support:") in places}
func manual_effect(objective: Dictionary) -> Dictionary:return {"loaded":true} if objective.get("command","") == LOAD else {}
func manual_control_actions(_objective: Dictionary) -> Array:return []
func manual_load(objective: Dictionary) -> Dictionary:return {"build":BUILD,"station":RIG} if objective.get("command","") == LOAD else {}
## What readies the saddles: INSERT, while other supports are on the rig.
func way_controls(_way: Array) -> Array[Dictionary]:
	return supports.controls().filter(func(entry):return entry.get("cycle_templates",false))
