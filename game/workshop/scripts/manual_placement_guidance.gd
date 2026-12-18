extends Node3D
## While the player holds a part the tracked manual objective needs, its
## destination pulses amber through walls and equipment so it can be found from
## anywhere. Recipe order still applies: only placements the build would accept
## now glow. Reach, access and sightlines are not checked, so the cue never uses
## the ready green; only the aimed snap preview turns green, when a click works.
## A part-sized glow is a few pixels from across the hangar, so one amber cone
## of constant screen size hovers above the step's destinations until the player
## is in reach, and an arrow at the screen edge points to them when off-screen.
const MAX_COMPONENTS = 12
## Marker height as a share of the view height, at any distance.
const MARKER_SCREEN_SHARE = 0.05
const MARKER_MIN_HEIGHT = 0.12
## Gap between the destination's top and the cone's tip, and the bob, in marker heights.
const MARKER_GAP = 0.5
const MARKER_BOB = 0.3
const MARKER_BOB_SECONDS = 1.4
## Edge arrow inset from the screen border, in pixels, and from the bottom as a
## share of the height, so it stays above the prompt and pocket bar.
const EDGE_MARGIN = 40.0
const EDGE_BOTTOM_SHARE = 0.24
var game: Node
var material: ShaderMaterial
var marker: MeshInstance3D
var marker_material: ShaderMaterial
var edge_arrow: EdgeArrow
var _bounds := AABB()
var _has_bounds := false

class EdgeArrow extends Control:
	var color := Color(1.0,0.78,0.12)
	func _draw() -> void:
		var s := 15.0
		draw_colored_polygon(PackedVector2Array([Vector2(s,0),Vector2(-s*0.7,s*0.85),Vector2(-s*0.3,0),Vector2(-s*0.7,-s*0.85)]),color)
var component_ghosts: Array[MeshInstance3D] = []
var assembly_ghost: Node3D
var assembly_signature := ""

func setup(workshop: Node) -> void:
	game = workshop
	material = ShaderMaterial.new()
	material.shader = preload("res://scripts/manual_placement_glow.gdshader")
	material.render_priority = 10
	var amber: Color = game.SNAP_DISTANT_COLOR
	material.set_shader_parameter("glow_color",Color(amber.r,amber.g,amber.b))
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
	# Same shader as the glow, so no extra compile; denser so it reads at range.
	marker_material = ShaderMaterial.new()
	marker_material.shader = material.shader
	marker_material.render_priority = 11
	marker_material.set_shader_parameter("glow_color",Color(amber.r,amber.g,amber.b))
	marker_material.set_shader_parameter("dim_alpha",0.7)
	marker_material.set_shader_parameter("bright_alpha",0.95)
	marker_material.set_shader_parameter("rim_alpha",0.2)
	var cone = CylinderMesh.new()
	cone.top_radius = 0.42
	cone.bottom_radius = 0.0
	cone.height = 1.0
	cone.radial_segments = 16
	cone.rings = 1
	marker = MeshInstance3D.new()
	marker.mesh = cone
	marker.material_override = marker_material
	marker.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	marker.visible = false
	add_child(marker)
	var layer = CanvasLayer.new()
	# Above the HUD (layer 1), so the arrow is never dimmed behind a panel.
	layer.layer = 2
	add_child(layer)
	edge_arrow = EdgeArrow.new()
	edge_arrow.mouse_filter = Control.MOUSE_FILTER_IGNORE
	edge_arrow.visible = false
	layer.add_child(edge_arrow)

func clear() -> void:
	for ghost in component_ghosts:ghost.visible = false
	if is_instance_valid(assembly_ghost):assembly_ghost.visible = false
	if is_instance_valid(marker):marker.visible = false
	if is_instance_valid(edge_arrow):edge_arrow.visible = false

