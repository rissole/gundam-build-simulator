extends RefCounted
## Static checks on the shop floor. Keep the actual player capsule, reach
## and sight rules. Sweep the last hand/tool approach from that same eye.
const Player = preload("res://scripts/player_controller.gd")
var game: Node
var space: PhysicsDirectSpaceState3D
var body := PhysicsShapeQueryParameters3D.new()
var probe := PhysicsShapeQueryParameters3D.new()

func _init(workshop: Node):
	game = workshop
	space = game.get_world_3d().direct_space_state
	body.shape = CapsuleShape3D.new()
	body.shape.radius = game.player_collision.shape.radius
	probe.shape = SphereShape3D.new()
	for q in [body,probe]:
		q.exclude = [game.player.get_rid()]
		q.collision_mask = game.WORLD_MASK

func clear_path(start: Vector3, end: Vector3, radius: float) -> bool:
	probe.shape.radius = radius
	probe.transform = Transform3D(Basis.IDENTITY,start)
	probe.motion = Vector3.ZERO
	if not space.intersect_shape(probe,1).is_empty():return false
	probe.motion = end-start
	return space.cast_motion(probe)[0]==1.0

func reaches(point: Vector3, bin: Node3D = null, tool := .012) -> bool:
	if not point.is_finite() or point.y<0:return false
	for distance in [1.2,.8,1.7,2.1]:
		for n in 16:
			var direction := Vector3.BACK.rotated(Vector3.UP,TAU*n/16)
			if bin!=null:
				direction = bin.global_basis*direction
				if direction.dot(bin.global_basis.z)<=0:continue
			var foot: Vector3 = Vector3(point.x,0,point.z)+direction*distance
			var ground := space.intersect_ray(PhysicsRayQueryParameters3D.create(
				foot+Vector3.UP*.08,foot-Vector3.UP*.08,game.WORLD_MASK,body.exclude))
			if ground.is_empty() or ground.normal.y<.9:continue
			for crouched in [false,true]:
				var eye: Vector3 = ground.position+Vector3.UP*(Player.CROUCHED_EYE if crouched else Player.EYE)
				if eye.distance_to(point)>game.REACH:continue
				body.shape.height = 1.0 if crouched else 1.7
				body.transform = Transform3D(Basis.IDENTITY,ground.position+Vector3.UP*(body.shape.height*.5+.01))
				if not space.intersect_shape(body,1).is_empty():continue
				if not game.targeting.can_see(point,[bin] if bin!=null else [],bin!=null,.065,eye):continue
				if bin!=null or clear_path(point.move_toward(eye,.30),point,tool):return true
	return false

## Full authored load shapes on the final translation into a hoist seat.
func load_clear(pose: Transform3D, offset: Vector3, shapes: Array) -> bool:
	var load := PhysicsShapeQueryParameters3D.new()
	load.collision_mask = game.WORLD_MASK
	load.exclude = body.exclude
	for part in shapes:
		load.shape = part.shape
		load.transform = pose.translated(offset)*part.transform
		load.motion = Vector3.ZERO
		var overlap := space.intersect_shape(load,1)
		if not overlap.is_empty():
			print("START ",overlap[0].collider.get_path())
			return false
		load.motion = -offset
		var cast := space.cast_motion(load)
		if cast[0]<1.0:
			load.transform = load.transform.translated(-offset*cast[1])
			load.motion = Vector3.ZERO
			print("SWEEP ",cast,space.intersect_shape(load,4).map(func(hit):return hit.collider.get_path()))
			return false
	return true
