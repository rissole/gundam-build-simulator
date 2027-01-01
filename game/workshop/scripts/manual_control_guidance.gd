extends Node3D
## The tracked objective selects controls only on manual updates. Availability
## checks stay live, so undo and equipment motion cannot leave a cue. Like the
## held part's destination glow, a cue shows at any distance and through models;
## a guide_grip instead points to the work until the grip is accessible.
## The manual's shared marker
## (manual_cue_marker.gd) points at the nearest cued control until it is in hand,
## then at the machine's ghost, where it has one: the player finds what to take
## hold of first (playtest 2026-12-29: the arrow stood over the core prop's ghost
## while its hand chain hung 2.5 m aside).
const Outline = preload("res://scripts/interaction_outline.gd")
const Marker = preload("res://scripts/manual_cue_marker.gd")
const FloorWay = preload("res://scripts/floor_way.gd")
const Controller = preload("res://scripts/player_controller.gd")
const MAX_CONTROLS = 8
## Metres of a kit handle a hand covers.
const HAND = 0.1
var game: Node
var objective: Dictionary = {}
var machine: Node
var objective_owner = ""
var outlines: Array = []
var grip_glow: ShaderMaterial
var visible_controls: Array[Node3D] = []
## The workshop's shared marker, or this cue's own when it runs alone (tests).
var cue_marker: Node3D
var owns_marker := false
## The control the marker points at, if any, and that choice (Marker.pick()).
var marked: Node3D
## Whether the marker is at a control offered in place of the step's fetching: its parts' cue leaves it there.
var leading := false
var _marked: Dictionary = {}
## The refusal whose named control is lit, and for how much longer (heed()).
const LIT_SECONDS = 4.0
## A prompt's refusal lights its control once read, not as the aim sweeps by.
const READ_SECONDS = .4
var lit_reason := ""
var lit_left := 0.0
var _reading := ""
var _read_for := 0.0
var _read_frame := -1
## How they come to a control on the work: "" they see it, "under" they do crouched, "round" from elsewhere on the floor,
## "down" from the floor only, for a rider of the crane. It changes once another has held for a moment (_come_to()).
const SETTLE_SECONDS := .4
## No further off than this are they led round.
const AROUND := 3.5
var floor_way: RefCounted
var _comes := ""
var _comes_next := ["",0.0]
## The floor a rider of the crane is sent down to: the control's key and point, and the spot, or null for none.
var _down := {}
## The equipment whose controls glow now, or would in view.
var _cued: Array = []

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
	# The drag arrows sit over this surface. Keep the amber edge, with
	# just a light wash beneath them on larger grips.
	grip_glow = material.duplicate()
	grip_glow.set_shader_parameter("dim_alpha",.04)
	grip_glow.set_shader_parameter("bright_alpha",.18)
	grip_glow.set_shader_parameter("rim_alpha",.12)
	for i in MAX_CONTROLS:
		var outline = Outline.new()
		outline.outline_material = material
		add_child(outline)
		outlines.append(outline)
	cue_marker = game.get("manual_cue_marker")
	if not is_instance_valid(cue_marker):
		cue_marker = Marker.new();add_child(cue_marker);cue_marker.setup(game);owns_marker = true
	floor_way = FloorWay.new(game)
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
## cues what its refusal asks for instead. For a part to fit, what brings on the one on the hoist's hook.
func asked_entries() -> Array:
	if objective.is_empty() or fetching():return []
	if not is_instance_valid(machine):
		var hoist = game.equipment.get_equipment("floor_hoist") if objective.get("op","")=="fit" else null
		if objective.get("op") == "fit":
			var lift = game.equipment.get_equipment("chest_lift")
			if lift != null and objective_owner == lift.BASE:
				var way: Array = lift.platform_for(objective_owner,game.manual_placement_guidance.placements())
				if not way.is_empty():return way
		return hoist.next_controls() if hoist!=null else []
	var asked: Array = machine.manual_control_entries(objective)
	asked.append_array(_performing_entries())
	return asked if not asked.is_empty() else game.equipment.refusal_controls(machine.manual_refusal(objective))

