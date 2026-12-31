class_name MotionSweep
extends RefCounted
## The one sampled-pose collision sweep and occupancy query used by moving
## equipment, carried bodies and the player. Callers own their sample counts,
## margins and player-facing messages; this owns the physics queries.
## Set WORKSHOP_SWEEP_DIAGNOSTIC to print every reported contact.
const Refusal = preload("res://scripts/refusal.gd")
const DIAGNOSTIC_ENV = "WORKSHOP_SWEEP_DIAGNOSTIC"

## Reuse a rigid load's local geometry, never a collision result. Owners must
## invalidate on articulation/model changes; collision rebuilds carry a revision.
## Unversioned bodies deliberately fall back to live collection.
class RigidGeometry extends RefCounted:
	var shapes: Array[Dictionary] = []
	## A few boxes containing `shapes` (coarse_proxy), empty for a simple load.
	var proxy: Array[Dictionary] = []
	var rids: Array[RID] = []
	var _body: WeakRef
	var _revision: int = -1
	func invalidate() -> void:
		_body = null
		shapes.clear();proxy.clear();rids.clear()
	func read(body: Node3D) -> void:
		var revision: int = body.get_meta("collision_revision",-1)
		if revision >= 0 and _body != null and _body.get_ref() == body and revision == _revision:return
		shapes = [];rids = []
		MotionSweep.collect_shapes(body,body.global_transform.affine_inverse(),shapes)
		MotionSweep.collect_rids(body,rids)
		proxy = MotionSweep.coarse_proxy(shapes)
		_body = weakref(body);_revision = revision

## First overlapping collider for one shape at one pose, or {}.
static func overlap(space: PhysicsDirectSpaceState3D, shape: Shape3D, at: Transform3D, mask: int, exclude: Array[RID], margin: float) -> Dictionary:
	var query = PhysicsShapeQueryParameters3D.new()
	query.shape = shape;query.transform = at;query.collision_mask = mask;query.exclude = exclude;query.margin = margin
	var hits = space.intersect_shape(query,1)
	return hits[0] if not hits.is_empty() else {}

## As overlap, past the parts named in `past`: what the group's real shape is known to clear though
## their coarse boxes don't (tools/core_passage.py). A box without a part of its own always counts.
static func overlap_past(space: PhysicsDirectSpaceState3D, shape: Shape3D, at: Transform3D, mask: int, exclude: Array[RID], margin: float, past: Dictionary) -> Dictionary:
	var query = PhysicsShapeQueryParameters3D.new()
	query.shape = shape;query.transform = at;query.collision_mask = mask;query.exclude = exclude;query.margin = margin
	for hit in space.intersect_shape(query,512):
		var target: Object = hit.collider.shape_owner_get_owner(hit.collider.shape_find_owner(hit.shape)) if hit.collider is CollisionObject3D else null
		if target == null or not past.has(target.get_meta("physical_uid","")):return hit
	return {}

## Fractions from a linear cast between two poses of one shape.
static func cast(space: PhysicsDirectSpaceState3D, shape: Shape3D, from: Transform3D, to: Transform3D, mask: int, exclude: Array[RID], margin: float) -> PackedFloat32Array:
	var query = PhysicsShapeQueryParameters3D.new()
	query.shape = shape;query.transform = from;query.motion = to.origin-from.origin;query.collision_mask = mask;query.exclude = exclude;query.margin = margin
	return space.cast_motion(query)

## Surface travel, not a fixed angle: long arms need finer angular sampling.
static func steps(from: Transform3D, to: Transform3D, radius: float, max_travel: float = 0.025) -> int:
	var angle = from.basis.get_rotation_quaternion().angle_to(to.basis.get_rotation_quaternion())
	return maxi(1,ceili((from.origin.distance_to(to.origin)+angle*radius)/maxf(0.002,max_travel)))

## Enabled direct collision shapes of one body, in its own frame.
static func body_shapes(body: CollisionObject3D) -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	for child in body.get_children():
		if child is CollisionShape3D and not child.disabled:result.append({"shape":child.shape,"transform":child.transform})
	return result

