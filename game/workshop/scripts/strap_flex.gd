extends RefCounted
## Flex the original spring strip. Map each vertex by its distance along the
## closed centreline to the same distance on the open one, keeping both eye
## centres on their hinge pins. Both halves use the same local drawing.
var closed := PackedVector3Array()
var opened := PackedVector3Array()
var length := PackedFloat32Array()
var meshes := {}

func _init(spec: Dictionary) -> void:
	for p in spec.closed_path:closed.append(AssemblyRuntime.vec(p))
	for p in spec.open_path:opened.append(AssemblyRuntime.vec(p))
	length.append(0.0)
	for i in opened.size()-1:length.append(length[i]+opened[i].distance_to(opened[i+1]))

func _mapped(point: Vector3) -> Vector3:
	var nearest := INF
	var shift := Vector3.ZERO
	var start := 0.0
	for i in closed.size()-1:
		var chord := closed[i+1]-closed[i]
		var along := clampf((point-closed[i]).dot(chord)/chord.length_squared(),0,1)
		var projected := closed[i]+along*chord
		var d := point.distance_squared_to(projected)
		if d < nearest:
			var distance := start+along*chord.length()
			var j := clampi(length.bsearch(distance)-1,0,length.size()-2)
			var t := inverse_lerp(length[j],length[j+1],distance)
			shift = opened[j].lerp(opened[j+1],t)-projected
			nearest = d
		start += chord.length()
	# Each knuckle and its bore move rigidly with the corresponding pin.
	if point.distance_to(closed[0]) < .04:shift = opened[0]-closed[0]
	elif point.distance_to(closed[-1]) < .04:shift = opened[-1]-closed[-1]
	return point+shift

func _flex_mesh(rest: Mesh) -> ArrayMesh:
	if meshes.has(rest):return meshes[rest]
	var mesh := ArrayMesh.new()
	mesh.add_blend_shape("Spread")
	mesh.blend_shape_mode = Mesh.BLEND_SHAPE_MODE_NORMALIZED
	for index in rest.get_surface_count():
		var original := rest.surface_get_arrays(index)
		var shape := []
		shape.resize(Mesh.ARRAY_MAX)
		for key in [Mesh.ARRAY_VERTEX,Mesh.ARRAY_NORMAL,Mesh.ARRAY_TANGENT]:shape[key] = original[key]
		var points: PackedVector3Array = original[Mesh.ARRAY_VERTEX].duplicate()
		for i in points.size():points[i] = _mapped(points[i])
		shape[Mesh.ARRAY_VERTEX] = points
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,original,[shape])
		mesh.surface_set_material(index,rest.surface_get_material(index))
	meshes[rest] = mesh
	return mesh

func apply(node: MeshInstance3D, fraction: float) -> void:
	if fraction==0.0:
		if node.has_meta("strap_rest"):
			node.mesh = node.get_meta("strap_rest")
			node.remove_meta("strap_rest")
			node.remove_meta("moving_solids")
		return
	if not node.has_meta("strap_rest"):
		node.set_meta("strap_rest",node.mesh)
		node.mesh = _flex_mesh(node.mesh)
	node.set_blend_shape_value(0,fraction)
	var boxes := []
	for i in closed.size()-1:
		var a := closed[i].lerp(opened[i],fraction)
		var b := closed[i+1].lerp(opened[i+1],fraction)
		var mid := (a+b)*.5
		boxes.append({"type":"box","position":[mid.x,mid.y,mid.z],"size":[a.distance_to(b),.048,.003],
			"rotation_degrees":[0,rad_to_deg(atan2(a.z-b.z,b.x-a.x)),0]})
	node.set_meta("moving_solids",boxes)
