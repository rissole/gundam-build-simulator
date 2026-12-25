extends Node
## Takes down the stands whose parts have left: the crane's source racks
## (hangar_layout.gd) and its stores in the blockout. A stand is up while its load
## is on it, or on the hook on a trip from it, and down otherwise. All of that is
## model state, so saves, stage jumps and undo need nothing of their own.
const Layout = preload("res://scripts/hangar_layout.gd")
const MotionSweep = preload("res://scripts/motion_sweep.gd")
const SINK_SECONDS := .5
## A query this much inside a solid's faces ignores what only rests against it.
const TOUCH := .005
## Used again after their load has left: the foot cradle returns to its pad, and
## the sole pallets use the right foot's store (sole_pallets.gd).
const STAY: Array[String] = ["foot_cradle_pad","right_foot_store"]
## A zone's sign stands while any of its racks is needed.
const ZONE_SIGNS := {"STRUCTURAL STOCK":["shin","fork","spar","right_shin","right_fork","right_spar"]}

var game: Node3D
## Source support, or zone sign -> {loads, parts, boards, solids, base, bounds, solid, depth}.
## `loads` is each source support it stands for -> that support's load.
## `depth` runs from 0, standing, to 1, sunk out of sight.
var stands: Dictionary = {}

func setup(workshop: Node3D, layout: Node3D) -> void:
	game = workshop
	var tasks: Dictionary = Layout.layout().crane.tasks
	for task in tasks:
		var support: String = tasks[task].source_support
		if support in STAY:continue
		var parts: Array = layout.static_pieces.filter(func(piece):return piece.id == "CraneRack_"+task or piece.id == "CraneRack_"+task+"_tie")
		var boards: Array = [layout.rack_signs[task]] if layout.rack_signs.has(task) else []
		if support.ends_with("_store"):
			for id in layout.blockout.pieces:
				if id.begins_with(support+"_"):parts.append(layout.blockout.pieces[id])
			# A blockout sign naming the store: its board, and the post under it.
			var named: Array = layout.blockout.signs.get(support.trim_suffix("_store").replace("_"," ").to_upper(),[])
			if not named.is_empty():
				boards.append(named[0]);parts.append({"visual":named[1]})
		if not parts.is_empty():stands[support] = _stand({support:tasks[task].load_uid},parts,boards)
	for text in ZONE_SIGNS:
		var sign: Array = layout.blockout.signs.get(text,[])
		var racks: Array = ZONE_SIGNS[text].filter(func(task):return tasks.has(task))
		if sign.is_empty() or racks.is_empty():continue
		var loads := {}
		for task in racks:loads[tasks[task].source_support] = tasks[task].load_uid
		stands[text] = _stand(loads,[{"visual":sign[1]}],[sign[0]])
	game.model.changed.connect(_model_changed)

func _stand(loads: Dictionary, pieces: Array, boards: Array) -> Dictionary:
	var stand := {"loads":loads,"parts":[],"boards":boards,"solids":[],"base":INF,"bounds":AABB(),"solid":true,"depth":0.0}
	for piece in pieces:
		var visual: MeshInstance3D = piece.visual
		var body: StaticBody3D = piece.get("body")
		stand.parts.append({"visual":visual,"body":body,"rest":visual.global_transform,"shown":visual.visible})
		stand.base = minf(stand.base,(visual.global_transform*visual.get_aabb()).position.y)
		if body == null:continue
		for shape in body.find_children("*","CollisionShape3D",false,false):
			var size: Vector3 = shape.shape.size
			var box: AABB = shape.global_transform*AABB(-size/2,size)
			stand.bounds = box if stand.solids.is_empty() else stand.bounds.merge(box)
			stand.solids.append({"size":size,"at":shape.global_transform})
	return stand

## A save being restored or a stage being supplied puts stands straight where
## they belong.
func _model_changed() -> void:
	if not game.started or game.staging:_update(0,true)

func _physics_process(delta: float) -> void:
	if not game.started or game.paused and not game.staging:return
	_update(delta,game.staging)

