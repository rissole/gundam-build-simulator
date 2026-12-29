extends Node3D
## The manual's one way of pointing at a target, shared by every cue: a held
## part's destinations and the controls a step asks for. A part- or control-sized
## glow is a few pixels from across the hangar, so one outlined amber arrow of
## constant screen size points at one exact place at any range, up close too, and a
## larger one at the screen edge leads to it when it is off-screen. The arrow stands
## beside the place on screen, never over it, so it can't cover what the player aims at.
## The workshop owns one marker; each frame it is cleared, then each cue offers
## its target, and the held part's destinations (offered last) win.
## Its third form is the turn cue: the same arrow bent round work on a workbench, its head
## going the way the near side has to (work_stands.gd point_way()).
const GLOW = preload("res://scripts/manual_cue_glow.gdshader")
## The manual's cue amber: glows, contours and arrows. The workshop's
## SNAP_DISTANT_COLOR (an aimed snap that would not place yet) is the same amber.
const AMBER = Color(1.0,0.78,0.12)
## The arrow's own colour once a click fits the part there: the workshop's
## SNAP_READY_COLOR, as the place it points at. A washer's own green is a few pixels.
const READY = Color(0.35,1.0,0.73)
## The arrow's length as a share of the view height, and its dark rim's width as a
## share of its length: the rim and a pale hairline round it part the arrow from the
## glow it points at, and from dark and bright walls.
const MARKER_SCREEN_SHARE = 0.056
const ARROW_RIM = 0.094
## The ways it may point, best first: down on the place, from its left, up from below.
const WAYS = [Vector2.DOWN,Vector2.RIGHT,Vector2.UP]
## From the marked point to the arrow's tip, in view heights: just clear of the
## thing there, never so close that it touches the crosshair on a small hole, and
## on a large thing's own face rather than far above the place on it.
const MARKER_GAP = 0.007
const CLEAR_MIN = 0.012
const CLEAR_MAX = 0.1
## The bob, in arrow lengths.
const MARKER_BOB = 0.15
const MARKER_BOB_SECONDS = 1.4
## How far inside the screen a place must be, in view heights, to go back from the
## edge arrow to the one over it, and that one back to a better way of pointing.
const SCREEN_HOLD = 0.04
## Another place takes the arrow only once the player has gone this far, and is then
## this much nearer to it (metres): shifting on the spot never moves the arrow.
const MOVED = 0.5
const CLOSER = 0.1
## The edge arrow, in view heights: its length and its nudge towards the edge.
const EDGE_ARROW_SHARE = 0.085
const EDGE_NUDGE_SHARE = 0.012
const EDGE_NUDGE_SECONDS = 1.1
## What it keeps clear at the bottom: the pocket bar, the rope's and toasts' lines.
const EDGE_BOTTOM_SHARE = 0.215
## Turned this near straight away from the target (sideways over behind), the
## edge arrow keeps the side it showed.
const BEHIND_HOLD = 0.2
## The turn cue: how far round it goes, how much of that lies before the point nearest the
## player (its head, just past that, points across their view and not away from them), and how
## long it is at least, in the arrow's lengths.
const ARC_SPAN = deg_to_rad(100.0)
const ARC_LEAD = 0.8
const ARC_LENGTH = 2.6
const ARC_POINTS = 24
## A spot to step to is to the side when it is this much of its way ahead or more.
const STEP_ASIDE = 0.4
## Seen edge on it would look straight: it is drawn leaning at least this far open.
const ARC_LEAN = deg_to_rad(28.0)
## A test holds the arrow still at its closest to the place with 0.
var bob_share := MARKER_BOB
var game: Node
## Over the place marked, and at the edge while that is off-screen.
var marker: Arrow
var edge_arrow: Arrow
## The point either arrow marks now, or null.
var pointed: Variant = null
## How each cue's last mark stood, so that nothing flips while the player shifts:
## "off" (the edge arrow), "way" (of WAYS) and "right" (the edge arrow's side with
## the place behind). By cue, as two can point in one frame.
var _last: Dictionary = {}
## The turn cue, and where it runs in the world, tail to tip.
var arc: BentArrow
var arc_line := PackedVector3Array()
## The mark: one outlined arrow, over a place or at the screen's edge.
class Arrow extends Control:
	const DARK = Color(0.05,0.07,0.09)
	const PALE = Color(1.0,0.97,0.9)
	## Pointing right, 1 long, its middle at the origin.
	const SHAPE = [Vector2(0.5,0),Vector2(-0.12,0.44),Vector2(-0.12,0.19),Vector2(-0.5,0.19),Vector2(-0.5,-0.19),Vector2(-0.12,-0.19),Vector2(-0.12,-0.44)]
	var length := 0.0
	var rim := 0.0
	var color := AMBER
	var _layers: Array = []
	func _init() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		visible = false
	func fit(long: float) -> void:
		if is_equal_approx(length,long):return
		length = long
		rim = long*ARROW_RIM
		_outline(PackedVector2Array(SHAPE.map(func(at):return at*length)))
	func _outline(body: PackedVector2Array) -> void:
		_layers = [[Geometry2D.offset_polygon(body,rim*1.35,Geometry2D.JOIN_ROUND)[0],PALE],[Geometry2D.offset_polygon(body,rim,Geometry2D.JOIN_ROUND)[0],DARK],[body,color]]
		queue_redraw()
	func paint(wanted: Color) -> void:
		if color == wanted:return
		color = wanted
		if not _layers.is_empty():_layers[-1][1] = color
		queue_redraw()
	## From its middle to its furthest point.
	func reach() -> float:return length*0.5+rim*1.35
	## What it covers on screen.
	func covers() -> Rect2:
		var box := Rect2(position,Vector2.ZERO)
		for at in _layers[0][0]:box = box.expand(get_transform()*at)
		return box
	func _draw() -> void:
		for layer in _layers:
			draw_colored_polygon(layer[0],layer[1])
			# Its edge again as a line: the browser smooths lines, not faces.
			var edge: PackedVector2Array = layer[0].duplicate()
			edge.append(edge[0])
			draw_polyline(edge,layer[1],1.0,true)

