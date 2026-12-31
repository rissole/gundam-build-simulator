extends CraneParticipant
## The two floor stands behind the chest lift (models/rigs/chest-stands), on which the long
## beams of the chest are built. A foot pedal works both: up, they carry a beam waist-high;
## down, their pads lie flush and people walk over them. They rise only with nothing over them,
## sink again under whatever comes in on the way, and stay up under a load. The crane sets the
## first piece of a build on them and takes the build off again finished, the shoulder beam in
## the straps of the lifting bar (beam_sling.gd).
## The front rail has no first piece: both its halves come by floor hoist, so it is here from the
## start, empty (`rack` and `task` are ""). Two builds of one name lie side by side, any other waits.
## Numbers, solids and `builds` (build -> its bed here, its rack, the trip that brings its first
## piece, the one that flies it `over`, its names): workshop-layout.json workshop.chest_stands, in this node's frame
## (author_workshop_blockout.py chest_stands()).
const RigKit = preload("res://scripts/rig_kit.gd")
const Motion = preload("res://scripts/equipment_motion.gd")
const Sweep = preload("res://scripts/motion_sweep.gd")
const Names = preload("res://scripts/player_names.gd")
const Hangar = preload("res://scripts/hangar_dressing.gd")
const Layout = preload("res://scripts/hangar_layout.gd")
const Sling = preload("res://scripts/beam_sling.gd")
const MODEL := "chest_stands"
const PAINTS := {"yellow":"marking","steel":"worn"}
const BEAM := "chest_beam"
const RAISE_FIRST := "Raise the floor stands"
const STEP_OFF := "Step off the pads"
const FINISH_FIRST := "Finish the %s"
const CRANE_OFF := "Crane the %s off"
## Seconds to full speed and to a stop, and how near a stop counts as there.
const PICK_UP := .35
const BRAKE := .3
const AT_STOP := .0006
const PEDAL_SECONDS := .12

var data: Dictionary
var stands: AnimatableBody3D
var pedal: MeshInstance3D
## Metres the pads are up, 0 flush with the floor.
var height := 0.0
var rate := 0.0
## 1 going up, -1 going down, 0 standing.
var way := 0
var moving: bool:
	get:return way != 0
const DOCK_RING := "chest_dock_ring"
var bearer: MeshInstance3D
var bearer_shape: CollisionShape3D
var sling: Node3D
var _pressed := 0.0
var _pedal_home: Transform3D
var _beam_geometry := Sweep.RigidGeometry.new()

func setup(workshop: Node3D, layout: Node) -> void:
	game = workshop;equipment_id = "chest_stands";name = "ChestStands"
	data = layout.layout().workshop.chest_stands
	position = _vec(data.origin)
	# The curb is floor paint, as the bays' lines; what lies in the floor is lit as the floor is.
	RigKit.add(self,MODEL,"Ground",Transform3D.IDENTITY,["yellow"],PAINTS,Hangar.Shell.LAYER)
	var curb := RigKit.add(self,MODEL,"Ground",Transform3D.IDENTITY,["deck","steel","deep_slate","slate","rubber","graphite"],{},Hangar.Shell.LAYER)
	curb.name = "Curb";curb.material_override = Hangar.floor_line(Color(Hangar.MARKING))
	stands = AnimatableBody3D.new();stands.name = "ChestStandsPads";stands.collision_mask = 0
	stands.sync_to_physics = false;stands.set_meta("player_name",Names.EQUIPMENT.chest_stands);add_child(stands)
	for side in ["L","R"]:
		var drawn := RigKit.add(stands,MODEL,["Stand_"+side,"Pad_"+side],RigKit.at(MODEL,"Stand_"+side),[],PAINTS)
		drawn.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	for box in data.solids:
		var solid := CollisionShape3D.new();solid.shape = BoxShape3D.new()
		solid.shape.size = Vector3(box[1]-box[0],box[3]-box[2],box[5]-box[4])
		solid.position = Vector3(box[0]+box[1],box[2]+box[3],box[4]+box[5])/2
		stands.add_child(solid)
	# Removable crossbar supplied with the ring. Its flat rests at .93 m.
	var bar := BoxMesh.new()
	bar.size = Vector3(1.68,.08,.21)
	bearer = MeshInstance3D.new()
	bearer_shape = CollisionShape3D.new()
	bearer.mesh = bar
	bearer.material_override = game.material(Color("505d63"),.3)
	bearer.position = Vector3(0,.89,0)
	bearer.visible = false
	stands.add_child(bearer)
	bearer_shape.shape = BoxShape3D.new()
	bearer_shape.shape.size = bar.size
	bearer_shape.position = bearer.position
	bearer_shape.disabled = true
	stands.add_child(bearer_shape)
	_pedal_home = RigKit.at(MODEL,"Pedal")
	pedal = RigKit.add(self,MODEL,"Pedal",_pedal_home,[],PAINTS)
	hardware = [stands.get_rid()]
	sling = Sling.new();add_child(sling);sling.setup(self)
	_pose()
	game.model.changed.connect(_sync)
	_sync.call_deferred()

