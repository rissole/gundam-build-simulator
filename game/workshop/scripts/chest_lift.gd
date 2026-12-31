extends CraneParticipant
## The lift the chest is built on (models/rigs/chest-lift): a frame on two screw
## columns, over a steel plate that closes its pit. It parks raised. Going down,
## the frame meets the plate (the rubber rings touch) and takes it down with it;
## coming up it leaves the plate flush with the floor. It runs only while Up or
## Down is held on the pendant, which comes along in the hand as far as its cable
## goes, so the player can ride the plate. The boom it hangs from turns after the
## hand and stays where it was left. A ladder in the pit's wall is the way out for
## whoever stands on the lowered plate. It stops short of whatever is in its way.
## Numbers and solids: workshop-layout.json workshop.chest_lift, in this node's
## frame (author_workshop_blockout.py chest_lift()).
const RigKit = preload("res://scripts/rig_kit.gd")
const Builder = preload("res://scripts/rig_builder.gd")
const RigSounds = preload("res://scripts/rig_sounds.gd")
const HoldButton = preload("res://scripts/equipment_button.gd")
const Motion = preload("res://scripts/equipment_motion.gd")
const Sweep = preload("res://scripts/motion_sweep.gd")
const Names = preload("res://scripts/player_names.gd")
const Hangar = preload("res://scripts/hangar_dressing.gd")
const RAISE_FIRST := "Raise the chest lift"
const LOWER_FIRST := "Lower the chest lift"
## Two lamps meet over it, so it takes the hall's deeper yellow: the brighter ones burn out here.
const PAINTS := {"yellow":"marking","steel":"worn"}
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
## It stops this far before what is in its way.
const CLEAR = .03
## What stands on the closed plate is looked for this high above it.
const STANDING = 1.0
## The boom's turn from its front (to -z), kept over the lift's own ground, and how
## fast the hand draws it round. Nearer the post than this, the hand gives no direction.
const BOOM_TURN = [-15.0,180.0]
const BOOM_FOLLOW = 4.0
const BOOM_SPEED = 1.6
const BOOM_NEAR = .3
## What hangs on the crane, this near the pit's middle or the post, sends the boom to its front.
const CRANE_NEAR = 4.5
## The hook holds the lift down from this far off its middle (x, z), and its magnets hang this far under it.
const HOOK_OVER = Vector2(2.6,2.3)
const HOOK_HANGS = 1.65
const CABLE_LINKS = 14
const CABLE_RADIUS = .009
const READY = Color("7fd47a")
const DARK = Color("2f383c")
const HELD = Color("e0503c")

## The base built on the frame, and where it is: on the frame, or its first beam on the
## chest's rack (tools/author_chest_build.py).
const BASE := "chest_base"
const BED := "chest_lift_bed"
const RACK := "chest_beam_rack_1"
const FIRST_BEAM := "Side beam first"
const FINISH_FIRST := "Finish the chest base"
const ROUND_PIT := "Go round the pit"

var data: Dictionary
var head: AnimatableBody3D
var plate: AnimatableBody3D
var pendant: Node3D
var ladder: Node3D
var boom: AnimatableBody3D
## The boom's turn from its front, in radians.
var boom_yaw := 0.0
## The frame's height, and its speed as a share of the full speed, up positive.
var height := 0.0
var rate := 0.0
var moving: bool:
	get:return rate != 0.0
## The way its held button runs it: 1 up, -1 down, 0 let go.
var way := 0
## Why it stands though a button is held.
## Its cable ran out in this hold: a fresh press takes it again.
var _spent := false
var _buttons: Dictionary = {}
var _lamps: Array[MeshInstance3D] = []
var _lit: Material
var _dark: Material
var _held: Material
## This tick's obstruction by way, so the prompt and the motion ask once.
var _asked: Dictionary = {}
var _asked_at := -1
## The chest is rigid during travel. A change to the fitted parts updates its collision revision.
var _base_geometry := Sweep.RigidGeometry.new()
var _cable: MultiMesh
var _cable_out: Vector3
## Where the pendant hangs: on the boom, and from there in the lift's frame.
var _hang: Transform3D
var _rest: Transform3D
var _hum: AudioStreamPlayer3D
var _knock: AudioStreamPlayer3D