## The same arrow with its shaft along a line on screen.
class BentArrow extends Arrow:
	func bend(line: PackedVector2Array, long: float) -> void:
		length = long
		rim = long*ARROW_RIM
		var tip := line[-1]
		var neck := line.duplicate()
		var left := (SHAPE[0].x-SHAPE[1].x)*long
		while neck.size() > 2 and neck[-1].distance_to(neck[-2]) <= left:
			left -= neck[-1].distance_to(neck[-2])
			neck.remove_at(neck.size()-1)
		neck[-1] = neck[-1].move_toward(neck[-2],left)
		var ahead := neck[-1].direction_to(tip)
		var head := PackedVector2Array([tip,neck[-1]+ahead.orthogonal()*SHAPE[1].y*long,neck[-1]-ahead.orthogonal()*SHAPE[1].y*long])
		neck[-1] += ahead*rim
		var body := head
		for shaft in Geometry2D.offset_polyline(neck,SHAPE[2].y*long,Geometry2D.JOIN_ROUND,Geometry2D.END_BUTT):
			var whole := Geometry2D.merge_polygons(shaft,body)
			if whole.size() == 1:body = whole[0]
		_outline(body)

## The manual's amber glow on a new material, at the shader's default strength.
static func glow_material(priority: int = 10) -> ShaderMaterial:
	var glow := ShaderMaterial.new()
	glow.shader = GLOW
	glow.render_priority = priority
	glow.set_shader_parameter("glow_color",AMBER)
	return glow

func setup(workshop: Node) -> void:
	game = workshop
	# Over the world and under the HUD (layer 1); the edge arrow over it, so that no
	# panel dims it.
	arc = BentArrow.new()
	marker = Arrow.new()
	edge_arrow = Arrow.new()
	_on_layer(0,[arc,marker])
	_on_layer(2,[edge_arrow])

func _on_layer(layer: int, arrows: Array) -> void:
	var canvas := CanvasLayer.new()
	canvas.layer = layer
	add_child(canvas)
	for arrow in arrows:canvas.add_child(arrow)

