extends Node3D
## While the player holds a part the tracked manual objective needs, its
## destination pulses amber through walls and equipment so it can be found from
## anywhere. Recipe order still applies: only placements the build would accept
## now glow. Reach, access and sightlines are not checked, so the cue never uses
## the ready green; only the aimed snap preview turns green, when a click works.
## From afar, the manual's shared marker (manual_cue_marker.gd) points at the
## step's destinations, as it does for the controls a step asks for.
## When every destination faces away from the player on a workbench stand's
## work, out of sight only because of that work and near enough to reach, the
## cue turns to the stand: the marker's turn arc under the work shows which way
## TURN brings them round, the stand's TURN dial is cued (turn_controls(), read
## by manual_control_guidance.gd) and their glows drop to a faint steady tint, so
## they no longer read as holes in the near face. Any build, any stand: the test
## is the one behind the "Turn the stand" refusal (targeting.turn_needed()).
## Before the player has a part the objective takes (in hand or in any pocket),
## the cue points to where to get one instead (pickup_source()): the nearest
## stocked bin, drawer or shelf, a loose part, or a build lying loose or on a
## stand (a kit table's ring, a bench's actuator). Empty bins are never cued.
## The source glows like a cued control and the marker points at it; aiming at
## it hands over to its pickup outline, as aiming at a destination does.
const MAX_COMPONENTS = 12
const Marker = preload("res://scripts/manual_cue_marker.gd")
const Outline = preload("res://scripts/interaction_outline.gd")
## Metres from the eye to the nearest destination within which the turn cue shows.
const TURN_RANGE = 3.5
## Within this sine of straight behind, either way round is about as short:
## the arc keeps the way it showed rather than flip as the player shifts.
const TURN_DECISIVE = 0.2
var game: Node
var material: ShaderMaterial
## The same glow, faint and steady, for destinations on the far side.
var faint_material: ShaderMaterial
## The stand whose work must turn to bring every destination round, or "", and
## the way (+1 the dial's positive way, -1 the other).
var turn_station := ""
var turn_sign := 1.0
## Seconds of play a changed sightline verdict must hold before the cue follows
## it, so a sightline grazing an edge cannot flicker it.
var turn_settle_seconds := 0.2
var _turn_seen := ""
var _turn_seen_for := 0.0
var _turn_points: Array = []
## The workshop's shared marker, or this cue's own when it runs alone (tests).
var cue_marker: Node3D
var owns_marker := false
var _bounds := AABB()
var _has_bounds := false
var component_ghosts: Array[MeshInstance3D] = []
var assembly_ghost: Node3D
var assembly_signature := ""
## The glow on the cued pickup source (a bin's drawer or shelf part, a loose part).
var source_outline: Node3D
## The source the cue points at this frame ({} when none), for tests.
var source: Dictionary = {}
## Kind -> whether its bin has stock, until the model next changes: the bin
## count scans every stored item, too much to repeat every frame. Only kept
## where the model announces its changes.
var _stocked: Dictionary = {}
var _keep_stock := false

func setup(workshop: Node) -> void:
	game = workshop
	# The control cue's glow (manual_control_guidance.gd): pulse plus contour.
	var contour := ShaderMaterial.new()
	contour.shader = preload("res://scripts/interaction_outline.gdshader")
	contour.set_shader_parameter("outline_color",Marker.AMBER)
	contour.set_shader_parameter("width_pixels",1.25)
	var source_glow := Marker.glow_material()
	source_glow.set_shader_parameter("dim_alpha",.12)
	source_glow.set_shader_parameter("bright_alpha",.55)
	source_glow.set_shader_parameter("rim_alpha",.35)
	source_glow.set_shader_parameter("brightness",1.4)
	source_glow.next_pass = contour
	source_outline = Outline.new()
	source_outline.outline_material = source_glow
	add_child(source_outline)
	if game.model.has_signal("changed"):
		game.model.changed.connect(func():_stocked.clear())
		_keep_stock = true
	material = Marker.glow_material()
	faint_material = Marker.glow_material()
	faint_material.set_shader_parameter("dim_alpha",0.05)
	faint_material.set_shader_parameter("bright_alpha",0.05)
	faint_material.set_shader_parameter("rim_alpha",0.15)
	faint_material.set_shader_parameter("brightness",1.0)
	for i in MAX_COMPONENTS:
		var ghost = MeshInstance3D.new()
		ghost.material_override = material
		ghost.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		ghost.visible = false
		add_child(ghost)
		component_ghosts.append(ghost)
	assembly_ghost = Node3D.new()
	assembly_ghost.visible = false
	add_child(assembly_ghost)
	cue_marker = game.get("manual_cue_marker")
	if not is_instance_valid(cue_marker):
		cue_marker = Marker.new();add_child(cue_marker);cue_marker.setup(game);owns_marker = true

