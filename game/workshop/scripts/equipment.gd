class_name WorkshopEquipment
extends Node3D
## Base for workshop equipment. Defaults describe equipment that offers no
## controls, blocks nothing, holds nothing and saves nothing.
## Constants cannot be redeclared in GDScript subclasses; override save_version().
const SAVE_VERSION = 1
const Refusal = preload("res://scripts/refusal.gd")
var game: Node
var equipment_id: String = ""
var motion_obstruction: Dictionary = {}
## What holds this machine still, "" for nothing. It outlives the ask that found it, so the
## control it sends the player to is kept with it (refusal.gd).
var blocked_reason: String = "":
	set(words):
		blocked_reason = words
		blocked_way = Refusal.way(words)
var blocked_way: Dictionary = {}
## Whether a click operates controls; E always does.
var click_operates: bool = true
## Other machines whose actions some of this equipment's controls also perform,
## such as a platform switch that opens a gantry. Each such control entry carries
## "performs": {"machine": id, "action": that machine's action}, and the manual
## cues it whenever it cues that machine's own control for the action.
var performs_for: Array[String] = []

## blocked_reason as an answer.
func hold_reason() -> String:return Refusal.again(blocked_reason,blocked_way)

func save_version() -> int:return SAVE_VERSION
func controls() -> Array[Dictionary]:return []
func action_error(_action: String) -> String:return "Unknown equipment control."
func request(action: String) -> String:return action_error(action)
func status_text() -> String:return ""
## Manual objectives: command names this machine understands, their player label,
## its live comparable state and the state a completed objective leaves.
func manual_commands() -> Array:return []
func command_label(_action: String, _task: String = "") -> String:return ""
func manual_subject(_objective: Dictionary) -> String:return ""
func manual_hint(_objective: Dictionary) -> String:return ""
func manual_state() -> Dictionary:return {}
func manual_effect(_objective: Dictionary) -> Dictionary:return {}
func manual_count(_objective: Dictionary) -> Vector2i:return Vector2i(-1,-1)
func manual_proves(_condition: Dictionary) -> bool:return false
## The manual_state() keys a control action leaves, with their values, so slot
## state gates can hold the control (EquipmentRegistry.state_hold_error). By
## default an action named like a manual command leaves that command's effect;
## toggles override this. A null value means "may change". A machine that a
## slot gate reads declares every control action's effect or neutrality
## (EquipmentRegistry.gate_coverage_errors).
func action_effect(action: String) -> Dictionary:
	return manual_effect({"command":action}) if manual_commands().has(action) else {}
## Whether a control action changes nothing in manual_state() (stop, height).
func neutral_action(_action: String) -> bool:return false
## Physical controls for one typed manual objective. Machines map grouped or
## abstract commands to their existing local actions; English labels are never IDs.
func manual_control_actions(objective: Dictionary) -> Array:
	return [str(objective.get("command",""))]

## What may be done here instead of this objective of `owner`'s page (a finished copy swapped in): it
## glows too, and the arrow stays with what the page asks for.
func manual_offers(_objective: Dictionary, _owner: String) -> Array[Dictionary]:return []

## The kinds a click would place now: the picked pocket's and what is in the hands.
func kinds_in_hand() -> Array:return [game.selected_kind,str(game.model.items.get(game.model.held_item(),{}).get("kind",""))]

## What the player sets on this machine by hand for an objective no control of it
## performs: {"build","station"} (a build and the machine's own station that takes
## it), or {}. The guidance then cues the build where it lies, its place on the
## machine once it is in hand, and, while the place refuses it, the control that
## readies the machine (manual_placement_guidance.gd machine_load()).
## A fixed resting place uses the same pickup, ghost, clearance and save path as a stand.
func resting_place(id: String, build: String, pose: Transform3D, volume: Vector3, check: Callable) -> void:
	var station := Node3D.new()
	add_child(station)
	station.global_transform = pose*game.station_hold(build).affine_inverse()
	station.set_meta("accepts_builds",[build])
	station.set_meta("same_as",game.runtime.definition(build).only_station)
	station.set_meta("station_error",check)
	station.set_meta("work_volume",volume)
	game.stations[id] = station

func manual_load(_objective: Dictionary) -> Dictionary:return {}

## Whether the player goes up with this objective: its control is up a stair or on
## what moves. What goes on from there is then fetched first: the guidance lights
## its shelves, and the control once the trip's parts are in hand
## (manual_placement_guidance.gd batch_slots()).
func manual_climbs(_objective: Dictionary) -> bool:return false

## Whether `objective` is done by hand on the work itself, a part in the pocket or
## not (a pipe's nut), so a trip up to it carries what goes on after it too.
func manual_by_hand(_objective: Dictionary) -> bool:return false

