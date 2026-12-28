extends Node3D
## The manual's one way of pointing at a target from afar, shared by every cue: a
## held part's destinations and the controls a step asks for. A part- or
## control-sized glow is a few pixels from across the hangar, so one amber cone
## of constant screen size hovers above the target until the player is in reach,
## and an arrow at the screen edge points to it when it is off-screen.
## The workshop owns one marker; each frame it is cleared, then each cue offers
## its target, and the held part's destinations (offered last) win.
## Its third form is the turn cue: when every destination faces away on a
## stand's work, dashes march round the stand's turn axis, just under the work,
## into an arrowhead, the short way TURN brings them round.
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
## The turn cue's arc: its span centred on the player's side, its dashes, the
## time one dash takes to march one place, and its tube as a share of its radius.
const ARC_SPAN_DEGREES = 100.0
## How much of the arc lies before the point nearest the player: its head, just past that,
## points across their view and not away from them.
const ARC_LEAD = .8
const ARC_DASHES = 5
const ARC_MARCH_SECONDS = 0.7
const ARC_TUBE_SHARE = 0.06
var game: Node
var marker: MeshInstance3D
## Named `material` so the browser shader warm-up finds it.
var material: ShaderMaterial
var edge_arrow: EdgeArrow
## The turn cue, built from the cone's own primitive meshes and material.
var arc: Node3D
var arc_dashes: Array[MeshInstance3D] = []
var arc_head: MeshInstance3D
## Delayed hints: where a cue declares a delay (manual_progress.hint_delay()), the
## cone and edge arrow wait until the player has made no progress for that many
## seconds of play; any change in the cue's target or objective restarts the wait.
## Glows and the turn arc stay immediate. 0 shows them at once.
var hint_delay := 0.0
var _hint_key := ""
var _hint_idle := 0.0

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
	arc = Node3D.new()
	arc.visible = false
	add_child(arc)
	var dash := CylinderMesh.new()
	dash.radial_segments = 8
	dash.rings = 1
	for i in ARC_DASHES:
		var piece := MeshInstance3D.new()
		piece.mesh = dash
		piece.material_override = material
		piece.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		arc.add_child(piece)
		arc_dashes.append(piece)
	# A cone like the marker's, its tip at its own -Y.
	var head := CylinderMesh.new()
	head.bottom_radius = 0.0
	head.radial_segments = 12
	head.rings = 1
	arc_head = MeshInstance3D.new()
	arc_head.mesh = head
	arc_head.material_override = material
	arc_head.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	arc.add_child(arc_head)

## Called once a frame of play with the current cue's progress key and delay.
func hold_hints(key: String, delay: float, delta: float) -> void:
	if key != _hint_key:
		_hint_key = key
		_hint_idle = 0.0
	else:_hint_idle += delta
	hint_delay = delay

## Whether the cone and edge arrow may show now.
func hint_ready() -> bool:
	return hint_delay <= 0.0 or _hint_idle >= hint_delay

func clear() -> void:
	_clear_pointer()
	if is_instance_valid(arc):arc.visible = false

func _clear_pointer() -> void:
	if is_instance_valid(marker):marker.visible = false
	if is_instance_valid(edge_arrow):edge_arrow.visible = false

## One cone above `bounds` (all of a cue's targets), sized to the view so it reads
## at any range, hidden once the nearest point is in reach. Off-screen, the edge
## arrow points at it instead. Neither shows before hint_ready(). The turn cue is
## left as it is.
func point_at(bounds: AABB) -> void:
	_clear_pointer()
	if not hint_ready():return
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
	# Keep the bearing, but slide the arrow along the edge clear of the HUD.
	var hud = game.get("hud")
	var panel: Control = hud.get("manual") if hud != null else null
	if is_instance_valid(panel) and panel.is_visible_in_tree():
		edge_arrow.position = clear_panel(edge_arrow.position,inset,panel.get_global_rect())
	edge_arrow.visible = true

static func clear_panel(point: Vector2, inset: Rect2, panel: Rect2) -> Vector2:
	var blocked := panel.grow(20)
	if not blocked.has_point(point):return point
	if is_equal_approx(point.x,inset.end.x) and blocked.end.y<=inset.end.y:
		return Vector2(point.x,blocked.end.y)
	return Vector2(blocked.position.x,inset.position.y)

## Shows the turn cue round the axis `axis` through `pivot` (the middle of a workbench's
## hold), just under `work`, the arc on the player's side. Its dashes
## march into the arrowhead the positive way about `axis` when `direction` >= 0.
func turn_around(axis: Vector3, pivot: Vector3, work: AABB, direction: float) -> void:
	var up := axis.normalized()
	var low := INF
	var reach := 0.0
	for corner in 8:
		var offset := work.get_endpoint(corner)-pivot
		var along := offset.dot(up)
		low = minf(low,along)
		reach = maxf(reach,(offset-up*along).length())
	# A box's corners overstate a round work's reach.
	var radius := clampf(reach*0.8,0.12,1.5)
	var tube := clampf(radius*ARC_TUBE_SHARE,0.01,0.03)
	var side := up.cross(Vector3.BACK) if absf(up.dot(Vector3.BACK)) < 0.9 else up.cross(Vector3.RIGHT)
	side = side.normalized()
	# Arc space: the turn axis is +Y; angle phi lies at (cos phi, 0, -sin phi).
	var frame := Basis(side,up,side.cross(up))
	var center := pivot+up*(low-tube*3.0-0.02)
	var eye: Vector3 = frame.inverse()*(game.camera.global_position-center)
	var way := -1.0 if direction < 0 else 1.0
	var span := deg_to_rad(ARC_SPAN_DEGREES)
	var start := atan2(-eye.z,eye.x)-way*span*ARC_LEAD
	var spacing := span/ARC_DASHES
	var dash := arc_dashes[0].mesh as CylinderMesh
	var length := radius*spacing*0.55
	if not is_equal_approx(dash.top_radius,tube) or not is_equal_approx(dash.height,length):
		dash.top_radius = tube
		dash.bottom_radius = tube
		dash.height = length
	var head := arc_head.mesh as CylinderMesh
	if not is_equal_approx(head.top_radius,tube*2.6):
		head.top_radius = tube*2.6
		head.height = tube*6.0
	var march := fmod(Time.get_ticks_msec()*0.001/ARC_MARCH_SECONDS,1.0)
	for i in ARC_DASHES:
		var travelled := (i+march)*spacing
		var piece := arc_dashes[i]
		# A dash marching into the head gives way to it.
		piece.visible = travelled+spacing*0.275 <= span
		if piece.visible:piece.global_transform = _on_arc(frame,center,radius,start+way*travelled,way,1.0)
	var tip := _on_arc(frame,center,radius,start+way*span,way,-1.0)
	# The cone's base sits on the arc's end; its tip leads along the way round.
	tip.origin += tip.basis.y.normalized()*-head.height*0.5
	arc_head.global_transform = tip
	arc.visible = true

## A pose on the arc at angle `phi`: its +Y along the way round (`flip` -1
## turns it back, for the cone whose tip is its -Y), its +X outward.
static func _on_arc(frame: Basis, center: Vector3, radius: float, phi: float, way: float, flip: float) -> Transform3D:
	var outward := Vector3(cos(phi),0,-sin(phi))
	var along := Vector3(-sin(phi),0,-cos(phi))*way*flip
	return Transform3D(frame*Basis(outward,along,outward.cross(along)),center+frame*(outward*radius))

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