static func _vec(at: Array) -> Vector3:return Vector3(at[0],at[1],at[2])

func _at(id: String) -> String:return str(game.model.assemblies.get(id,{}).get("location","")).trim_prefix("support:")
func _on(id: String) -> bool:return data.builds.has(id) and _at(id) == data.builds[id].bed and _begun(game.model,id)
static func _begun(model: AssemblyModel, id: String) -> bool:return model.assemblies[id].slots.values().any(func(uid):return not str(uid).is_empty())
func _up() -> bool:return absf(float(data.rise)-height) < AT_STOP
func _down() -> bool:return height < AT_STOP

## What must leave the stands before `id` can come onto them, as one reason, or "".
func _taken(id: String) -> String:
	if id.begins_with("tie_"):
		var cockpit: Node = game.equipment.get_equipment("cockpit_work")
		if cockpit==null or not cockpit.made.has("final_shut"):return "Shut the cockpit door"
		if id=="tie_left" and not game.model.milestone("chest_base","tie_right_bolted"):return "Bolt the right tie"
	for other in data.builds:
		if data.builds[other].name == data.builds[id].name or not _on(other):continue
		var unfinished := source_error(other)
		return unfinished if not unfinished.is_empty() else Refusal.crane(CRANE_OFF%data.builds[other].short)
	return ""

## Each build lies where the crane's trips say. On the magnets the crane moves it, on the chest it goes with that.
func _sync() -> void:
	for id in data.builds:_lay(id,data.builds[id])
	var waiting:=false
	if data.builds.has(DOCK_RING) and not _begun(game.model,DOCK_RING):
		var wind: Node=game.equipment.get_equipment("thread_wind")
		waiting=wind!=null and range(1,5).all(func(i):return wind.home.get("chest_base.CH-156__%03d"%i)==1.0)
	bearer.visible = waiting or _on(DOCK_RING)
	bearer_shape.set_deferred("disabled",not bearer.visible)

func _lay(id: String, build: Dictionary) -> void:
	var at := _at(id)
	if at.is_empty() or at not in [build.bed,build.rack]:return
	var body: AnimatableBody3D = game.runtime.node(id)
	var trip: Dictionary = Layout.layout().crane.tasks.get(build.over if at == build.bed else build.task,{})
	if not is_instance_valid(body) or trip.is_empty():return
	var pose: Transform3D = Layout.authored_pose(trip.source_pose)
	if body.visible and body.collision_layer == PhysicsLayers.LOOSE_PARTS and body.global_transform.is_equal_approx(pose):return
	body.visible = true;body.collision_layer = PhysicsLayers.LOOSE_PARTS
	body.global_transform = pose;body.force_update_transform()
	PhysicsServer3D.body_set_state(body.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM,pose)

# The crane's trips ----------------------------------------------------------
func start_error(uid: String = "") -> String:
	if not data.builds.has(uid) or _on(uid):return ""
	return ask("up",RAISE_FIRST) if not _up() else _taken(uid)