## Every enabled shape under `node`, posed by `inverse`; concave shapes become box proxies.
static func collect_shapes(node: Node, inverse: Transform3D, output: Array[Dictionary]) -> void:
	if node is CollisionShape3D and not node.disabled:
		var shape: Shape3D = node.shape
		var pose = inverse*node.global_transform
		if node.has_meta("motion_shapes"):
			for entry in node.get_meta("motion_shapes"):output.append({"shape":entry.shape,"transform":pose*entry.transform})
			return
		if shape is ConcavePolygonShape3D:
			var bounds = shape.get_debug_mesh().get_aabb()
			shape = BoxShape3D.new();shape.size = bounds.size.max(Vector3.ONE*.004)
			pose *= Transform3D(Basis.IDENTITY,bounds.get_center())
		output.append({"shape":shape,"transform":pose})
	for child in node.get_children():collect_shapes(child,inverse,output)

## A few boxes that together contain every shape (same frame as `shapes`): a
## cheap first pass for a detailed load. Each box is the merged bounds of the
## shapes whose centres share one grid cell, so a proxy that touches nothing
## proves its shapes touch nothing; callers check the detailed shapes only
## when the proxy reports a contact. Shapes without cheap bounds stay as they
## are. Empty when the load is already this simple.
static func coarse_proxy(shapes: Array[Dictionary], max_boxes: int = 12, cell: float = .8) -> Array[Dictionary]:
	if shapes.size() <= max_boxes:return []
	var result: Array[Dictionary] = []
	var bounded: Array[AABB] = []
	for entry in shapes:
		var local = local_bounds(entry.shape)
		if local == null:result.append(entry)
		else:bounded.append((entry.transform as Transform3D)*(local as AABB))
	var size := cell
	var cells: Dictionary = {}
	while true:
		cells.clear()
		for box in bounded:
			var key := Vector3i((box.get_center()/size).floor())
			cells[key] = (cells[key] as AABB).merge(box) if cells.has(key) else box
		if cells.size() <= max_boxes:break
		size *= 1.5
	for box in cells.values():
		# Jolt rounds a box's edges and corners by its margin without enlarging
		# it; growing by the margin keeps every contained corner inside.
		var shape := BoxShape3D.new()
		shape.size = (box as AABB).grow(shape.margin).size.max(Vector3.ONE*.004)
		result.append({"shape":shape,"transform":Transform3D(Basis.IDENTITY,(box as AABB).get_center())})
	return result

## Adds the RID of every collision object at or under `node`.
static func collect_rids(node: Node, output: Array[RID]) -> void:
	if node is CollisionObject3D and not output.has(node.get_rid()):output.append(node.get_rid())
	for child in node.get_children():collect_rids(child,output)