func setup(workshop: Node3D, layout: Node) -> void:
	game = workshop;equipment_id = "chest_lift";name = "ChestLift"
	data = layout.layout().workshop.chest_lift
	position = _vec(data.origin)
	height = float(data.head[1])
	_lit = game.material(READY,0.0,true);_dark = game.material(DARK,0.0)
	_held = game.material(HELD,0.0,true)
	var fixed := _body(StaticBody3D.new(),"ChestLiftFixed")
	for model in ["pit","ground","power"]:
		var at := _vec(data.poses[model])
		RigKit.add(fixed,"lift_"+model,str(model).capitalize(),Transform3D(Basis.IDENTITY,at),["yellow"] if model == "pit" else [],PAINTS,1 if model == "power" else Hangar.Shell.LAYER)
		_solids(fixed,data.solids[model],at)
	_lamps.append(RigKit.lens(fixed,"lift_power","Lamp",Transform3D(Basis.IDENTITY,_vec(data.poses.power))*RigKit.at("lift_power","Lamp")))
	# The kerb is floor paint, as the bays' lines; what lies in the floor is lit as the floor is.
	var kerb := RigKit.add(fixed,"lift_pit","Pit",Transform3D.IDENTITY,["steel","deep_slate","rubber"],{},Hangar.Shell.LAYER)
	kerb.name = "Kerb";kerb.material_override = Hangar.floor_line(Color(Hangar.MARKING))
	_pit(fixed)
	plate = _body(AnimatableBody3D.new(),"ChestLiftPlate")
	head = _body(AnimatableBody3D.new(),"ChestLiftFrame")
	RigKit.add(plate,"lift_plate","Plate",Transform3D.IDENTITY,[],PAINTS,Hangar.Shell.LAYER)
	_solids(plate,data.solids.plate)
	RigKit.add(head,"lift_head","Head",Transform3D.IDENTITY,[],PAINTS).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	_solids(head,data.solids.head)
	boom = _body(AnimatableBody3D.new(),"ChestLiftBoom")
	boom.position = _vec(data.poses.boom)
	RigKit.add(boom,"lift_boom","Boom",Transform3D.IDENTITY,[],PAINTS);_solids(boom,data.solids.boom)
	_pendant()
	_hum = _sound(head);_hum.stream = RigSounds.stream("hum")
	_knock = _sound(head)
	_pose()
	game.model.changed.connect(_sync_base)
	_sync_base.call_deferred()

## The two fixed rail strips are part of lift_ground. They stay put through
## the full stroke. The rear beam datum is 3.60 m forward of its installed pose.
var cockpit_track: Node3D

func dock_track(station: Node3D) -> void:
	cockpit_track = station
	station.reparent(get_node("ChestLiftFixed"),false)
	station.position = Vector3(0,.274,-3.2)

func _base_at() -> String:return str(game.model.assemblies.get(BASE,{}).get("location","")).trim_prefix("support:")

## The base's body while it lies on the frame: it goes along.
func _base_body() -> AnimatableBody3D:return game.runtime.node(BASE) as AnimatableBody3D if _base_at() == BED else null

## The base lies where the crane's trips say, and goes with the frame. On the magnets
## the crane moves it. A stage that passed it over keeps it out of sight.
func _sync_base() -> void:
	var at := _base_at()
	var out: bool = not str(game.model.kept_out(BASE)).is_empty()
	var body: AnimatableBody3D = game.runtime.node(BASE) if at in [BED,RACK] or out else null
	var trip: Dictionary = preload("res://scripts/hangar_layout.gd").layout().crane.tasks.get("side_beam_1",{})
	if not is_instance_valid(body) or trip.is_empty():return
	var pose: Transform3D = preload("res://scripts/hangar_layout.gd").authored_pose(trip.receiver_pose if at == BED else trip.source_pose)
	if at == BED:pose.origin.y += height-float(data.head[1])
	var layer := 0 if out else PhysicsLayers.LOOSE_PARTS
	if body.visible != out and body.collision_layer == layer and body.global_transform.is_equal_approx(pose):return
	body.visible = not out;body.collision_layer = layer
	body.global_transform = pose;body.force_update_transform()
	PhysicsServer3D.body_set_state(body.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM,pose)

# The crane's trips ----------------------------------------------------------
## A load goes on with the lift where its place needs it: the base's own up, the skeleton's down.
func start_error(uid: String = "") -> String:
	var gauge: Node=game.equipment.get_equipment("dock_gauge")
	if gauge!=null and gauge.in_dock():return "Finish gauging"
	var place: Dictionary = game.model.definitions.assemblies[BASE].slots.get(uid,{})
	if place.get("requires_state",{}).get("state",{}).get("lowered",false):return "" if not moving and _at_stop(-1) else ask("down",LOWER_FIRST)
	if moving or not _at_stop(1):return ask("up",RAISE_FIRST)
	return "" if uid in ["",BASE] or _base_at() == BED else FIRST_BEAM
## The finished chest stands on the frame until it is off it.
func source_rests() -> Array[RID]:return [head.get_rid()]

func source_error(uid: String = "") -> String:
	if uid != BASE:return Refusal.WRONG_LOAD
	if not game.model.milestone(BASE,"flight"):return "Finish the chest"
	var piece: String = game.equipment.get_equipment("armour_drive").waiting()
	if piece != "":return piece
	return start_error(BASE)

