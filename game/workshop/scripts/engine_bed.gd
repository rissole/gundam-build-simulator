extends WorkshopEquipment
## The engines' stands (models/rigs/engine-stands): the service bed with the axle block as its end
## piece, one machine on a plate in the floor. It comes up by itself once both chambers are finished,
## or as soon as an axle is wanted, and lies under two flush lids before that. What it carries is model
## state, so saves, stage jumps and undo need nothing of their own (as empty_stands.gd). Nobody can fall
## in: the floor under the player's feet stays whole, and it waits while anyone or anything is over it.
## Numbers and solids: workshop-layout.json workshop.engine_bed (tools/engine_stands.py).
const RigKit = preload("res://scripts/rig_kit.gd")
const Hangar = preload("res://scripts/hangar_dressing.gd")
const Names = preload("res://scripts/player_names.gd")
const CHAMBERS := ["booster_chamber_1","booster_chamber_2"]
const AXLES := ["booster_axle_1","booster_axle_2"]
## Seconds for the lids to slide under the floor, and for the plate to come up after them.
const LIDS := 3.0
const RISE := 5.0
## The lids drop this far first, so that the floor closes over them.
const DROP := .05
## The well's walls end this far under the floor, so that no two tops lie in one plane.
const UNDER := .002
## Kept clear around what comes up, and how high.
const MARGIN := .25
const HEAD := 2.75
var data: Dictionary
var plate: AnimatableBody3D
var lids: Array[MeshInstance3D] = []
## 0 with the lids shut, 1 with the plate up.
var way := 0.0
var moving: bool:
	get:return way > 0.0 and way < 1.0

func setup(workshop: Node, layout: Node) -> void:
	game = workshop;equipment_id = "engine_bed";name = "EngineBed"
	data = layout.layout().workshop.engine_bed
	position = AssemblyRuntime.vec(data.origin)
	RigKit.add(self,"bed_pit","Well",Transform3D(Basis.IDENTITY,Vector3.DOWN*UNDER),[],{},Hangar.Shell.LAYER)
	for lid in ["Cover0","Cover1"]:lids.append(RigKit.add(self,"bed_pit",lid,Transform3D.IDENTITY,[],{},Hangar.Shell.LAYER))
	plate = AnimatableBody3D.new()
	plate.name = "EngineBedPlate";plate.sync_to_physics = false
	plate.set_meta("player_name","axle block")
	add_child(plate)
	RigKit.add(plate,"bed_pit","Platen",Transform3D.IDENTITY,[],{},Hangar.Shell.LAYER)
	var drawn: Array = RigKit.parts("service_bed").filter(func(node):return not node.begins_with("Contact"))
	# Folded in the frame of the first: the spine's is the bed's own.
	drawn.erase("Spine");drawn.push_front("Spine")
	for model in [["service_bed",drawn,Vector3.ZERO],["axle_block",["AxleBlock"],AssemblyRuntime.vec(data.block)]]:
		RigKit.add(plate,model[0],model[1],Transform3D(Basis.IDENTITY,model[2])).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	for box in data.solids:
		var shape := CollisionShape3D.new();shape.shape = BoxShape3D.new()
		shape.shape.size = Vector3(box[1]-box[0],box[3]-box[2],box[5]-box[4])
		shape.position = Vector3(box[0]+box[1],box[2]+box[3],box[4]+box[5])/2
		plate.add_child(shape)
	for index in AXLES.size():
		if game.model.assemblies.has(AXLES[index]):_place(AXLES[index],AssemblyRuntime.vec(data.shoulders[index]))
	game.model.changed.connect(_model_changed)
	_model_changed()
	_pose()

## The shoulder of the block an axle stands on.
func _place(build: String, at: Vector3) -> void:
	var place := Node3D.new()
	var station: String = game.runtime.definition(build).only_station
	place.name = station.to_pascal_case()
	place.set_meta("player_name","axle block")
	add_child(place)
	place.global_position = at
	place.set_meta("accepts_builds",[build])
	place.set_meta("work_volume",Vector3.ONE*3.0);place.set_meta("work_radius",1.5)
	place.set_meta("station_error",func(_build: String) -> String:return "" if way == 1.0 else Refusal.MOVING)
	game.stations[station] = place

## Wanted from the end of the chambers on, and by whoever begins with an axle.
func needed() -> bool:
	if AXLES.any(func(id):return game.model.assemblies.has(id) and game.model.assemblies[id].location != "loose"):return true
	if CHAMBERS.all(func(id):return game.model.assemblies.has(id) and game.model.milestone(id,"ready")):return true
	return str(game.manual_progress.tracked().get("owner","")) in AXLES if game.get("manual_progress") != null else false

## A save being restored or a stage being supplied puts it straight where it belongs.
func _model_changed() -> void:
	if game.started and not game.staging:return
	blocked_reason = ""
	_move(1.0 if needed() else 0.0)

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
	for hole in data.holes:
		var query := PhysicsShapeQueryParameters3D.new()
		query.shape = BoxShape3D.new()
		query.shape.size = Vector3(hole[1]-hole[0]+MARGIN*2,HEAD,hole[3]-hole[2]+MARGIN*2)
		query.transform.origin = Vector3((hole[0]+hole[1])/2,HEAD/2+.02,(hole[2]+hole[3])/2)
		query.collision_mask = PhysicsLayers.ALL
		query.exclude = [plate.get_rid()]
		for hit in get_world_3d().direct_space_state.intersect_shape(query,32):
			if hit.collider == game.player:return Refusal.STEP_BACK
			var named: String = Names.obstacle(game.model,hit.collider)
			found = Refusal.IN_THE_WAY if named.is_empty() else Refusal.move(Names.brief(named))
	return found