## Destinations for the held part on the tracked step's current objective:
## {"owner","sid"} for a component, {"owner","sid","build"} for a held assembly
## and {"station","build"} for the step's own build.
func placements() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	var step: Dictionary = game.manual_progress.tracked()
	if step.is_empty() or game.manual_progress.status(str(step.owner),int(step.page))=="locked":return result
	var owner := str(step.owner)
	var held_build: String = game.held_build()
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
		if not SolidHandling.fits_station(game.bodies[build],node):continue
		if game.model.assemblies.keys().any(func(id):return id!=build and game.model.assemblies[id].location=="station:"+station):continue
		var distance: float = game.camera.global_position.distance_squared_to(node.global_position)
		if distance<best_distance:
			best = station
			best_distance = distance
	return best

func update() -> void:
	clear()
	if game.paused:return
	var used := 0
	var aimed := false
	_has_bounds = false
	for placement in placements():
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
		ghost.visible = true
		_merge(ghost.global_transform*ghost.mesh.get_aabb())
		used += 1
	# Aiming at a destination means it has been found; the preview takes over.
	if _has_bounds and not aimed:_show_marker()

func _merge(box: AABB) -> void:
	_bounds = _bounds.merge(box) if _has_bounds else box
	_has_bounds = true

## One cone above all of the step's destinations, sized to the view so it reads
## at any range, hidden once the nearest is in reach. Off-screen, the edge arrow
## points at it instead.
func _show_marker() -> void:
	var camera: Camera3D = game.camera
	var eye := camera.global_position
	var top := Vector3(_bounds.get_center().x,_bounds.end.y,_bounds.get_center().z)
	var height := maxf(MARKER_MIN_HEIGHT,2.0*eye.distance_to(top)*tan(deg_to_rad(camera.fov)*0.5)*MARKER_SCREEN_SHARE)
	var bob := (0.5-0.5*cos(Time.get_ticks_msec()*0.001*TAU/MARKER_BOB_SECONDS))*MARKER_BOB*height
	var point := top+Vector3.UP*(height*MARKER_GAP+bob)
	marker.global_transform = Transform3D(Basis.from_scale(Vector3.ONE*height),point+Vector3.UP*height*0.5)
	marker.visible = eye.distance_to(eye.clamp(_bounds.position,_bounds.end)) > game.REACH
	var rect := camera.get_viewport().get_visible_rect()
	var inset := Rect2(rect.position+Vector2.ONE*EDGE_MARGIN,rect.size-Vector2(2*EDGE_MARGIN,EDGE_MARGIN+rect.size.y*EDGE_BOTTOM_SHARE))
	# No arrow while any of the destination, or the cone above it, is in view.
	var seen: Array[Vector3] = [point]
	for corner in 8:seen.append(_bounds.get_endpoint(corner))
	for at in seen:
		if (camera.global_transform.affine_inverse()*at).z < -0.01 and rect.has_point(camera.unproject_position(at)):return
	var local := camera.global_transform.affine_inverse()*point
	if local.z < -0.01:
		var screen := camera.unproject_position(point)
		var direction := screen-rect.get_center()
		if direction.length_squared() < 1e-6:direction = Vector2.DOWN
		edge_arrow.position = edge_point(inset,direction)
		edge_arrow.rotation = direction.angle()
	else:
		# Behind the player, height says nothing about which way to turn: point
		# to the side to turn towards (right when straight behind), level with
		# the crosshair.
		var right := local.x >= 0
		edge_arrow.position = Vector2(inset.end.x if right else inset.position.x,rect.get_center().y)
		edge_arrow.rotation = 0.0 if right else PI
	edge_arrow.visible = true

## Where a ray from the centre of `box` along `direction` leaves it.
static func edge_point(box: Rect2, direction: Vector2) -> Vector2:
	var center := box.get_center()
	var half := box.size*0.5
	var reach_x := half.x/absf(direction.x) if not is_zero_approx(direction.x) else INF
	var reach_y := half.y/absf(direction.y) if not is_zero_approx(direction.y) else INF
	return center+direction*minf(reach_x,reach_y)

func _previewed(placement: Dictionary) -> bool:
	if not is_instance_valid(game.ghost) or not game.ghost.visible:return false
	var target: Dictionary = game.target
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
	assembly_ghost.global_transform = game.stations[placement.station].global_transform if placement.has("station") else game.runtime.mount_pose(placement.owner,placement.sid,build)
	assembly_ghost.visible = true
