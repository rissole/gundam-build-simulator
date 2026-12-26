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
			"ring":
				result.append_array(_ring(primitive));continue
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

## A round bar or cone along its own Y (`radius` at the near end, `far` at the other), or
## with a `bore` (`bore_far` at the other end) a ring of wedges, open through its middle; `arc` is
## the first side and how many of them a half shell has.
static func _ring(primitive: Dictionary) -> Array[Dictionary]:
	const SIDES := 16
	var made: Array[Dictionary] = []
	var pose := Transform3D(Basis.from_euler(AssemblyRuntime.vec(primitive.get("rotation_degrees",[0,0,0]))*PI/180.0),AssemblyRuntime.vec(primitive.position))
	var half: float = primitive.height/2.0
	var corner := func(side: int, radius: float, y: float) -> Vector3:return Vector3(cos(TAU*side/SIDES)*radius,y,sin(TAU*side/SIDES)*radius)
	var bore: float = primitive.get("bore",0.0)
	var arc: Array = primitive.get("arc",[0,SIDES]) if bore > 0 else [0,1]
	for side in range(arc[0],arc[0]+arc[1]):
		var points := PackedVector3Array()
		for at in ([side,side+1] if bore > 0 else range(SIDES)):
			points.append(corner.call(at,primitive.radius,-half));points.append(corner.call(at,primitive.get("far",primitive.radius),half))
			if bore > 0:points.append(corner.call(at,bore,-half));points.append(corner.call(at,primitive.get("bore_far",bore),half))
		var shape := ConvexPolygonShape3D.new();shape.points = points
		made.append({"shape":shape,"transform":pose})
	return made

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
## `hold` is where the build hangs in the station's frame (game.station_hold):
## the work turns about the station point, so its sweep radius is measured there.
## Work that only rolls there (`turns` false, the knee cylinder) may be longer
## than that sweep: it must lie within the bench's own length (`work_length`).
static func fits_station(body: CollisionObject3D, station: Node3D, hold := Transform3D.IDENTITY, turns := true) -> bool:
	if not turns:
		if not station.has_meta("work_length"):return false
		var along: Vector3 = station.get_meta("work_axis")
		for col in shapes(body):
			var solid := col.shape.get_debug_mesh().get_aabb()
			for corner in 8:
				var point: Vector3 = hold*col.transform*solid.get_endpoint(corner)
				var reach := absf(point.dot(along))
				if reach > station.get_meta("work_length")/2 or (point-along*point.dot(along)).length() > station.get_meta("work_radius"):return false
		return true
	var volume: Vector3 = station.get_meta("work_volume")
	var size := bounds(body).size
	if size.x>volume.x or size.y>volume.y or size.z>volume.z:return false
	if not station.has_meta("work_radius"):return true
	var revision: int = body.get_meta("collision_revision",0)
	if body.get_meta("sweep_radius_revision",-1)!=revision or body.get_meta("sweep_radius_hold",Transform3D.IDENTITY)!=hold:
		var radius := 0.0
		for col in shapes(body):
			var box := col.shape.get_debug_mesh().get_aabb()
			for corner in 8:
				radius = maxf(radius,(hold*col.transform*box.get_endpoint(corner)).length())
		body.set_meta("sweep_radius",radius)
		body.set_meta("sweep_radius_revision",revision)
		body.set_meta("sweep_radius_hold",hold)
	return body.get_meta("sweep_radius")<=station.get_meta("work_radius")

static func sweep_steps(from: Transform3D, to: Transform3D, radius: float, max_travel: float = 0.025) -> int:
	return Sweep.steps(from,to,radius,max_travel)

static func sweep_error(body: CollisionObject3D, destination: Transform3D, excluded: Array[RID], mask: int, travel: float = 0.025) -> String:
	return sweep_contact(body,body.global_transform,destination,excluded,mask,travel).get("error","")

## The carried body swept from `from` to `to`: {} when clear, else MotionSweep's
## {"error","index","collider"}. Players never see "error": callers name the
## carried part and the collider (player_names.gd blocked()). A negative
## `margin` pads for the rotation between samples; 0 counts only real overlap,
## so resting contact is clear.
static func sweep_contact(body: CollisionObject3D, from: Transform3D, to: Transform3D, excluded: Array[RID], mask: int, travel: float = 0.025, margin: float = -1.0) -> Dictionary:
	var envelope = bounds(body)
	var radius = envelope.get_center().length()+envelope.size.length()/2
	var steps = sweep_steps(from,to,radius,travel)
	var angle = from.basis.get_rotation_quaternion().angle_to(to.basis.get_rotation_quaternion())
	var group = {"shapes":Sweep.body_shapes(body),"margin":margin if margin >= 0.0 else 0.001+radius*angle/steps*0.5,"cast":true,"linear":from.basis == to.basis,
		"error":"blocked"}  # internal marker, never shown
	return Sweep.sweep(body.get_world_3d().direct_space_state,[group],steps,func(weight: float) -> Transform3D:return from.interpolate_with(to,weight),mask,excluded,"carried_body")

