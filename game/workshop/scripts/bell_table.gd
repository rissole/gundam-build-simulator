extends CraneParticipant
## The bell stands mouth up on its neck. Haul any grip by a quarter
## turn to bring another roller to hand. The yellow key marks crane zero.
const Core = preload("res://scripts/core_parts.gd")
const Layout = preload("res://scripts/hangar_layout.gd")
const Hangers = preload("res://scripts/bell_hangers.gd")
const Flask = preload("res://scripts/bell_flask.gd")
const Fit = preload("res://scripts/bell_fit.gd")
const Stud = preload("res://scripts/bell_stud_driver.gd")
const Driver = preload("res://scripts/bell_driver.gd")
const Shape = preload("res://scripts/rig_kit_shape.gd")
const Target = preload("res://scripts/rig_target.gd")
const ID := "booster_bell_1"
const ENGINE := "booster_engine_2"
const LOWER := "BP-267__001"
const UPPER := "BP-256__001"
const SEAT := "support:bell_table_1"
const HOME := "Turn the table home"
const QUARTER := PI/2
const HEIGHT := .075
var deck: AnimatableBody3D
var driver: Driver
var stud: Stud
var flask := Flask.new()
var fit: Fit
var hangers: Hangers
var handles: Array[MeshInstance3D] = []
var key: MeshInstance3D
var ghost: Target
var receiver: Transform3D
var raised := false
## Quarter turns, measured from the last detent. The grip moves only
## during physics so the registry can carry the player and loose cargo.
var index := 0
var offset := 0.0
var want := 0.0
var pulling := false
var moving: bool:
	get:return pulling or offset != want

func _init() -> void:
	add_child(flask)

func setup(workshop: Node) -> void:
	game = workshop
	equipment_id = "bell_table"
	if not game.model.assemblies.has(ID):return
	position = AssemblyRuntime.vec(Core.data(Core.BELL).table)
	receiver = Layout.authored_pose(Layout.layout().crane.tasks.bell_neck_1.receiver_pose)
	deck = AnimatableBody3D.new()
	deck.sync_to_physics = false
	deck.set_meta("player_name","turntable")
	add_child(deck)
	hardware = [deck.get_rid()]
	var solid := CollisionShape3D.new()
	var drum := CylinderShape3D.new()
	drum.radius = .6
	drum.height = HEIGHT
	solid.shape = drum
	solid.position.y = -HEIGHT/2
	deck.add_child(solid)
	var base := Shape.new()
	base.rod(Vector3.DOWN*.074,Vector3.DOWN*.046,.60,"foundation",64)
	base.rod(Vector3.DOWN*.046,Vector3.DOWN*.034,.55,"steel",64)
	base.box(Transform3D(Basis.IDENTITY,Vector3(0,-.043,.58)),Vector3(.04,.006,.036),"yellow")
	base.commit(self,"Pedestal")
	var platter := Shape.new()
	platter.rod(Vector3.DOWN*.034,Vector3.DOWN*.008,.553,"slate",64)
	platter.rod(Vector3.DOWN*.008,Vector3.ZERO,.505,"pad",64)
	for i in 16:
		var at := Vector3.BACK.rotated(Vector3.UP,i*TAU/16)*.527
		platter.rod(at+Vector3.DOWN*.008,at+Vector3.DOWN*.002,.009,"steel",6)
	platter.commit(deck,"Platen")
	for i in 4:
		var grip := Shape.new()
		for side in [-1,1]:
			grip.box(Transform3D(Basis.IDENTITY,Vector3(.059*side,-.019,.561)),Vector3(.015,.024,.047),"steel")
		grip.rod(Vector3(-.068,-.019,.58),Vector3(.068,-.019,.58),.014,"yellow",12)
		var handle := grip.commit(deck,"Grip%d"%i)
		handle.rotation.y = i*QUARTER
		handles.append(handle)
	var marker := Shape.new()
	marker.box(Transform3D(Basis.IDENTITY,Vector3(0,-.004,.529)),Vector3(.037,.008,.042),"yellow")
	key = marker.commit(deck,"Key")
	ghost = Target.new(game.runtime)
	add_child(ghost)
	driver = Driver.new()
	deck.add_child(driver)
	driver.setup(game,ID)
	flask.setup(self,ID)
	fit = Fit.new(game,ID)
	stud = Stud.new()
	deck.add_child(stud)
	stud.setup(self,ID)
	hangers = Hangers.new()
	deck.add_child(hangers)
	hangers.setup()
	settle()

