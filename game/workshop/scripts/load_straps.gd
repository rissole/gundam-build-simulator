extends MultiMeshInstance3D
## Flat webbing round a load that has no eyes: one strap for every long or flat part, whatever hangs it (floor_hoist.gd,
## beam_sling.gd). Each strap is laid along its way as flat pieces.
const WIDE := .05
const THICK := .006
const SEGMENTS := 8
const COLOUR := Color("c9952c")

func setup(game: Node, count: int) -> void:
	name = "Straps"
	multimesh = MultiMesh.new();multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.mesh = BoxMesh.new();multimesh.instance_count = count*SEGMENTS
	material_override = game.material(COLOUR,.92)

## From `top` round the corners `over` of a load's section, in the plane they lie in, and back up to `top`. `flat` puts a
## point in that plane, its y up; `back` takes it out again.
static func round_section(top: Vector3, over: Array, flat: Callable, back: Callable) -> PackedVector3Array:
	var points := PackedVector2Array([flat.call(top)])
	for corner in over:points.append(flat.call(corner))
	# Convex and closed: turned so that it begins where the strap hangs.
	var hull := Geometry2D.convex_hull(points);hull.remove_at(hull.size()-1)
	var first := 0
	for i in hull.size():
		if hull[i].y > hull[first].y:first = i
	var result := PackedVector3Array()
	for i in hull.size()+1:result.append(back.call(hull[(first+i)%hull.size()]))
	return result

static func length(way: PackedVector3Array) -> float:
	var sum := 0.0
	for i in range(1,way.size()):sum += way[i-1].distance_to(way[i])
	return sum

## Strap `n` along the first `long` metres of the way, its width along `across`; the rest unseen.
func lay(n: int, way: PackedVector3Array, across: Vector3, long: float = INF) -> void:
	for i in SEGMENTS:
		var piece := Transform3D(Basis.from_scale(Vector3.ZERO),way[0] if not way.is_empty() else Vector3.ZERO)
		if i+1 < way.size() and long > .001:
			var along := way[i+1]-way[i];var part := minf(long,along.length())
			if part > .001:
				var up := along.normalized()
				piece = Transform3D(Basis(across*WIDE,up*(part+THICK),across.cross(up)*THICK),way[i]+up*part/2)
			long -= part
		multimesh.set_instance_transform(n*SEGMENTS+i,piece)
