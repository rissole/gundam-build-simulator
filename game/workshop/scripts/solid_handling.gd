class_name SolidHandling
extends RefCounted
## Authored primitive compounds, with per-installed-part mesh bounds as fallback.
## This keeps openings in frames and grows collision only as pieces are installed.
const Sweep = preload("res://scripts/motion_sweep.gd")
static func authored_shapes(profile: Array, fallback: AABB) -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	if profile.is_empty():
		var shape = BoxShape3D.new()
		shape.size = fallback.size.max(Vector3.ONE*0.004)
		return [{"shape":shape,"transform":Transform3D(Basis.IDENTITY,fallback.get_center())}]
	for primitive in profile:
		var shape: Shape3D
		match primitive.get("type","box"):
			"sphere":
				shape = SphereShape3D.new()
				shape.radius = primitive.radius
			"cylinder":
				shape=CylinderShape3D.new();shape.radius=primitive.radius;shape.height=primitive.height
			"convex":
				shape=ConvexPolygonShape3D.new();var vertices=PackedVector3Array()
				for point in primitive.points:vertices.append(AssemblyRuntime.vec(point))
				shape.points=vertices
			"capsule":
				shape = CapsuleShape3D.new()
				shape.radius = primitive.radius
				shape.height = primitive.height
			_:
				shape = BoxShape3D.new()
				shape.size = AssemblyRuntime.vec(primitive.size)
		var basis = Basis.from_euler(AssemblyRuntime.vec(primitive.get("rotation_degrees",[0,0,0]))*PI/180.0)
		result.append({"shape":shape,"transform":Transform3D(basis,AssemblyRuntime.vec(primitive.get("position",[0,0,0])))})
	return result

static func shapes(body: CollisionObject3D) -> Array[CollisionShape3D]:
	var result: Array[CollisionShape3D] = []
	for child in body.get_children():
		if child is CollisionShape3D and not child.disabled:result.append(child)
	return result

static func bounds(body: CollisionObject3D) -> AABB:
	var revision: int = body.get_meta("collision_revision",0)
	if body.get_meta("solid_bounds_revision",-1) == revision:return body.get_meta("solid_bounds")
	var result = AABB()
	var first = true
	for col in shapes(body):
		var local_bounds: AABB = col.transform*col.shape.get_debug_mesh().get_aabb()
		result = local_bounds if first else result.merge(local_bounds)
		first = false
	body.set_meta("solid_bounds_revision",revision)
	body.set_meta("solid_bounds",result)
	return result

## Bound each solid separately about the rotation pivot. The corners of
## one combined box can lie well beyond a diagonal actuator's actual sweep.
static func fits_station(body: CollisionObject3D, station: Node3D) -> bool:
	var volume: Vector3 = station.get_meta("work_volume")
	var size := bounds(body).size
	if size.x>volume.x or size.y>volume.y or size.z>volume.z:return false
	if not station.has_meta("work_radius"):return true
	var revision: int = body.get_meta("collision_revision",0)
	if body.get_meta("sweep_radius_revision",-1)!=revision:
		var radius := 0.0
		for col in shapes(body):
			var box := col.shape.get_debug_mesh().get_aabb()
			for corner in 8:
				radius = maxf(radius,(col.transform*box.get_endpoint(corner)).length())
		body.set_meta("sweep_radius",radius)
		body.set_meta("sweep_radius_revision",revision)
	return body.get_meta("sweep_radius")<=station.get_meta("work_radius")

static func sweep_steps(from: Transform3D, to: Transform3D, radius: float, max_travel: float = 0.025) -> int:
	return Sweep.steps(from,to,radius,max_travel)

static func sweep_error(body: CollisionObject3D, destination: Transform3D, excluded: Array[RID], mask: int, travel: float = 0.025) -> String:
	var current = body.global_transform
	var envelope = bounds(body)
	var radius = envelope.get_center().length()+envelope.size.length()/2
	var steps = sweep_steps(current,destination,radius,travel)
	var angle = current.basis.get_rotation_quaternion().angle_to(destination.basis.get_rotation_quaternion())
	var group = {"shapes":Sweep.body_shapes(body),"margin":0.001+radius*angle/steps*0.5,"cast":true,"linear":current.basis == destination.basis,
		"error":"The assembly's approach is blocked by an obstacle. Pull it clear before placing it.",
		"cast_error":"The assembly's approach is blocked by scenery. Reposition before placing it."}
	return Sweep.sweep(body.get_world_3d().direct_space_state,[group],steps,func(weight: float) -> Transform3D:return current.interpolate_with(destination,weight),mask,excluded,"carried_body").get("error","")

static func carry_offset(body: CollisionObject3D, _view_basis: Basis, profile: Dictionary) -> Vector3:
	var envelope = bounds(body)
	var orientation: Basis = profile.get("basis",Basis.IDENTITY)
	var oriented: AABB = Transform3D(orientation,Vector3.ZERO)*envelope
	var size = oriented.size
	var extra = maxf(0.0,maxf(size.x,size.z)-0.8)
	var distance = float(profile.get("distance",1.1))
	if profile.has("offset"):distance = -AssemblyRuntime.vec(profile.offset).z
	# Center the held geometry, including off-origin source meshes, on the view
	# axis. Legacy lateral/height offsets no longer move the grip off-screen-center.
	# Larger workpieces still suspend farther forward and retain solid collision.
	return Vector3(0,0,-distance-extra*0.65)-oriented.get_center()