func _loaded() -> bool:return game.model.assemblies[ID].location == SEAT

func _engine_ready() -> bool:
	var frame: Node = game.equipment.get_equipment("engine_frame")
	return frame != null and frame.manual_proves({"owner":ENGINE,"turned":"studs"}) and game.model.milestone(ENGINE,"ready")

func _deploy(up: bool) -> void:
	raised = up
	visible = up
	deck.collision_layer = PhysicsLayers.WORLD if up else 0
	blocked_reason = ""

func settle() -> void:
	if deck == null:return
	_deploy(_loaded() or _engine_ready())
	_pose()

func _pose() -> void:
	var turn := Basis(Vector3.UP,(index+offset)*QUARTER)
	deck.basis = turn
	deck.force_update_transform()
	if _loaded():
		var bell: Node3D = game.assembly_node(ID)
		bell.global_transform = Transform3D(turn*receiver.basis,receiver.origin)
		bell.force_update_transform()

func cargo_decks() -> Array[Dictionary]:
	if not raised:return []
	return [{"body":deck,"bounds":AABB(Vector3(-.60,-.01,-.60),Vector3(1.2,.02,1.2))}]

func home() -> bool:return not moving and index == 0 and offset == 0

func receiving_error(uid: String = "", _destination: String = "") -> String:
	if uid == ID:
		if not _engine_ready():return "Finish the second engine"
		return "" if raised else "Clear the turntable"
	if uid == LOWER:
		if not _loaded() or not game.model.milestone(ID,"gasket"):return "Fit BP-266"
		if hangers.moving or not fit.active.is_empty():return Refusal.MOVING
		return "" if home() else ask("home",HOME)
	if uid != UPPER:return Refusal.WRONG_LOAD
	if not _loaded() or not game.model.milestone(ID,"sealed"):return "Fit OR-898"
	return "" if home() else ask("home",HOME)

func seat_holds(_uid: String = "") -> bool:return true

func reacquire_error(uid: String = "") -> String:
	if moving:return Refusal.MOVING
	if not home():return ask("home",HOME)
	for sid: String in game.model.assemblies[ID].slots:
		if (uid==ID and (sid.begins_with("BP-252__") or sid.begins_with("BP-253__"))) or (uid==UPPER and sid.begins_with("H-12035__")) or (uid==LOWER and sid.begins_with("BP-268__")):
			if not game.model.assemblies[ID].slots[sid].is_empty():return Refusal.FITTED
	return ""

func _hook() -> String:
	var crane := _crane()
	if crane == null:return ""
	if crane.task == "bell_over_1":
		if crane.attached_count()>0:return Refusal.crane(Refusal.MAGNETS_OFF)
		if crane.station=="source" and not crane.raised or crane.ride.phase=="dock":return Refusal.MOVING
		return ""
	if crane.task not in ["bell_neck_1","bell_upper_1","bell_lower_1"]:return ""
	if crane.attached_count()>0:return Refusal.crane(Refusal.MAGNETS_OFF)
	if crane.station=="receiver" and not crane.raised:return Refusal.crane(Refusal.RAISE_CRANE)
	return ""

func source_error(uid: String = "") -> String:
	if uid!=ID:return Refusal.WRONG_LOAD
	if not game.model.milestone(ID,"lipped"):return "Finish the lip"
	if not fit.active.is_empty() or moving:return Refusal.MOVING
	return "" if home() else ask("home",HOME)

func lift_error(uid: String = "") -> String:
	var error := source_error(uid)
	if not error.is_empty():return error
	return game.equipment.get_equipment("bell_turnover").pickup_error()

func supplied(owner: String, sid: String) -> void:
	if owner!=ID or driver==null:return
	fit.supplied()
	if fit.routes.has(sid):hangers.sync(game.model.assemblies[ID].slots,true)
	if driver.active==sid:driver.clear()
	if stud.active==sid:stud.clear()

func placement_error(owner: String, sid: String) -> String:
	if owner!=ID:return ""
	if driver.feeding or not fit.active.is_empty() or hangers.moving:return Refusal.MOVING
	if not driver.active.is_empty() and sid!=driver.active:return Driver.RELOAD
	if not stud.active.is_empty() and sid!=stud.active:return stud.error(false)
	if sid.begins_with("BP-276__"):
		return "" if game.equipment.get_equipment("bell_turnover").clear_of_bed() else "Lift the frame clear"
	if not _loaded():return "Land the neck ring"
	return Refusal.MOVING if moving else _hook()

