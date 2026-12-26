extends Node3D
## The tracked objective selects controls only on manual updates. Availability
## checks stay live, so undo and equipment motion cannot leave a cue. Like the
## held part's destination glow, a cue shows at any distance and through models;
## operating the control still checks reach and sight. From afar, the manual's
## shared marker (manual_cue_marker.gd) points at the nearest cued control, as it
## does for a held part's destinations. While every destination of a fitting
## objective faces away on a stand's work, the stand's TURN dial is cued too.
const Outline = preload("res://scripts/interaction_outline.gd")
const Marker = preload("res://scripts/manual_cue_marker.gd")
const MAX_CONTROLS = 8
var game: Node
var objective: Dictionary = {}
var machine: Node
var objective_owner = ""
var outlines: Array = []
var visible_controls: Array[Node3D] = []
## The workshop's shared marker, or this cue's own when it runs alone (tests).
var cue_marker: Node3D
var owns_marker := false
## The control the marker points at, if any, and where it is aimed at when it
## is a kit handle (rig_controls.gd).
var marked: Node3D
var marked_point: Variant = null
## The refusal whose named control is lit, and for how much longer (heed()).
const LIT_SECONDS = 4.0
## A prompt's refusal lights its control once read, not as the aim sweeps by.
const READ_SECONDS = .4
var lit_reason := ""
var lit_left := 0.0
var _reading := ""
var _read_for := 0.0
var _read_frame := -1

func setup(workshop: Node) -> void:
	game = workshop
	# Pulsing face tint drawn through geometry, then a steady thin contour that
	# keeps small parts readable where they are in plain view. The contour keeps
	# its depth test: an inverted hull without one fills the whole silhouette.
	# One override renders both passes on each mesh copy.
	var contour = ShaderMaterial.new()
	contour.shader = preload("res://scripts/interaction_outline.gdshader")
	contour.set_shader_parameter("outline_color",Marker.AMBER)
	contour.set_shader_parameter("width_pixels",1.25)
	# The manual's one amber glow, a little stronger: it tints a real control.
	var material := Marker.glow_material()
	material.set_shader_parameter("dim_alpha",.12)
	material.set_shader_parameter("bright_alpha",.55)
	material.set_shader_parameter("rim_alpha",.35)
	material.set_shader_parameter("brightness",1.4)
	material.next_pass = contour
	for i in MAX_CONTROLS:
		var outline = Outline.new()
		outline.outline_material = material
		add_child(outline)
		outlines.append(outline)
	cue_marker = game.get("manual_cue_marker")
	if not is_instance_valid(cue_marker):
		cue_marker = Marker.new();add_child(cue_marker);cue_marker.setup(game);owns_marker = true
	game.manual_progress.updated.connect(refresh)
	refresh()

## Picks the tracked objective and has every machine show or drop its ghost for
## it. A player launch builds the machines frames before this, a test in the same
## call; asking them from here holds in both, and for one registered later.
func refresh() -> void:
	_select()
	for equipment in game.equipment.all():equipment.refresh_ghost()

func _select() -> void:
	clear()
	objective = {}
	machine = null
	var step: Dictionary = game.manual_progress.tracked()
	if step.is_empty():
		# No step to follow: the orientation room cues the manual to pick up.
		var room = game.equipment.get_equipment("orientation")
		if room != null and not room.pickup_objective().is_empty():
			objective = room.pickup_objective()
			machine = room
		return
	if game.manual_progress.status(str(step.owner),int(step.page))=="locked":return
	var evaluation: Dictionary = game.manual_progress.evaluation(str(step.owner),int(step.page))
	var index := int(evaluation.get("current",-1))
	var objectives: Array = step.definition.get("objectives",[])
	if index<0 or index>=objectives.size():return
	objective_owner = str(step.owner)
	objective = objectives[index]
	if objective.get("op","")=="seat" and objective.get("via") is Dictionary:
		objective = objective.via.duplicate()
		objective.op = "operate"
	if objective.get("op","") not in ["operate","connect","detach","fit","seat"]:
		objective = {}
		return
	machine = game.equipment.get_equipment(str(objective.get("machine","")))

## Controls elsewhere that perform the objective machine's cued actions.
func _performing_entries() -> Array:
	var result: Array = []
	if not is_instance_valid(machine):return result
	var id := str(machine.equipment_id)
	var actions: Array = machine.manual_control_actions(objective)
	for equipment in game.equipment.all():
		if equipment == machine or not equipment.performs_for.has(id):continue
		for entry in equipment.controls():
			var performs: Dictionary = entry.get("performs",{})
			var action := str(performs.get("action",""))
			if performs.get("machine","") == id and actions.has(action) and machine.action_error(action).is_empty():result.append(equipment.cue_entry(entry))
	return result

## Whether the parts' cue leads now, and this one waits for the trip to be in hand
## (manual_placement_guidance.gd fetching_first()).
func fetching() -> bool:
	var placement = game.get("manual_placement_guidance")
	return is_instance_valid(placement) and placement.fetching_first()