func clear() -> void:
	_clear_pointer()
	if is_instance_valid(arc):arc.visible = false

func _clear_pointer() -> void:
	pointed = null
	if is_instance_valid(marker):marker.visible = false
	if is_instance_valid(edge_arrow):edge_arrow.visible = false

## The arrow at the middle of `bounds`: one thing's box, never a group's.
func point_at(bounds: AABB, by: String = "") -> void:
	mark(bounds.get_center(),bounds,Transform3D.IDENTITY,by)

## The arrow's tip at `point`, just clear of what is there (`box`, in `frame`), or
## the edge arrow towards it while it is off-screen or under the step panel.
## `by` names the cue. `whole` is all of the thing
## in the world, for one marked at a single point (a chain, a long lever): the arrow
## stands where it covers none of it, if it can. `ready`: a click fits the part now.
## Never beside the turn cue.
## `under`: rather from below, for a place the player has to crouch to.
func mark(point: Vector3, box: AABB = AABB(), frame: Transform3D = Transform3D.IDENTITY, by: String = "", whole: AABB = AABB(), ready: bool = false, under: bool = false) -> void:
	clear()
	pointed = point
	var last: Dictionary = _last.get_or_add(by,{"off":false,"way":0})
	var camera: Camera3D = game.camera
	var rect := camera.get_viewport().get_visible_rect()
	var ahead := -(camera.global_transform.affine_inverse()*point).z
	var hold: float = rect.size.y*SCREEN_HOLD if last.off else 0.0
	last.off = true
	if ahead > 0.01:
		var screen := camera.unproject_position(point)
		last.off = not rect.grow(-hold).has_point(screen) or _hud_box("manual").grow(hold).has_point(screen)
		if not last.off:
			marker.paint(READY if ready else AMBER)
			_stand(point,ahead,box,frame,screen,rect,last,_drawn(whole),under)
	if last.off:_lead_off_screen(point,ahead,rect,last)

## The arrow over the point as the player sees it, or beside or under it where there
## is no room. Its tip is just clear of the thing there, so it covers nothing of it,
## and its size on screen never changes.
func _stand(point: Vector3, ahead: float, box: AABB, frame: Transform3D, screen: Vector2, rect: Rect2, last: Dictionary, whole: Rect2, under: bool) -> void:
	marker.fit(rect.size.y*MARKER_SCREEN_SHARE)
	var axes: Basis = game.camera.global_basis.orthonormalized()
	var view := 2.0*ahead*tan(deg_to_rad(game.camera.fov)*0.5)
	var panel := _hud_box("manual")
	var others: Array[Rect2] = [_hud_box("target_panel"),_hud_box("pocket_bar","action_bar")]
	var bob := marker.length*bob_share
	var chosen := -1
	var middles: Array[Vector2] = []
	for i in WAYS.size():
		var out: Vector3 = axes.y*WAYS[i].y-axes.x*WAYS[i].x
		middles.append(screen-WAYS[i]*(_clearance(point,out,box,frame,view)/view*rect.size.y+marker.reach()))
	# Clear of the whole thing, the prompt and the pocket bar; if one is in every way, of
	# those two; at the least of the screen's edge and the step panel.
	for tries in (0 if under else 3):
		var kept_clear := whole if tries == 0 else Rect2()
		for i in WAYS.size():
			# Back to a better way only with room to spare.
			var hold: float = rect.size.y*SCREEN_HOLD if i < int(last.way) else 0.0
			var at := Rect2(middles[i],Vector2.ZERO)
			var room := at.grow(marker.reach()+bob+hold)
			if not rect.encloses(room) or panel.intersects(room):continue
			if tries < 2 and others.any(func(box):return box.intersects(room)):continue
			if kept_clear.intersection(at.grow(marker.length*0.5+hold)).get_area() > marker.length*marker.length*0.1:continue
			chosen = i
			break
		if chosen >= 0:break
	if under:
		# Up, whatever is there: beside the prompt or the step panel it steps aside.
		chosen = WAYS.find(Vector2.UP)
		middles[chosen] = _aside(middles[chosen],marker.reach()+bob,others+([panel] as Array[Rect2]),rect,last)
	chosen = maxi(chosen,0)
	last.way = chosen
	marker.position = middles[chosen]-WAYS[chosen]*bob*(0.5-0.5*cos(Time.get_ticks_msec()*0.001*TAU/MARKER_BOB_SECONDS))
	marker.rotation = WAYS[chosen].angle()
	marker.visible = true