## Raised, a build waits for what still lies there.
func gate_refusal(reason: String, _machines: Array = []) -> String:
	if reason != RAISE_FIRST or not _up():return reason
	for id in data.builds:
		if data.builds[id].rack.is_empty() and not _taken(id).is_empty():return _taken(id)
	return reason
func receiving_error(uid: String = "", _destination: String = "") -> String:
	return start_error(uid) if data.builds.has(uid) else Refusal.WRONG_LOAD
func seat_holds(_uid: String = "") -> bool:return true
func source_error(uid: String = "") -> String:
	if uid in ["frame_side_r","frame_side_l"]:
		if not game.model.milestone(uid,"ready"):return "Finish the side plate"
		if _at(uid)=="station:"+uid+"_pad":
			var plate: Basis=game.runtime.node(uid).global_basis
			if plate.get_rotation_quaternion().angle_to(preload("res://scripts/work_stands.gd").PLATE_UPRIGHT.get_rotation_quaternion())>.045:return "Roll the plate upright"
		return ""
	if uid==DOCK_RING:
		var wind: Node = game.equipment.get_equipment("thread_wind")
		for key in wind.home:
			if key.begins_with(uid+".") and wind.home[key]<1:return "Finish the rear ring"
	return FINISH_FIRST%data.builds[uid].name if data.builds.has(uid) and not game.model.milestone(uid,"ready") else ""

# How the finished beam hangs: in two straps under the lifting bar.
func beam_for_load(frame: Transform3D) -> Transform3D:return sling.beam_for_load(frame)
func end_transform(frame: Transform3D, index: int) -> Transform3D:return sling.end_transform(frame,index)
func cable_position(frame: Transform3D, index: int) -> Vector3:return sling.end_transform(frame,index).origin+Vector3.UP*.045
func rig_solids(frame: Transform3D, _amount: float = 0.0) -> Array[Dictionary]:return sling.solids(frame)
func refresh_rig() -> void:sling.pose()

# Controls -------------------------------------------------------------------
func controls() -> Array[Dictionary]:
	var up := way > 0 or way == 0 and _up()
	return [control_entry(pedal,"down" if up else "up","Floor stands",.16,
		{"point":to_global(_vec(data.pedal.at)+Vector3.UP*.03),"verb":"Lower" if up else "Raise"})]

const MANUAL_COMMANDS = ["up","down"]
func manual_commands() -> Array:return MANUAL_COMMANDS
func command_label(action: String, _task: String = "") -> String:return {"up":"Raise the stands","down":"Lower the stands"}.get(action,"")
func manual_subject(_objective: Dictionary) -> String:return "Floor stands"
func manual_state() -> Dictionary:
	var state := {"raised":_up(),"lowered":_down()}
	for id in data.builds:state["on_"+id] = _on(id);state["ready_"+id] = _up() and _taken(id).is_empty()
	return state
func manual_effect(objective: Dictionary) -> Dictionary:return {"up":{"raised":true},"down":{"lowered":true}}.get(objective.get("command",""),{})

func action_error(action: String) -> String:
	if action not in MANUAL_COMMANDS:return super(action)
	return Refusal.MOVING if way != 0 else _obstruction(1 if action == "up" else -1)

func request(action: String) -> String:
	var refusal := action_error(action)
	if not refusal.is_empty():return refusal
	_pressed = PEDAL_SECONDS;way = 1 if action == "up" else -1;blocked_reason = ""
	return ""

# Motion ---------------------------------------------------------------------
func physics(delta: float) -> void:
	if game.paused:return
	if _pressed > 0:_pressed = maxf(0,_pressed-delta)
	var tilt := deg_to_rad(float(data.pedal.turn)) if _pressed > 0 else 0.0
	pedal.transform = _pedal_home*Transform3D(Basis(Vector3.RIGHT,move_toward(pedal.transform.basis.get_euler().x,tilt,delta)),Vector3.ZERO)
	if way != 0:_travel(delta)
	sling.step(delta)

