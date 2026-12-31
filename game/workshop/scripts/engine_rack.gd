extends CraneParticipant
## The rack the crane takes the thrust frame's plates from (models/rigs/engine-racks): four plates one
## above the other, the next one always on top. The rests of a taken plate swing back out of the way of
## the one below. Its foot, posts and rests are solid each by itself: what comes back to it aslant meets
## them, and only straight over its place does a plate go down between the posts onto the rests
## (crane_ride.gd _try_return()). Numbers from tools/engine_stands.py.
const RigKit = preload("res://scripts/rig_kit.gd")
const PitStand = preload("res://scripts/pit_stand.gd")
## The plate on each tier, from the top, and the build it goes with. The lowest one's rests stay.
const TIERS := [["BP-201__001","booster_engine_1"],["BP-212__001",""],["BP-201__002","booster_engine_2"],["BP-212__002",""]]
## A rest turns back this far, and how fast, degrees and degrees a second.
const TURN := 90.0
const SPEED := 60.0
## The way each of a tier's four rests turns.
const WAYS := [1,-1,-1,1]
## A rest from its post inwards, in its own frame; the second pair's point the other way.
const REST := [-.05,.373,-.06,.001,-.05,.05]
var rests: Array = []
var turned: Array = []

func setup(workshop: Node, layout: Node) -> void:
	game = workshop;equipment_id = "engine_rack";name = "EngineRack"
	var data: Dictionary = layout.layout().workshop.engine_rack
	transform = Transform3D(Basis(Vector3.UP,PI/2),AssemblyRuntime.vec(data.origin))
	RigKit.add(self,"engine_plate_rack","PlateRack").cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	for tier in 4:
		var row: Array = []
		for i in 4:
			var node := "Rest%d%d"%[tier,i]
			row.append({"node":RigKit.add(self,"engine_plate_rack",node,RigKit.at("engine_plate_rack",node)),"at":RigKit.at("engine_plate_rack",node)})
			PitStand._solid(_body(row[-1].node),REST if i < 2 else [-REST[1],-REST[0]]+REST.slice(2))
		rests.append(row)
	for tier in TIERS.size():turned.append(0.0)
	var body := _body(self)
	for box in data.solids:PitStand._solid(body,box)
	game.model.changed.connect(_model_changed)
	_model_changed()

func _body(on: Node3D) -> StaticBody3D:
	var body := StaticBody3D.new();body.set_meta("player_name","plate rack")
	on.add_child(body)
	hardware.append(body.get_rid())
	return body

func _taken(tier: int) -> bool:
	# The first flange lies there as the frame it begins, the others as the pieces they are.
	var id: String = TIERS[tier][1] if not TIERS[tier][1].is_empty() else TIERS[tier][0]
	var record: Dictionary = game.model.assemblies.get(id,game.model.items.get(id,{}))
	return record.get("location","") not in ["support:plate_rack_%d"%(tier+1),"support:crane_rigging"]

## A save being restored or a stage being supplied has all of it where it belongs.
func _model_changed() -> void:
	if not game.started or game.staging:settle()

func apply(_data: Dictionary) -> void:settle()

func settle() -> void:
	for task in ["flange_1","flange_2"]:PitStand.lay(game,task,"source")
	for tier in TIERS.size():
		turned[tier] = TURN if tier < TIERS.size()-1 and _taken(tier) else 0.0
		_show(tier)

func physics(delta: float) -> void:
	if game.paused:return
	for tier in TIERS.size():
		var goal: float = TURN if tier < TIERS.size()-1 and _taken(tier) else 0.0
		if turned[tier] == goal:continue
		turned[tier] = move_toward(turned[tier],goal,SPEED*delta)
		_show(tier)

## Nothing is gripped or lifted before the crane's head is down in it.
func lift_error(_uid: String = "") -> String:return game.equipment.get_equipment("engine_head").frame_error()

func _show(tier: int) -> void:
	for i in 4:rests[tier][i].node.transform = rests[tier][i].at*Transform3D(Basis(Vector3.UP,deg_to_rad(turned[tier]*WAYS[i])))
