extends RefCounted
## Gaps between drawn rig pieces (platform_kit.gd "platform_kit_pieces") and
## collision shapes, as convex solids in world space: a box, a shaped plate
## from its outline (its convex hull), a tube as a 16-sided bar round its
## circle. `gap` is the widest separation found on the solids' face and edge
## axes: exact where two faces, a face and a corner, or two edges are nearest,
## and never more than the true gap. Negative: they overlap by about that much.
const PlatformKit = preload("res://scripts/platform_kit.gd")

## A convex solid: {id, node, points (world), normals, edges, aabb}.
static func solid(id: String, points: PackedVector3Array, normals: Array, edges: Array, node: Node = null) -> Dictionary:
	var box := AABB(points[0],Vector3.ZERO)
	for p in points:box = box.expand(p)
	return {"id":id,"node":node,"points":points,"normals":normals,"edges":edges,"aabb":box}

static func box(id: String, xf: Transform3D, size: Vector3, node: Node = null) -> Dictionary:
	var points := PackedVector3Array()
	for sx in [-.5,.5]:
		for sy in [-.5,.5]:
			for sz in [-.5,.5]:points.append(xf*Vector3(size.x*sx,size.y*sy,size.z*sz))
	var axes: Array = [xf.basis.x.normalized(),xf.basis.y.normalized(),xf.basis.z.normalized()]
	return solid(id,points,axes,axes,node)

## A plate `width` thick about `xf`'s z, shaped by `outline` in its x, y.
static func plate(id: String, xf: Transform3D, outline: PackedVector2Array, width: float, node: Node = null) -> Dictionary:
	var hull: PackedVector2Array = Geometry2D.convex_hull(outline)
	if hull.size()>1 and hull[0].is_equal_approx(hull[hull.size()-1]):hull.remove_at(hull.size()-1)
	var points := PackedVector3Array();var normals: Array = [xf.basis.z.normalized()];var edges: Array = [xf.basis.z.normalized()]
	for k in hull.size():
		var p: Vector2 = hull[k];var q: Vector2 = hull[(k+1)%hull.size()]
		points.append(xf*Vector3(p.x,p.y,-width/2));points.append(xf*Vector3(p.x,p.y,width/2))
		var edge: Vector2 = q-p
		if edge.length()<1e-6:continue
		normals.append((xf.basis*Vector3(edge.y,-edge.x,0)).normalized())
		edges.append((xf.basis*Vector3(edge.x,edge.y,0)).normalized())
	return solid(id,points,normals,edges,node)

## A round bar along `xf`'s y: `size` is its box (2r, length, 2r).
static func bar(id: String, xf: Transform3D, size: Vector3, node: Node = null) -> Dictionary:
	var outline := PackedVector2Array();var r: float = size.x/2/cos(PI/16)
	for k in 16:outline.append(Vector2(cos(TAU*k/16),sin(TAU*k/16))*r)
	# The plate's z is the bar's y.
	return plate(id,xf*Transform3D(Basis(Vector3.RIGHT,Vector3.BACK,Vector3.DOWN),Vector3.ZERO),outline,size.y,node)

## Every drawn piece under `roots`, where it stands now.
static func pieces(roots: Array) -> Array:
	var out: Array = []
	for root in roots:
		for node in [root]+root.find_children("*","Node3D",true,false):
			if not node.has_meta("platform_kit_pieces") or not node.is_visible_in_tree():continue
			var at: Transform3D = node.global_transform
			for piece in PlatformKit.pieces_of(node):
				if piece.has("outline"):out.append(plate(piece.id,at*piece.outline.xf,piece.outline.points,piece.outline.width,node))
				elif piece.get("round",false):out.append(bar(piece.id,at*piece.xf,piece.size,node))
				else:out.append(box(piece.id,at*piece.xf,piece.size,node))
	return out

## The collision shapes under `root` (a build's parts): boxes as they are, any
## other shape as its bounding box.
static func shapes(root: Node, id: String) -> Array:
	var out: Array = []
	for node in [root]+root.find_children("*","CollisionShape3D",true,false):
		if not node is CollisionShape3D or node.disabled or node.shape==null:continue
		var shape: Shape3D = node.shape
		if shape is BoxShape3D:out.append(box(id,node.global_transform,shape.size,node))
		else:
			var bounds: AABB = shape.get_debug_mesh().get_aabb()
			out.append(box(id,node.global_transform*Transform3D(Basis.IDENTITY,bounds.get_center()),bounds.size,node))
	return out

static func _span(points: PackedVector3Array, axis: Vector3) -> Vector2:
	var lo := INF;var hi := -INF
	for p in points:
		var d: float = p.dot(axis)
		lo = minf(lo,d);hi = maxf(hi,d)
	return Vector2(lo,hi)

static func gap(a: Dictionary, b: Dictionary) -> float:
	var axes: Array = a.normals.duplicate();axes.append_array(b.normals)
	for ea: Vector3 in a.edges:
		for eb: Vector3 in b.edges:
			var cross: Vector3 = ea.cross(eb)
			if cross.length_squared()>1e-8:axes.append(cross.normalized())
	var best := -INF
	for axis: Vector3 in axes:
		var sa: Vector2 = _span(a.points,axis);var sb: Vector2 = _span(b.points,axis)
		best = maxf(best,maxf(sb.x-sa.y,sa.x-sb.y))
	return best

## The nearest pair between two sets within `reach`: {gap, a, b} (gap INF and
## empty ids when none is that near). `skip.call(a,b)` true leaves a pair out.
static func nearest(first: Array, second: Array, reach: float = .1, skip: Callable = Callable()) -> Dictionary:
	var best := {"gap":INF,"a":"","b":""}
	for a: Dictionary in first:
		var near: AABB = a.aabb.grow(reach)
		for b: Dictionary in second:
			if not near.intersects(b.aabb):continue
			if skip.is_valid() and skip.call(a,b):continue
			var d: float = gap(a,b)
			if d<best.gap:best = {"gap":d,"a":a.id,"b":b.id}
	return best