func clear() -> void:
	for ghost in component_ghosts:ghost.visible = false
	if is_instance_valid(assembly_ghost):assembly_ghost.visible = false
	if is_instance_valid(source_outline):source_outline.clear()
	source = {}
	if owns_marker and is_instance_valid(cue_marker):cue_marker.clear()

## Destinations for the held part on the tracked step's current objective:
## {"owner","sid"} for a component, {"owner","sid","build"} for a held assembly
## and {"station","build"} for the step's own build. Before the step's own
## build is on a stand, {"pickup","build"} cues the build where it lies.
func placements() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	var step: Dictionary = game.manual_progress.tracked()
	if step.is_empty() or game.manual_progress.status(str(step.owner),int(step.page))=="locked":return result
	var owner := str(step.owner)
	var held_build: String = game.held_build()
	# A workbench build not yet started lies loose (on its bench or wherever it
	# was set down); nothing fits until it hangs on a stand, so cue the build.
	var builds = game.get("builds")
	if held_build.is_empty() and builds is Dictionary and builds.has(owner) and str(game.model.assemblies[owner].get("location",""))=="loose":
		result.append({"pickup":owner,"build":owner})
		return result
	# The step's own build is worked on on a workbench stand.
	if held_build==owner:
		var station := _free_station(owner)
		if not station.is_empty():result.append({"station":station,"build":owner})
		return result
	if not game.interactable_assembly(owner):return result
	var slots := objective_slots(step)
	if not held_build.is_empty():return _destinations(owner,slots,held_build,true)
	var uid: String = game.components.selected_uid(game.selected_kind)
	if not uid.is_empty():result = _destinations(owner,slots,uid,false)
	# A part the objective takes, waiting in another pocket, counts as in hand.
	if result.is_empty():
		for kind in game.model.pockets:
			if kind.is_empty() or (not uid.is_empty() and kind==game.model.items[uid].kind):continue
			var pocketed: String = game.model.find_item(kind,"pocket")
			if not pocketed.is_empty():result = _destinations(owner,slots,pocketed,false)
			if not result.is_empty():break
	return result

## The connections the tracked step's current objective fills by hand.
func objective_slots(step: Dictionary) -> Array:
	var page: Dictionary = step.definition
	if not page.has("objectives"):return page.get("slots",[]) if page.get("slots") is Array else []
	var index := int(game.manual_progress.evaluation(str(step.owner),int(step.page)).get("current",-1))
	var objectives: Array = page.get("objectives",[])
	if index<0 or index>=objectives.size():return []
	var objective: Dictionary = objectives[index]
	var op := str(objective.get("op",""))
	if op=="fit":return objective.get("slots",[]) if objective.get("slots") is Array else []
	# A seat performed through a machine is guided by its controls instead.
	if op=="seat" and not objective.has("via"):return [objective.get("slot","")]
	return []

## The empty connections among `slots` that take `what` (a part uid or a held
## build) and that the build would accept now.
func _destinations(owner: String, slots: Array, what: String, build: bool) -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	for entry in slots:
		var sid := str(entry)
		if not str(game.model.assemblies[owner].slots.get(sid,"")).is_empty():continue
		var definition: Dictionary = game.model.slot_definition(owner,sid)
		if build:
			if definition.get("assembly","")!=game.model.assemblies[what].definition:continue
			if not game.model.placement_error(owner,sid,what).is_empty():continue
			result.append({"owner":owner,"sid":sid,"build":what})
		else:
			if definition.get("accepts","")!=game.model.items[what].kind:continue
			if not game.components.placement_error(owner,sid,what).is_empty():continue
			result.append({"owner":owner,"sid":sid})
		if result.size()==MAX_COMPONENTS:break
	return result

