extends RefCounted
## Detect overlapping, same-facing coplanar mesh surfaces that can z-fight.
## Uses rendered triangles rather than box extents; contact on opposite faces and
## triangle edges is allowed. Different surfaces inside one node are not compared.

## `kept` carries each mesh's triangles from one call to the next: only a mesh
## that moved or changed since is read again.
static func inspect(meshes: Array[MeshInstance3D], plane_tolerance: float = 0.00025, min_overlap_area: float = 0.000001,
		kept: Dictionary = {}) -> Array[Dictionary]:
	assert(plane_tolerance >= 0.0 and min_overlap_area >= 0.0)
	# Boxes decide only which triangles are worth comparing, so they are a hair too big.
	var reach := plane_tolerance + 0.00001
	var geometry: Array[Dictionary] = []
	var occluders: Array[Dictionary] = []
	for instance in meshes:
		if not is_instance_valid(instance) or instance.mesh == null or not _visible(instance):
			continue
		var data := _placed(instance, kept)
		geometry.append(data)
		if instance.mesh is BoxMesh and _opaque_box(instance):
			var pose: Transform3D = data.pose
			if absf(pose.basis.determinant()) > 1e-12:
				occluders.append({"instance": instance, "inverse": pose.affine_inverse(),
					"half_size": instance.mesh.size.abs() * 0.5})
	# Sweep the widest world axis so distant meshes never reach triangle tests.
	var whole := AABB()
	for i in range(geometry.size()):
		whole = geometry[i].box if i == 0 else whole.merge(geometry[i].box)
	var axis := whole.size.max_axis_index()
	geometry.sort_custom(func(a, b): return a.box.position[axis] < b.box.position[axis])
	var findings: Array[Dictionary] = []
	for i in range(geometry.size()):
		var a: Dictionary = geometry[i]
		var a_box: AABB = a.box.grow(reach)
		for j in range(i + 1, geometry.size()):
			var b: Dictionary = geometry[j]
			if b.box.position[axis] > a_box.end[axis]:
				break
			if a.instance == b.instance or not a_box.intersects(b.box):
				continue
			_read(a)
			_read(b)
			var evidence: Dictionary = {}
			var total_area := 0.0
			var pair_count := 0
			var shared: AABB = a_box.intersection(b.box.grow(reach))
			for group in a.groups:
				if not shared.intersects(group.box):
					continue
				var nearby := _nearby_triangles(shared.intersection(group.box.grow(reach)), b)
				if nearby.is_empty():
					continue
				for ta in group.triangles:
					var ta_box: AABB = ta.box
					if not shared.intersects(ta_box):
						continue
					ta_box = ta_box.grow(reach)
					var normal: Vector3 = ta.normal
					for tb in nearby:
						if normal.dot(tb.normal) < 0.9999 or not ta_box.intersects(tb.box):
							continue
						var depth := _plane_separation(ta, tb)
						if depth > plane_tolerance:
							continue
						var intersection := _intersection(ta.vertices, tb.vertices, ta.normal)
						var area: float = intersection.area
						if area <= min_overlap_area:
							continue
						if _occluded(intersection.polygon, ta, tb, a.instance, b.instance, occluders, plane_tolerance):
							continue
						pair_count += 1
						total_area += area
						if evidence.is_empty() or area > evidence.overlap_area:
							evidence = {
								"path_a": a.path, "path_b": b.path,
								"position_a": a.position, "position_b": b.position,
								"normal_a": ta.normal, "normal_b": tb.normal,
								"surface_a": ta.surface, "surface_b": tb.surface,
								"triangle_a": ta.triangle, "triangle_b": tb.triangle,
								"vertices_a": ta.vertices, "vertices_b": tb.vertices,
								"overlap_area": area, "depth_separation": depth,
							}
			if not evidence.is_empty():
				evidence["total_overlap_area"] = total_area
				evidence["triangle_pair_count"] = pair_count
				findings.append(evidence)
	return findings

## One mesh's triangles where it stands: vertices, normal, box, surface and index.
static func triangles(instance: MeshInstance3D) -> Array[Dictionary]:
	var data := _placed(instance, {})
	_read(data)
	var result: Array[Dictionary] = []
	for group in data.groups:
		result.append_array(group.triangles)
	return result