## Why nothing here can serve the objective yet ("" when something can): the
## place of its manual_load refuses, or every control for it does. The control
## that reason asks for is cued instead (way_controls()).
func manual_refusal(objective: Dictionary) -> String:return Refusal.answer(_manual_refusal.bind(objective))
func _manual_refusal(objective: Dictionary) -> String:
	var taken := manual_load(objective)
	if not taken.is_empty():return game.station_error(str(taken.station),str(taken.build))
	var actions := manual_control_actions(objective)
	var refusal := "";var sent := {}
	for entry in controls():
		if not actions.has(str(entry.get("manual_command",entry.action))):continue
		var error := Refusal.asked(action_error.bind(str(entry.action)))
		if error.is_empty():return ""
		if refusal.is_empty():refusal = error;sent = Refusal.way(error)
	return Refusal.again(refusal,sent)

## World bounds of a ghost target this machine shows for the objective (where
## to bring its load), or null. The manual's marker points there while the
## player has hold of the cued control, or once none is left to take hold of.
func manual_target(_objective: Dictionary) -> Variant:return null

## Shows this machine's ghost target for the tracked objective, or none when it
## is another machine's. The guidance (manual_control_guidance.gd) calls it on
## every machine each time it picks the objective, so no machine has to be built
## after it to follow it.
func refresh_ghost() -> void:pass

## A machine whose ghost stands far from its control (a rig driven from a
## lever or console) shows the ghost only once the player has found a cued
## control: until then manual_target returns null and the marker points at the
## control (playtest 2026-12-23: the leg cart's ghost at the bay hid its lever).
func manual_target_after_control(objective: Dictionary, ghost_bounds: Variant) -> Variant:
	var cued: Array = manual_control_entries(objective)
	if cued.is_empty():return ghost_bounds
	var held: Dictionary = game.desktop_input.held_control() if game != null and game.get("desktop_input") != null else {}
	var aimed: Variant = game.get("target") if game != null else null
	for entry in cued:
		for picked in [held,aimed if aimed is Dictionary else {}]:
			if picked.get("controller") == self and str(picked.get("action","")) == str(entry.action):return ghost_bounds
	return null

func manual_control_entries(objective: Dictionary) -> Array[Dictionary]:
	var actions := manual_control_actions(objective)
	var result: Array[Dictionary] = []
	for entry in controls():
		if not actions.has(str(entry.get("manual_command",entry.action))):continue
		if action_error(str(entry.action)).is_empty():result.append(entry)
	return result

## A refusal whose words send the player to this machine's control `way`, or to
## several: the manual's glow lights them while the refusal is fresh (refusal.gd).
func ask(way: Variant, words: String) -> String:return Refusal.to(equipment_id,way,words)

## The controls here that a refusal's `way` names: by default those with these actions, and for
## "state:roll" those that change it (action_effect()).
func way_controls(way: Array) -> Array[Dictionary]:
	return controls().filter(func(entry):return way.has(entry.get("manual_command",entry.action)) or way.has(entry.action) or \
		way.any(func(named):return str(named).begins_with("state:") and action_effect(entry.action).has(str(named).trim_prefix("state:"))))

## The cue for a control here that performs another machine's cued action.
func cue_entry(entry: Dictionary) -> Dictionary:return entry

func physics(_delta: float) -> void:pass
func placement_error(_owner: String, _slot: String) -> String:return ""
## The build that keeps `build` from its next work here on `station`, to be moved first, or "".
func in_the_way(_build: String, _station: String) -> String:return ""
## A slot gate's `reason` that names one of this machine's controls, or what that
## control waits for itself while it can't move, or "" when only a part is missing.
## `_machines` are all the gate reads.
func gate_refusal(reason: String, _machines: Array = []) -> String:return reason
func access_error(_owner: String) -> String:return ""
func hand_payload() -> String:return ""
func drop() -> Dictionary:return {"handled":false,"error":""}
func busy_reason(_subject: String) -> String:return ""
## Why a crane may not let go of `owner` yet, before its `milestone` work is complete.
func detach_error(_owner: String, _milestone: String = "") -> String:return ""
## The builds this equipment is there for. Once they are all on the robot it asks for nothing more.
func brings() -> Array:return game.model.support_definitions.get(equipment_id,{}).get("assembly_ids",[])
func all_fitted() -> bool:
	var builds := brings()
	return not builds.is_empty() and builds.all(func(id):return not str(game.model.assemblies.get(id,{}).get("parent","")).is_empty())
## Name of a load occupying this gantry front’s swing, or empty when clear.
func gantry_occupant(_front: String) -> String:return ""
func travel_error(_carrier_id: String, _from: float, _to: float) -> String:return ""
func carrier_moved(_carrier_id: String) -> void:pass
## A stage supplied this slot's part (supplied_progress.gd): whatever the player
## does with a machine to finish fitting it is done too.
func supplied(_owner: String, _slot: String) -> void:pass
func capture() -> Dictionary:return {}
## Whether a save takes this machine halted where it is instead of at its last
## stop: for machines whose motion the model and other machines follow mid-move.
func saves_in_motion() -> bool:return false
func validate(_data: Variant, _candidate: AssemblyModel = null, _world: Dictionary = {}) -> Array[String]:return []
func apply(_data: Dictionary) -> void:pass

