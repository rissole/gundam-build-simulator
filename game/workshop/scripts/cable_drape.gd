extends RefCounted
## A short visual rope. Verlet integration with fixed ends and distance
## constraints, then swept point contacts against the workshop. No bodies,
## joints or saved particles. One tube, only while a plug is in.
const SEGMENTS := 18
const SIDES := 8
const RADIUS := .011
var points := PackedVector3Array()
var previous := PackedVector3Array()
var mesh := ImmediateMesh.new()
var rubber := StandardMaterial3D.new()
var ray := PhysicsRayQueryParameters3D.new()

func _init() -> void:
	rubber.albedo_color = Color("242527")
	rubber.roughness = .65
	ray.collision_mask = PhysicsLayers.WORLD_MASK

func update(a: Vector3, b: Vector3, length: float, space: PhysicsDirectSpaceState3D, coil: RID, delta: float) -> void:
	var distance := a.distance_to(b)
	# Keep the last position for the contact sweep even on a sudden turn or snap.
	if points.is_empty():
		points.resize(SEGMENTS+1)
		for i in SEGMENTS+1:points[i] = a.lerp(b,float(i)/SEGMENTS)
		previous = points.duplicate()
	points[0] = a
	points[SEGMENTS] = b
	for i in range(1,SEGMENTS):
		var at := points[i]
		points[i] += (at-previous[i])*.95+Vector3.DOWN*9.81*delta*delta
		previous[i] = at
	# Let out a little slack as the hand moves, up to the full length.
	var rest := minf(length,distance+.16)/SEGMENTS
	for pass_index in 8:
		for i in SEGMENTS:
			var offset := points[i+1]-points[i]
			var correction := offset-offset.normalized()*rest
			if i > 0:points[i] += correction*(1.0 if i == SEGMENTS-1 else .5)
			if i+1 < SEGMENTS:points[i+1] -= correction*(1.0 if i == 0 else .5)
	ray.exclude = [coil]
	for i in range(1,SEGMENTS):
		var move := points[i]-previous[i]
		if move.is_zero_approx():continue
		ray.from = previous[i]
		ray.to = points[i]+move.normalized()*RADIUS
		var hit := space.intersect_ray(ray)
		if hit.is_empty():continue
		points[i] = hit.position+hit.normal*RADIUS
		previous[i] = points[i]-move.slide(hit.normal)*.5
	_edges(space)
	_draw()

## Two clear points can still cut through the corner of a shelf. The two
## faces hit along the chord give a bend outside both, one radius clear.
func _edges(space: PhysicsDirectSpaceState3D) -> void:
	for i in SEGMENTS:
		ray.from = points[i]
		ray.to = points[i+1]
		var entry := space.intersect_ray(ray)
		if entry.is_empty():continue
		ray.from = points[i+1]
		ray.to = points[i]
		var exit := space.intersect_ray(ray)
		if exit.is_empty() or exit.rid != entry.rid or exit.shape != entry.shape:continue
		var axis: Vector3 = exit.normal.slide(entry.normal)
		if axis.length_squared() < .01:
			# A fast swing can pass through both faces of a thin shelf.
			# Keep paying out along the first face until the edge clears.
			var index := i+1 if i+1<SEGMENTS else i
			var face := entry if index==i+1 else exit
			points[index] += face.normal*(RADIUS-face.normal.dot(points[index]-face.position))
			previous[index] = points[index]
			continue
		var corner: Vector3 = entry.position+entry.normal*RADIUS
		corner += axis*((RADIUS-exit.normal.dot(corner-exit.position))/axis.length_squared())
		var n := i if i>0 and (i==SEGMENTS-1 or points[i].distance_squared_to(corner)<points[i+1].distance_squared_to(corner)) else i+1
		points[n] = corner
		previous[n] = corner

func _draw() -> void:
	mesh.clear_surfaces()
	var normal := Vector3.UP
	var last := Vector3.RIGHT
	var rings := PackedVector3Array()
	for i in points.size():
		var tangent := (points[mini(i+1,SEGMENTS)]-points[maxi(0,i-1)]).normalized()
		if tangent.is_zero_approx():tangent = last
		last = tangent
		normal = normal.slide(tangent).normalized()
		if normal.is_zero_approx():normal = tangent.cross(Vector3.RIGHT if absf(tangent.x)<.9 else Vector3.UP).normalized()
		for j in SIDES:rings.append(normal.rotated(tangent,TAU*j/SIDES))
	mesh.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP,rubber)
	for i in SEGMENTS:
		# Repeat the seam vertex between strips, so the join is degenerate.
		for j in SIDES+1:
			for k in [i,i+1]:
				var n := rings[k*SIDES+j%SIDES]
				mesh.surface_set_normal(n)
				mesh.surface_add_vertex(points[k]+n*RADIUS)
	mesh.surface_end()