# Authored meshes concatenate small fittings into large surfaces. Keep adjacent
# triangles together and reject only whole groups outside the other bounds.
static func _groups(triangles: Array[Dictionary]) -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	const BATCH = 24
	for i in range(0,triangles.size(),BATCH):
		var batch = triangles.slice(i,i+BATCH)
		var box: AABB = batch[0].box
		for triangle in batch:
			box = box.merge(triangle.box)
		result.append({"triangles":batch,"box":box})
	return result

static func _nearby_triangles(within: AABB, other: Dictionary) -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	for candidate in other.groups:
		if within.intersects(candidate.box):
			for triangle in candidate.triangles:
				if within.intersects(triangle.box):
					result.append(triangle)
	return result

## The mesh where it stands, its triangles still unread (`_read`).
static func _placed(instance: MeshInstance3D, kept: Dictionary) -> Dictionary:
	# Reading global_transform outside a scene tree emits an engine error.
	var pose := instance.global_transform if instance.is_inside_tree() else _detached_transform(instance)
	var mesh: Mesh = instance.mesh
	# A box mesh can be resized where it stands, so its size counts too.
	var shape := [mesh, mesh.get_aabb(), mesh.get_surface_count()]
	var last: Dictionary = kept.get(instance, {})
	if not last.is_empty() and last.pose == pose and last.shape == shape:
		return last
	var data := {"instance": instance, "mesh": mesh, "shape": shape, "pose": pose, "box": (pose * mesh.get_aabb()).grow(0.001), "groups": null,
		"path": str(instance.get_path()) if instance.is_inside_tree() else str(instance.name), "position": pose.origin}
	# A mesh may state a box of its own for culling, which its triangles can leave.
	if mesh.get("custom_aabb") is AABB and mesh.get("custom_aabb") != AABB():
		_read(data)
		data.box = data.groups[0].box if not data.groups.is_empty() else AABB(pose.origin, Vector3.ZERO)
		for group in data.groups:
			data.box = data.box.merge(group.box)
	kept[instance] = data
	return data

static func _read(data: Dictionary) -> void:
	if data.groups != null:
		return
	var pose: Transform3D = data.pose
	var mesh: Mesh = data.mesh
	var triangles: Array[Dictionary] = []
	var orientation := -1.0 if pose.basis.determinant() >= 0.0 else 1.0
	for surface in range(mesh.get_surface_count()):
		var primitive := Mesh.PRIMITIVE_TRIANGLES
		if mesh is ArrayMesh:
			primitive = mesh.surface_get_primitive_type(surface)
		if primitive != Mesh.PRIMITIVE_TRIANGLES and primitive != Mesh.PRIMITIVE_TRIANGLE_STRIP:
			continue
		var arrays := mesh.surface_get_arrays(surface)
		if arrays.is_empty() or arrays[Mesh.ARRAY_VERTEX] == null:
			continue
		var vertices: PackedVector3Array = pose * (arrays[Mesh.ARRAY_VERTEX] as PackedVector3Array)
		var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX] if arrays[Mesh.ARRAY_INDEX] != null else PackedInt32Array()
		var indexed := not indices.is_empty()
		var count := indices.size() if indexed else vertices.size()
		var step := 3 if primitive == Mesh.PRIMITIVE_TRIANGLES else 1
		for start in range(0, count - 2, step):
			var first := start
			var second := start + 1
			if step == 1 and start % 2 == 1:
				first = start + 1
				second = start
			var p0 := vertices[indices[first] if indexed else first]
			var p1 := vertices[indices[second] if indexed else second]
			var p2 := vertices[indices[start + 2] if indexed else start + 2]
			var cross := (p1 - p0).cross(p2 - p0)
			if cross.length_squared() <= 1e-20:
				continue
			triangles.append({"vertices": PackedVector3Array([p0, p1, p2]), "normal": cross.normalized() * orientation,
				"surface": surface, "triangle": start / step, "box": AABB(p0, Vector3.ZERO).expand(p1).expand(p2)})
	data.groups = _groups(triangles)

static func _visible(instance: MeshInstance3D) -> bool:
	if instance.is_inside_tree():
		return instance.is_visible_in_tree()
	var node: Node = instance
	while node != null:
		if node is Node3D and not node.visible:
			return false
		node = node.get_parent()
	return true

