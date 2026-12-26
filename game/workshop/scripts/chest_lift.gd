extends "res://scripts/equipment.gd"
## The lift the chest is built on (models/rigs/chest-lift): a frame on two screw
## columns, over a steel plate that closes its pit. It parks raised. Going down,
## the frame meets the plate (the rubber rings touch) and takes it down with it;
## coming up it leaves the plate flush with the floor. It runs only while Up or
## Down is held on the pendant, which comes along in the hand as far as its cable
## goes, so the player can ride the plate. A ladder in the pit's wall is the way
## out for whoever stands on the lowered plate.
## Numbers and solids: workshop-layout.json workshop.chest_lift, in this node's
## frame (author_workshop_blockout.py chest_lift()).
const RigKit = preload("res://scripts/rig_kit.gd")
const Builder = preload("res://scripts/rig_builder.gd")
const RigSounds = preload("res://scripts/rig_sounds.gd")
const HoldButton = preload("res://scripts/equipment_button.gd")
const Motion = preload("res://scripts/equipment_motion.gd")
const Sweep = preload("res://scripts/motion_sweep.gd")
## Seconds from rest to full speed, and from full speed to rest.
const PICK_UP = .25
const BRAKE = .3
## This near a stop, it is there.
const AT_STOP = .0006
## Where the pendant sits in the hand, in the camera's frame, and how fast it follows.
const IN_HAND = Vector3(.2,-.2,-.5)
const FOLLOW = 9.0
const BUTTON_SINK = .005
const BUTTON_RADIUS = .045
## The player's feet this far under the floor count as in the pit.
const IN_PIT = .25
const CABLE_LINKS = 14
const CABLE_RADIUS = .009
const READY = Color("7fd47a")
const DARK = Color("2f383c")

var data: Dictionary
var head: AnimatableBody3D
var plate: AnimatableBody3D
var pendant: Node3D
var ladder: Node3D
## The frame's height, and its speed as a share of the full speed, up positive.
var height := 0.0
var rate := 0.0
## The way its held button runs it: 1 up, -1 down, 0 let go.
var way := 0
## Its cable ran out in this hold: a fresh press takes it again.
var _spent := false
var _buttons: Dictionary = {}
var _lamps: Array[MeshInstance3D] = []
var _lit: Material
var _dark: Material
var _cable: MultiMesh
var _cable_out: Vector3
var _rest: Transform3D
var _hum: AudioStreamPlayer3D
var _knock: AudioStreamPlayer3D

func setup(workshop: Node3D, layout: Node) -> void:
	game = workshop;equipment_id = "chest_lift";name = "ChestLift"
	data = layout.layout().workshop.chest_lift
	position = _vec(data.origin)
	height = float(data.head[1])
	_lit = game.material(READY,0.0,true);_dark = game.material(DARK,0.0)
	var fixed := _body(StaticBody3D.new(),"ChestLiftFixed")
	for model in ["pit","ground","power","boom"]:
		var at := _vec(data.poses[model])
		RigKit.add(fixed,"lift_"+model,str(model).capitalize(),Transform3D(Basis.IDENTITY,at))
		_solids(fixed,data.solids[model],at)
	_lamps.append(RigKit.lens(fixed,"lift_power","Lamp",Transform3D(Basis.IDENTITY,_vec(data.poses.power))))
	_pit(fixed)
	plate = _body(AnimatableBody3D.new(),"ChestLiftPlate")
	head = _body(AnimatableBody3D.new(),"ChestLiftFrame")
	RigKit.add(plate,"lift_plate","Plate");_solids(plate,data.solids.plate)
	RigKit.add(head,"lift_head","Head").cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	_solids(head,data.solids.head)
	_pendant()
	_hum = _sound(head);_hum.stream = RigSounds.stream("hum")
	_knock = _sound(head)
	_pose()

func _body(body: PhysicsBody3D, title: String) -> PhysicsBody3D:
	body.name = title;body.collision_layer = PhysicsLayers.WORLD;body.collision_mask = 0
	if body is AnimatableBody3D:body.sync_to_physics = false
	body.set_meta("player_name","chest lift")
	add_child(body)
	return body

## Boxes as the models' spec writes them: x0, x1, y0, y1, z0, z1.
func _solids(body: PhysicsBody3D, boxes: Array, at: Vector3 = Vector3.ZERO) -> void:
	for box in boxes:
		var solid := CollisionShape3D.new();solid.shape = BoxShape3D.new()
		solid.shape.size = Vector3(box[1]-box[0],box[3]-box[2],box[5]-box[4])
		solid.position = at+Vector3(box[0]+box[1],box[2]+box[3],box[4]+box[5])/2
		body.add_child(solid)

