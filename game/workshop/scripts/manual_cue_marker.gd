extends Node3D
## The manual's one way of pointing at a target, shared by every cue: a held
## part's destinations and the controls a step asks for. A part- or control-sized
## glow is a few pixels from across the hangar, so one amber cone of constant
## screen size points at one exact place at any range, up close too, and an arrow
## at the screen edge points to it when it is off-screen. The cone stands off the
## place across the view, never in the line of sight, so it can't cover what the
## player aims at.
## The workshop owns one marker; each frame it is cleared, then each cue offers
## its target, and the held part's destinations (offered last) win.
## Its third form is the turn cue: when every destination faces away on a
## stand's work, dashes march round the stand's turn axis, just under the work,
## into an arrowhead, the short way TURN brings them round.
const GLOW = preload("res://scripts/manual_cue_glow.gdshader")
## The manual's cue amber: glows, contours, cone and arrow. The workshop's
## SNAP_DISTANT_COLOR (an aimed snap that would not place yet) is the same amber.
const AMBER = Color(1.0,0.78,0.12)
## The cone's height as a share of the view height.
const MARKER_SCREEN_SHARE = 0.05
## From the marked point to the cone's tip, in view heights: just clear of the
## thing there, never so close that it touches the crosshair on a small hole, and
## on a large thing's own face rather than far above the place on it.
const MARKER_GAP = 0.006
const CLEAR_MIN = 0.012
const CLEAR_MAX = 0.1
## The bob, in marker heights.
const MARKER_BOB = 0.2
const MARKER_BOB_SECONDS = 1.4
## How far inside the screen a place must be, in view heights, to go back from the
## edge arrow to the cone, and the cone from below its place (no room above) to above.
const SCREEN_HOLD = 0.04
## Another place takes the cone only once the player has gone this far, and is then
## this much nearer to it (metres): shifting on the spot never moves the cone.
const MOVED = 0.5
const CLOSER = 0.1
## The edge arrow, in view heights: its length, its dark rim and pale hairline
## (it reads on dark and bright walls), and its nudge towards the edge.
const EDGE_ARROW_SHARE = 0.085
const EDGE_RIM_SHARE = 0.008
const EDGE_NUDGE_SHARE = 0.012
const EDGE_NUDGE_SECONDS = 1.1
## What it keeps clear at the bottom: the pocket bar, the rope's and toasts' lines.
const EDGE_BOTTOM_SHARE = 0.215
## Turned this near straight away from the target (sideways over behind), the
## edge arrow keeps the side it showed.
const BEHIND_HOLD = 0.2
## The turn cue's arc: its span centred on the player's side, its dashes, the
## time one dash takes to march one place, and its tube as a share of its radius.
const ARC_SPAN_DEGREES = 150.0
const ARC_DASHES = 6
const ARC_MARCH_SECONDS = 0.7
const ARC_TUBE_SHARE = 0.06
var game: Node
var marker: MeshInstance3D
## Named `material` so the browser shader warm-up finds it.
var material: ShaderMaterial
var edge_arrow: EdgeArrow
## The point the cone or the edge arrow marks now, or null.
var pointed: Variant = null
## How each cue's last mark stood, so that nothing flips while the player shifts:
## "off" (the edge arrow), "below" (the cone under its place) and "right" (the edge
## arrow's side with the place behind). By cue, as two can point in one frame.
var _last: Dictionary = {}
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
	const DARK = Color(0.05,0.07,0.09)
	const PALE = Color(1.0,0.97,0.9)
	## Pointing right, 1 long, its middle at the origin.
	const SHAPE = [Vector2(0.5,0),Vector2(-0.12,0.44),Vector2(-0.12,0.19),Vector2(-0.5,0.19),Vector2(-0.5,-0.19),Vector2(-0.12,-0.19),Vector2(-0.12,-0.44)]
	var length := 0.0
	var rim := 0.0
	var _layers: Array = []
	## Fits the arrow to a view `height` pixels tall.
	func fit(height: float) -> void:
		if is_equal_approx(length,height*EDGE_ARROW_SHARE):return
		length = height*EDGE_ARROW_SHARE
		rim = height*EDGE_RIM_SHARE
		var body := PackedVector2Array(SHAPE.map(func(at):return at*length))
		_layers = [[Geometry2D.offset_polygon(body,rim*1.35,Geometry2D.JOIN_ROUND)[0],PALE],[Geometry2D.offset_polygon(body,rim,Geometry2D.JOIN_ROUND)[0],DARK],[body,AMBER]]
		queue_redraw()
	## From its middle to its furthest point, nudged or not.
	func reach() -> float:return length*0.5+rim*1.35
	func _draw() -> void:
		for layer in _layers:draw_colored_polygon(layer[0],layer[1])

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
	pointed = null
	if is_instance_valid(marker):marker.visible = false
	if is_instance_valid(edge_arrow):edge_arrow.visible = false