func _update(delta: float, instant: bool) -> void:
	for support in stands:
		var stand: Dictionary = stands[support]
		var wanted: bool = stand.loads.keys().any(func(source):return needed(source,stand.loads[source]))
		if stand.solid and not wanted:_set_solid(stand,false,instant)
		elif wanted and not stand.solid and (instant or not _blocked(stand)):_set_solid(stand,true,instant)
		var target := 0.0 if stand.solid else 1.0
		var depth: float = target if instant else move_toward(stand.depth,target,delta/SINK_SECONDS)
		if depth == stand.depth:continue
		stand.depth = depth
		_draw(stand)

## The load is on its stand, or on the hook on a trip that starts there. Every
## trip reads as the same crane support, so the crane's task says which.
func needed(support: String, load: String) -> bool:
	var record: Dictionary = game.model.assemblies[load] if game.model.assemblies.has(load) else game.model.items.get(load,{})
	var at: String = record.get("location","")
	if at == "support:"+support:return true
	var crane = game.equipment.get_equipment("service_crane") if game.equipment != null else null
	return crane != null and at == "support:"+crane.support and crane.tasks.get(crane.task,{}).get("source_support","") == support

func _set_solid(stand: Dictionary, solid: bool, instant: bool) -> void:
	stand.solid = solid
	for part in stand.parts:
		if part.body != null:part.body.collision_layer = PhysicsLayers.WORLD if solid else 0
	for board in stand.boards:board.visible = solid
	if solid or instant or stand.solids.is_empty():return
	# A piece left lying on a post falls with it: a sleeping body would hang there.
	var above: AABB = stand.bounds.grow(.1)
	for hit in _query(above.size,Transform3D(Basis.IDENTITY,above.get_center()),PhysicsLayers.LOOSE_PARTS|PhysicsLayers.ASSEMBLIES):
		if hit.collider is RigidBody3D:hit.collider.sleeping = false

## Squashed toward its foot, so a post sinks into the floor, or into the shelf it
## stands on, with nothing showing underneath.
func _draw(stand: Dictionary) -> void:
	var height: float = 1.0-stand.depth
	var sunk := Transform3D(Basis.from_scale(Vector3(1,maxf(height,.001),1)),Vector3(0,stand.base*(1.0-height),0))
	for part in stand.parts:
		part.visual.visible = part.shown and height > 0.0
		part.visual.global_transform = sunk*part.rest if height > 0.0 else part.rest

## A stand stays down while the player is anywhere among its posts, so they never
## rise round anyone, or while something that moves is where a post goes. Its own
## load belongs on it.
func _blocked(stand: Dictionary) -> bool:
	if stand.solids.is_empty():return false
	var whole: AABB = stand.bounds
	if not _query(whole.size,Transform3D(Basis.IDENTITY,whole.get_center()),PhysicsLayers.PLAYER).is_empty():return true
	var own: Array[RID] = []
	var crane = game.equipment.get_equipment("service_crane")
	for load in stand.loads.values():
		if crane != null and crane.stock_bodies.has(load):MotionSweep.collect_rids(crane.stock_bodies[load],own)
	for solid in stand.solids:
		for hit in _query(solid.size,solid.at,PhysicsLayers.ALL,own):
			if _moves(hit.collider):return true
	return false

func _query(size: Vector3, at: Transform3D, mask: int, exclude: Array[RID] = []) -> Array[Dictionary]:
	var shape := BoxShape3D.new()
	shape.size = (size-Vector3.ONE*TOUCH*2).max(Vector3.ONE*TOUCH)
	var query := PhysicsShapeQueryParameters3D.new()
	query.shape = shape;query.transform = at;query.collision_mask = mask;query.exclude = exclude
	return game.get_world_3d().direct_space_state.intersect_shape(query,32)

## The room's own solids never move. The parts trolley (animatable) and the mobile
## platform's base do.
func _moves(body: Object) -> bool:
	if not body is StaticBody3D or body is AnimatableBody3D:return true
	var platform = game.equipment.get_equipment("mobile_platform")
	return platform != null and platform.is_ancestor_of(body)