## The last stretch of an approach into a seat, in metres of travel, judged
## without the sweep's padding: a part coming to rest on a neighbour (the hip
## pedestal on the parked keel right under it) is seated, while anything it
## would pass through on the way, however thin, still blocks it.
const SEAT_REST = 0.005

## The part swept from `from` into its seat at `destination`: the padded sweep,
## except that a contact only on the last SEAT_REST, with the seat itself
## overlapping nothing, is resting contact. {} when clear, else the padded
## sweep's contact.
static func seat_contact(body: CollisionObject3D, from: Transform3D, destination: Transform3D, excluded: Array[RID], mask: int) -> Dictionary:
	var hit: Dictionary = sweep_contact(body,from,destination,excluded,mask)
	if hit.is_empty():return hit
	var envelope := bounds(body)
	var radius: float = envelope.get_center().length()+envelope.size.length()/2
	var travel: float = from.origin.distance_to(destination.origin)+from.basis.get_rotation_quaternion().angle_to(destination.basis.get_rotation_quaternion())*radius
	var short: Transform3D = from.interpolate_with(destination,1.0-minf(1.0,SEAT_REST/maxf(travel,.000001)))
	if short != from and not sweep_contact(body,from,short,excluded,mask).is_empty():return hit
	if not sweep_contact(body,short,destination,excluded,mask,0.025,0.0).is_empty():return hit
	return {}

## Heights above a destination from which a carried part may be lowered
## straight in, lowest first.
const LOWER_IN_HEIGHTS: Array[float] = [0.3,0.6,1.0]
## How far beside a seat a part is lined up before being pushed in level,
## when nothing can come down onto the seat from above.
const PUSH_IN = 0.3
## The least lift off whatever the held part rests on before carrying it over.
const LIFT_OFF = 0.05
## Fractions of the way back from the held part toward the player's eye: where
## the hand may draw the part back to before lifting it.
const WITHDRAW_FRACTIONS: Array[float] = [0.2,0.4,0.6]
## Distances from the eye, along the line of sight to the destination, at which
## the part may be held up in front of the player instead.
const HOLD_DISTANCES: Array[float] = [0.6,0.9]
## A refused approach is up to a dozen sweeps: it is reused for a few frames
## while the held part and the eye barely move.
const CACHE_FRAMES = 6
const CACHE_TRAVEL = 0.01
static var _approach_cache: Dictionary = {}
## The lowered-in drops depend only on the part and the seat, not the hand:
## kept per seat for half a second (moving equipment can change them).
const DROP_CACHE_FRAMES = 30
static var _drop_cache: Dictionary = {}

