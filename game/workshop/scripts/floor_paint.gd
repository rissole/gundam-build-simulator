extends RefCounted
## Paint on the hangar floor (design/game/workshop-look/kit.md, "Floor paint"):
## lines, hazard bands and arrows as one flat lit mesh, never a slab to step on.
const RigKit = preload("res://scripts/rig_kit.gd")
const LINE := .10
const BAND := .20
const LIFT := .0035

## A machine's parking place, `half` its half size: a yellow border with a hazard
## band across both ends and an arrow beyond the end the machine's front faces (-Z).
static func parking(half: Vector2) -> ArrayMesh:
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	surface.set_normal(Vector3.UP)
	for x in [-1,1]:_flat(surface,[Vector2(x*half.x-LINE/2,-half.y),Vector2(x*half.x+LINE/2,-half.y),Vector2(x*half.x+LINE/2,half.y),Vector2(x*half.x-LINE/2,half.y)],"moving")
	for z in [-1,1]:_hazard(surface,Rect2(-half.x-LINE/2,z*half.y+(0.0 if z>0 else -BAND),half.x*2+LINE,BAND))
	var tip := -half.y-BAND-.62
	_flat(surface,[Vector2(0,tip),Vector2(.24,tip+.28),Vector2(-.24,tip+.28)],"moving")
	_flat(surface,[Vector2(-.08,tip+.28),Vector2(.08,tip+.28),Vector2(.08,tip+.52),Vector2(-.08,tip+.52)],"moving")
	surface.index()
	return surface.commit()

static func _hazard(surface: SurfaceTool, rect: Rect2) -> void:
	_flat(surface,[rect.position,Vector2(rect.end.x,rect.position.y),rect.end,Vector2(rect.position.x,rect.end.y)],"moving")
	# Black stripes at 45 degrees, one hand wide, cut off at the band's ends.
	var stripe := .14
	var x := rect.position.x-rect.size.y
	while x<rect.end.x:
		var poly := PackedVector2Array([Vector2(x+rect.size.y,rect.position.y),Vector2(x+rect.size.y+stripe,rect.position.y),Vector2(x+stripe,rect.end.y),Vector2(x,rect.end.y)])
		for piece in Geometry2D.intersect_polygons(poly,PackedVector2Array([rect.position,Vector2(rect.end.x,rect.position.y),rect.end,Vector2(rect.position.x,rect.end.y)])):
			var points := Array(piece)
			if Geometry2D.is_polygon_clockwise(piece):points.reverse()
			_flat(surface,points,"stripe",.0006)
		x += stripe*2

## A convex patch, given clockwise as seen from above with -Z up the page.
static func _flat(surface: SurfaceTool, points: Array, role: String, over: float = 0.0) -> void:
	surface.set_color(RigKit.color(role))
	for i in range(1,points.size()-1):
		for point in [points[0],points[i],points[i+1]]:
			surface.set_uv(point)
			surface.add_vertex(Vector3(point.x,LIFT+over,point.y))