static func _opaque_box(instance: MeshInstance3D) -> bool:
	var material := instance.get_active_material(0)
	# Unknown shaders may discard pixels or displace vertices. Default material is
	# opaque; built-in transparent/alpha-scissored materials cannot prove coverage.
	return material == null or (material is StandardMaterial3D
		and material.transparency == BaseMaterial3D.TRANSPARENCY_DISABLED)

static func _occluded(polygon: PackedVector3Array, a: Dictionary, b: Dictionary,
		instance_a: MeshInstance3D, instance_b: MeshInstance3D,
		occluders: Array[Dictionary], tolerance: float) -> bool:
	var visible_points := PackedVector3Array()
	for point in polygon:
		# Polygon lies on A. Move beyond whichever face is closer to the viewer,
		# including a slightly tilted B plane, before testing opaque enclosure.
		var to_b: float = b.normal.dot(b.vertices[0] - point) / b.normal.dot(a.normal)
		visible_points.append(point + a.normal * (maxf(0.0, to_b) + maxf(0.0005, 2.0 * tolerance)))
	for box in occluders:
		if box.instance == instance_a or box.instance == instance_b:
			continue
		var covered := true
		for point in visible_points:
			var local: Vector3 = (box.inverse * point).abs()
			var half_size: Vector3 = box.half_size
			if local.x >= half_size.x - 1e-7 or local.y >= half_size.y - 1e-7 or local.z >= half_size.z - 1e-7:
				covered = false
				break
		# A convex box containing every polygon vertex contains the whole patch.
		# Partial coverage or coverage split across boxes is deliberately reported.
		if covered:
			return true
	return false

static func _detached_transform(node: Node3D) -> Transform3D:
	var pose := node.transform
	var parent := node.get_parent()
	while parent is Node3D and not node.top_level:
		pose = parent.transform * pose
		node = parent
		parent = parent.get_parent()
	return pose

static func _plane_separation(a: Dictionary, b: Dictionary) -> float:
	var distance := 0.0
	for vertex in b.vertices:
		distance = maxf(distance, absf(a.normal.dot(vertex - a.vertices[0])))
	for vertex in a.vertices:
		distance = maxf(distance, absf(b.normal.dot(vertex - b.vertices[0])))
	return distance

static func _intersection(a: PackedVector3Array, b: PackedVector3Array, normal: Vector3) -> Dictionary:
	# Drop the dominant normal axis, then restore world-space area afterwards.
	# Subtract a shared origin before clipping to keep arithmetic local.
	var axis := normal.abs().max_axis_index()
	var subject: Array[Vector2] = []
	var clip: Array[Vector2] = []
	for vertex in a:
		subject.append(_project(vertex - a[0], axis))
	for vertex in b:
		clip.append(_project(vertex - a[0], axis))
	var orientation := 1.0 if (clip[1] - clip[0]).cross(clip[2] - clip[0]) >= 0.0 else -1.0
	for edge in range(3):
		if subject.is_empty():
			return {"area": 0.0, "polygon": PackedVector3Array()}
		var output: Array[Vector2] = []
		var origin := clip[edge]
		var direction := clip[(edge + 1) % 3] - origin
		var previous := subject[-1]
		var previous_distance := direction.cross(previous - origin) * orientation
		for current in subject:
			var current_distance := direction.cross(current - origin) * orientation
			if (current_distance >= 0.0) != (previous_distance >= 0.0):
				output.append(previous.lerp(current, previous_distance / (previous_distance - current_distance)))
			if current_distance >= 0.0:
				output.append(current)
			previous = current
			previous_distance = current_distance
		subject = output
	if subject.size() < 3:
		return {"area": 0.0, "polygon": PackedVector3Array()}
	var area := 0.0
	for i in range(1, subject.size() - 1):
		area += (subject[i] - subject[0]).cross(subject[i + 1] - subject[0])
	var polygon := PackedVector3Array()
	for point in subject:
		var relative := Vector3(0.0, point.x, point.y) if axis == 0 else (
			Vector3(point.x, 0.0, point.y) if axis == 1 else Vector3(point.x, point.y, 0.0))
		relative[axis] = -normal.dot(relative) / normal[axis]
		polygon.append(a[0] + relative)
	return {"area": absf(area) * 0.5 / absf(normal[axis]), "polygon": polygon}

static func _project(point: Vector3, axis: int) -> Vector2:
	if axis == 0:
		return Vector2(point.y, point.z)
	if axis == 1:
		return Vector2(point.x, point.z)
	return Vector2(point.x, point.y)