func _sound(parent: Node3D) -> AudioStreamPlayer3D:
	var player := AudioStreamPlayer3D.new();player.unit_size = 4;player.max_distance = 30
	parent.add_child(player)
	return player

## The pit's floor, which keeps small parts in, and the ladder. The plate passes
## 15 mm off the wall, so the ladder is flat bars over dark footholds.
func _pit(fixed: Node3D) -> void:
	var pit: Array = data.pit;var bottom: float = data.pit_floor
	_solids(fixed,[[pit[0],pit[1],bottom-.1,bottom,pit[2],pit[3]]])
	ladder = Node3D.new();ladder.name = "PitLadder";fixed.add_child(ladder)
	var kit := Builder.new();kit.begin(ladder,"pit_ladder")
	kit.block_span("pit_floor",Vector3(pit[0],bottom-.02,pit[2]),Vector3(pit[1],bottom,pit[3]),"foundation","")
	var x: float = data.ladder.x;var half: float = float(data.ladder.width)/2;var wall: float = pit[2]-.005
	for side in [-1,1]:
		kit.block_span("stile",Vector3(x+side*half-.02,-1.56,wall),Vector3(x+side*half+.02,-.04,wall+.011),"rail","pit_floor")
	for step in 6:
		var y := -.16-step*.26
		kit.block_span("foothold",Vector3(x-half+.02,y-.02,wall),Vector3(x+half-.02,y+.10,wall+.0065),"stripe","stile")
		kit.block_span("rung",Vector3(x-half+.02,y-.05,wall),Vector3(x+half-.02,y-.02,wall+.011),"rail","stile")
	kit.finish()

func _pendant() -> void:
	pendant = Node3D.new();pendant.name = "Pendant";add_child(pendant)
	_rest = Transform3D(Basis(Vector3.UP,deg_to_rad(float(data.pendant_yaw))),_vec(data.poses.pendant))
	pendant.transform = _rest
	RigKit.add(pendant,"lift_pendant","Pendant")
	_lamps.append(RigKit.lens(pendant,"lift_pendant","Lamp"))
	for run in {"Up":1,"Down":-1}:
		var button := RigKit.add(pendant,"lift_pendant",run)
		HoldButton.set_hold_handler(button,_hold.bind(1 if run == "Up" else -1))
		_buttons[run] = button
	_cable_out = _vec(data.poses.boom)+RigKit.at("lift_boom","Cable_Out").origin
	var link := CylinderMesh.new();link.top_radius = CABLE_RADIUS;link.bottom_radius = CABLE_RADIUS
	link.height = 1;link.radial_segments = 6;link.rings = 1
	_cable = MultiMesh.new();_cable.transform_format = MultiMesh.TRANSFORM_3D;_cable.mesh = link
	_cable.instance_count = CABLE_LINKS
	var drawn := MultiMeshInstance3D.new();drawn.name = "PendantCable";drawn.multimesh = _cable
	drawn.material_override = game.material(Color("1c2025"),0.0);add_child(drawn)

static func _vec(at: Array) -> Vector3:return Vector3(at[0],at[1],at[2])

# Controls -------------------------------------------------------------------
func controls() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	for run in _buttons:
		var button: MeshInstance3D = _buttons[run]
		result.append(control_entry(button,str(run).to_lower(),"Chest lift",BUTTON_RADIUS,
			{"point":pendant.global_transform*RigKit.at("lift_pendant",run).origin,"verb":"Raise" if run == "Up" else "Lower"}))
	if in_pit():
		var at := Vector3(data.ladder.x,maxf(-.45,plate.position.y+.15),float(data.pit[2])+.015)
		result.append(control_entry(ladder,"climb","Pit ladder",.25,{"point":global_transform*at,"verb":"Climb out"}))
	return result

func action_error(action: String) -> String:
	if action in ["up","down"]:return ""
	if action != "climb":return super(action)
	if not in_pit():return "Climb out from the lowered plate."
	var body := BoxShape3D.new();body.size = Vector3(.7,1.6,.7)
	var excluded: Array[RID] = [game.player.get_rid()]
	if carried_body() != null:Sweep.collect_rids(carried_body(),excluded)
	var at := global_transform*Transform3D(Basis.IDENTITY,_vec(data.ladder.out)+Vector3.UP*.95)
	return "" if Motion.overlap(self,body,at,excluded).is_empty() else "Clear the floor beside the pit ladder."