func receiving_error(uid: String = "", _destination: String = "") -> String:return start_error(uid)
## All but what the crane holds until it is fastened (the neck's foot, the neck).
func seat_holds(_uid: String = "") -> bool:
	var crane := _crane()
	return crane == null or crane.ride == null or bool(crane.ride.spec.get("routes",{}).get(crane.task,{}).get("seat_holds",true))

## A fastener driven from above on a high, crane-held load needs the rider's deck.
## Side pins are worked from the floor. Keep the stock cue until a part fits.
func platform_for(owner: String, places: Array) -> Array:
	if owner != BASE or places.is_empty():return []
	if places.all(func(place):return place.get("owner")==BASE and place.has("sid") and game.model.slot_definition(BASE,place.sid).get("mobile_deck",false)):
		var platform: Node=game.equipment.get_equipment("mobile_platform")
		if platform==null or platform.drive_controls.is_open:return []
		var point: Vector3=game.components.slot_point(BASE,places[0].sid)
		if platform.rider()!=null and game.camera.global_position.distance_to(point)<=game.REACH and game.targeting.can_see(point,[game.runtime.node(BASE)]):return []
		var entry: Dictionary=platform.controls()[0]
		entry.leads=true
		return [entry]
	var crane := _crane()
	if crane == null or crane.ride == null or crane.attached_count() == 0 or crane.load_owner != BASE or not crane._installed() or crane.ride.rider() != null:return []
	for place in places:
		if place.get("owner") != BASE or not place.has("sid"):return []
		var sid: String = place.sid
		var offset: Array = game.model.slot_definition(BASE,sid).get("target_offset",[0,0,0])
		if offset[1] <= 0 or game.components.slot_point(BASE,sid).y <= preload("res://scripts/player_controller.gd").EYE:return []
	# Finish this trip's pocket stock while still beside the drawers.
	for stock in game.manual_placement_guidance.pickup_sources():
		if stock.has("bin") and game.camera.global_position.distance_to(stock.point)<=game.REACH:return []
	var entries: Array = crane.console_entries()
	for entry in entries:entry.leads = true
	return entries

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
	_hang = Transform3D(Basis(Vector3.UP,deg_to_rad(float(data.pendant_yaw))),_vec(data.poses.pendant)-boom.position)
	RigKit.add(pendant,"lift_pendant","Pendant")
	_lamps.append(RigKit.lens(pendant,"lift_pendant","Lamp",RigKit.at("lift_pendant","Lamp")))
	for run in {"Up":1,"Down":-1}:
		var button := RigKit.add(pendant,"lift_pendant",run,RigKit.at("lift_pendant",run))
		HoldButton.set_hold_handler(button,_hold.bind(1 if run == "Up" else -1))
		_buttons[run] = button
	var link := CylinderMesh.new();link.top_radius = CABLE_RADIUS;link.bottom_radius = CABLE_RADIUS
	link.height = 1;link.radial_segments = 6;link.rings = 1
	_cable = MultiMesh.new();_cable.transform_format = MultiMesh.TRANSFORM_3D;_cable.mesh = link
	_cable.instance_count = CABLE_LINKS
	var drawn := MultiMeshInstance3D.new();drawn.name = "PendantCable";drawn.multimesh = _cable
	drawn.material_override = game.material(Color("1c2025"),0.0);add_child(drawn)
	_turn_boom(0.0)
	pendant.transform = _rest

static func _vec(at: Array) -> Vector3:return Vector3(at[0],at[1],at[2])

# Controls -------------------------------------------------------------------
func controls() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	for run in _buttons:
		if _at_stop(1 if run == "Up" else -1):continue
		var button: MeshInstance3D = _buttons[run]
		result.append(control_entry(button,str(run).to_lower(),"Chest lift",BUTTON_RADIUS,
			{"point":pendant.global_transform*RigKit.at("lift_pendant",run).origin,"verb":"Raise" if run == "Up" else "Lower"}))
	if in_pit():
		var at := Vector3(data.ladder.x,maxf(-.45,plate.position.y+.15),float(data.pit[2])+.015)
		result.append(control_entry(ladder,"climb","Pit ladder",.25,{"point":global_transform*at,"verb":"Climb out"}))
	return result

# In the manual the crane's trips to it ask for Up while it is down, and the finished floor for Down (author_chest_build.py).
const MANUAL_COMMANDS = ["up","down"]
func manual_commands() -> Array:return MANUAL_COMMANDS
func command_label(action: String, _task: String = "") -> String:return {"up":"Raise the lift","down":"Lower the lift"}.get(action,"")
func manual_subject(_objective: Dictionary) -> String:return "Chest lift"
func manual_state() -> Dictionary:return {"raised":_at_stop(1),"lowered":_at_stop(-1)}
func manual_effect(objective: Dictionary) -> Dictionary:return {"up":{"raised":true},"down":{"lowered":true}}.get(objective.get("command",""),{})

func action_error(action: String) -> String:
	if action in ["up","down"]:return _obstruction(1 if action == "up" else -1)
	if action != "climb":return super(action)
	if not in_pit():return ask("down","Lower the lift")
	var out := _way_out()
	return "" if out.has("at") else _beside_ladder(out.get("body"))