## The controls the objective asks for now. Refused where it stands, the machine
## cues what its refusal asks for instead.
func asked_entries() -> Array:
	if objective.is_empty() or not is_instance_valid(machine) or fetching():return []
	var asked: Array = machine.manual_control_entries(objective)
	asked.append_array(_performing_entries())
	return asked if not asked.is_empty() else game.equipment.refusal_controls(machine.manual_refusal(objective))

func clear() -> void:
	visible_controls.clear()
	marked = null
	for outline in outlines:outline.clear()
	if owns_marker and is_instance_valid(cue_marker):cue_marker.clear()

## A refusal the player was just shown: a control it names glows like a cued
## one for a few seconds, on any step (playtest 2026-12-24: "retract the core
## prop first (wtf is that?"). A refusal that names none changes nothing.
func heed(reason: String) -> void:
	if game.equipment.refusal_controls(reason).is_empty():return
	lit_reason = reason
	lit_left = LIT_SECONDS

## The aimed prompt's refusal, every frame it shows.
func read(reason: String) -> void:
	var frame := Engine.get_process_frames()
	if reason != _reading or frame > _read_frame+1:_read_for = 0.0
	elif frame != _read_frame:_read_for += get_process_delta_time()
	_reading = reason
	_read_frame = frame
	if _read_for >= READ_SECONDS:heed(reason)

## The controls the last refusal named, until found or the time is up.
func _lit_entries(held: Dictionary) -> Array:
	lit_left = maxf(0.0,lit_left-get_process_delta_time())
	var entries: Array = game.equipment.refusal_controls(lit_reason) if lit_left > 0.0 else []
	if entries.is_empty() or entries.any(func(entry):return _aimed(entry,held)):
		lit_left = 0.0
		return []
	return entries

func update() -> void:
	if game.paused or (objective.is_empty() and lit_left <= 0.0) or game.manual_progress._queued:
		clear()
		return
	var eligible: Array[Node3D] = []
	marked = null
	if owns_marker:cue_marker.clear()
	var nearest := INF
	var found := false
	var held: Dictionary = game.desktop_input.held_control()
	var entries: Array = _lit_entries(held) if lit_left > 0.0 else []
	entries.append_array(asked_entries())
	var rope = game.equipment.get_equipment("rope_access")
	if rope!=null and not objective.is_empty():entries.append_array(rope.access_control_entries(objective,objective_owner,machine))
	# Every destination faces away on a stand's work: its TURN dial is the control
	# to use (decided by the held part's cue, manual_placement_guidance.gd).
	var placement = game.get("manual_placement_guidance")
	if is_instance_valid(placement):entries.append_array(placement.turn_controls())
	for entry in entries:
		var node = entry.get("node") as Node3D
		if not is_instance_valid(node) or not node.is_visible_in_tree():continue
		# The marker points at the nearest cued control, on screen or not; aiming
		# at or holding a cued control means it has been found.
		if _aimed(entry,held):found = true
		var distance: float = game.camera.global_position.distance_to(entry.get("point",node.global_position))
		if distance < nearest:
			nearest = distance;marked = node
			marked_point = entry.get("point") if entry.has("kit") else null
		# Offscreen controls would only take a slot from visible ones.
		if not game.camera.is_position_in_frustum(entry.get("point",node.global_position)):continue
		# The cue rests while E holds this control, so the player knows they found it.
		if not held.is_empty() and held.get("controller")==entry.get("controller") and held.get("action")==entry.get("action"):continue
		# Pickup/obstruction focus wins over the quieter manual cue.
		var focus: Node3D = game.interaction_outline.focused
		if is_instance_valid(focus) and (focus==node or focus.is_ancestor_of(node)):continue
		if not eligible.has(node):eligible.append(node)
		if eligible.size()==MAX_CONTROLS:break
	visible_controls = eligible
	if found:marked = null
	# A ghost target (where to bring the load) wins over the control that moves it.
	var target: Variant = machine.manual_target(objective) if is_instance_valid(machine) and not fetching() else null
	if target is AABB:marked = null;cue_marker.point_at(target)
	elif marked != null:cue_marker.point_at(marker_bounds(marked,marked_point))
	for i in outlines.size():
		if i<eligible.size():outlines[i].focus(eligible[i])
		else:outlines[i].clear()

## What the cone stands over for a cued control: its meshes' box. A kit handle
## is aimed at one point (its knob, its rim, the middle of its bar), so there
## the cone stands over that point, above the top of the part that glows.
static func marker_bounds(node: Node3D, point: Variant = null) -> AABB:
	var box: Variant = Marker.bounds_of(node)
	var bounds: AABB = box if box is AABB else AABB(node.global_position,Vector3.ZERO)
	if point is Vector3:return AABB(point,Vector3(0,maxf(0.0,bounds.end.y-(point as Vector3).y),0))
	return bounds

func _aimed(entry: Dictionary, held: Dictionary) -> bool:
	var target: Dictionary = game.target
	if not held.is_empty() and held.get("controller")==entry.get("controller") and held.get("action")==entry.get("action"):return true
	return target.get("controller")==entry.get("controller") and target.get("action")==entry.get("action")