## Samples `pose_at(fraction)` at steps+1 poses. At each pose every group is
## checked in order: {"shapes":[{shape,transform}], "frame":Callable(pose),
## "shapes_at":Callable(pose, fraction) -> [{shape,world,margin}], "margin",
## "error", "cast", "cast_error", "linear", "past" (overlap_past; not with "cast")}. An explicitly linear group has
## constant shape dimensions/orientations and straight paths for every member:
## endpoints plus a continuous cast suffice. Never infer this from equal endpoint
## bases (an articulated route may curve), or skip pose-dependent exclusions.
## "{collider}" in an error is dropped for players; the hit body is returned as `collider`.
## Returns {} when clear, else {"error","index","collider"}.
## Every shape is first bounded over its whole sweep (all sampled poses and the
## casts between them) and queried once. A shape whose swept bounds touch nothing
## cannot report a contact, so it skips its detailed queries; the first reported
## contact is unchanged. Callers never opt in: every sweep pays per detailed
## shape only near obstacles, however many members or samples it has.
## A group's own "shapes" are read once and posed per sample only where needed;
## a detailed group's shapes are first bounded a few cells at a time (_cells),
## and a cell that touches nothing clears all its shapes at once.
static func sweep(space: PhysicsDirectSpaceState3D, groups: Array, sample_count: int, pose_at: Callable, mask: int, exclude: Array[RID], label: String = "", exclusions_at: Callable = Callable()) -> Dictionary:
	var previous_shapes: Dictionary = {}
	if not exclusions_at.is_valid() and groups.all(func(group):return group.get("linear",false) and group.get("cast",false)):
		sample_count = 1
	# Groups without shapes_at keep their shapes in one frame: read them once and
	# keep only that frame per sample (null where a linear cast skips a sample).
	var fixed: Array = []
	for group in groups:fixed.append(null if group.has("shapes_at") else _local_shapes(group))
	var plan: Array[Dictionary] = []
	for index in range(sample_count+1):
		var fraction = float(index)/sample_count
		var pose: Transform3D = pose_at.call(fraction)
		var ignored: Array[RID] = exclusions_at.call(pose) if exclusions_at.is_valid() else exclude
		var posed: Array = []
		for group_index in groups.size():
			var group: Dictionary = groups[group_index]
			if index > 0 and index < sample_count and not exclusions_at.is_valid() and group.get("linear",false) and group.get("cast",false):
				posed.append(null);continue
			if fixed[group_index] != null:posed.append(group.frame.call(pose) if group.has("frame") else pose)
			else:posed.append(_posed_shapes(group,pose,fraction))
		plan.append({"pose":pose,"fraction":fraction,"ignored":ignored,"groups":posed})
	var clear: Dictionary = _clear_shapes(space,groups,plan,mask,fixed)
	for index in range(plan.size()):
		var step: Dictionary = plan[index]
		var ignored: Array[RID] = step.ignored
		for group_index in groups.size():
			var group: Dictionary = groups[group_index]
			var posed = step.groups[group_index]
			if posed == null:continue
			var local = fixed[group_index]
			var shapes: Array = posed if local == null else local
			var pending := false
			for shape_index in shapes.size():
				if not clear.has(Vector2i(group_index,shape_index)):pending = true;break
			if not pending:continue
			# shapes_at may reuse and resize its query shapes; pose them again here.
			if group.has("shapes_at"):shapes = _posed_shapes(group,step.pose,step.fraction)
			for shape_index in shapes.size():
				if clear.has(Vector2i(group_index,shape_index)):continue
				var entry: Dictionary = shapes[shape_index] if local == null else _pose_local(local[shape_index],posed)
				var at: Transform3D = entry.at
				var margin: float = entry.margin
				var hit = overlap(space,entry.shape,at,mask,ignored,margin)
				if not hit.is_empty() and group.has("past"):hit = overlap_past(space,entry.shape,at,mask,ignored,margin,group.past)
				if not hit.is_empty():
					if OS.has_environment(DIAGNOSTIC_ENV):
						var target=hit.collider.shape_owner_get_owner(hit.collider.shape_find_owner(hit.shape)) if hit.collider is CollisionObject3D else null
						print("SWEEP_SHAPE ",label," at=",at," moving=",entry.shape," target=",target," source=",target.get_meta("source_uid","") if target!=null else "")
					return _report(group.error,hit.collider,index,label)
				var key = Vector2i(group_index,shape_index)
				if group.get("cast",false) and previous_shapes.has(key):
					var previous: Transform3D = previous_shapes[key]
					var fractions = cast(space,entry.shape,previous,at,mask,ignored,margin)
					if fractions.size() == 2 and fractions[0] < 0.999:
						# cast_motion returns fractions only. Query at contact so thin
						# obstacles between samples still have an identity for feedback.
						var contact = previous
						contact.origin = contact.origin.lerp(at.origin,fractions[1])
						var blocker = overlap(space,entry.shape,contact,mask,ignored,margin+.001)
						return _report(group.get("cast_error",group.error),blocker.get("collider"),index,label)
				if group.get("cast",false):previous_shapes[key] = at
	return {}

static func _posed_shapes(group: Dictionary, pose: Transform3D, fraction: float) -> Array[Dictionary]:
	var frame: Transform3D = group.frame.call(pose) if group.has("frame") else pose
	var shapes: Array = group.shapes_at.call(pose,fraction) if group.has("shapes_at") else group.shapes
	var result: Array[Dictionary] = []
	for entry in shapes:
		var at: Transform3D = entry.world if entry.has("world") else frame*entry.transform
		result.append({"shape":entry.shape,"at":at,"margin":float(entry.get("margin",group.get("margin",0.001))),"bounds":local_bounds(entry.shape)})
	return result

## A group's own shapes with their margins and local bounds, read once a sweep.
static func _local_shapes(group: Dictionary) -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	for entry in group.shapes:
		result.append({"entry":entry,"margin":float(entry.get("margin",group.get("margin",0.001))),"bounds":local_bounds(entry.shape)})
	return result

## One of a group's own shapes posed in the group frame `frame`, as _posed_shapes poses it.
static func _pose_local(item: Dictionary, frame: Transform3D) -> Dictionary:
	var entry: Dictionary = item.entry
	var at: Transform3D = entry.world if entry.has("world") else frame*entry.transform
	return {"shape":entry.shape,"at":at,"margin":item.margin,"bounds":item.bounds}