func _travel(delta: float) -> void:
	if way > 0:
		var stopped := _obstruction(way)
		if not stopped.is_empty():
			# Something came in over a pad: they sink out of its way.
			way = -1;rate = 0.0
			game.hud.tell(stopped)
	var speed: float = data.speed;var stop := float(data.rise) if way > 0 else 0.0
	var left := absf(stop-height)
	rate = minf(move_toward(rate,1.0,delta/PICK_UP),maxf(.08,sqrt(2*left/(speed*BRAKE))))
	height = move_toward(height,stop,rate*speed*delta)
	if absf(stop-height) < AT_STOP:height = stop;rate = 0.0;way = 0
	_pose()

func _pose() -> void:
	stands.position.y = height-float(data.rise)
	# Flush, they are floor.
	stands.collision_layer = 0 if _down() else PhysicsLayers.WORLD
	stands.force_update_transform()
	PhysicsServer3D.body_set_state(stands.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM,stands.global_transform)

## Why they can't go up (1) or down (-1); "" when the whole way is clear.
func _obstruction(run: int) -> String:
	motion_obstruction = {}
	if run > 0 and _up() or run < 0 and _down():return ""
	if run < 0:
		for id in ["frame_side_r","frame_side_l"]:
			if _at(id)=="station:"+id+"_pad":return "Lift the side plate"
		# On the floor hoist's hook still, home here: it isn't fitted yet.
		var hoist: Node = game.equipment.get_equipment("floor_hoist")
		for id in data.builds:
			var kept: String = hoist.keeps(id) if hoist != null and _at(id) == data.builds[id].bed else ""
			if not kept.is_empty():return kept
		var here: Array = data.builds.keys().filter(_on)
		if here.is_empty():return ""
		for id in here:
			if not source_error(id).is_empty():return source_error(id)
		return Refusal.crane(CRANE_OFF%data.builds[here[0]].short)
	var own: Array[RID] = []
	Sweep.collect_rids(self,own)
	own.append(game.leg_layout.blockout.pieces["floor_rear"].body.get_rid())
	var shapes: Array[Dictionary] = []
	Sweep.collect_shapes(stands,global_transform.affine_inverse(),shapes)
	var pose := func(p):return global_transform.translated(Vector3.UP*(lerpf(height,float(data.rise),p)-height))
	var hit: Dictionary = Motion.sweep(self,[{"shapes":shapes,"linear":true,"margin":-.002}],1,pose,own)
	if hit.is_empty():return ""
	var body: Object = hit.get("collider")
	if body == game.player or body != null and body == carried_body():return STEP_OFF
	var named: String = Names.obstacle(game.model,body)
	if body is Node and body.has_meta("hoist_load"):return Refusal.use(Names.EQUIPMENT.floor_hoist)
	return Refusal.move(Names.brief(named) if body is RigidBody3D else named) if not named.is_empty() else Refusal.IN_THE_WAY

## Whoever stands on a raised pad goes down with it.
func carries(body: CollisionObject3D) -> bool:return body == stands

func saves_in_motion() -> bool:return true
func capture() -> Dictionary:return {"version":1,"height":height}

func validate(saved: Variant, candidate: AssemblyModel = null, _world: Dictionary = {}) -> Array[String]:
	if not saved is Dictionary or not saved.get("height") is float and not saved.get("height") is int:return ["Floor stands have no height."]
	if saved.height < 0 or saved.height > float(data.rise):return ["Floor stands are off their travel."]
	if candidate != null and data.builds.keys().any(func(id):return candidate.assemblies.get(id,{}).get("location","") == "support:"+str(data.builds[id].bed) and _begun(candidate,id)) and absf(float(saved.height)-float(data.rise)) > AT_STOP:return ["A build lies on sunken floor stands."]
	return []

func apply(saved: Dictionary) -> void:
	height = float(saved.height);rate = 0.0;way = 0;_pressed = 0.0;blocked_reason = "";motion_obstruction = {}
	_pose();_sync();sling.settle.call_deferred()