## Whether the work at hand needs the machine of the control `entry`, so that a look at it shows its
## name while it refuses. Any other shows nothing until it is pressed (user, 2027-01-01, at an empty leg rig long after the
## legs: "Why is it yelling at me").
func uses(entry: Dictionary) -> bool:
	var equipment: Object = entry.get("controller")
	if equipment == null or equipment == machine or equipment in _cued:return true
	# A swap is the aimed build's own offer, whatever machine makes it.
	if str(entry.get("action","")).begins_with("swap:"):return true
	for taken in [game.desktop_input.held_control(),game.desktop_input.dragged()]:
		if taken.get("controller") == equipment:return true
	# Under way, held up, or with its load in the player's hands: this is the work.
	if equipment.get("moving") == true or not str(equipment.get("blocked_reason")) in ["","<null>"]:return true
	if equipment == game.manual_progress.standalone() or equipment == game.hands.payload_holder():return true
	var step: Dictionary = game.manual_progress.tracked()
	if step.is_empty():return false
	if entry.get("on_build","") == step.owner:return true
	# A rope serves a place, not a machine: the one that hangs by the work.
	if equipment.has_method("reaches") and equipment.reaches(str(entry.get("action","")),objective,objective_owner,machine):return true
	var ids := [str(equipment.get("equipment_id"))]
	if entry.has("performs"):ids.append(str(entry.performs.get("machine")))
	for row in step.definition.get("objectives",[]):
		if row.get("machine","") in ids or row.get("via") is Dictionary and row.via.get("machine","") in ids:return true
	return _fetches(ids[0],step)

## Whether this machine brings a part the step still lacks.
func _fetches(id: String, step: Dictionary) -> bool:
	var takes: Array = game.model.support_definitions.get(id,{}).get("parts",[])
	var slots: Dictionary = game.model.assemblies.get(step.owner,{}).get("slots",{})
	var listed: Array = step.definition.get("slots",[]).duplicate()
	for row in step.definition.get("objectives",[]):
		if row.get("slots") is Array:listed.append_array(row.slots)
	for sid in listed:
		if not str(slots.get(sid,"")).is_empty():continue
		var kind := str(game.model.slot_definition(step.owner,sid).get("accepts",""))
		var by := str(game.model.definitions.parts.get(kind,{}).get("carry",""))
		if takes.has(kind) or {"trolley":"parts_trolley","hoist":"floor_hoist","crane":"service_crane"}.get(by,"") == id:return true
	return false

func clear() -> void:
	visible_controls.clear()
	marked = null
	leading = false
	for outline in outlines:outline.clear()
	if owns_marker and is_instance_valid(cue_marker):cue_marker.clear()

## A refusal the player was just shown: a control it names glows like a cued
## one for a few seconds, on any step (playtest 2026-12-24: "retract the core
## prop first (wtf is that?"). A refusal that names none changes nothing.
func heed(reason: String) -> void:
	if game.equipment.refusal_controls(reason).is_empty():return
	lit_reason = reason
	lit_left = LIT_SECONDS

## The refusal on the prompt of a control in hand, every frame it shows.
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

## Keep the destination marker for navigation. Only light a stroke and
## its stop where the same reach and sight checks as the hand pass.
var _muted: Array[Node] = []
var stroke_step: Variant = null

func _restore_strokes() -> void:
	for target in _muted:
		if is_instance_valid(target):target.stroke_access(true)
	_muted.clear()

## Only on work in a bench's stand, which R turns round. What stands on the floor is walked round: its
## control stays lit, and the arrow leads to where it shows (_come_to()).
func _stroke(entry: Dictionary) -> bool:
	var stands = game.equipment.get_equipment("work_stands")
	return not entry.get("guide_grip",false) and entry.has("on_build") and entry.get("input","") in ["spin","drag"] and stands != null and not stands.hold_of(entry.on_build).is_empty()