## A first pass for a group with many shapes in its frame: up to `max_boxes`
## cells, each the merged group-frame bounds of the shapes whose centres share a
## grid cell, with the largest member margin and `reach`, the farthest a
## member's bounds extend from its own origin. Shapes in "world" or without
## cheap bounds stay out. Empty when the group is already this simple.
static func _cells(local: Array[Dictionary], max_boxes: int = 12, size: float = .8) -> Array[Dictionary]:
	var boxes: Dictionary = {}
	for index in local.size():
		var item: Dictionary = local[index]
		if item.bounds == null or item.entry.has("world"):continue
		boxes[index] = (item.entry.transform as Transform3D)*(item.bounds as AABB)
	if boxes.size() <= max_boxes:return []
	var cells: Dictionary = {}
	while true:
		cells.clear()
		for index in boxes:
			var box: AABB = boxes[index]
			var key := Vector3i((box.get_center()/size).floor())
			if not cells.has(key):cells[key] = {"box":box,"members":[],"reach":0.0,"margin":0.0}
			var cell: Dictionary = cells[key]
			cell.box = (cell.box as AABB).merge(box)
			cell.members.append(index)
		if cells.size() <= max_boxes:break
		size *= 1.5
	var result: Array[Dictionary] = []
	for cell in cells.values():
		for index in cell.members:
			var item: Dictionary = local[index]
			var basis: Basis = (item.entry.transform as Transform3D).basis
			var bounds: AABB = item.bounds
			for corner in 8:cell.reach = maxf(cell.reach,(basis*bounds.get_endpoint(corner)).length())
			cell.margin = maxf(cell.margin,item.margin)
		result.append(cell)
	return result

## True when a cell's bounds over every frame of the sweep touch nothing, so no
## member's own swept bounds can (each lies inside: a member's cast keeps the
## previous basis while it travels to the next origin, which strays from the
## cell's posed bounds by at most the basis change times the member's reach).
## Grown by the probe's margin twice: once as a member's probe is, once because
## Jolt rounds this probe's own corners inward.
static func _cell_clear(space: PhysicsDirectSpaceState3D, cell: Dictionary, frames: Array, cast: bool, mask: int, common: Array[RID]) -> bool:
	var swept := AABB()
	var last := Basis()
	for index in frames.size():
		var frame: Transform3D = frames[index]
		var box: AABB = frame*(cell.box as AABB)
		if cast and index > 0:
			var turn := sqrt((frame.basis.x-last.x).length_squared()+(frame.basis.y-last.y).length_squared()+(frame.basis.z-last.z).length_squared())
			box = box.grow(turn*float(cell.reach))
		swept = box if index == 0 else swept.merge(box)
		last = frame.basis
	var probe := BoxShape3D.new()
	var bounds: AABB = swept.grow(maxf(float(cell.margin),0.0)+.003+2*probe.margin+.0001)
	probe.size = bounds.size
	return overlap(space,probe,Transform3D(Basis.IDENTITY,bounds.get_center()),mask,common,0.0).is_empty()