## A green ghost is a promise: placing succeeds whenever a person could get the
## part there. The straight path from the hand is tried first. But aiming at a
## seat pulls the hand into the fixture around it, so the held part is often
## pressed against, or tucked under, a jaw, clamp or frame member. Then the part
## may be drawn back toward the player, or held up in front of them on their
## line of sight to the destination, and from there or where it is, go straight
## in, or be lifted, carried over the destination and lowered straight in. A
## pose other than the hand's is only used when the part can be brought to it
## from the player's eye (the way a person pulls a part back and holds it up),
## and it is never closer than the seat. Every leg is swept; resting contact is
## not a collision, including the seat resting on another body (seat_contact). Returns {} when an approach is clear, else the straight
## path's contact.
static func approach_contact(body: CollisionObject3D, destination: Transform3D, excluded: Array[RID], mask: int, eye: Variant = null) -> Dictionary:
	var start: Transform3D = body.global_transform
	var direct: Dictionary = seat_contact(body,start,destination,excluded,mask)
	if direct.is_empty():return {}
	var key := [body.get_instance_id(),destination,excluded]
	var frame := Engine.get_physics_frames()
	if _approach_cache.get("key",[]) == key and frame-int(_approach_cache.frame) < CACHE_FRAMES \
			and _approach_cache.start.origin.distance_to(start.origin) < CACHE_TRAVEL and _approach_cache.start.basis.is_equal_approx(start.basis) \
			and (eye is Vector3) == (_approach_cache.eye is Vector3) and (not eye is Vector3 or _approach_cache.eye.distance_to(eye) < CACHE_TRAVEL):
		return _approach_cache.result
	var result: Dictionary = direct
	var local: AABB = bounds(body)
	var hands: Array[Transform3D] = [start]
	if eye is Vector3:
		var centre: Vector3 = local.get_center()
		var aim: Vector3 = destination*centre
		var held: Variant = body.get("carry_basis")
		var basis: Basis = held if held is Basis else start.basis
		for distance in HOLD_DISTANCES:
			# Never closer than the seat: a hold pose at the seat would skip its sweep.
			if distance >= eye.distance_to(aim):continue
			var at: Vector3 = eye+(aim-eye).normalized()*distance
			hands.append(Transform3D(basis,at-basis*centre))
		for fraction in WITHDRAW_FRACTIONS:hands.append(Transform3D(start.basis,start.origin.lerp(eye,fraction)))
	var drops: Array[Transform3D] = _drops(body,destination,excluded,mask,key,frame)
	for hand in hands:
		if not _clear_at(body,hand,excluded,mask):continue
		# Any other pose is reached from the player's eye; nothing jumps a wall.
		if hand != start and not sweep_contact(body,Transform3D(hand.basis,eye-hand.basis*local.get_center()),hand,excluded,mask,0.025,0.0).is_empty():continue
		if hand != start and seat_contact(body,hand,destination,excluded,mask).is_empty():result = {};break
		if _lowered_in(body,hand,drops,excluded,mask):result = {};break
	_approach_cache = {"key":key,"result":result,"start":start,"eye":eye,"frame":frame}
	return result

## Forget cached approaches (tests that move the world under a held part).
static func clear_approach_cache() -> void:
	_approach_cache = {};_drop_cache = {}

## Poses the part can be brought straight into its seat from: above it
## (lowered in), and, for a seat that faces sideways or down (a sole part with
## the foot rolled on its side, under a clamp), lined up beside it and pushed in
## level. A straight slide with no turn needs no padding: a close fit passes (the
## ankle ring against its pitch stop), real overlap does not.
static func _drops(body: CollisionObject3D, destination: Transform3D, excluded: Array[RID], mask: int, key: Array, frame: int) -> Array[Transform3D]:
	if _drop_cache.get("key",[]) == key and frame-int(_drop_cache.frame) < DROP_CACHE_FRAMES:return _drop_cache.drops
	var drops: Array[Transform3D] = []
	for height in LOWER_IN_HEIGHTS:
		var above := Transform3D(destination.basis,destination.origin+Vector3.UP*height)
		if _slides_in(body,above,destination,excluded,mask):drops.append(above)
	if drops.is_empty():
		for side in [Vector3.RIGHT,Vector3.LEFT,Vector3.BACK,Vector3.FORWARD]:
			var beside := Transform3D(destination.basis,destination.origin+side*PUSH_IN)
			if _slides_in(body,beside,destination,excluded,mask):drops.append(beside)
	_drop_cache = {"key":key,"drops":drops,"frame":frame}
	return drops

static func _slides_in(body: CollisionObject3D, from: Transform3D, destination: Transform3D, excluded: Array[RID], mask: int) -> bool:
	return sweep_contact(body,from,destination,excluded,mask,0.025,0.0).is_empty()

## Whether the part, from `hand`, can be lifted and carried to one of `drops`
## (poses above or beside the destination it can be brought straight in from).
static func _lowered_in(body: CollisionObject3D, hand: Transform3D, drops: Array[Transform3D], excluded: Array[RID], mask: int) -> bool:
	for above in drops:
		var lifted := Transform3D(hand.basis,Vector3(hand.origin.x,maxf(hand.origin.y+LIFT_OFF,above.origin.y),hand.origin.z))
		if not sweep_contact(body,hand,lifted,excluded,mask,0.025,0.0).is_empty():continue
		if sweep_contact(body,lifted,above,excluded,mask).is_empty():return true
	return false

## Whether the body at `pose` overlaps nothing (resting contact counts as clear).
static func _clear_at(body: CollisionObject3D, pose: Transform3D, excluded: Array[RID], mask: int) -> bool:
	return sweep_contact(body,pose,pose,excluded,mask,0.025,0.0).is_empty()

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