func update() -> void:
	stroke_step = null
	_cued = []
	_restore_strokes()
	# While the chapter's parts are fetched, no control is wanted but one a refusal names.
	var idle: bool = objective.is_empty() or is_instance_valid(game.get("manual_placement_guidance")) and game.manual_placement_guidance.shopping()
	if game.paused or (idle and lit_left <= 0.0) or game.manual_progress._queued:
		clear()
		return
	var eligible: Array[Node3D] = []
	var grip_materials := {}
	var places: Array[Dictionary] = []
	marked = null
	leading = false
	if owns_marker:cue_marker.clear()
	var aimed := {}
	var in_hand := false
	var held: Dictionary = game.desktop_input.held_control()
	var asked := asked_entries()
	var stroke := {}
	var drag: Dictionary = game.desktop_input.dragged() if game.desktop_input.has_method("dragged") else {}
	for entry in asked:
		if not _stroke(entry):continue
		# Multiple grips can share one action and one destination.
		if stroke.is_empty() or (_same(entry,game.target) and not _same(stroke,game.target)) or (_same(entry,stroke) and game.targeting.control_accessible(entry)):
			stroke = entry
		if _same(entry,drag) or _same(entry,held):
			stroke = {}
			break
	var reachable := {}
	var turn := {}
	if not stroke.is_empty() and not game.targeting.control_accessible(stroke):
		var work = game.equipment.get_equipment("work_stands")
		if work != null:
			var offered: Dictionary = work.offer()
			if offered.get("owner") == stroke.on_build and offered.get("sid") == stroke.action:
				turn = stroke
		for child in stroke.controller.get_children():
			if child.has_method("stroke_access"):
				child.stroke_access(false)
				_muted.append(child)
	else:
		reachable = stroke
		stroke = {}
	# Where the machine must end up, while it shows. With nothing asked for, the machine
	# is under way (a ridden crane): a control a refusal named a moment ago only glows.
	var target: Variant = machine.manual_target(objective) if is_instance_valid(machine) and not fetching() else null
	var entries: Array = _lit_entries(held) if lit_left > 0.0 else []
	if target is AABB and asked.is_empty():in_hand = true
	entries.append_array(asked)
	var rope = game.equipment.get_equipment("rope_access")
	if rope!=null and not idle:entries.append_array(rope.access_control_entries(objective,objective_owner,machine))
	var offers: Array = []
	if not idle:
		for equipment in game.equipment.all():offers.append_array(equipment.manual_offers(objective,objective_owner))
	for entry in entries+offers:
		_cued.append(entry.get("controller"))
		var node = entry.get("node") as Node3D
		if not is_instance_valid(node) or not node.is_visible_in_tree():continue
		# The marker remembers an action, so a hidden sibling can otherwise
		# keep its arrow when only the other grip lights up.
		if _same(entry,reachable) and node != reachable.node and not game.targeting.control_accessible(entry):continue
		# The marker points at one cued control, on screen or not: the aimed one,
		# else the nearest.
		if _same(entry,held):in_hand = true
		# What is only offered glows; the marker leads to what is asked for.
		var offered: bool = entry in offers
		if not offered:places.append({"key":str(entry.get("controller"))+str(entry.get("action","")),"point":entry.get("point",node.global_position),"node":node,"kit":entry.has("kit"),"on_build":entry.get("on_build",""),"action":entry.action,"leads":entry.get("leads",false),"entry":entry})
		if _same(entry,game.target) and not offered:aimed = places[-1]
		# Keep the grip in asked_entries for the stand's turn search. Until
		# the hand can take it, point at the work and leave the grip dark.
		if entry.get("guide_grip",false):
			if not game.targeting.control_accessible(entry):
				if not offered:places[-1].blocked = true
				continue
			# The drag chevrons take over from the amber pointer on aim.
			if _same(entry,game.target):in_hand = true
			# A tint over a few pixels hides the control's own colour.
			if node is MeshInstance3D and game.camera.is_position_in_frustum(entry.point):
				var size: Vector3 = (game.camera.global_transform.affine_inverse()*node.global_transform*node.get_aabb()).size
				var width: Vector3 = game.camera.global_basis.x*maxf(size.x,size.y)
				var pixels: float = game.camera.unproject_position(entry.point).distance_to(game.camera.unproject_position(entry.point+width))
				grip_materials[node] = grip_glow.next_pass if pixels<32 else grip_glow
		# Offscreen controls would only take a slot from visible ones.
		if not game.camera.is_position_in_frustum(entry.get("point",node.global_position)):continue
		# The cue rests while E holds this control, so the player knows they found it.
		if _same(entry,held):continue
		# A hidden handle identifies what to bring round with R.
		# Its stop and stroke arrows stay dark until the hand can act.
		if _stroke(entry) and not game.targeting.control_accessible(entry) and not _same(entry,turn):continue
		# Pickup/obstruction focus wins over the quieter manual cue, but for a control on
		# the aimed build: only its glow tells where on it that is, through it if need be.
		var focus: Node3D = game.interaction_outline.focused
		if is_instance_valid(focus) and (focus==node or focus.is_ancestor_of(node) and not entry.has("on_build")):continue
		if eligible.size()<MAX_CONTROLS and not eligible.has(node):eligible.append(node)
	visible_controls = eligible
	var eye: Vector3 = game.camera.global_position
	# Refusal and manual can both name the same pair. Keep every grip lit.
	if aimed.is_empty() and places.size()>1:
		var first: Dictionary = places.front().entry
		if places.all(func(p):return first.controller==p.entry.controller and _grip_command(first)==_grip_command(p.entry)):
			var accessible := places.filter(func(p):return game.targeting.control_accessible(p.entry))
			if accessible.is_empty():_marked.clear() # Out of reach, lead to the nearer grip.
			else:places = accessible
	var place: Dictionary = Marker.pick(places,_marked,eye) if aimed.is_empty() else Marker.take(aimed,_marked,eye)
	if in_hand or place.is_empty():
		# Nothing left to take hold of.
		if target is AABB:cue_marker.point_at(target,"control")
	else:
		marked = place.node
		leading = place.leads
		var spot := marker_spot(place.node,place.point,place.kit)
		# One the work on a workbench hides (work_stands.gd arrow_on()).
		var stands = game.equipment.get_equipment("work_stands") if not place.on_build.is_empty() else null
		var aim := "place"
		if stands != null:
			aim = "work" if place.get("blocked",false) else stands.arrow_on(place.on_build,place.action,place.point)
		var step: Variant = _come_to(place) if aim == "place" else null
		# What they can't work from the crane's platform doesn't glow up there.
		if step != null and _comes == "down":eligible.erase(place.node)
		match aim:
			"place" when step != null:cue_marker.step_to(step)
			"place":cue_marker.mark(place.point,spot.box,spot.frame,"control",spot.get("whole",AABB()),false,_comes == "under")
			"work":stands.mark_work(cue_marker,place.on_build,"control")
		if turn.is_empty() and not stroke.is_empty() and stands != null and game.camera.global_position.distance_to(stroke.point)<=game.REACH:
			stroke_step = stands.control_step(stroke)
			if stroke_step is Vector3:cue_marker.step_to(stroke_step)
		# Aimed at, and what it moves out of view: the edge arrow leads to that as well.
		var way: Variant = machine.manual_way() if not aimed.is_empty() and is_instance_valid(machine) and machine.has_method("manual_way") else null
		if way is Vector3:cue_marker.lead_also(way)
	for i in outlines.size():
		if i<eligible.size():
			var outline = outlines[i]
			outline.focus(eligible[i])
			if (outline.copies.is_empty() and eligible[i] is MeshInstance3D) or grip_materials.get(eligible[i])==grip_glow.next_pass:
				outline.trace_grip(game.camera,Marker.AMBER)
			elif grip_materials.has(eligible[i]):
				for copy in outline.copies.values():
					copy.outline.material_override = grip_materials[eligible[i]]
		else:outlines[i].clear()