## Where to get what the tracked objective takes while the player has none of
## it in hand or in a pocket: the nearest stocked bin, loose part, or build
## lying loose or on a stand, for connections the recipe would take now (their
## prerequisites fitted, no handling equipment needed). One of
## {"bin":kind,"node","point"}, {"loose":uid,"node","point"} or
## {"pickup":build,"build":build,"point"}; {} when there is none.
func pickup_source() -> Dictionary:
	var step: Dictionary = game.manual_progress.tracked()
	if step.is_empty() or game.manual_progress.status(str(step.owner),int(step.page))=="locked":return {}
	var owner := str(step.owner)
	if not game.interactable_assembly(owner):return {}
	var assembly: Dictionary = game.model.assemblies[owner]
	# Part kinds and build definitions (-> their milestone) ready now, and
	# everything the objective still takes.
	var kinds := {}
	var definitions := {}
	var wanted := {}
	for entry in objective_slots(step):
		var sid := str(entry)
		if not str(assembly.slots.get(sid,"")).is_empty():continue
		var slot: Dictionary = game.model.slot_definition(owner,sid)
		wanted[str(slot.get("assembly",slot.get("accepts","")))] = true
		if slot.get("support_required",false):continue
		if not slot.get("requires",[]).all(func(required):return not str(assembly.slots.get(required,"")).is_empty()):continue
		if slot.has("assembly"):definitions[str(slot.assembly)] = str(slot.get("milestone",""))
		else:kinds[str(slot.get("accepts",""))] = true
	if wanted.is_empty() or _has_any(wanted):return {}
	var found := {}
	var nearest := INF
	var eye: Vector3 = game.camera.global_position
	var candidates: Array[Dictionary] = []
	for kind in kinds:
		var bin = game.bins.get(kind)
		if not _keep_stock or not _stocked.has(kind):_stocked[kind] = game.model.count_at(kind,"bin")>0
		if not bin is Node3D or not bin.is_visible_in_tree() or not _stocked[kind]:continue
		candidates.append({"bin":kind,"node":bin.get_node("ShelfPart") if bin.has_node("ShelfPart") else bin,"point":bin.global_transform*Vector3(0,0.13,0.27)})
	for uid in game.loose:
		var body = game.loose[uid]
		if is_instance_valid(body) and body.is_visible_in_tree() and kinds.has(game.model.items[uid].kind) and game.model.items[uid].location=="loose":
			candidates.append({"loose":uid,"node":body,"point":body.global_position})
	var builds = game.get("builds")
	for id in builds if builds is Dictionary else {}:
		var build: Dictionary = game.model.assemblies[id]
		if not definitions.has(build.definition) or not str(build.get("parent","")).is_empty():continue
		var location := str(build.get("location",""))
		if location!="loose" and not location.begins_with("station:"):continue
		if game.model.definitions.assemblies.get(build.definition,{}).get("carry_class","")=="equipment":continue
		var milestone: String = definitions[build.definition]
		if not milestone.is_empty() and not game.model.milestone(id,milestone):continue
		candidates.append({"pickup":id,"build":id,"point":game.bodies[id].global_position})
	for candidate in candidates:
		var distance := eye.distance_squared_to(candidate.point)
		if distance<nearest:
			nearest = distance
			found = candidate
	return found

## Whether the player holds, or has in a pocket, a part kind or build
## definition in `wanted`.
func _has_any(wanted: Dictionary) -> bool:
	var held_build: String = game.held_build()
	if not held_build.is_empty() and wanted.has(game.model.assemblies[held_build].definition):return true
	var held: String = game.model.held_item()
	if not held.is_empty() and wanted.has(game.model.items[held].kind):return true
	return game.model.pockets.any(func(kind):return not kind.is_empty() and wanted.has(kind) and not game.model.find_item(kind,"pocket").is_empty())