func request(action: String) -> String:
	var refusal := action_error(action)
	if refusal.is_empty() and action == "climb":
		game.player_controller.arrive(global_transform*(_way_out().at as Vector3),global_transform*_rest.origin)
	return refusal

## Where the ladder lets the player out, in the lift's frame: at its own top, else the
## nearest free place round the pit, so nothing left at the ladder shuts anyone in.
func _ways_out() -> Array[Vector3]:
	var top := _vec(data.ladder.out);var pit: Array = data.pit;var off: float = pit[2]-top.z
	var places: Array[Vector3] = []
	for step in 5:
		var x := lerpf(pit[0],pit[1],step/4.0);var z := lerpf(pit[2],pit[3],step/4.0)
		places.append_array([Vector3(x,0,pit[2]-off),Vector3(x,0,pit[3]+off),Vector3(pit[0]-off,0,z),Vector3(pit[1]+off,0,z)])
	places.sort_custom(func(a,b):return a.distance_squared_to(top) < b.distance_squared_to(top))
	places.push_front(top)
	return places

## The first free one as "at", else the "body" that stands at the ladder's top.
func _way_out() -> Dictionary:
	var room := BoxShape3D.new();room.size = Vector3(.7,1.6,.7)
	var excluded: Array[RID] = [game.player.get_rid()]
	if carried_body() != null:Sweep.collect_rids(carried_body(),excluded)
	var first: Object = null
	for place in _ways_out():
		var hit: Dictionary = Motion.overlap(self,room,global_transform*Transform3D(Basis.IDENTITY,place+Vector3.UP*.95),excluded)
		if hit.is_empty():motion_obstruction = {};return {"at":place}
		if first == null:first = hit.get("collider")
	return {"body":first}

func _beside_ladder(body: Object) -> String:
	var named: String = Names.obstacle(game.model,body)
	if named == Names.EQUIPMENT.service_crane:return Refusal.move(named)
	var away: String = Motion.away(game.model,body)
	return away if not away.is_empty() else Refusal.IN_THE_WAY

## Whether the player stands in the pit, on the lowered plate or the frame.
func in_pit() -> bool:
	var feet: Vector3 = global_transform.affine_inverse()*game.player.global_position
	var pit: Array = data.pit
	return feet.y < -IN_PIT and feet.x > pit[0] and feet.x < pit[1] and feet.z > pit[2] and feet.z < pit[3]

func _hold(held: bool, _delta: float, run: int) -> void:
	if not held:way = 0;_spent = false;blocked_reason = "";motion_obstruction = {};return
	if _spent:return
	var post := global_transform*_vec(data.poses.power)
	var reach := Vector2(game.camera.global_position.x-post.x,game.camera.global_position.z-post.z).length()
	if reach > float(data.cable):way = 0;_spent = true;blocked_reason = "";return
	if way == 0:_play("clunk")
	way = run

func _at_stop(run: int) -> bool:return absf(float(data.head[1 if run > 0 else 0])-height) < AT_STOP

func _play(sound: String) -> void:
	_knock.stream = RigSounds.stream(sound);_knock.play()

# Motion ---------------------------------------------------------------------
func physics(delta: float) -> void:
	_retract_fork(delta)
	if game.paused:return
	rate = move_toward(rate,float(way),delta/(PICK_UP if way != 0 else BRAKE))
	var run := int(signf(rate))
	if run != 0:_travel(run,delta)
	_follow_hand(delta)
	_pose_pendant(delta)

func _travel(run: int, delta: float) -> void:
	var speed: float = data.speed;var stop := float(data.head[1 if run > 0 else 0])
	var left := absf(stop-height)
	# It slows before a stop as it does when let go.
	rate = run*minf(absf(rate),sqrt(2*left/(speed*BRAKE)))
	blocked_reason = _obstruction(run)
	if not blocked_reason.is_empty():
		if absf(rate) > .2:_play("clunk")
		rate = 0.0;return
	var before := plate.position.y
	height = move_toward(height,stop,absf(rate)*speed*delta)
	if absf(stop-height) < AT_STOP:
		height = stop;rate = 0.0
		if left >= AT_STOP:_play("clunk")
	_pose()
	if (before < 0) != (plate.position.y < 0):_play("clunk")

## Why it can't go on, 1 up or -1 down, from where it stands; "" when the way is clear.
func _obstruction(run: int) -> String:
	if _asked_at != Engine.get_physics_frames():_asked = {};_asked_at = Engine.get_physics_frames()
	if not _asked.has(run):
		motion_obstruction = {}
		var words := _in_the_way(run)
		_asked[run] = {"words":words,"way":Refusal.way(words)}
	return Refusal.again(_asked[run].words,_asked[run].way)

func _latched() -> bool:
	return cockpit_track!=null and cockpit_track.get_meta("latched",false)