## Whether the player standing on `body` rides this equipment. By default every
## body under this node moves with it.
func carries(body: CollisionObject3D) -> bool:return is_ancestor_of(body)

## The player while standing on, or hopping just above, a body this moves.
## The registry carries a rider and their hand load with that body.
func rider() -> CharacterBody3D:
	var floor = EquipmentRegistry.rider_floor(game)
	return game.get("player") if floor != null and carries(floor) else null

## The component or build in the player's hands.
func carried_body() -> CollisionObject3D:return EquipmentRegistry.carried_body(game)

## Walking surfaces which can support loose cargo. Bounds are in the body frame.
func cargo_decks() -> Array[Dictionary]:return []

## The rider, their hand load and resting cargo: moving parts of this equipment's envelope,
## not obstacles to it.
func passengers() -> Array[CollisionObject3D]:
	var result: Array[CollisionObject3D] = []
	if rider() != null:
		result.append(game.player)
		var carried = carried_body()
		if carried != null:result.append(carried)
	var registry = game.get("equipment") if game != null else null
	if registry != null:result.append_array(registry.loose_passengers(self))
	return result

## `excluded` plus every passenger body.
func without_passengers(excluded: Array[RID]) -> Array[RID]:
	var result = excluded.duplicate()
	for body in passengers():MotionSweep.collect_rids(body,result)
	return result

## The registry finds the controller of any targeted entry through "controller".
## Project a linear stroke from the grip itself so the cue and drag follow
## the moving part, including off-centre grips and turned bench assemblies.
func stroke_direction(point: Vector3, travel: Vector3) -> Vector2:
	var camera: Camera3D = game.camera
	var delta := camera.unproject_position(point+travel)-camera.unproject_position(point)
	return Vector2.DOWN if delta.is_zero_approx() else delta.normalized()

func linear_stroke(amount: float, motion: Vector2, direction: Vector2, pixels := 85.0, limit := 1.0) -> float:
	return clampf(amount+motion.dot(direction)/pixels,0,limit)

func control_entry(node: Node3D, action: String, label: String, radius: float, extra: Dictionary = {}) -> Dictionary:
	var entry = {"type":"equipment","controller":self,"node":node,"action":action,"label":label,"radius":radius,"control_id":action}
	entry.merge(extra,true)
	return entry


## A short strip of the pull ring's chevrons in the camera plane. The tangent
## follows the required mouse movement even when the work is turned over.
var hand_arrows: Node3D
var arrow_source: MeshInstance3D

func clear_arrows() -> void:
	if hand_arrows!=null:hand_arrows.hide()

func show_arrows(point: Vector3, direction: Vector2, circular: bool, ready: bool) -> void:
	if hand_arrows==null:
		hand_arrows = preload("res://scripts/rig_target.gd").new(game.runtime)
		add_child(hand_arrows)
		hand_arrows.material.set_shader_parameter("dim_alpha",.95)
		hand_arrows.material.render_priority = 11
		arrow_source = arrowhead()
		add_child(arrow_source)
	var view: Basis = game.camera.global_basis
	var parts := []
	for i in 3:
		var radial := Vector2.UP.rotated((i-1)*.62)
		var tangent := radial.rotated(PI/2) if circular else direction.normalized()
		var offset := radial*.057 if circular else tangent*(.048+.027*i)
		var x := view*Vector3(tangent.x,-tangent.y,0)
		var frame := Basis(x,view.z,x.cross(view.z)).scaled(Vector3.ONE*.36)
		parts.append({"node":arrow_source,"pose":Transform3D(frame,point+view*Vector3(offset.x,-offset.y,.025))})
	hand_arrows.show_parts(parts,"hand")
	preload("res://scripts/rig_target.gd").show_ready(hand_arrows.material,ready)
	hand_arrows.material.set_shader_parameter("bright_alpha",1.0)

## A flat arrowhead pointing along +X, seen from both sides. On no layer: only its copies in the ghost are drawn.
static func arrowhead() -> MeshInstance3D:
	var made := MeshInstance3D.new()
	var sheet := SurfaceTool.new()
	sheet.begin(Mesh.PRIMITIVE_TRIANGLES)
	for up in [1.0,-1.0]:
		sheet.set_normal(Vector3.UP*up)
		for half in [1.0,-1.0]:
			var back := Vector3(-.04,0,.045*half)
			var quad := [back,Vector3.ZERO,Vector3(.03,0,0),back+Vector3(.03,0,0)]
			for i in ([0,1,2,0,2,3] if up*half > 0.0 else [0,2,1,0,3,2]):sheet.add_vertex(quad[i])
	made.name = "TurnArrowhead"
	made.mesh = sheet.commit()
	preload("res://scripts/render_masks.gd").set_layers(made,0)
	return made