func controls() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	if not raised or not _loaded():return result
	result.append_array(flask.controls())
	result.append_array(stud.controls())
	for i in handles.size():
		var grip := handles[i]
		result.append(control_entry(grip,"turn:"+str(i),"Turntable",.075,
			{"point":grip.to_global(Vector3(0,-.005,.58)),"input":"drag","drag_verb":"Turn",
			"allowed":[deck],"on_build":ID,"manual_command":"home"}))
	# With the lower manifold seated on its guides the exposed face
	# transmits the same quarter turn as the floor grips.
	if not game.model.assemblies[ID].slots[LOWER].is_empty():
		var bell: Node3D = game.assembly_node(ID)
		for i in handles.size():
			var point := handles[i].to_global(Vector3(0,1.740-HEIGHT,.803))
			result.append(control_entry(bell,"rim:"+str(i),"Turntable",.060,
				{"point":point,"input":"drag","drag_verb":"Turn",
				"allowed":[bell],"on_build":ID,"on_work":true,"manual_command":"home"}))
	return result

func action_error(action: String) -> String:
	if not raised or not _loaded():return "Land the neck ring"
	if driver.feeding or not fit.active.is_empty() or hangers.moving:return Refusal.MOVING
	if not driver.active.is_empty():return Driver.RELOAD
	var frame: Node = game.equipment.get_equipment("engine_frame")
	if frame != null and frame.striking(ID):return Refusal.MOVING
	if moving and not pulling and blocked_reason.is_empty():return Refusal.MOVING
	if game.model.hands_occupied():return Refusal.HANDS_FULL
	var error := _hook()
	if not error.is_empty():return error
	if not stud.active.is_empty():return stud.error(action=="lock")
	if action=="lock":return Refusal.FITTED
	if action=="fill":return flask.action_error()
	if flask.captive:return ask("fill",Flask.FINISH)
	return ""

func drag(action: String, motion: Vector2, reset := false) -> void:
	if reset or not action_error(action).is_empty():return
	if action=="lock":
		stud.drag(motion)
		return
	var grip := handles[int(action.get_slice(":",1))]
	if not pulling:
		pulling = true
		want = offset
	var radial := grip.global_basis.z
	var point := grip.to_global(Vector3(0,1.740-HEIGHT,.803)) if action.begins_with("rim:") else global_position+radial*.58
	var direction := stroke_direction(point,Vector3.UP.cross(radial)*.1)
	want = clampf(want+motion.dot(direction)/115,-1,1)

func physics(delta: float) -> void:
	if deck == null or game.paused:return
	flask.physics(delta)
	driver.physics(delta)
	stud.physics(delta)
	if hangers.moving:
		blocked_reason = hangers.physics(delta,game.assembly_node(ID),game.player)
		return
	if not fit.active.is_empty():
		fit.physics(delta)
		if fit.active.is_empty():hangers.sync(game.model.assemblies[ID].slots)
	if not raised:
		if _engine_ready():
			var query := PhysicsShapeQueryParameters3D.new()
			query.shape = deck.get_child(0).shape
			query.transform.origin = global_position-Vector3.UP*(HEIGHT/2-.005)
			query.collision_mask = PhysicsLayers.ALL
			if get_world_3d().direct_space_state.intersect_shape(query,1).is_empty():_deploy(true)
		return
	if not moving:return
	if pulling and game.desktop_input.dragged().get("controller") != self:
		pulling = false
		want = roundf(want)
	var next := move_toward(offset,want,delta*1.6)
	blocked_reason = ""
	if next != offset:
		blocked_reason = _sweep(next)
		if not blocked_reason.is_empty():return
		offset = next
		_pose()
	if not pulling and offset == want:
		index = posmod(index+roundi(offset),4)
		offset = 0.0
		want = 0.0
		_pose()

func _sweep(next: float) -> String:
	var ignored: Array[RID] = hardware.duplicate()
	var shapes: Array[Dictionary] = []
	hangers.sweep(shapes)
	var from := deck.global_transform
	for member in [game.assembly_node(ID)]+passengers():
		MotionSweep.collect_rids(member,ignored)
		MotionSweep.collect_shapes(member,from.affine_inverse(),shapes)
	var angle := (next-offset)*QUARTER
	var hit := MotionSweep.sweep(get_world_3d().direct_space_state,[{"shapes":shapes,"error":Refusal.IN_THE_WAY}],
		maxi(1,ceili(absf(angle)/.02)),func(t):return from.rotated_local(Vector3.UP,angle*t),PhysicsLayers.ALL,ignored,equipment_id)
	if hit.is_empty():return ""
	return Refusal.STEP_BACK if hit.collider==game.player else Refusal.IN_THE_WAY