func _in_the_way(run: int) -> String:
	if run>0 and cockpit_track!=null and cockpit_track.get_meta("crossing",false):return "Finish the ride"
	if run>0 and _latched() and not cockpit_track.get_meta("shut",false):return "Finish the cockpit"
	var gauge: Node=game.equipment.get_equipment("dock_gauge")
	if gauge!=null and gauge.in_dock():return "Finish gauging"
	if _at_stop(run):return ""
	# A seated load moves with the bed, even when the hook clears the sweep.
	var crane := _crane()
	if crane != null and crane.attached_count() > 0 and ((crane.config.spec.get("receiver_equipment") == equipment_id and crane._installed()) or (crane.config.spec.get("source_equipment") == equipment_id and _base_at()==BED)):
		if crane._installed() and not crane._seat_holds() and not crane.secured():return crane._retention_block(false)
		return Refusal.crane(Refusal.MAGNETS_OFF)
	if run < 0 and _base_at() == BED and not game.model.milestone(BASE,"floored"):return FINISH_FIRST
	if run > 0 and _base_at() == BED and game.model.milestone(BASE,"necked") and not game.model.milestone(BASE,"cabled"):
		return "Hang both cockpit coils first"
	if run > 0 and _under_hook():return Refusal.crane(Refusal.RAISE_CRANE)
	var hoist = game.equipment.get_equipment("floor_hoist")
	var kept: String = hoist.keeps(BASE) if hoist != null else ""
	if not kept.is_empty():return kept
	var next := move_toward(height,float(data.head[1 if run > 0 else 0]),CLEAR)
	var meet: float = data.meet
	var error := _on_plate() if run < 0 else ""
	# The frame by itself, over the plate: whoever stands on the frame goes along.
	var from := maxf(height,meet);var to := maxf(next,meet)
	if error.is_empty() and from != to:
		var riding: Array[CollisionObject3D] = []
		var floor := EquipmentRegistry.rider_floor(game)
		if floor == head or floor != null and floor == _base_body():riding = _riders()
		error = _sweep(run,from,to,_frame(),riding)
	# Both together, with all that stands on them. Nothing is under the plate.
	from = minf(height,meet);to = minf(next,meet)
	if error.is_empty() and from != to:error = _sweep(run,from,to,_frame()+[plate],passengers())
	return error

## The crane's hook over the base, too low for it to come up: the magnets are no solid the sweep would meet.
func _under_hook() -> bool:
	var base := _base_body()
	var crane = game.equipment.get_equipment("service_crane")
	if base == null or crane == null:return false
	var hook: Vector3 = to_local(crane._beam_pose().origin)
	if absf(hook.x) > HOOK_OVER.x or absf(hook.z) > HOOK_OVER.y:return false
	_base_geometry.read(base)
	var boxes: Array = _base_geometry.proxy if not _base_geometry.proxy.is_empty() else _base_geometry.shapes
	var top := -INF
	for box in boxes:top = maxf(top,(base.global_transform*(box.transform as Transform3D)*Sweep.local_bounds(box.shape)).end.y)
	return to_global(hook).y-HOOK_HANGS < top+CLEAR

## The frame, with the base on it.
func _frame() -> Array:
	if _base_body()==null:return [head]
	return [head,_base_body(),cockpit_track] if _latched() else [head,_base_body()]

func _riders() -> Array[CollisionObject3D]:
	var riding: Array[CollisionObject3D] = [game.player]
	if carried_body() != null:riding.append(carried_body())
	return riding

func _own() -> Array[RID]:
	var own: Array[RID] = []
	Sweep.collect_rids(self,own)
	# A cockpit on the stationary track must still obstruct the travelling
	# head if a later build ever protrudes across the pit.
	if cockpit_track!=null and not _latched():
		var parked: Array[RID] = []
		Sweep.collect_rids(cockpit_track,parked)
		for rid in parked:own.erase(rid)
	var base := _base_body()
	if base != null:
		_base_geometry.read(base)
		own.append_array(_base_geometry.rids)
	return own

