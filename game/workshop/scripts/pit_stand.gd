extends CraneParticipant
## A stand on a plate in the floor: it lies under two flush lids until it is wanted, then the lids slide
## apart under the floor and the plate comes up. It moves by itself. What it carries is model state, so
## saves, stage jumps and undo need nothing of their own (as empty_stands.gd). Nobody can fall in: the
## floor under the player's feet stays whole, and it waits while anyone or anything is over it.
## Used by engine_bed.gd and engine_cart.gd; numbers and solids from tools/engine_stands.py.
const RigKit = preload("res://scripts/rig_kit.gd")
const Hangar = preload("res://scripts/hangar_dressing.gd")
const Names = preload("res://scripts/player_names.gd")
const Layout = preload("res://scripts/hangar_layout.gd")
const Sweep = preload("res://scripts/motion_sweep.gd")
## Seconds for the lids to slide under the floor, and for the plate to come up after them.
const LIDS := 3.0
const RISE := 5.0
## The lids drop this far first, so that the floor closes over them.
const DROP := .05
## The well's walls end this far under the floor, so that no two tops lie in one plane.
const UNDER := .002
## Kept clear around what comes up.
const MARGIN := .25
var data: Dictionary
## Kept clear this high.
var head := 2.75
var plate: StaticBody3D
var lids: Array[MeshInstance3D] = []
## 0 with the lids shut, 1 with the plate up.
var way := 0.0
var moving: bool:
	get:return way > 0.0 and way < 1.0

## The well with its lids and the empty plate, from the kit's `model`.
func _pit(workshop: Node, id: String, numbers: Dictionary, model: String, player_name: String) -> void:
	game = workshop;equipment_id = id;name = id.to_pascal_case();data = numbers
	position = AssemblyRuntime.vec(data.origin)
	RigKit.add(self,model,"Well",Transform3D(Basis.IDENTITY,Vector3.DOWN*UNDER),[],{},Hangar.Shell.LAYER)
	for lid in ["Cover0","Cover1"]:lids.append(RigKit.add(self,model,lid,Transform3D.IDENTITY,[],{},Hangar.Shell.LAYER))
	plate = StaticBody3D.new()
	plate.name = name+"Plate"
	plate.set_meta("player_name",player_name)
	add_child(plate)
	RigKit.add(plate,model,"Platen",Transform3D.IDENTITY,[],{},Hangar.Shell.LAYER)

static func _solid(body: Node3D, box: Array) -> void:
	var shape := CollisionShape3D.new();shape.shape = BoxShape3D.new()
	shape.shape.size = Vector3(box[1]-box[0],box[3]-box[2],box[5]-box[4])
	shape.position = Vector3(box[0]+box[1],box[2]+box[3],box[4]+box[5])/2
	body.add_child(shape)

## Lays the crane's load of `trip` where that trip takes it from ("source") or puts it down ("receiver"),
## if it is there. On the magnets the crane moves it.
static func lay(workshop: Node, trip: String, end: String) -> void:
	var spec: Dictionary = Layout.layout().crane.tasks[trip]
	if not workshop.model.assemblies.has(spec.load_uid) or workshop.model.assemblies[spec.load_uid].location != "support:"+str(spec[end+"_support"]):return
	var body: Node3D = workshop.assembly_node(spec.load_uid)
	body.global_transform = Layout.authored_pose(spec[end+"_pose"]);body.force_update_transform()

## Follows the build from here on.
func _begin() -> void:
	game.model.changed.connect(_model_changed)
	_model_changed()
	_pose()

## Whether it is wanted up.
func needed() -> bool:return false

## A save being restored or a stage being supplied puts it straight where it belongs.
func _model_changed() -> void:
	if not game.started or game.staging:settle()

## A save loaded into a running workshop too: what stands on it is there already, in its way up.
func apply(_data: Dictionary) -> void:settle()

func settle() -> void:
	blocked_reason = ""
	_move(1.0 if needed() else 0.0)
	# Solid where it now is, for whoever asks within the same step.
	for body in [plate]+plate.find_children("*","StaticBody3D",true,false):body.force_update_transform()

func physics(delta: float) -> void:
	if game.paused:return
	var goal := 1.0 if needed() else 0.0
	if way == goal:
		blocked_reason = ""
		return
	blocked_reason = _in_the_way()
	if blocked_reason.is_empty():_move(move_toward(way,goal,delta/(LIDS+RISE)))

func _move(to: float) -> void:
	if to == way:return
	way = to
	_pose()

func _pose() -> void:
	var open: float = clampf(way*(LIDS+RISE)/LIDS,0.0,1.0)
	var up: float = clampf((way*(LIDS+RISE)-LIDS)/RISE,0.0,1.0)
	for index in lids.size():
		lids[index].position = AssemblyRuntime.vec(data.lids[index])*smoothstep(.1,1.0,open)+Vector3.DOWN*DROP*smoothstep(0.0,.1,open)
	plate.position.y = -float(data.stroke)*(1.0-smoothstep(0.0,1.0,up))
	plate.collision_layer = PhysicsLayers.WORLD if up > 0.0 else 0
	plate.visible = open > 0.0
	for lid in lids:lid.visible = up < 1.0

## The player, or something on the lids or over them, up to the bed's own height.
func _in_the_way() -> String:
	var found := ""
	var own: Array[RID] = []
	Sweep.collect_rids(self,own)
	for hole in data.holes:
		var query := PhysicsShapeQueryParameters3D.new()
		query.shape = BoxShape3D.new()
		query.shape.size = Vector3(hole[1]-hole[0]+MARGIN*2,head,hole[3]-hole[2]+MARGIN*2)
		query.transform.origin = Vector3((hole[0]+hole[1])/2,head/2+.02,(hole[2]+hole[3])/2)
		query.collision_mask = PhysicsLayers.ALL
		query.exclude = own
		for hit in get_world_3d().direct_space_state.intersect_shape(query,32):
			if hit.collider == game.player:return Refusal.STEP_BACK
			var named: String = Names.obstacle(game.model,hit.collider)
			found = Refusal.IN_THE_WAY if named.is_empty() else Refusal.move(Names.brief(named))
	return found