## The cone at the middle of `bounds`: one thing's box, never a group's.
func point_at(bounds: AABB, by: String = "") -> void:
	mark(bounds.get_center(),bounds,Transform3D.IDENTITY,by)

## The cone's tip at `point`, just clear of what is there (`box`, in `frame`), or
## the edge arrow towards it while it is off-screen or under the step panel.
## Neither shows before hint_ready(). `by` names the cue. The turn cue is left as it is.
func mark(point: Vector3, box: AABB = AABB(), frame: Transform3D = Transform3D.IDENTITY, by: String = "") -> void:
	_clear_pointer()
	if not hint_ready():return
	pointed = point
	var last: Dictionary = _last.get_or_add(by,{"off":false,"below":false})
	var camera: Camera3D = game.camera
	var rect := camera.get_viewport().get_visible_rect()
	var ahead := -(camera.global_transform.affine_inverse()*point).z
	var hold: float = rect.size.y*SCREEN_HOLD if last.off else 0.0
	last.off = true
	if ahead > 0.01:
		var screen := camera.unproject_position(point)
		last.off = not rect.grow(-hold).has_point(screen) or _hud_box("manual").grow(hold).has_point(screen)
		if not last.off:_stand(point,ahead,box,frame,screen,rect,last)
	if last.off:_lead_off_screen(point,ahead,rect,last)

## The cone above the point as the player sees it, or below where there is no
## room above. It lies across the view at the point's own depth, so it covers
## nothing on the line to it and its size on screen never changes.
func _stand(point: Vector3, ahead: float, box: AABB, frame: Transform3D, screen: Vector2, rect: Rect2, last: Dictionary) -> void:
	var axes: Basis = game.camera.global_basis.orthonormalized()
	var view := 2.0*ahead*tan(deg_to_rad(game.camera.fov)*0.5)
	var height := view*MARKER_SCREEN_SHARE
	var clear := _clearance(point,axes.y,box,frame,view)
	var top := screen-Vector2(0,(clear+height*(1.0+MARKER_BOB))/view*rect.size.y)
	var hold: float = rect.size.y*SCREEN_HOLD if last.below else 0.0
	last.below = top.y < rect.position.y+hold or _hud_box("manual").grow(hold).has_point(top)
	var up := axes.y
	if last.below:
		up = -axes.y
		clear = _clearance(point,up,box,frame,view)
	var bob := (0.5-0.5*cos(Time.get_ticks_msec()*0.001*TAU/MARKER_BOB_SECONDS))*MARKER_BOB*height
	marker.global_transform = Transform3D(Basis(up.cross(axes.z),up,axes.z)*height,point+up*(clear+bob+height*0.5))
	marker.visible = true

## From `point` to the cone's tip along `way`: out of `box` where the line leaves
## it, within CLEAR_MIN and CLEAR_MAX of a view `view` metres tall.
static func _clearance(point: Vector3, way: Vector3, box: AABB, frame: Transform3D, view: float) -> float:
	var inside := frame.affine_inverse()
	var from := inside*point
	var along := inside.basis*way
	# Where a line back in from far out meets the box.
	var edge: Variant = box.intersects_ray(from+along*100.0,-along)
	var leaves: float = (edge-from).dot(along)/along.length_squared() if edge is Vector3 else 0.0
	return clampf(leaves+view*MARKER_GAP,view*CLEAR_MIN,view*CLEAR_MAX)