## `middle` moved sideways off `boxes`, to the nearer side with room on screen; it stays on a side it took.
func _aside(middle: Vector2, room: float, boxes: Array[Rect2], rect: Rect2, last: Dictionary) -> Vector2:
	var inside := rect.grow(-room)
	middle = middle.clamp(inside.position,inside.end)
	var hit := boxes.filter(func(box):return box.has_area() and box.grow(room).has_point(middle))
	if hit.is_empty():
		last.erase("side")
		return middle
	var ways := [-1,1].map(func(side):
		var at := middle
		for tries in boxes.size():
			for box in boxes:
				if box.has_area() and box.grow(room).has_point(at):at.x = box.position.x-room-.5 if side < 0 else box.end.x+room+.5
		return at).filter(func(at):return inside.grow(.01).has_point(at))
	if ways.is_empty():return middle
	ways.sort_custom(func(a,b):return absf(a.x-middle.x) < absf(b.x-middle.x))
	for at in ways:
		if signf(at.x-middle.x) == last.get("side",0.0):return at
	last.side = signf(ways[0].x-middle.x)
	return ways[0]

## The edge arrow towards `point` besides the arrow that stands: something else to look at, out of view.
func lead_also(point: Vector3) -> void:
	if edge_arrow.visible:return
	_lead_off_screen(point,-(game.camera.global_transform.affine_inverse()*point).z,game.camera.get_viewport().get_visible_rect(),_last.get_or_add("also",{}))

## From `point` to the arrow's tip along `way`: out of `box` where the line leaves
## it, within CLEAR_MIN and CLEAR_MAX of a view `view` metres tall.
static func _clearance(point: Vector3, way: Vector3, box: AABB, frame: Transform3D, view: float) -> float:
	var inside := frame.affine_inverse()
	var from := inside*point
	var along := inside.basis*way
	# Where a line back in from far out meets the box.
	var edge: Variant = box.intersects_ray(from+along*100.0,-along)
	var leaves: float = (edge-from).dot(along)/along.length_squared() if edge is Vector3 else 0.0
	return clampf(leaves+view*MARKER_GAP,view*CLEAR_MIN,view*CLEAR_MAX)

## What `box` covers on screen; nothing for none, or while part of it is behind the camera.
func _drawn(box: AABB) -> Rect2:
	var camera: Camera3D = game.camera
	var result := Rect2()
	if box.has_surface():
		for i in 8:
			var corner := box.get_endpoint(i)
			if -(camera.global_transform.affine_inverse()*corner).z < 0.05:return Rect2()
			var at := camera.unproject_position(corner)
			result = Rect2(at,Vector2.ZERO) if i == 0 else result.expand(at)
	return result

func _lead_off_screen(point: Vector3, ahead: float, rect: Rect2, last: Dictionary) -> void:
	edge_arrow.fit(rect.size.y*EDGE_ARROW_SHARE)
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
	_at_edge(at,heading,inset,margin,nudge)

## The arrow to `spot` on the floor, where the player is to step: on it while it is in view, else
## at the edge, to the side they go. At their feet it is off the bottom, which would say "down".
func step_to(spot: Vector3) -> void:
	mark(spot,AABB(),Transform3D.IDENTITY,"step")
	if not edge_arrow.visible:return
	var basis: Basis = game.camera.global_basis
	var way: Vector3 = spot-game.camera.global_position
	var aside := way.dot(basis.x)
	if absf(aside) < absf(way.dot(basis.x.cross(Vector3.UP)))*STEP_ASIDE:return
	var rect: Rect2 = game.camera.get_viewport().get_visible_rect()
	var nudge := rect.size.y*EDGE_NUDGE_SHARE
	var margin := edge_arrow.reach()+nudge
	var inset := Rect2(rect.position+Vector2.ONE*margin,rect.size-Vector2(2.0*margin,2.0*margin+rect.size.y*EDGE_BOTTOM_SHARE))
	_at_edge(Vector2(inset.end.x if aside > 0 else inset.position.x,rect.get_center().y),Vector2.RIGHT*signf(aside),inset,margin,nudge)