## The nearest station that is empty and large enough for the build.
func _free_station(build: String) -> String:
	var best := ""
	var best_distance := INF
	for station in game.stations:
		var node: Node3D = game.stations[station]
		if game.has_method("station_accepts") and not game.station_accepts(station,build):continue
		if game.has_method("station_error") and not game.station_error(station,build).is_empty():continue
		if not SolidHandling.fits_station(game.bodies[build],node,game.station_hold(build) if game.has_method("station_hold") else Transform3D.IDENTITY):continue
		if game.model.assemblies.keys().any(func(id):return id!=build and game.model.assemblies[id].location=="station:"+station):continue
		var distance: float = game.camera.global_position.distance_squared_to(node.global_position)
		if distance<best_distance:
			best = station
			best_distance = distance
	return best

func update() -> void:
	clear()
	if game.paused:
		_reset_turn()
		return
	var used := 0
	var aimed := false
	_has_bounds = false
	var list := placements()
	# Nothing the objective takes in hand or pocket: cue where to get it. A
	# build to fetch glows where it lies, as the step's own build does.
	if list.is_empty():
		source = pickup_source()
		if source.has("build"):list = [source]
	var turning := _update_turn(list)
	for placement in list:
		# The aimed snap preview already shows this destination: green when a
		# click would place it, amber otherwise. The pulse would only double it.
		if _previewed(placement):
			aimed = true
			continue
		if placement.has("build"):
			_show_assembly(placement)
			for child in assembly_ghost.get_children():
				if child.visible:_merge(assembly_ghost.global_transform*child.transform*child.mesh.get_aabb())
			continue
		var ghost: MeshInstance3D = component_ghosts[used]
		ghost.mesh = game.source[game.model.slot_definition(placement.owner,placement.sid).pose_source].mesh
		ghost.global_transform = game.slot_pose(placement.owner,placement.sid)
		ghost.material_override = faint_material if turning else material
		ghost.visible = true
		_merge(ghost.global_transform*ghost.mesh.get_aabb())
		used += 1
	if source.has("node"):
		if _previewed(source):aimed = true
		else:
			# Pickup focus (aiming near the source) wins over the quieter cue.
			var outline = game.get("interaction_outline")
			var focus: Node3D = outline.focused if outline != null else null
			if not (is_instance_valid(focus) and (focus==source.node or focus.is_ancestor_of(source.node))):source_outline.focus(source.node)
			var box: Variant = Marker.bounds_of(source.node)
			_merge(box if box is AABB else AABB(source.point,Vector3.ZERO))
	# Aiming at a destination means it has been found; the preview takes over.
	if _has_bounds and not aimed:cue_marker.point_at(_bounds)
	if turning:_show_turn()

## The TURN dial to cue while every destination faces away on its stand.
func turn_controls() -> Array:
	if turn_station.is_empty():return []
	var stands = game.equipment.get_equipment("work_stands")
	var entry: Dictionary = stands.turn_control(turn_station) if stands != null else {}
	return [] if entry.is_empty() else [entry]

## Whether every destination in `list` is a connection on one stand's work,
## near, and hidden only because it faces away: then the cue shows the turn.
## Leaving the stand or the range ends it at once; a changed sightline verdict
## must hold for turn_settle_seconds first.
func _update_turn(list: Array[Dictionary]) -> bool:
	var candidate := _turn_candidate(list)
	if candidate.is_empty():
		_reset_turn()
		return false
	var verdict: String = candidate.station if candidate.hidden else ""
	if verdict != _turn_seen:
		_turn_seen = verdict
		_turn_seen_for = 0.0
	else:_turn_seen_for += get_process_delta_time()
	var fresh := false
	if verdict != turn_station and _turn_seen_for >= turn_settle_seconds:
		fresh = turn_station.is_empty()
		turn_station = verdict
	if turn_station.is_empty() or turn_station != candidate.station:return false
	_turn_points = candidate.points
	# The short way round. Straight behind either way is as short: keep the
	# way already shown, so the arc cannot flip as the player shifts.
	var bias: float = game.equipment.get_equipment("work_stands").turn_bias(turn_station,_turn_points,game.camera.global_position)
	if fresh or absf(bias) > TURN_DECISIVE:turn_sign = -1.0 if bias < 0 else 1.0
	return true

