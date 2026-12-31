extends RefCounted
## Runtime support, never model ownership. Cargo remains loose, is moved once by
## the registry, and returns to dynamic physics as soon as it leaves its support.
const Sweep = preload("res://scripts/motion_sweep.gd")
const CONTACT = .008
## How far over a deck a part may lie and still ride: on the lift's shelf, or on another part.
const STACK = 1.2
var _cargo: Dictionary = {}
var _observed: Dictionary = {}
## One reusable deck probe; refresh() runs every physics tick.
var _probe := BoxShape3D.new()
var _deck_query := PhysicsShapeQueryParameters3D.new()

func _is_loose(game: Node, body) -> bool:
	if not is_instance_valid(body) or body.is_queued_for_deletion() or body.held or body == EquipmentRegistry.carried_body(game):return false
	var loose = game.get("loose")
	var model = game.get("model")
	return loose is Dictionary and loose.get(body.uid) == body and model != null and model.items.has(body.uid) and model.items[body.uid].location == "loose"

func passengers(game: Node, equipment: Node) -> Array[CollisionObject3D]:
	var result: Array[CollisionObject3D] = []
	for entry in _cargo.values():
		if entry.equipment == equipment and _is_loose(game,entry.body):result.append(entry.body)
	return result

func _release(entry: Dictionary) -> void:
	var body = entry.body
	if not is_instance_valid(body) or body.is_queued_for_deletion() or body.held:return
	# Pickup has already installed kinematic hand physics; never overwrite it.
	if body.freeze_mode != RigidBody3D.FREEZE_MODE_STATIC:return
	body.freeze_mode = entry.mode
	body.freeze = entry.frozen
	body.linear_velocity = Vector3.ZERO;body.angular_velocity = Vector3.ZERO

func refresh(game: Node, items: Array) -> void:
	var next: Dictionary = {};var observed: Dictionary = {}
	if game == null:return
	for equipment in items:
		for surface in equipment.cargo_decks():
			var support: CollisionObject3D = surface.body
			var bounds: AABB = surface.bounds
			bounds.size.y += STACK
			if _probe.size != bounds.size:_probe.size = bounds.size
			var query := _deck_query
			query.shape = _probe;query.transform = support.global_transform*Transform3D(Basis.IDENTITY,bounds.get_center());query.collision_mask = PhysicsLayers.LOOSE_PARTS
			# What each part lies against. One that only touches what rides, rides too.
			var resting: Dictionary = {}
			for hit in support.get_world_3d().direct_space_state.intersect_shape(query,256):
				var body = hit.collider as WorkshopPart
				if body == null or support.is_ancestor_of(body) or next.has(body.get_instance_id()) or resting.has(body) or not _is_loose(game,body):continue
				var touched := _touched(body)
				if not touched.is_empty():resting[body] = touched
			for left in resting.size():
				var before: int = resting.size()
				for body in resting.keys():
					if resting[body].any(func(other):return other != support and not support.is_ancestor_of(other) and not resting.has(other)):resting.erase(body)
				if resting.size() == before:break
			# A ring of parts that only touch each other lies on nothing.
			if not resting.values().any(func(touched):return touched.any(func(other):return other == support or support.is_ancestor_of(other))):continue
			for body in resting:
				var id = body.get_instance_id()
				var local = support.global_transform.affine_inverse()*body.global_transform
				observed[id] = {"support":support,"pose":local}
				var previous: Dictionary = _observed.get(id,{})
				if previous.get("support") != support or not _stable(previous.pose,local):continue
				if body.linear_velocity.length() > .15 or body.angular_velocity.length() > .15:continue
				var old: Dictionary = _cargo.get(id,{})
				var entry = {"body":body,"support":support,"equipment":equipment,"before":support.global_transform,"mode":body.freeze_mode,"frozen":body.freeze}
				if not old.is_empty():entry.mode = old.mode;entry.frozen = old.frozen
				body.freeze_mode = RigidBody3D.FREEZE_MODE_STATIC;body.freeze = true
				body.linear_velocity = Vector3.ZERO;body.angular_velocity = Vector3.ZERO
				next[id] = entry
	for id in _cargo:
		if not next.has(id):_release(_cargo[id])
	_cargo = next;_observed = observed

func _stable(from: Transform3D, to: Transform3D) -> bool:
	return from.origin.distance_to(to.origin) < .008 and from.basis.get_rotation_quaternion().angle_to(to.basis.get_rotation_quaternion()) < .015

## The bodies `body` lies on or leans against.
func _touched(body: WorkshopPart) -> Array:
	var space = body.get_world_3d().direct_space_state
	var excluded: Array[RID] = [];Sweep.collect_rids(body,excluded)
	var shapes: Array[Dictionary] = [];Sweep.collect_shapes(body,Transform3D.IDENTITY,shapes)
	var found := []
	for entry in shapes:
		var query = PhysicsShapeQueryParameters3D.new()
		query.shape = entry.shape;query.transform = entry.transform.translated(Vector3.DOWN*CONTACT)
		query.collision_mask = PhysicsLayers.WORLD|PhysicsLayers.LOOSE_PARTS;query.exclude = excluded;query.margin = 0.0
		for hit in space.intersect_shape(query,64):
			if hit.collider not in found:found.append(hit.collider)
	return found

func move_cargo(game: Node) -> void:
	for entry in _cargo.values():
		var body = entry.body
		if not _is_loose(game,body) or not is_instance_valid(entry.support):continue
		entry.support.force_update_transform()
		PhysicsServer3D.body_set_state(entry.support.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM,entry.support.global_transform)
		var moved: Transform3D = entry.support.global_transform*entry.before.affine_inverse()
		body.global_transform = moved*body.global_transform
		body.force_update_transform()
		PhysicsServer3D.body_set_state(body.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM,body.global_transform)
		# Remember the post-move relative pose, rather than stale physics history.
		_observed[body.get_instance_id()] = {"support":entry.support,"pose":entry.support.global_transform.affine_inverse()*body.global_transform}