## Shape keys whose complete swept bounds overlap nothing outside the RIDs
## excluded at every sample. Bounds cover each sampled pose and, for cast
## groups, the translation from the previous checked pose that the cast tests.
static func _clear_shapes(space: PhysicsDirectSpaceState3D, groups: Array, plan: Array[Dictionary], mask: int, fixed: Array = []) -> Dictionary:
	var swept: Dictionary = {}
	var padding: Dictionary = {}
	var unbounded: Dictionary = {}
	var previous: Dictionary = {}
	var clear: Dictionary = {}
	var common: Array[RID] = plan[0].ignored
	for step in plan:
		if step.ignored == common:continue
		var kept: Array[RID] = []
		for rid in common:
			if step.ignored.has(rid):kept.append(rid)
		common = kept
	# A group's own shapes: cells first, then each shape no clear cell covers.
	for group_index in groups.size():
		var local = fixed[group_index] if group_index < fixed.size() else null
		if local == null:continue
		var cast: bool = groups[group_index].get("cast",false)
		var frames: Array = []
		for step in plan:
			if step.groups[group_index] != null:frames.append(step.groups[group_index])
		for cell in _cells(local):
			if _cell_clear(space,cell,frames,cast,mask,common):
				for shape_index in cell.members:clear[Vector2i(group_index,shape_index)] = true
		for shape_index in local.size():
			var key = Vector2i(group_index,shape_index)
			if clear.has(key):continue
			var item: Dictionary = local[shape_index]
			if item.bounds == null:unbounded[key] = true;continue
			var bounds: AABB = item.bounds
			for frame in frames:
				var at: Transform3D = _pose_local(item,frame).at
				var box: AABB = at*bounds
				if cast and previous.has(key):
					var from: Transform3D = previous[key]
					box = box.merge(from*bounds).merge(Transform3D(from.basis,at.origin)*bounds)
				if cast:previous[key] = at
				swept[key] = swept[key].merge(box) if swept.has(key) else box
				padding[key] = maxf(padding.get(key,0.0),item.margin)
	for step in plan:
		for group_index in groups.size():
			if group_index < fixed.size() and fixed[group_index] != null:continue
			var shapes = step.groups[group_index]
			if shapes == null:continue
			var cast: bool = groups[group_index].get("cast",false)
			for shape_index in shapes.size():
				var key = Vector2i(group_index,shape_index)
				var entry: Dictionary = shapes[shape_index]
				if entry.bounds == null:unbounded[key] = true;continue
				var local: AABB = entry.bounds
				var at: Transform3D = entry.at
				var box: AABB = at*local
				if cast and previous.has(key):
					var from: Transform3D = previous[key]
					box = box.merge(from*local).merge(Transform3D(from.basis,at.origin)*local)
				if cast:previous[key] = at
				swept[key] = swept[key].merge(box) if swept.has(key) else box
				padding[key] = maxf(padding.get(key,0.0),entry.margin)
	var probe := BoxShape3D.new()
	for key in swept:
		if unbounded.has(key):continue
		# The detail check queries again with margin+0.001 at a cast contact.
		# Grown by the probe's own margin too: Jolt rounds its corners inward.
		var box: AABB = swept[key].grow(maxf(padding[key],0.0)+.003+probe.margin)
		probe.size = box.size
		if overlap(space,probe,Transform3D(Basis.IDENTITY,box.get_center()),mask,common,0.0).is_empty():clear[key] = true
	return clear

static var _hull_bounds: Dictionary = {}

## Local bounds of a query shape, or null when it has no cheap bound (such a
## shape is always checked in detail).
static func local_bounds(shape: Shape3D) -> Variant:
	if shape is BoxShape3D:return AABB(-shape.size/2,shape.size)
	if shape is SphereShape3D:return AABB(-Vector3.ONE*shape.radius,Vector3.ONE*2*shape.radius)
	if shape is CapsuleShape3D or shape is CylinderShape3D:
		var radius: float = shape.radius;var height: float = shape.height
		return AABB(Vector3(-radius,-height/2,-radius),Vector3(2*radius,height,2*radius))
	if shape is ConvexPolygonShape3D:
		var points: PackedVector3Array = shape.points
		if points.is_empty():return null
		var signature := hash(points)
		var cached = _hull_bounds.get(shape.get_instance_id())
		if cached != null and cached[0] == signature:return cached[1]
		var bounds := AABB(points[0],Vector3.ZERO)
		for point in points:bounds = bounds.expand(point)
		if _hull_bounds.size() > 4096:_hull_bounds.clear()
		_hull_bounds[shape.get_instance_id()] = [signature,bounds]
		return bounds
	return null

static func _report(error: String, collider: Object, index: int, label: String) -> Dictionary:
	var name = str(collider.name) if collider is Node else ""
	if OS.has_environment(DIAGNOSTIC_ENV):print("SWEEP_CONTACT ",label," sample=",index," collider=",collider.get_path() if collider is Node and collider.is_inside_tree() else name)
	# What can be moved is named and told to go: the crane (its console glows with that,
	# service_crane.gd refusal_controls()), a build, or a part on its stand.
	var names := preload("res://scripts/player_names.gd")
	if collider is Node and error == Refusal.IN_THE_WAY:
		var named: String = names.movable(collider)
		var fixed: String = names.brief(names.obstacle(null,collider)) if named.is_empty() else ""
		if not named.is_empty():error = Refusal.move(names.brief(named))
		elif not fixed.is_empty():error = "Blocked by the %s" % fixed
	# Node names are internal ids: players see the outlined obstacle instead.
	return {"error":error.replace(" ({collider})","").replace("{collider}","the obstruction"),"index":index,"collider":collider}
