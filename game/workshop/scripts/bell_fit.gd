extends RefCounted
## A click fits one piece. The same UID travels with the table from the
## start of the stroke, including a saved screw still above its thread.
var game: Node
var bell: String
var routes := {}
var active := ""
var elapsed := 0.0
var installed := 0

func _init(workshop: Node, id: String) -> void:
	game = workshop
	bell = id
	var slots: Dictionary = game.runtime.definition(id).slots
	for sid in slots:
		if not slots[sid].has("approach"):continue
		routes[sid] = slots[sid].approach
		game.runtime.mounted_poses[id+"."+sid] = _pose.bind(sid)
	supplied()
	game.model.changed.connect(_changed)

## The staging runner suppresses signals while supplying completed pieces.
func supplied() -> void:
	installed = game.model.assemblies[bell].history.size()

func _changed() -> void:
	var history: Array = game.model.assemblies[bell].history
	var fresh := history.size()==installed+1
	installed = history.size()
	if not fresh or not routes.has(history.back().slot):return
	active = history.back().slot
	elapsed = 0.0

func _pose(sid: String) -> Transform3D:
	var seat: Transform3D = game.runtime.local_slot_pose(bell,sid,false)
	var way: Dictionary = routes[sid]
	if way.has("extension"):
		# The free seal projects above the compressed drawing. Scale
		# along its axis about its lower face, preserving the groove seat.
		var stroke: float = way.extension
		var ring: Dictionary = game.model.slot_definition(bell,sid).collision_shapes[0]
		var base: float = ring.position[1]-ring.height*.5
		seat.origin -= seat.basis.y*base*stroke/ring.height
		seat.basis.y *= 1.0+stroke/ring.height
	if sid!=active:return seat
	if elapsed>=way.duration:return seat
	var start := AssemblyRuntime.vec(way.start)
	if way.has("above"):
		# Enter the opening between the tubes before descending.
		var above := AssemblyRuntime.vec(way.above)
		if elapsed<way.slide:return seat.translated(start.lerp(above,elapsed/way.slide))
		start = above
	var time := float(way.get("slide",0.0))
	if way.has("hook"):
		# Keep one millimetre of relief until the rib foot clears the ring.
		var hook := AssemblyRuntime.vec(way.hook)
		if elapsed<way.lower:return seat.translated(start.lerp(hook,inverse_lerp(time,way.lower,elapsed)))
		start = hook
		time = way.lower
	var left := 1.0-inverse_lerp(time,float(way.duration),elapsed)
	if way.has("turns"):
		# The bank screw travels 1 mm straight down to touch the hole.
		var wind := minf(1.0,left*start.length()/float(way.thread)) if way.has("thread") else left
		seat.basis = seat.basis.rotated(seat.basis.y.normalized(),wind*TAU*float(way.turns))
	return seat.translated(start*left)

func physics(delta: float) -> void:
	if active.is_empty():return
	elapsed += delta
	move_piece(active,_pose(active))
	if elapsed<routes[active].duration:return
	active = ""
	elapsed = 0.0
	game.refresh_assembly_collision(bell)
	game.components.invalidate_candidate_geometry()

func move_piece(sid: String, pose: Transform3D) -> void:
	var uid: String = game.model.assemblies[bell].slots[sid]
	var children: Array = game.runtime.node(bell).get_children()
	for child in children:
		if not child is MeshInstance3D or child.get_meta("slot_id","")!=sid:continue
		# Only this piece travels. Keep its own compound shapes on it
		# until the final pose is baked into the stationary compound.
		var change: Transform3D = pose*child.transform.affine_inverse()
		child.transform = pose
		for solid in children:
			if solid is CollisionShape3D and solid.get_meta("physical_uid","")==uid:
				solid.transform = change*solid.transform
		break

func capture() -> Dictionary:
	return {} if active.is_empty() else {"slot":active,"elapsed":elapsed}

func valid(data: Variant, model: AssemblyModel) -> bool:
	if not data is Dictionary:return false
	if data.is_empty():return true
	var sid: Variant = data.get("slot")
	var assembly: Dictionary = model.assemblies[bell]
	return routes.has(sid) and not assembly.slots[sid].is_empty() and not assembly.history.is_empty() and assembly.history.back().slot==sid \
		and (data.get("elapsed") is float or data.get("elapsed") is int) and data.elapsed>=0 and data.elapsed<routes[sid].duration

func apply(data: Dictionary) -> void:
	supplied()
	active = data.get("slot","")
	elapsed = data.get("elapsed",0.0)
