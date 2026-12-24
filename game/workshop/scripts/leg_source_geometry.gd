class_name LegSourceGeometry
extends RefCounted
## Independent procedural blockout meshes in metres; never modifies FA-01.
## A source's local geometry and authored pose remain paired when copies swap.
## Render circles are tessellated by size: each chord stays within SAGITTA of the
## true radius, in multiples of four so axis-aligned extremes (and mesh bounds)
## stay exact. Exact meshes keep the original fixed counts for concave collision.
const SEGMENTS = 64
const HOLE_SEGMENTS = 24
const MIN_SEGMENTS = 12
const SAGITTA = 0.001
## Generated parts whose longest side is under this cast no shadow (see Workshop._mesh).
const SMALL_SIZE = 0.2

## Generated meshes by primitives (and exactness): placed copies of one part, and
## later workshops in the same process (tests boot several), share one mesh.
## Nothing modifies a source mesh after it is made.
static var _built: Dictionary = {}
static func shared_mesh(descriptor: Dictionary, exact: bool = false) -> ArrayMesh:
	var key: String = ("exact:" if exact else "")+JSON.stringify(descriptor.primitives)
	if not _built.has(key):_built[key] = make_mesh(descriptor,exact)
	return _built[key]

static func add_sources(destination: Dictionary, content: Dictionary) -> void:
	for uid in content.get("sources", {}):
		var descriptor: Dictionary = content.sources[uid]
		var angles = vec(descriptor.get("rotation_degrees", [0, 0, 0])) * PI / 180.0
		var mesh: ArrayMesh = shared_mesh(descriptor)
		var size = mesh.get_aabb().size
		destination[uid] = {"mesh": mesh, "family": descriptor.family,
			"transform": Transform3D(Basis.from_euler(angles), vec(descriptor.position)),
			"small": maxf(size.x, maxf(size.y, size.z)) < SMALL_SIZE}

## Segments for a circle of this radius; exact returns the fixed reference count.
static func segments(radius: float, exact: bool = false) -> int:
	if exact:
		return SEGMENTS
	var half_angle = acos(clampf(1.0 - SAGITTA / maxf(radius, 1e-6), 0.0, 1.0))
	return clampi(4 * ceili(PI / half_angle / 4.0), MIN_SEGMENTS, SEGMENTS)

## True when render tessellation can differ from the exact mesh.
static func has_round(descriptor: Dictionary) -> bool:
	for shape in descriptor.primitives:
		if shape.shape != "box" and (shape.shape != "plate" or not shape.get("holes", []).is_empty()):
			return true
	return false

## Exact-tessellation mesh for a generated or mirrored generated source, or null.
## Concave context collision uses it so render detail never moves fixed surfaces.
static func exact_mesh(content: Dictionary, uid: String) -> Mesh:
	var sources: Dictionary = content.get("sources", {})
	var original: String = content.get("mirror_sources", {}).get(uid, uid)
	if not sources.has(original) or not has_round(sources[original]):
		return null
	var mesh = shared_mesh(sources[original], true)
	return mesh if original == uid else preload("res://scripts/mirrored_sources.gd").reflected(mesh)

## Unindexed triangles in build order, indexed by SurfaceTool on commit as if
## each vertex had been added to it (same vertices, normals and indices).
class Builder extends RefCounted:
	var vertices := PackedVector3Array()
	var normals := PackedVector3Array()

	func triangle(a: Vector3, b: Vector3, c: Vector3, normal: Vector3) -> void:
		var face := (b - a).cross(c - a)
		if face.length_squared() < 1e-18:
			return
		# Godot's exterior winding is clockwise.
		if face.dot(normal) > 0:
			var temporary = b
			b = c
			c = temporary
		vertices.append(a)
		vertices.append(b)
		vertices.append(c)
		normals.append(normal)
		normals.append(normal)
		normals.append(normal)

	func quad(a: Vector3, b: Vector3, c: Vector3, d: Vector3, normal: Vector3) -> void:
		triangle(a, b, c, normal)
		triangle(a, c, d, normal)

	func commit() -> ArrayMesh:
		var surface = SurfaceTool.new()
		if vertices.is_empty():
			surface.begin(Mesh.PRIMITIVE_TRIANGLES)
		else:
			var arrays: Array = []
			arrays.resize(Mesh.ARRAY_MAX)
			arrays[Mesh.ARRAY_VERTEX] = vertices
			arrays[Mesh.ARRAY_NORMAL] = normals
			surface.create_from_arrays(arrays, Mesh.PRIMITIVE_TRIANGLES)
		surface.index()
		return surface.commit()