func _sweep(run: int, from: float, to: float, bodies: Array, riding: Array[CollisionObject3D]) -> String:
	var shapes: Array[Dictionary] = [];var inverse := global_transform.affine_inverse()
	var ignored := _own()
	var base := _base_body()
	for body in bodies:
		if body != base:Sweep.collect_shapes(body,inverse,shapes)
	for body in riding:
		Sweep.collect_rids(body,ignored)
		if run > 0:Sweep.collect_shapes(body,inverse,shapes)
	# A little inside the solids, so what only touches their sides stops nothing.
	var pose := func(p):return global_transform.translated(Vector3.UP*(lerpf(from,to,p)-height))
	var groups := [{"shapes":shapes,"linear":true,"margin":-.002}]
	if base != null:
		var local := inverse*base.global_transform
		# Like a crane load, the base needs a detailed sweep only when something
		# crosses its enclosing boxes. A box alone can never refuse the motion.
		var group := {"shapes":_base_geometry.shapes,"frame":func(at):return at*local,"linear":true,"margin":-.002}
		if not _base_geometry.proxy.is_empty():
			var coarse := group.merged({"shapes":_base_geometry.proxy},true)
			if Motion.sweep(self,groups+[coarse],1,pose,ignored).is_empty():return ""
			motion_obstruction = {}
		groups.append(group)
	while true:
		var hit: Dictionary = Motion.sweep(self,groups,1,pose,ignored)
		if hit.is_empty():return ""
		var body: Object = hit.get("collider")
		# A part lying anyhow on the plate moves with it, settled or not.
		if not plate in bodies or not _lies_on_plate(body) or ignored.has(body.get_rid()):return _refusal(body,run,str(hit.error))
		motion_obstruction = {}
		ignored.append(body.get_rid())
	return ""

## A loose part lying on the plate and not over its edge.
func _lies_on_plate(body: Object) -> bool:
	if not body is WorkshopPart or not body.collision_layer & PhysicsLayers.LOOSE_PARTS or body == carried_body():return false
	var area: AABB = cargo_decks()[0].bounds
	var lies: AABB = plate.global_transform.affine_inverse()*body.global_transform*SolidHandling.bounds(body)
	return lies.position.x > area.position.x and lies.end.x < area.end.x and lies.position.z > area.position.z and lies.end.z < area.end.z

## One of the refusals for a `body` in its way; `other` for anything they don't name.
func _refusal(body: Object, run: int, other: String) -> String:
	if body == game.player or (body != null and body == carried_body()):
		return Refusal.STEP_BACK
	var named: String = Names.obstacle(game.model,body)
	if named in [Names.EQUIPMENT.parts_trolley,Names.EQUIPMENT.mobile_platform,Names.EQUIPMENT.floor_hoist,Names.EQUIPMENT.service_crane]:return Refusal.move(named)
	if body is Node and body.has_meta("hoist_load"):return Refusal.use(Names.EQUIPMENT.floor_hoist)
	if body is CollisionObject3D and body.collision_layer & (PhysicsLayers.LOOSE_PARTS | PhysicsLayers.ASSEMBLIES) and not named.is_empty():
		return Refusal.move(Names.brief(named))
	return other

## What the closed plate can't take down with it: a machine or a build standing on it,
## or a loose part lying half on the floor.
func _on_plate() -> String:
	if plate.position.y < 0:return ""
	var area: AABB = cargo_decks()[0].bounds
	var query := PhysicsShapeQueryParameters3D.new()
	query.shape = BoxShape3D.new();query.shape.size = Vector3(area.size.x,STANDING,area.size.z)
	query.transform = plate.global_transform*Transform3D(Basis.IDENTITY,Vector3(area.get_center().x,.02+STANDING/2,area.get_center().z))
	query.exclude = _own();query.collision_mask = PhysicsLayers.WORLD | PhysicsLayers.ASSEMBLIES
	var space := get_world_3d().direct_space_state
	var hits := space.intersect_shape(query,32)
	# Keep the floor out of the machinery check. Thin loose parts such as
	# the 2.8 mm blade ring can lie entirely below its 20 mm clearance.
	query.collision_mask = PhysicsLayers.LOOSE_PARTS
	var extra := .02 - area.position.y
	query.shape.size.y += extra
	query.transform.origin.y -= extra/2
	hits.append_array(space.intersect_shape(query,32))
	var loose := "";var machine := ""
	for hit in hits:
		var body: CollisionObject3D = hit.collider
		if body == carried_body() or _lies_on_plate(body):continue
		var error := _refusal(body,-1,"")
		# The floor hoist's part takes the hoist away with it; else a machine is named before what lies on it.
		if not error.is_empty() and body.has_meta("hoist_load"):return error
		if error.is_empty():continue
		if body.collision_layer & PhysicsLayers.WORLD:machine = error
		else:loose = error
	return loose if machine.is_empty() else machine

## Why a machine on wheels can't stand at `pose`: its footprint is over the open pit.
func pit_error(footprint: AABB, pose: Transform3D) -> String:
	if plate.position.y >= 0:return ""
	var hole: Array = data.hole
	var pit := PackedVector2Array([Vector2(hole[0],hole[2]),Vector2(hole[1],hole[2]),Vector2(hole[1],hole[3]),Vector2(hole[0],hole[3])])
	var wheels := PackedVector2Array()
	for corner in [Vector2(0,0),Vector2(1,0),Vector2(1,1),Vector2(0,1)]:
		var at := pose*(footprint.position+footprint.size*Vector3(corner.x,0,corner.y))
		wheels.append(Vector2(at.x,at.z))
	if Geometry2D.intersect_polygons(pit,wheels).is_empty():return ""
	# With the base down in it, the work goes on from the pit's edge.
	return ROUND_PIT if _base_at() == BED and not moving and _at_stop(-1) else ask("up",RAISE_FIRST)