func request(action: String) -> String:
	var refusal := action_error(action)
	if refusal.is_empty() and action == "climb":
		game.player_controller.arrive(global_transform*_vec(data.ladder.out),global_transform*_rest.origin)
	return refusal

## Whether the player stands in the pit, on the lowered plate or the frame.
func in_pit() -> bool:
	var feet: Vector3 = global_transform.affine_inverse()*game.player.global_position
	var pit: Array = data.pit
	return feet.y < -IN_PIT and feet.x > pit[0] and feet.x < pit[1] and feet.z > pit[2] and feet.z < pit[3]

func _hold(held: bool, _delta: float, run: int) -> void:
	if not held:way = 0;_spent = false;return
	if _spent:return
	var post := global_transform*_vec(data.poses.power)
	var reach := Vector2(game.camera.global_position.x-post.x,game.camera.global_position.z-post.z).length()
	if reach > float(data.cable):way = 0;_spent = true;return
	if way == 0:_play("clack" if _at_stop(run) else "clunk")
	way = run

func _at_stop(run: int) -> bool:return absf(float(data.head[1 if run > 0 else 0])-height) < AT_STOP

func _play(sound: String) -> void:
	_knock.stream = RigSounds.stream(sound);_knock.play()

# Motion ---------------------------------------------------------------------
func physics(delta: float) -> void:
	if game.paused:return
	rate = move_toward(rate,float(way),delta/(PICK_UP if way != 0 else BRAKE))
	var run := int(signf(rate))
	if run != 0:_travel(run,delta)
	_pose_pendant(delta)

func _travel(run: int, delta: float) -> void:
	var speed: float = data.speed;var stop := float(data.head[1 if run > 0 else 0])
	var left := absf(stop-height)
	# It slows before a stop as it does when let go.
	rate = run*minf(absf(rate),sqrt(2*left/(speed*BRAKE)))
	var before := plate.position.y
	height = move_toward(height,stop,absf(rate)*speed*delta)
	if absf(stop-height) < AT_STOP:
		height = stop;rate = 0.0
		if left >= AT_STOP:_play("clunk")
	_pose()
	if (before < 0) != (plate.position.y < 0):_play("clunk")

func _pose() -> void:
	head.position.y = height
	plate.position.y = minf(0.0,height-float(data.meet))
	_pose_pendant(0.0)
	if game.get("equipment") != null:game.equipment.carrier_moved(equipment_id)

func moving() -> bool:return rate != 0.0

## In the hand while a button is held, else back on its hook under the boom.
func _pose_pendant(delta: float) -> void:
	var goal := _rest
	if way != 0:goal = global_transform.affine_inverse()*game.camera.global_transform*Transform3D(Basis.IDENTITY,IN_HAND)
	pendant.transform = pendant.transform.interpolate_with(goal,1-exp(-FOLLOW*delta))
	for run in _buttons:
		_buttons[run].position.z = -BUTTON_SINK if way == (1 if run == "Up" else -1) else 0.0
	for lamp in _lamps:lamp.material_override = _dark if moving() else _lit
	if moving() != _hum.playing:
		if moving():_hum.play()
		else:_hum.stop()
	var from := _cable_out;var to := pendant.transform*RigKit.at("lift_pendant","Cable").origin
	var sag := .06*Vector2(to.x-from.x,to.z-from.z).length()
	var last := from
	for link in CABLE_LINKS:
		var t := float(link+1)/CABLE_LINKS
		var next := from.lerp(to,t)+Vector3.DOWN*sag*4*t*(1-t)
		var along := next-last;var length := maxf(along.length(),.001)
		var turn := Basis(Quaternion(Vector3.UP,along/length)) if along.length() > .001 else Basis.IDENTITY
		_cable.set_instance_transform(link,Transform3D(turn.scaled_local(Vector3(1,length,1)),(last+next)/2))
		last = next

func carries(body: CollisionObject3D) -> bool:return body == plate or body == head

func cargo_decks() -> Array[Dictionary]:
	var box: Array = data.solids.plate[0]
	return [{"body":plate,"bounds":AABB(Vector3(box[0],-.01,box[4]),Vector3(box[1]-box[0],.06,box[5]-box[4]))}]