func _lead_off_screen(point: Vector3, ahead: float, rect: Rect2, last: Dictionary) -> void:
	edge_arrow.fit(rect.size.y)
	var nudge := rect.size.y*EDGE_NUDGE_SHARE
	var margin := edge_arrow.reach()+nudge
	var inset := Rect2(rect.position+Vector2.ONE*margin,rect.size-Vector2(2.0*margin,2.0*margin+rect.size.y*EDGE_BOTTOM_SHARE))
	var heading := Vector2.RIGHT
	var at := Vector2.ZERO
	if ahead > 0.01:
		var direction: Vector2 = game.camera.unproject_position(point)-rect.get_center()
		if direction.length_squared() < 1e-6:direction = Vector2.DOWN
		at = edge_point(inset,direction)
		heading = direction.normalized()
		last.erase("right")
	else:
		# Behind the player, height says nothing about which way to turn: point
		# to the side to turn towards (right when straight behind), level with
		# the crosshair.
		var aside: float = (game.camera.global_transform.affine_inverse()*point).x
		if not last.has("right") or absf(aside) > -ahead*BEHIND_HOLD:last["right"] = aside >= 0
		at = Vector2(inset.end.x if last.right else inset.position.x,rect.get_center().y)
		if not last.right:heading = Vector2.LEFT
	# Keep the bearing, but slide the arrow along the edge clear of the HUD.
	var panel := _hud_box("manual")
	if panel.has_area():at = clear_panel(at,inset,panel,margin)
	var prompt := _hud_box("target_panel").grow(margin)
	if prompt.has_point(at):at.y = prompt.end.y if prompt.end.y <= inset.end.y else prompt.position.y
	edge_arrow.position = at+heading*nudge*sin(Time.get_ticks_msec()*0.001*TAU/EDGE_NUDGE_SECONDS)
	edge_arrow.rotation = heading.angle()
	edge_arrow.visible = true

## Where a HUD panel is on screen (the step panel, the aimed prompt), or an empty box far off it.
func _hud_box(id: String) -> Rect2:
	var hud = game.get("hud")
	var panel: Control = hud.get(id) if hud != null else null
	return panel.get_global_rect() if is_instance_valid(panel) and panel.is_visible_in_tree() else Rect2(-1e6,-1e6,0,0)

static func clear_panel(point: Vector2, inset: Rect2, panel: Rect2, room: float = 20.0) -> Vector2:
	var blocked := panel.grow(room)
	if not blocked.has_point(point):return point
	if is_equal_approx(point.x,inset.end.x) and blocked.end.y<=inset.end.y:
		return Vector2(point.x,blocked.end.y)
	return Vector2(blocked.position.x,inset.position.y)

## The one of `places` ({"key","point"}) to mark from `eye`: the nearest, and `last`
## (what this chose before: {"key","eye"}, kept up to date here) until the player has
## gone somewhere and another is nearer from there. {} for none.
static func pick(places: Array, last: Dictionary, eye: Vector3) -> Dictionary:
	var best := {}
	var held := {}
	for place in places:
		if best.is_empty() or eye.distance_squared_to(place.point) < eye.distance_squared_to(best.point):best = place
		if held.is_empty() and place.key == last.get("key",""):held = place
	if not held.is_empty():
		if eye.distance_to(last.eye) < MOVED:return held
		if eye.distance_to(held.point)-eye.distance_to(best.point) < CLOSER:best = held
	return take(best,last,eye)

## Marks `place` whatever is nearer: the one the player aims at.
static func take(place: Dictionary, last: Dictionary, eye: Vector3) -> Dictionary:
	last.key = place.get("key","")
	last.eye = eye
	return place

## Shows the turn cue round the axis `axis` through `pivot` (a stand's TURN
## axis), just under `work`, the arc centred on the player's side. Its dashes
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
	var start := atan2(-eye.z,eye.x)-way*span*0.5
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

## Bounds of the visible meshes under `node` (and its own), or null: in the world,
## or in `node`'s own axes, where a leaning thing's box stays tight.
static func bounds_of(node: Node3D, own_axes: bool = false) -> Variant:
	if not is_instance_valid(node) or not node.is_visible_in_tree():return null
	var frame := node.global_transform.affine_inverse() if own_axes else Transform3D.IDENTITY
	var meshes: Array = node.find_children("*","VisualInstance3D",true,false)
	if node is VisualInstance3D:meshes.append(node)
	var box: Variant = null
	for mesh in meshes:
		if not mesh.is_visible_in_tree():continue
		var part: AABB = frame*mesh.global_transform*mesh.get_aabb()
		box = part if box == null else box.merge(part)
	return box

## Where a ray from the centre of `box` along `direction` leaves it.
static func edge_point(box: Rect2, direction: Vector2) -> Vector2:
	var center := box.get_center()
	var half := box.size*0.5
	var reach_x := half.x/absf(direction.x) if not is_zero_approx(direction.x) else INF
	var reach_y := half.y/absf(direction.y) if not is_zero_approx(direction.y) else INF
	return center+direction*minf(reach_x,reach_y)
