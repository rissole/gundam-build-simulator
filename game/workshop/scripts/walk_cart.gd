extends "res://scripts/equipment.gd"
## Walk a bar at either end of a cart. Local x is along its length.
## Check the load, floor and the player's own slid step before committing either pose.
## Metres the pusher stands behind the bar, and walks at (player_controller.gd).
const STAND_OFF := .55
## How far a brush against something may push them off that place.
const ARM := .40
const WALK := 2.8
const RUN := 4.5
const HEAVIEST := .85
const FLOOR_STEP := .03
var body: AnimatableBody3D
var speed := 0.0
## The end the player pushes from (1 or -1), or 0.
var grip := 0
var _airborne := 0.0
var _feet := Vector3.ZERO
func _hold(held: bool, _delta: float, end: int) -> void:
	if held and grip==0:
		grip = end;_airborne = 0.0
		game.player.add_collision_exception_with(body);_grabbed()
	elif not held and grip != 0:_let_go()

func _let_go() -> void:
	grip = 0
	game.player.remove_collision_exception_with(body)

func _ignored() -> Array[RID]:
	var ignored: Array[RID] = [body.get_rid()]
	if grip != 0:ignored.append(game.player.get_rid())
	return ignored

func _clear(from: Transform3D, to: Transform3D, ignored: Array[RID], stuck: float) -> bool:
	var deep := _depth(to,ignored)
	# Something closed in on it: any move that eases it out is allowed.
	if deep > 0.0 and (stuck <= 0.0 or deep >= stuck):return false
	for x in [-_half().x+.03,_half().x-.03]:
		for z in [-_half().y+.03,_half().y-.03]:
			if not _floored(to*Vector3(x,0,z),0.0):return false
	if grip==0:return true
	var feet: Vector3 = game.player.global_position
	_feet = _slide(to*(from.affine_inverse()*feet)-feet)
	# Never closer to the bar or further off the place than that, but a pusher who
	# already is may always go the better way.
	var was := _strain(from,feet)
	var now := _strain(to,_feet)
	if (now.x > 0.0 and now.x > was.x+.0005) or (now.y > ARM and now.y > was.y+.0005):return false
	return _floored(_feet,feet.y)

## How far inside the bar's elbow room feet are, and how far off the place behind it.
func _strain(pose: Transform3D, feet: Vector3) -> Vector2:
	var stood: Vector3 = pose.affine_inverse()*feet
	return Vector2(_half().x+.30-stood.x*grip,Vector2(stood.x-grip*(_half().x+STAND_OFF),stood.z-_deck_z()).length())

## Where a step takes the pusher, slid along what they brush against.
func _slide(step: Vector3) -> Vector3:
	var hit := KinematicCollision3D.new()
	var at: Transform3D = game.player.global_transform.translated(Vector3.UP*.02)
	var feet: Vector3 = game.player.global_position
	if not game.player.test_move(at,step,hit):return feet+step
	var there: Vector3 = hit.get_travel()
	var rest: Vector3 = hit.get_remainder().slide(hit.get_normal())
	there.y = 0;rest.y = 0
	if game.player.test_move(at.translated(there),rest,hit):rest = hit.get_travel()*Vector3(1,0,1)
	return feet+there+rest

## Flat floor at `level` under a point: no pit, step or ramp.
func _floored(at: Vector3, level: float) -> bool:
	var query := PhysicsRayQueryParameters3D.create(Vector3(at.x,level+.25,at.z),Vector3(at.x,level-.25,at.z),PhysicsLayers.WORLD,[body.get_rid(),game.player.get_rid()])
	var hit := get_world_3d().direct_space_state.intersect_ray(query)
	return not hit.is_empty() and absf(hit.position.y-level) <= FLOOR_STEP

func _query(box: AABB, pose: Transform3D, mask: int, ignored: Array[RID]) -> PhysicsShapeQueryParameters3D:
	var query := PhysicsShapeQueryParameters3D.new()
	var shape := BoxShape3D.new();shape.size = box.size
	query.shape = shape;query.transform = pose*Transform3D(Basis.IDENTITY,box.get_center());query.collision_mask = mask;query.exclude = ignored
	return query

func _depth(pose: Transform3D, ignored: Array[RID]) -> float:
	var deepest := 0.0
	for box in _hulls():
		var query := _query(box,pose,PhysicsLayers.ALL,ignored)
		var space := get_world_3d().direct_space_state
		if space.intersect_shape(query,1).is_empty():continue
		var pairs := space.collide_shape(query,16)
		deepest = maxf(deepest,.0001)
		for i in range(0,pairs.size(),2):deepest = maxf(deepest,pairs[i].distance_to(pairs[i+1]))
	return deepest

func _stand(at: Transform3D) -> void:
	global_transform = at
	body.force_update_transform()
	PhysicsServer3D.body_set_state(body.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM,body.global_transform)

func _place_player() -> void:
	PhysicsServer3D.body_set_state(game.player.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM,game.player.global_transform)

## The pusher walks to the place behind the bar, if there is room.
func _step_in(delta: float) -> void:
	var feet: Vector3 = game.player.global_position
	var place := to_global(Vector3(grip*(_half().x+STAND_OFF),0,_deck_z()));place.y = feet.y
	var step := (place-feet).limit_length(WALK*delta)
	if step.length() < .002:return
	var next := _slide(step)
	if next.distance_to(place) > feet.distance_to(place):return
	game.player.global_position = next
	_place_player()

func _half() -> Vector2:return Vector2.ZERO
func _deck_z() -> float:return 0.0
func _hulls() -> Array[AABB]:return []
func _grabbed() -> void:pass

func _walk_keys(delta: float) -> Vector2:
	if grip==0:return Vector2.ZERO
	_airborne = 0.0 if game.player.is_on_floor() else _airborne+delta
	if _airborne > .25:game.desktop_input.release_control()
	var keys: Object = game.player_controller
	return Vector2(float(keys.movement_pressed(KEY_W))-float(keys.movement_pressed(KEY_S)),
		float(keys.movement_pressed(KEY_A))-float(keys.movement_pressed(KEY_D)))

func _accelerate(ahead: float, full: float, delta: float) -> void:
	var top := RUN if game.player_controller.movement_pressed(KEY_SHIFT) else WALK
	speed = move_toward(speed,-grip*ahead*top,delta*maxf(top,absf(speed))/full)