static func make_mesh(descriptor: Dictionary, exact: bool = false) -> ArrayMesh:
	var surface = Builder.new()
	for shape in descriptor.primitives:
		var center = vec(shape.get("center", [0, 0, 0]))
		match shape.shape:
			"box":
				var mesh = BoxMesh.new()
				mesh.size = vec(shape.size)
				# Keep the builder unindexed until all primitives are appended.
				# append_from(BoxMesh) introduces indices that otherwise omit later
				# manually authored vertices at commit time.
				var faces = mesh.get_faces()
				for i in range(0, faces.size(), 3):
					var normal = -(faces[i + 1] - faces[i]).cross(faces[i + 2] - faces[i]).normalized()
					surface.triangle(center + faces[i], center + faces[i + 1], center + faces[i + 2], normal)
			"hexa":
				# Eight corners: one ring of four, then the ring joined to it.
				var p: Array = shape.points.map(func(at):return center+vec(at))
				var middle: Vector3 = p.reduce(func(sum,at):return sum+at,Vector3.ZERO)/8.0
				for face in [[0,1,2,3],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]]:
					var a: Vector3 = p[face[0]];var b: Vector3 = p[face[1]];var c: Vector3 = p[face[2]];var d: Vector3 = p[face[3]]
					var normal := (c-a).cross(d-b).normalized()
					if normal.dot(a-middle) < 0:normal = -normal
					surface.quad(a,b,c,d,normal)
			"sphere":
				_sphere(surface, center, shape.radius, PI, false, segments(shape.radius, exact), exact)
			"hemisphere_shell":
				var count = segments(shape.outer, exact)
				_sphere(surface, center, shape.outer, PI / 2.0, false, count, exact)
				_sphere(surface, center, shape.inner, PI / 2.0, true, count, exact)
				var outer = circle(shape.outer, Vector2.ZERO, count)
				var inner = circle(shape.inner, Vector2.ZERO, count)
				# The equatorial annulus closes the shell's material thickness.
				for i in range(count):
					var j = (i + 1) % count
					surface.quad(center + Vector3(outer[i].x, 0, outer[i].y), center + Vector3(outer[j].x, 0, outer[j].y), center + Vector3(inner[j].x, 0, inner[j].y), center + Vector3(inner[i].x, 0, inner[i].y), Vector3.DOWN)
			"tube", "ring_plate":
				var start: float = shape.get("start_degrees", 0) * PI / 180.0
				var end: float = shape.get("end_degrees", 360) * PI / 180.0
				var contours: Array[PackedVector2Array] = []
				var partial = end - start < TAU - .001
				# Coarse arcs and tilted circles would miss their axis extremes and shrink
				# the mesh bounds that collision, storage and aim points read; keep them exact.
				var around = segments(shape.outer, exact or partial or not _aligned(shape.get("axis", "y")))
				if partial:
					var boundary = PackedVector2Array()
					var count = int(around * (end - start) / TAU)
					for i in range(count + 1):
						var a = lerpf(start, end, float(i) / count)
						boundary.append(Vector2(cos(a), sin(a)) * shape.outer)
					for i in range(count, -1, -1):
						var a = lerpf(start, end, float(i) / count)
						boundary.append(Vector2(cos(a), sin(a)) * shape.inner)
					contours.append(boundary)
				else:
					contours.append(circle(shape.outer, Vector2.ZERO, around))
					if shape.inner > 0:
						contours.append(circle(shape.inner, Vector2.ZERO, around))
				_add_holes(contours, shape, exact)
				_extrude(surface, contours, shape.length, _axis_basis(shape.get("axis", "y")), center)
			"plate":
				var size = vec(shape.size)
				if shape.get("axis", "y") is String and shape.get("axis", "y") == "x":
					size = Vector3(size.y, size.x, size.z)
				var contours: Array[PackedVector2Array] = [_rectangle(Vector2.ZERO, Vector2(size.x, size.z))]
				_add_holes(contours, shape, exact)
				for opening in shape.get("rect_holes", []):
					contours.append(_rectangle(Vector2(opening[0], opening[1]), Vector2(opening[2], opening[3])))
				_extrude(surface, contours, size.y, _axis_basis(shape.get("axis", "y")), center)
	return surface.commit()

## True when the axis is a named axis or a vector along one coordinate axis.
static func _aligned(axis: Variant) -> bool:
	if not axis is Array:
		return true
	var nonzero = 0
	for value in axis:
		if absf(value) > 1e-9:
			nonzero += 1
	return nonzero == 1