## {"station","points","hidden"} when every destination is a connection on the
## same stand's work within TURN_RANGE; "hidden" when none can be seen and
## turning would bring each round, or when the aimed one faces away (then
## "points" is only that one). Otherwise {}.
func _turn_candidate(list: Array[Dictionary]) -> Dictionary:
	var targeting = game.get("targeting")
	var registry = game.get("equipment")
	if targeting == null or registry == null or list.is_empty():return {}
	if registry.get_equipment("work_stands") == null:return {}
	var station := ""
	var points: Array = []
	var nearest := INF
	var eye: Vector3 = game.camera.global_position
	for placement in list:
		if not placement.has("sid") or placement.has("build"):return {}
		var at: String = targeting.work_station(placement.owner)
		if at.is_empty() or not game.stations.has(at) or (not station.is_empty() and at != station):return {}
		station = at
		var point: Vector3 = game.components.slot_point(placement.owner,placement.sid)
		points.append(point)
		nearest = minf(nearest,eye.distance_to(point))
	if nearest > TURN_RANGE:return {}
	var hidden := true
	for i in list.size():
		if not targeting.turn_needed(list[i].owner,list[i].sid,points[i]):
			hidden = false
			break
	# Aiming at a seat that faces away shows the turn too, though another seat
	# is in view: that click is refused until the stand turns.
	if not hidden:
		var aimed: Dictionary = game.target
		for i in list.size():
			if aimed.get("type","") == "component" and aimed.get("owner","") == list[i].owner and aimed.get("sid","") == list[i].sid and targeting.turn_needed(list[i].owner,list[i].sid,points[i]):
				return {"station":station,"points":[points[i]],"hidden":true}
	return {"station":station,"points":points,"hidden":hidden}

func _reset_turn() -> void:
	turn_station = ""
	_turn_seen = ""
	_turn_points = []

func _show_turn() -> void:
	var stands = game.equipment.get_equipment("work_stands")
	var station: Node3D = game.stations[turn_station]
	var work: Variant = Marker.bounds_of(station)
	if not work is AABB:work = AABB(station.global_position,Vector3.ZERO).grow(0.15)
	cue_marker.turn_around(stands.turn_axis(turn_station),station.global_position,work,turn_sign)

func _merge(box: AABB) -> void:
	_bounds = _bounds.merge(box) if _has_bounds else box
	_has_bounds = true

func _previewed(placement: Dictionary) -> bool:
	var target: Dictionary = game.target
	# Aiming at a source to take from it: its pickup outline takes over.
	if placement.has("bin"):return target.get("type","")=="bin" and target.get("kind","")==placement.bin
	if placement.has("loose"):return target.get("type","")=="loose" and target.get("uid","")==placement.loose
	# Aiming at the build to pick it up: its pickup outline takes over.
	if placement.has("pickup"):return target.get("type","")=="assembly" and target.get("build","")==placement.build
	if not is_instance_valid(game.ghost) or not game.ghost.visible:return false
	if placement.has("station"):return target.get("type","")=="prep" and target.get("station","")==placement.station
	if placement.has("build"):return target.get("type","")=="mount" and target.get("owner","")==placement.owner and target.get("mount","")==placement.sid
	return target.get("type","")=="component" and target.get("owner","")==placement.owner and target.get("sid","")==placement.sid

func _show_assembly(placement: Dictionary) -> void:
	var build: String = placement.build
	var key := build
	for member in game.runtime.descendants(build):key += ":"+member+":"+str(game.assembly_node(member).get_meta("visual_revision",0))
	if key!=assembly_signature:
		for child in assembly_ghost.get_children():
			assembly_ghost.remove_child(child)
			child.queue_free()
		for piece in game.runtime.visual_pieces(build):
			var preview = MeshInstance3D.new()
			preview.mesh = piece.visual.mesh
			preview.transform = piece.transform
			preview.material_override = material
			preview.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			preview.set_meta("body_visual",piece.visual)
			assembly_ghost.add_child(preview)
		assembly_signature = key
	for child in assembly_ghost.get_children():
		var visual = child.get_meta("body_visual")
		child.visible = is_instance_valid(visual) and visual.visible
	if placement.has("pickup"):assembly_ghost.global_transform = game.assembly_node(build).global_transform
	elif placement.has("station"):assembly_ghost.global_transform = game.stations[placement.station].global_transform*(game.station_hold(build) if game.has_method("station_hold") else Transform3D.IDENTITY)
	else:assembly_ghost.global_transform = game.runtime.mount_pose(placement.owner,placement.sid,build)
	assembly_ghost.visible = true
