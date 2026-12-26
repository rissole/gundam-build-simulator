extends WorkshopEquipment
## The power core built by hand on the heavy module rig's core supports. Its narrow
## keel rail is set on the saddles by hand and can be taken off again while it lies
## there alone; with a second piece on, the rig holds the shell.
## Until the core is finished by hand a prepared one needs the same rig: once the
## crane has it more than half way there, the shell stands on the prepared core's
## own stand, and it is back on the rig when the prepared core goes back.
const Layout = preload("res://scripts/hangar_layout.gd")
const CoreParts = preload("res://scripts/core_parts.gd")
const BUILD := "power_core"
const PREPARED := "core"
const ROOT := "PC-201__001"
const RIG := "core_saddles"
const STAND := "core_shell_stand"
const LOAD := "load"
const MANUAL_COMMANDS := [LOAD]
const INSERT_FIRST := "Press INSERT to fit the core supports first."
const LOWER_FIRST := "Lower the heavy module rig first."
const CORE_FIRST := "Crane the power core into the chest first."
const OFF_FIRST := "Undo the core shell and take the narrow keel rail off the heavy module rig first."
const RAIL_FIRST := "Take the narrow keel rail off the heavy module rig first."
var supports: Node3D
## Place -> where the shell's first rail lies there.
var places: Dictionary = {}

func setup(workshop: Node3D, heavy_rig: Node3D) -> void:
	game = workshop;equipment_id = RIG;supports = heavy_rig
	var trip: Dictionary = Layout.layout().crane.tasks.core_store
	places = {RIG:Layout.authored_pose(trip.receiver_pose)*CoreParts.seat(ROOT),STAND:Layout.authored_pose(trip.source_pose)*CoreParts.seat(ROOT)}
	var station := Node3D.new();station.name = "CoreSaddles";add_child(station)
	station.global_transform = places[RIG]
	station.set_meta("accepts_builds",[BUILD])
	station.set_meta("station_error",station_error)
	station.set_meta("work_volume",Vector3.ONE*3.0);station.set_meta("work_radius",1.5)
	game.stations[RIG] = station
	game.model.changed.connect(_model_changed)
	_connect_crane.call_deferred()

## The shell makes room as the crane moves, before it comes down on either place.
func _connect_crane() -> void:
	var crane = game.equipment.get_equipment("service_crane") if game.equipment != null else null
	if crane != null:crane.changed.connect(func():if not game.paused:_sync())

func _location(id: String = BUILD) -> String:return str(game.model.assemblies[id].location)
func lies_loose() -> bool:return _location() == "station:"+RIG
func on_rig() -> bool:return _location() in ["station:"+RIG,"support:"+RIG]

func station_error(_build: String = "") -> String:
	if supports.template != PREPARED:return INSERT_FIRST
	if supports.moving or supports.height != 0:return LOWER_FIRST
	return "" if _location(PREPARED) == "support:core_store" or game.model.assemblies[PREPARED].parent == "chest" else CORE_FIRST

## The rig holds more than a bare rail; undone down to that, the rail is loose again.
func _model_changed() -> void:
	var bare: bool = game.model.assemblies[BUILD].history.is_empty()
	if lies_loose() and not bare:game.model.station_to_support(BUILD,RIG,RIG)
	elif bare and _location() == "support:"+RIG:game.model.support_to_station(BUILD,RIG,RIG)
	else:_sync()

func physics(_delta: float) -> void:
	if not game.paused:_sync()

## Where the prepared core leaves room for the shell, or "" while it says nothing.
func _room() -> String:
	var at := _location(PREPARED)
	if at == "support:core_store":return RIG
	# Older saves can have the core already delivered when the second rail
	# goes on. Give any supported shell the same stand, even on reload.
	if at == "support:bulky_fixture" or game.model.assemblies[PREPARED].parent == "chest":return STAND
	var crane = game.equipment.get_equipment("service_crane") if game.equipment != null else null
	if crane == null or at != "support:"+crane.support or crane.task != "core_store":return ""
	var core: Vector3 = game.runtime.node(PREPARED).global_position
	return STAND if core.distance_squared_to(places[RIG].origin) < core.distance_squared_to(places[STAND].origin) else RIG

func _sync() -> void:
	var here := _location().trim_prefix("support:")
	if not _location().begins_with("support:") or not places.has(here):return
	var room := _room()
	if not room.is_empty() and room != here:
		game.model.transfer_supported_assembly(BUILD,here,room);return
	var body: Node3D = game.runtime.node(BUILD)
	if is_instance_valid(body) and not (body.freeze and body.global_transform.is_equal_approx(places[here])):_place(body,places[here])

func _place(body: Node3D, pose: Transform3D) -> void:
	if body.get_parent() != game.stations[RIG]:body.reparent(game.stations[RIG])
	body.held = false
	body.freeze_mode = RigidBody3D.FREEZE_MODE_STATIC;body.freeze = true
	body.global_transform = pose
	body.force_update_transform()
	PhysicsServer3D.body_set_state(body.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM,pose)

## Finished, the shell has no open connection to aim at, and the manual has gone on to
## the coils: aimed at itself, Z still takes its last piece off.
func controls() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	if not _location().begins_with("support:") or not game.model.milestone(BUILD,"ready") or game.model.hands_occupied():return result
	var body: Node3D = game.bodies[BUILD]
	if game.camera.global_position.distance_to(body.global_position) > game.SNAP_DISCOVERY_RANGE+2.0:return result
	var hit: Dictionary = game.targeting.pickup_surfaces.aim_hit(body,game.camera,game.SNAP_DISCOVERY_RANGE)
	if hit.is_empty():return result
	result.append(control_entry(body,"undo_shell",game.build_label(BUILD),.05,{"point":hit.point,"allowed":[body],"allow_body_hit":true,"undoes":BUILD,"held_key":"Z","verb":"Undo"}))
	return result

func action_error(action: String) -> String:return "" if action == "undo_shell" else super(action)

func manual_commands() -> Array:return MANUAL_COMMANDS
func manual_subject(_objective: Dictionary) -> String:return "Heavy module rig"
func command_label(_action: String, _task: String = "") -> String:return "Set the narrow keel rail on the saddles"
func manual_state() -> Dictionary:return {"loaded":_location().trim_prefix("station:").trim_prefix("support:") in places}
func manual_effect(objective: Dictionary) -> Dictionary:return {"loaded":true} if objective.get("command","") == LOAD else {}
func manual_control_actions(_objective: Dictionary) -> Array:return []
func manual_load(objective: Dictionary) -> Dictionary:return {"build":BUILD,"station":RIG} if objective.get("command","") == LOAD else {}
## What readies the saddles: INSERT, while other supports are on the rig.
func refusal_controls(reason: String) -> Array[Dictionary]:
	var found: Array[Dictionary] = []
	if reason == INSERT_FIRST:found.assign(supports.controls().filter(func(entry):return entry.get("cycle_templates",false)))
	return found