## Where on the floor to step for a control on the work that is hidden from here, or null (`_comes`).
func _come_to(place: Dictionary) -> Variant:
	var entry: Dictionary = place.entry;var targeting = game.get("targeting")
	if targeting == null or not entry.get("on_work",false):return _seen("")
	# Once the player can grip the work, discard the previous route immediately.
	if _same(entry,game.target) and targeting.control_accessible(entry):return _seen("")
	var eye: Vector3 = game.camera.global_position
	var sees: Callable = entry.get("seen_from",func(from):return targeting.can_see(place.point,entry.get("allowed",[]),entry.get("allow_body_hit",false),entry.get("sight_depth",.065),from))
	var now := ""
	var guide_from: Callable=entry.get("guide_from",sees)
	if not targeting.on_foot():
		var crane = game.equipment.get_equipment("service_crane")
		if crane == null or crane.ride == null or crane.ride.rider() == null:return _seen("")
		if eye.distance_to(place.point) > game.REACH or not sees.call(eye):now = "down"
	elif entry.get("from_below",false):
		return _step_round(place,sees)
	elif eye.distance_to(place.point) <= AROUND:
		var feet: Vector3 = eye-Vector3.UP*game.camera.position.y
		if entry.has("guide_from") and not sees.call(eye):now="round"
		elif not sees.call(feet+Vector3.UP*Controller.EYE):now = "under" if sees.call(feet+Vector3.UP*Controller.CROUCHED_EYE) else "round"
	return _settle(place,guide_from,now)

