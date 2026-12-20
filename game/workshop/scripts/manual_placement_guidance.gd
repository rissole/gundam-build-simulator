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
const MAX_COMPONENTS = 12
const Marker = preload("res://scripts/manual_cue_marker.gd")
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

func setup(workshop: Node) -> void:
	game = workshop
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
	var page: Dictionary = step.definition
	var uid: String = "" if not held_build.is_empty() else game.components.selected_uid(game.selected_kind)
	if held_build.is_empty() and uid.is_empty():return result
	var slots: Array = []
	if page.has("objectives"):
		var index := int(game.manual_progress.evaluation(owner,int(step.page)).get("current",-1))
		var objectives: Array = page.get("objectives",[])
		if index<0 or index>=objectives.size():return result
		var objective: Dictionary = objectives[index]
		var op := str(objective.get("op",""))
		if op=="fit":slots = objective.get("slots",[]) if objective.get("slots") is Array else []
		# A seat performed through a machine is guided by its controls instead.
		elif op=="seat" and not objective.has("via"):slots = [objective.get("slot","")]
	else:slots = page.get("slots",[]) if page.get("slots") is Array else []
	for entry in slots:
		var sid := str(entry)
		if not str(game.model.assemblies[owner].slots.get(sid,"")).is_empty():continue
		var definition: Dictionary = game.model.slot_definition(owner,sid)
		if not held_build.is_empty():
			if definition.get("assembly","")!=game.model.assemblies[held_build].definition:continue
			if not game.model.placement_error(owner,sid,held_build).is_empty():continue
			result.append({"owner":owner,"sid":sid,"build":held_build})
		else:
			if definition.get("accepts","")!=game.model.items[uid].kind:continue
			if not game.components.placement_error(owner,sid,uid).is_empty():continue
			result.append({"owner":owner,"sid":sid})
		if result.size()==MAX_COMPONENTS:break
	return result

## The nearest station that is empty and large enough for the build.
func _free_station(build: String) -> String:
	var best := ""
	var best_distance := INF
	for station in game.stations:
		var node: Node3D = game.stations[station]
		if game.has_method("station_accepts") and not game.station_accepts(station,build):continue
		if game.has_method("station_error") and not game.station_error(station,build).is_empty():continue
		if not SolidHandling.fits_station(game.bodies[build],node):continue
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
	elif placement.has("station"):assembly_ghost.global_transform = game.stations[placement.station].global_transform
	else:assembly_ghost.global_transform = game.runtime.mount_pose(placement.owner,placement.sid,build)
	assembly_ghost.visible = true