static func _axis_basis(axis: Variant) -> Basis:
	if axis is Array:
		return Basis(Quaternion(Vector3.UP, vec(axis).normalized()))
	return Basis(Vector3.BACK, -PI / 2.0) if axis == "x" else Basis.IDENTITY

static func _rectangle(center: Vector2, size: Vector2) -> PackedVector2Array:
	return PackedVector2Array([center + Vector2(-size.x, -size.y) / 2,
		center + Vector2(size.x, -size.y) / 2, center + Vector2(size.x, size.y) / 2,
		center + Vector2(-size.x, size.y) / 2])

static func circle(radius: float, center: Vector2 = Vector2.ZERO, count: int = SEGMENTS) -> PackedVector2Array:
	var points = PackedVector2Array()
	for i in range(count):
		var a = TAU * i / count
		points.append(center + Vector2(cos(a), sin(a)) * radius)
	return points

static func _add_holes(contours: Array[PackedVector2Array], shape: Dictionary, exact: bool) -> void:
	for opening in shape.get("holes", []):
		var count = HOLE_SEGMENTS if exact else mini(HOLE_SEGMENTS, segments(opening[2]))
		contours.append(circle(opening[2], Vector2(opening[0], opening[1]), count))

static func _extrude(surface: Builder, contours: Array[PackedVector2Array], length: float, basis: Basis, center: Vector3) -> void:
	var points = PackedVector2Array()
	for contour in contours:
		points.append_array(contour)
	var triangles = Geometry2D.triangulate_delaunay(points)
	# Every point's place on the two faces, posed once for the caps and walls.
	var bottom = PackedVector3Array()
	var top = PackedVector3Array()
	bottom.resize(points.size())
	top.resize(points.size())
	for i in range(points.size()):
		var p = points[i]
		bottom[i] = center + basis * Vector3(p.x, -1.0 * length / 2.0, p.y)
		top[i] = center + basis * Vector3(p.x, 1.0 * length / 2.0, p.y)
	var down = basis * Vector3.UP * -1.0
	var up = basis * Vector3.UP * 1.0
	for i in range(0, triangles.size(), 3):
		var ia = triangles[i]
		var ib = triangles[i + 1]
		var ic = triangles[i + 2]
		var centroid = (points[ia] + points[ib] + points[ic]) / 3.0
		if not Geometry2D.is_point_in_polygon(centroid, contours[0]):
			continue
		var inside_hole = false
		for hole_index in range(1, contours.size()):
			if Geometry2D.is_point_in_polygon(centroid, contours[hole_index]):
				inside_hole = true
				break
		if inside_hole:
			continue
		surface.triangle(bottom[ia], bottom[ib], bottom[ic], down)
		surface.triangle(top[ia], top[ib], top[ic], up)
	var offset = 0
	for contour_index in range(contours.size()):
		var contour = contours[contour_index]
		for i in range(contour.size()):
			var j = (i + 1) % contour.size()
			var delta = contour[j] - contour[i]
			var normal = basis * Vector3(delta.y, 0, -delta.x).normalized()
			if contour_index > 0:
				normal = -normal
			surface.quad(bottom[offset + i], bottom[offset + j], top[offset + j], top[offset + i], normal)
		offset += contour.size()

static func _sphere(surface: Builder, center: Vector3, radius: float, end: float, inward: bool, count: int, exact: bool) -> void:
	# Full spheres keep an even ring count so the equator (and bounds) stay exact.
	var rings = 24 if end > PI * .75 else 12
	if not exact:
		rings = clampi(count / 2, 6, 24) if end > PI * .75 else clampi(count / 4, 3, 12)
	for row in range(rings):
		var a = end * row / rings
		var b = end * (row + 1) / rings
		for column in range(count):
			var left = TAU * column / count
			var right = TAU * (column + 1) / count
			var v0 = Vector3(sin(a) * cos(left), cos(a), sin(a) * sin(left))
			var v1 = Vector3(sin(a) * cos(right), cos(a), sin(a) * sin(right))
			var v2 = Vector3(sin(b) * cos(right), cos(b), sin(b) * sin(right))
			var v3 = Vector3(sin(b) * cos(left), cos(b), sin(b) * sin(left))
			var normal = (v0 + v1 + v2 + v3).normalized() * (-1 if inward else 1)
			surface.quad(center + v0 * radius, center + v1 * radius, center + v2 * radius, center + v3 * radius, normal)

static func vec(values: Array) -> Vector3:
	return Vector3(values[0], values[1], values[2])
