extends Node3D
## The manual's one way of pointing at a target from afar, shared by every cue: a
## held part's destinations and the controls a step asks for. A part- or
## control-sized glow is a few pixels from across the hangar, so one amber cone
## of constant screen size hovers above the target until the player is in reach,
## and an arrow at the screen edge points to it when it is off-screen.
## The workshop owns one marker; each frame it is cleared, then each cue offers
## its target, and the held part's destinations (offered last) win.
const GLOW = preload("res://scripts/manual_cue_glow.gdshader")
## The manual's cue amber: glows, contours, cone and arrow. The workshop's
## SNAP_DISTANT_COLOR (an aimed snap that would not place yet) is the same amber.
const AMBER = Color(1.0,0.78,0.12)
## The cone's height as a share of the view height, with a floor in metres.
const MARKER_SCREEN_SHARE = 0.05
const MARKER_MIN_HEIGHT = 0.12
## Gap between the target's top and the cone's tip, and the bob, in marker heights.
const MARKER_GAP = 0.5
const MARKER_BOB = 0.3
const MARKER_BOB_SECONDS = 1.4
## Edge arrow inset from the screen border, in pixels, and from the bottom as a
## share of the view, clear of the pocket bar.
const EDGE_MARGIN = 40.0
const EDGE_BOTTOM_SHARE = 0.24
var game: Node
var marker: MeshInstance3D
## Named `material` so the browser shader warm-up finds it.
var material: ShaderMaterial
var edge_arrow: EdgeArrow

class EdgeArrow extends Control:
	var color := AMBER
	func _draw() -> void:
		var s := 15.0
		draw_colored_polygon(PackedVector2Array([Vector2(s,0),Vector2(-s*0.7,s*0.85),Vector2(-s*0.3,0),Vector2(-s*0.7,-s*0.85)]),color)

## The manual's amber glow on a new material, at the shader's default strength.
static func glow_material(priority: int = 10) -> ShaderMaterial:
	var glow := ShaderMaterial.new()
	glow.shader = GLOW
	glow.render_priority = priority
	glow.set_shader_parameter("glow_color",AMBER)
	return glow

func setup(workshop: Node) -> void:
	game = workshop
	# Same shader as every cue glow, so no extra compile; denser so it reads at range.
	material = glow_material(11)
	material.set_shader_parameter("dim_alpha",0.7)
	material.set_shader_parameter("bright_alpha",0.95)
	material.set_shader_parameter("rim_alpha",0.2)
	var cone = CylinderMesh.new()
	cone.top_radius = 0.42
	cone.bottom_radius = 0.0
	cone.height = 1.0
	cone.radial_segments = 16
	cone.rings = 1
	marker = MeshInstance3D.new()
	marker.mesh = cone
	marker.material_override = material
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
	if is_instance_valid(marker):marker.visible = false
	if is_instance_valid(edge_arrow):edge_arrow.visible = false

## One cone above `bounds` (all of a cue's targets), sized to the view so it reads
## at any range, hidden once the nearest point is in reach. Off-screen, the edge
## arrow points at it instead.
func point_at(bounds: AABB) -> void:
	clear()
	var camera: Camera3D = game.camera
	var eye := camera.global_position
	var top := Vector3(bounds.get_center().x,bounds.end.y,bounds.get_center().z)
	var height := maxf(MARKER_MIN_HEIGHT,2.0*eye.distance_to(top)*tan(deg_to_rad(camera.fov)*0.5)*MARKER_SCREEN_SHARE)
	var bob := (0.5-0.5*cos(Time.get_ticks_msec()*0.001*TAU/MARKER_BOB_SECONDS))*MARKER_BOB*height
	var point := top+Vector3.UP*(height*MARKER_GAP+bob)
	marker.global_transform = Transform3D(Basis.from_scale(Vector3.ONE*height),point+Vector3.UP*height*0.5)
	marker.visible = eye.distance_to(eye.clamp(bounds.position,bounds.end)) > game.REACH
	var rect := camera.get_viewport().get_visible_rect()
	var inset := Rect2(rect.position+Vector2.ONE*EDGE_MARGIN,rect.size-Vector2(2*EDGE_MARGIN,EDGE_MARGIN+rect.size.y*EDGE_BOTTOM_SHARE))
	# No arrow while any of the target, or the cone above it, is in view.
	var seen: Array[Vector3] = [point]
	for corner in 8:seen.append(bounds.get_endpoint(corner))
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

## World bounds of the visible meshes under `node` (and its own), or null.
static func bounds_of(node: Node3D) -> Variant:
	if not is_instance_valid(node) or not node.is_visible_in_tree():return null
	var meshes: Array = node.find_children("*","VisualInstance3D",true,false)
	if node is VisualInstance3D:meshes.append(node)
	var box: Variant = null
	for mesh in meshes:
		if not mesh.is_visible_in_tree():continue
		var part: AABB = mesh.global_transform*mesh.get_aabb()
		box = part if box == null else box.merge(part)
	return box

## Where a ray from the centre of `box` along `direction` leaves it.
static func edge_point(box: Rect2, direction: Vector2) -> Vector2:
	var center := box.get_center()
	var half := box.size*0.5
	var reach_x := half.x/absf(direction.x) if not is_zero_approx(direction.x) else INF
	var reach_y := half.y/absf(direction.y) if not is_zero_approx(direction.y) else INF
	return center+direction*minf(reach_x,reach_y)