func _pose() -> void:
	head.position.y = height
	_sync_base()
	plate.position.y = minf(0.0,height-float(data.meet))
	_pose_pendant(0.0)
	if game.get("equipment") != null:game.equipment.carrier_moved(equipment_id)

## The boom points at the hand that holds the pendant, and stays where it was left;
## a load coming on the crane sends it to its front, out of the load's way.
func _follow_hand(delta: float) -> void:
	var goal := boom_yaw
	if way != 0:
		var hand: Vector3 = boom.get_parent().to_local(game.camera.global_position)-boom.position
		if Vector2(hand.x,hand.z).length() > BOOM_NEAR:goal = atan2(-hand.x,-hand.z)
	elif _crane_near():goal = 0.0
	var low := deg_to_rad(BOOM_TURN[0]);var high := deg_to_rad(BOOM_TURN[1])
	var middle := (low+high)/2
	goal = clampf(wrapf(goal,middle-PI,middle+PI),low,high)
	if is_equal_approx(goal,boom_yaw):return
	var step := clampf((goal-boom_yaw)*(1-exp(-BOOM_FOLLOW*delta)),-BOOM_SPEED*delta,BOOM_SPEED*delta)
	# Something as high as the boom stops it; the cable reaches on.
	var next := Transform3D(Basis(Vector3.UP,boom_yaw+step),boom.position)
	var ignored := _own()
	for solid in boom.get_children():
		if solid is CollisionShape3D and not Motion.overlap(self,solid.shape,global_transform*next*solid.transform,ignored).is_empty():
			motion_obstruction = {};return
	_turn_boom(boom_yaw+step)

func _turn_boom(yaw: float) -> void:
	boom_yaw = yaw;boom.rotation.y = yaw
	_rest = boom.transform*_hang
	_cable_out = boom.transform*RigKit.at("lift_boom","Cable_Out").origin

## The load on the hook, or the platform the player rides beside it. A ridden flight
## moves both by itself: the crane is not `moving` then.
func _crane_near() -> bool:
	var crane = game.equipment.get_equipment("service_crane") if game.get("equipment") != null else null
	if crane == null:return false
	var hanging: Array[Vector3] = []
	if crane.attached_count() > 0:hanging.append(to_local(crane.current_load_pose().origin))
	if crane.ride != null and crane.ride.flying():hanging.append(to_local(crane.ride._deck_world()))
	return hanging.any(func(at):return minf(Vector2(at.x,at.z).length(),Vector2(at.x-boom.position.x,at.z-boom.position.z).length()) < CRANE_NEAR)

## In the hand while a button is held, else back on its hook under the boom.
func _pose_pendant(delta: float) -> void:
	var goal := _rest
	if way != 0:goal = global_transform.affine_inverse()*game.camera.global_transform*Transform3D(Basis.IDENTITY,IN_HAND)
	pendant.transform = pendant.transform.interpolate_with(goal,1-exp(-FOLLOW*delta))
	for run in _buttons:
		_buttons[run].position.z = RigKit.at("lift_pendant",run).origin.z-(BUTTON_SINK if way == (1 if run == "Up" else -1) else 0.0)
	for lamp in _lamps:lamp.material_override = _held if not blocked_reason.is_empty() else _dark if moving else _lit
	if moving != _hum.playing:
		if moving:_hum.play()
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

func carries(body: CollisionObject3D) -> bool:return body == plate or body == head or body != null and body == _base_body()

func cargo_decks() -> Array[Dictionary]:
	var box: Array = data.solids.plate[0]
	return [{"body":plate,"bounds":AABB(Vector3(box[0],-.01,box[4]),Vector3(box[1]-box[0],.06,box[5]-box[4]))}]

# Saving ---------------------------------------------------------------------
func capture() -> Dictionary:return {"version":1,"height":height,"boom":boom_yaw}

## The plate and whoever rides it are saved where they are.
func saves_in_motion() -> bool:return true

func validate(saved: Variant, _candidate: AssemblyModel = null, _world: Dictionary = {}) -> Array[String]:
	if not PoseCodec.same_keys(saved,["version","height","boom"]) or saved.version != 1:return ["Invalid chest lift snapshot."]
	if not PoseCodec.number(saved.height) or saved.height < data.head[0] or saved.height > data.head[1]:return ["Chest lift height exceeds its limits."]
	if not PoseCodec.number(saved.boom) or saved.boom < deg_to_rad(BOOM_TURN[0])-.001 or saved.boom > deg_to_rad(BOOM_TURN[1])+.001:return ["Chest lift boom exceeds its limits."]
	return []

func apply(saved: Dictionary) -> void:
	if not validate(saved).is_empty():return
	way = 0;_spent = false;rate = 0.0;blocked_reason = "";motion_obstruction = {};_asked = {}
	height = saved.height
	_turn_boom(saved.boom)
	pendant.transform = _rest
	_pose()