## A low control needs a route only when neither eye height shows it.
func _step_round(place: Dictionary, sees: Callable) -> Variant:
	var eye: Vector3 = game.camera.global_position
	var feet: Vector3 = eye-Vector3.UP*game.camera.position.y
	var hidden: bool = eye.distance_to(place.point) <= AROUND and not [Controller.EYE,Controller.CROUCHED_EYE].any(func(up):return sees.call(feet+Vector3.UP*up))
	return _settle(place,sees,"round" if hidden else "under")

func _settle(place: Dictionary, sees: Callable, now: String) -> Variant:
	if now != _comes_next[0]:_comes_next = [now,0.0]
	_comes_next[1] += get_process_delta_time()
	if _comes_next[1] >= SETTLE_SECONDS:_comes = now
	if _comes != "round":floor_way.forget()
	match _comes:
		"round":return floor_way.to(str(place.key),place.point,sees)
		"down":return _floor_for(place,sees)
	return null

## The control the arrow is on, if the player's own feet can bring them to it.
func on_foot_mark() -> Node3D:return marked if is_instance_valid(marked) and _comes != "down" else null

func _seen(how: String) -> Variant:
	_comes = how;_comes_next = [how,0.0]
	floor_way.forget()
	return null

## The nearest free floor to the rider that shows the control within reach; looked for once, and once a second while there
## is none.
func _floor_for(place: Dictionary, sees: Callable) -> Variant:
	var now := Time.get_ticks_msec()
	if _down.get("key") == place.key and _down.point.distance_to(place.point) < AROUND/4.0 and (_down.spot != null or now-_down.at < 1000):return _down.spot
	_down = {"key":place.key,"point":place.point,"spot":null,"at":now}
	var stands = game.equipment.get_equipment("work_stands");var space: PhysicsDirectSpaceState3D = game.get_world_3d().direct_space_state
	var spots: Array[Vector3] = []
	for out in [.7,.95,1.2,1.5]:
		for turn in 16:
			var over: Vector3 = place.point*Vector3(1,0,1)+Vector3.BACK.rotated(Vector3.UP,turn*TAU/16)*out
			var floor := space.intersect_ray(PhysicsRayQueryParameters3D.create(over+Vector3.UP*.3,over+Vector3.DOWN*.2,PhysicsLayers.WORLD))
			if not floor.is_empty() and floor.normal.y > .9:spots.append(floor.position)
	var eye: Vector3 = game.camera.global_position
	spots.sort_custom(func(a,b):return a.distance_squared_to(eye) < b.distance_squared_to(eye))
	for spot in spots:
		if [Controller.EYE,Controller.CROUCHED_EYE].any(func(up):return (spot+Vector3.UP*up).distance_to(place.point) <= game.REACH-FloorWay.SPARE and sees.call(spot+Vector3.UP*up)) and stands.stands_free(spot):
			_down.spot = spot
			break
	return _down.spot

## What the arrow stands clear of at a cued control: its meshes, in their own axes.
## A kit handle is taken at one point (its knob, its rim, the middle of its bar),
## so there it is just a hand's width round that, and the `whole` of it apart.
static func marker_spot(node: Node3D, point: Vector3, kit: bool) -> Dictionary:
	var box: Variant = Marker.bounds_of(node,not kit)
	if kit:return {"box":AABB(point-Vector3.ONE*HAND*0.5,Vector3.ONE*HAND),"frame":Transform3D.IDENTITY,"whole":box if box is AABB else AABB()}
	return {"box":box if box is AABB else AABB(),"frame":node.global_transform}

## Opposite grips can have distinct action IDs for one operation.
func _grip_command(entry: Dictionary) -> String:
	return entry.get("grip_group",entry.get("manual_command",entry.action))

## Whether `entry` is the control `other` (the target, or what is in hand) is.
func _same(entry: Dictionary, other: Dictionary) -> bool:
	return not other.is_empty() and other.get("controller")==entry.get("controller") and other.get("action")==entry.get("action")

func _aimed(entry: Dictionary, held: Dictionary) -> bool:return _same(entry,held) or _same(entry,game.target)