func manual_commands() -> Array:return ["home","fill","lock_outer","lock_inner"]
func manual_control_actions(objective: Dictionary) -> Array:
	if objective.get("command")=="fill" and index!=1:return ["home"]
	if objective.get("command") in ["lock_outer","lock_inner"]:return ["lock"]
	return super(objective)
func action_effect(action: String) -> Dictionary:
	if action.begins_with("rim:") or action.begins_with("turn:"):return {"home":null}
	if action=="lock":return {"stud":false}
	return super(action)
func command_label(action: String, _task: String = "") -> String:
	if action in ["lock_outer","lock_inner","lock"]:return Stud.TURN
	return "Tip the flask" if action=="fill" else HOME

func _locked(group: String) -> bool:
	if game==null or not game.model.milestone(ID,group):return false
	return stud==null or stud.active not in game.runtime.definition(ID).milestones[group]

func manual_state() -> Dictionary:
	return {"home":home(),"filled":flask.filled,"stud":stud!=null and stud.fed,
		"lock_outer":_locked("outer_locked"),"lock_inner":_locked("inner_locked")}

func manual_effect(objective: Dictionary) -> Dictionary:
	if objective.command=="fill":return {"filled":true}
	return {str(objective.command):true}

func manual_target(_objective: Dictionary) -> Variant:return ghost.bounds() if ghost != null else null

func refresh_ghost() -> void:
	if ghost == null:return
	if not raised or game.manual_control_guidance.machine != self:
		ghost.clear()
		return
	if game.manual_control_guidance.objective.get("command")=="fill":
		flask.show_target(ghost)
		return
	if game.manual_control_guidance.objective.get("command") in ["lock_outer","lock_inner"]:
		stud.show_target(ghost)
		return
	ghost.show_node(key,"home",global_transform)
	Target.show_ready(ghost.material,absf(wrapf(index+offset,-2,2)) < .08)

func capture() -> Dictionary:
	# The save format compares equipment keys to the idle machine on boot.
	return {"index":index, "flask":flask.capture(), "driver":driver.capture() if driver!=null else {},
		"stud":stud.capture() if stud!=null else {}, "fit":fit.capture() if fit!=null else {}, "hangers":hangers.capture() if hangers!=null else {}}

func validate(data: Variant, _candidate: AssemblyModel = null, _world: Dictionary = {}) -> Array[String]:
	if data is Dictionary and fit!=null and not flask.valid(data.get("flask",{}),_candidate if _candidate!=null else game.model):return ["Invalid coolant fill."]
	if data is Dictionary and stud!=null:
		if not stud.valid(data.get("stud",{}),_candidate if _candidate!=null else game.model):return ["Invalid petal stud."]
		if data.get("stud",{})!={} and (data.get("fit",{})!={} or data.get("driver",{})!={} or data.get("hangers",{})!={}):return ["Invalid petal stud."]
	if data is Dictionary and data.get("driver",{})!={}:
		if driver==null or not driver.valid(data.driver,_candidate if _candidate!=null else game.model):return ["Invalid panel screw."]
	if data is Dictionary and data.get("fit",{})!={}:
		if data.get("driver",{})!={} or fit==null or not fit.valid(data.fit,_candidate if _candidate!=null else game.model):return ["Invalid bell fitting."]
	if data is Dictionary and data.get("hangers",{})!={}:
		var model: AssemblyModel = _candidate if _candidate!=null else game.model
		if data.get("driver",{})!={} or data.get("fit",{})!={} or hangers==null or not hangers.valid(data.hangers,model.assemblies[ID]):return ["Invalid hoop support."]
	if data is Dictionary and (data.get("index") is float or data.get("index") is int):
		if data.index == floorf(data.index) and data.index >= 0 and data.index < 4:return []
	return ["Invalid turntable position."]

func apply(data: Dictionary) -> void:
	index = int(data.index)
	flask.apply(data.get("flask",{}))
	if driver!=null:driver.apply(data.get("driver",{}))
	if fit!=null:
		fit.apply(data.get("fit",{}))
		stud.apply(data.get("stud",{}))
		hangers.apply(game.model.assemblies[ID].slots,fit.active,data.get("hangers",{}))
	pulling = false
	offset = 0.0
	want = 0.0
	settle()