func _at_edge(at: Vector2, heading: Vector2, inset: Rect2, margin: float, nudge: float) -> void:
	# Keep the bearing, but slide the arrow along the edge clear of the HUD.
	var panel := _hud_box("manual")
	if panel.has_area():at = clear_panel(at,inset,panel,margin)
	var prompt := _hud_box("target_panel").grow(margin)
	if prompt.has_point(at):at.y = prompt.end.y if prompt.end.y <= inset.end.y else prompt.position.y
	edge_arrow.position = at+heading*nudge*sin(Time.get_ticks_msec()*0.001*TAU/EDGE_NUDGE_SECONDS)
	edge_arrow.rotation = heading.angle()
	edge_arrow.visible = true

## Where a HUD panel is on screen (the step panel, the aimed prompt), or an empty box far off
## it. `inside`: the panel of the thing named (the pocket bar's).
func _hud_box(id: String, inside: String = "") -> Rect2:
	var hud = game.get("hud")
	var holder = hud.get(id) if hud != null else null
	var panel: Control = holder.get(inside) if holder != null and not inside.is_empty() else holder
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

## The turn cue: `radius` metres round the axis `end`, on the player's side of the work, out from
## its middle to `center`. `way` 1 leads the right-handed way about `end`, -1 the other, and
## it nudges that way as the edge arrow does. While it is on screen it stands alone: no arrow.
func turn_around(end: Vector3, center: Vector3, radius: float, way: float) -> void:
	var camera: Camera3D = game.camera
	var toward := center.direction_to(camera.global_position)
	var lean := asin(clampf(toward.dot(end.normalized()),-1.0,1.0))
	if absf(lean) < ARC_LEAN and end.cross(toward).length() > 0.01:
		# As it looks from the middle of the work, bulging outwards.
		lean = ARC_LEAN if lean > ARC_LEAN*0.5 else -ARC_LEAN
		end = end.slide(toward).normalized()*cos(lean)+toward*sin(lean)
	var up := end.normalized()*way
	var side := up.cross(Vector3.BACK if absf(up.dot(Vector3.BACK)) < 0.9 else Vector3.RIGHT).normalized()
	# Arc space: the turn axis is +Y; angle phi lies at (cos phi, 0, -sin phi).
	var frame := Basis(side,up,side.cross(up))
	var tall := camera.get_viewport().get_visible_rect().size.y
	var long := tall*MARKER_SCREEN_SHARE
	var away := maxf(camera.global_position.distance_to(center)-radius,0.1)
	var metres := 2.0*away*tan(deg_to_rad(camera.fov)*0.5)/tall
	radius = maxf(radius,ARC_LENGTH*long*metres/ARC_SPAN)
	# Seen along the axis, its lower side is the near one.
	var eye: Vector3 = frame.inverse()*(camera.global_position-center-camera.global_basis.y*radius*0.3)
	var nudge := tall*EDGE_NUDGE_SHARE*metres/radius*sin(Time.get_ticks_msec()*0.001*TAU/EDGE_NUDGE_SECONDS)
	var start := atan2(-eye.z,eye.x)-ARC_SPAN*ARC_LEAD+nudge
	var line := PackedVector2Array()
	arc_line.clear()
	for i in ARC_POINTS+1:
		var phi := start+ARC_SPAN*i/ARC_POINTS
		var at := center+frame*Vector3(cos(phi),0,-sin(phi))*radius
		arc_line.append(at)
		if -(camera.global_transform.affine_inverse()*at).z > 0.05:line.append(camera.unproject_position(at))
	arc.visible = line.size() == ARC_POINTS+1 and camera.get_viewport().get_visible_rect().has_point(line[roundi(ARC_POINTS*ARC_LEAD)])
	if not arc.visible:return
	arc.bend(line,long)
	_clear_pointer()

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