# The cage enters the open rear under the floor. The frame hangs from the
# two falls outside the chest. Its two sliding arms reach the rear faces.
var dock_arms: Array[MeshInstance3D] = []
var extension := 0.0

func cable_position(frame: Transform3D, index: int) -> Vector3:
	var crane := _crane()
	return frame*(crane.points[index]+Vector3.BACK*float(crane.config.spec.dock_fork))

func end_transform(frame: Transform3D, index: int) -> Transform3D:
	return frame*Transform3D(Basis(Vector3.RIGHT,PI/2),_crane().points[index]+Vector3.BACK*.045)

func rig_solids(frame: Transform3D, _amount := 0.0) -> Array[Dictionary]:
	var crane := _crane()
	var parts: Array[Dictionary] = crane.rig_solids(frame)
	for index in crane.required_ends:
		parts.append(crane.line_solid(end_transform(frame,index).origin,cable_position(frame,index),.075))
	parts.append(crane.line_solid(cable_position(frame,0),cable_position(frame,1),.09))
	return parts

func _arm(index: int, a: Vector3, b: Vector3, width: float) -> void:
	if dock_arms.size() <= index:
		var part := MeshInstance3D.new()
		part.mesh = BoxMesh.new()
		part.material_override = game.material(Color("cb9239" if index==0 else "535e64"),.3)
		add_child(part)
		dock_arms.append(part)
	var arm := dock_arms[index]
	arm.visible = true
	arm.global_transform = Transform3D(Basis(Quaternion(Vector3.UP,a.direction_to(b))).scaled_local(Vector3(width,a.distance_to(b),width)),(a+b)/2)

func refresh_rig() -> void:
	var crane := _crane()
	if crane.attached_count()>0 or crane.station=="source" and not crane.raised and crane.motion.is_empty():extension = 1.0
	var frame: Transform3D = crane.current_load_pose()
	var crosspoint: Array[Vector3] = []
	for i in crane.required_ends:
		var end: Node3D = crane.end_nodes[crane.END_IDS[i]]
		var tail: Vector3 = crane.beam.global_position+frame.basis*Vector3(crane.points[i].x,-1.5,0)
		if crane.config.spec.get("source_station",false):
			# The tilted pair of pads follows the work as it rolls under the level spreader.
			tail = cable_position(frame,i)+crane.beam.global_position-crane.default_beam_for_load(frame).origin
		var nose: Vector3 = tail-frame.basis.z*lerpf(.16,float(crane.config.spec.dock_fork)-.045,extension)
		if crane.task=="hang_ring" and crane._installed():
			nose.z+=game.equipment.get_equipment("thread_wind").ring_gap()-.008
		end.global_transform = Transform3D(frame.basis*Basis(Vector3.RIGHT,PI/2),nose)
		var anchor: Vector3 = crane.beam.global_position+AssemblyRuntime.vec(crane.config.spec.spreader_points[i])
		crane._line(crane.cables[crane.END_IDS[i]],anchor,tail,1)
		crosspoint.append(tail)
		_arm(i*2,tail,tail.lerp(nose,.52),.075)
		_arm(i*2+1,tail.lerp(nose,.52),nose,.055)
	_arm(4,crosspoint[0],crosspoint[1],.09)

# The telescoping arms are visual boxes. Use the actual extension and
# crossbar for sight, independently of the crane's swept travel envelope.
func fork_blocks(eye: Vector3, spot: Vector3) -> bool:
	for arm in dock_arms:
		if not arm.visible:continue
		var local: Transform3D=arm.global_transform.affine_inverse()
		if arm.mesh.get_aabb().intersects_segment(local*eye,local*spot)!=null:return true
	return false

func _retract_fork(delta: float) -> void:
	if dock_arms.is_empty():return
	var crane := _crane()
	if crane._adapter()!=self:
		for arm in dock_arms:arm.visible = false
		extension = 0.0
	elif crane.attached_count()==0 and extension>0.0 and crane.station!="source":
		extension = move_toward(extension,0,delta*1.25)
		refresh_rig()

func empty_hook_error() -> String:
	return "Wait for the fork" if extension>0 else ""

func detach_error(owner: String, milestone: String = "") -> String:
	if owner!=BASE or not (milestone.ends_with("_pinned") or milestone.ends_with("_bolted")):return ""
	var wind: Node = game.equipment.get_equipment("thread_wind")
	for sid in game.runtime.definition(BASE).milestones[milestone].slice(1):
		if wind.home[BASE+"."+sid]<1.0:
			if milestone.ends_with("turn_bolted"):return "Tighten all four bolts"
			if milestone.ends_with("_bolted"):return "Tighten both bolts"
			return "Tighten the nuts" if milestone=="hang_ring_pinned" else "Drive the pins"
	return ""
