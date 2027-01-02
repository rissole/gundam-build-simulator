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
const FinishedCopy = preload("res://scripts/finished_copy.gd")
var common: Node
var suffix := ""
var unit := 1
var bell_id := "booster_bell_1"
const ENGINE := "booster_engine_2"
var lower_id := "BP-267__001"
var upper_id := "BP-256__001"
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
var swap_solids: Array[Dictionary] = []
var swap_proxy: Array[Dictionary] = []
var raised := false:
	get:return common.raised if common!=null else raised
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

func configure_second(shared: Node) -> void:
	common = shared
	suffix = "_2"
	unit = 2
	bell_id = "booster_bell_2"
	lower_id = "BP-267__002"
	upper_id = "BP-256__002"

func setup(workshop: Node) -> void:
	game = workshop
	equipment_id = "bell_table"+suffix
	if not game.model.assemblies.has(bell_id):return
	position = AssemblyRuntime.vec(Core.data(Core.BELL).table)
	receiver = Layout.authored_pose(Layout.layout().crane.tasks.bell_neck_1.receiver_pose)
	if common==null:_make_platen()
	else:
		deck = common.deck
		key = common.key
		handles = common.handles
		hardware = common.hardware
	ghost = Target.new(game.runtime)
	add_child(ghost)
	driver = Driver.new()
	deck.add_child(driver)
	driver.setup(game,bell_id)
	flask.setup(self,bell_id)
	fit = Fit.new(game,bell_id)
	stud = Stud.new()
	deck.add_child(stud)
	stud.setup(self,bell_id)
	hangers = Hangers.new()
	deck.add_child(hangers)
	hangers.setup(unit)
	settle()

func _make_platen() -> void:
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

func _loaded() -> bool:return game.model.assemblies[bell_id].location == SEAT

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
	if common==null:_deploy(_loaded() or _engine_ready())
	if _loaded() or game.model.support_occupant("bell_table_1").is_empty():_pose()

func _pose() -> void:
	var turn := Basis(Vector3.UP,(index+offset)*QUARTER)
	deck.basis = turn
	deck.force_update_transform()
	if _loaded():
		var bell: Node3D = game.assembly_node(bell_id)
		bell.global_transform = Transform3D(turn*receiver.basis,receiver.origin)
		bell.force_update_transform()

func cargo_decks() -> Array[Dictionary]:
	if common!=null or not raised:return []
	return [{"body":deck,"bounds":AABB(Vector3(-.60,-.01,-.60),Vector3(1.2,.02,1.2))}]

func home() -> bool:return not moving and index == 0 and offset == 0

func receiving_error(uid: String = "", _destination: String = "") -> String:
	if uid == bell_id:
		if unit==2 and not _first_proved():return Refusal.to("bell_bed","lap","Roll the first bell")
		if not _engine_ready():return "Finish the second engine"
		return "" if raised else "Clear the turntable"
	if uid == lower_id:
		if not _loaded() or not game.model.milestone(bell_id,"gasket"):return "Fit BP-266"
		if hangers.moving or not fit.active.is_empty():return Refusal.MOVING
		return "" if home() else ask("home",HOME)
	if uid != upper_id:return Refusal.WRONG_LOAD
	if not _loaded() or not game.model.milestone(bell_id,"sealed"):return "Fit OR-898"
	return "" if home() else ask("home",HOME)

func seat_holds(_uid: String = "") -> bool:return true

func reacquire_error(uid: String = "") -> String:
	if moving:return Refusal.MOVING
	if not home():return ask("home",HOME)
	for sid: String in game.model.assemblies[bell_id].slots:
		if (uid==bell_id and (sid.begins_with("BP-252__") or sid.begins_with("BP-253__"))) or (uid==upper_id and sid.begins_with("H-12035__")) or (uid==lower_id and sid.begins_with("BP-268__")):
			if not game.model.assemblies[bell_id].slots[sid].is_empty():return Refusal.FITTED
	return ""

func _hook() -> String:
	var crane := _crane()
	if crane == null:return ""
	if crane.task == "bell_over_%d"%unit:
		if crane.attached_count()>0:return Refusal.crane(Refusal.MAGNETS_OFF)
		if crane.station=="source" and not crane.raised or crane.ride.phase=="dock":return Refusal.MOVING
		return ""
	if crane.task not in ["bell_neck_%d"%unit,"bell_upper_%d"%unit,"bell_lower_%d"%unit]:return ""
	if crane.attached_count()>0:return Refusal.crane(Refusal.MAGNETS_OFF)
	if crane.station=="receiver" and not crane.raised:return Refusal.crane(Refusal.RAISE_CRANE)
	return ""

func source_error(uid: String = "") -> String:
	if uid!=bell_id:return Refusal.WRONG_LOAD
	if not game.model.milestone(bell_id,"lipped"):return "Finish the lip"
	if not fit.active.is_empty() or moving:return Refusal.MOVING
	return "" if home() else ask("home",HOME)

func lift_error(uid: String = "") -> String:
	var error := source_error(uid)
	if not error.is_empty():return error
	return game.equipment.get_equipment("bell_turnover"+suffix).pickup_error()

func supplied(owner: String, sid: String) -> void:
	if owner!=bell_id or driver==null:return
	fit.supplied()
	if fit.routes.has(sid):hangers.sync(game.model.assemblies[bell_id].slots,true)
	if driver.active==sid:driver.clear()
	if stud.active==sid:stud.clear()

func placement_error(owner: String, sid: String) -> String:
	if owner!=bell_id:return ""
	if driver.feeding or not fit.active.is_empty() or hangers.moving:return Refusal.MOVING
	if not driver.active.is_empty() and sid!=driver.active:return Driver.RELOAD
	if not stud.active.is_empty() and sid!=stud.active:return stud.error(false)
	if sid.begins_with("BP-276__"):
		return "" if game.equipment.get_equipment("bell_turnover"+suffix).clear_of_bed() else "Lift the frame clear"
	if not _loaded():return "Land the neck ring"
	return Refusal.MOVING if moving else _hook()

func controls() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	if not raised or not _loaded():return result
	if _offer():result.append(_swap_entry())
	result.append_array(flask.controls())
	result.append_array(stud.controls())
	for i in handles.size():
		var grip := handles[i]
		result.append(control_entry(grip,"turn:"+str(i),"Turntable",.075,
			{"point":grip.to_global(Vector3(0,-.005,.58)),"input":"drag","drag_verb":"Turn",
			"allowed":[deck],"on_build":bell_id,"manual_command":"home"}))
	# With the lower manifold seated on its guides the exposed face
	# transmits the same quarter turn as the floor grips.
	if not game.model.assemblies[bell_id].slots[lower_id].is_empty():
		var bell: Node3D = game.assembly_node(bell_id)
		for i in handles.size():
			var point := handles[i].to_global(Vector3(0,1.740-HEIGHT,.803))
			result.append(control_entry(bell,"rim:"+str(i),"Turntable",.060,
				{"point":point,"input":"drag","drag_verb":"Turn",
				"allowed":[bell],"on_build":bell_id,"on_work":true,"manual_command":"home"}))
	return result

func action_error(action: String) -> String:
	if action=="swap":return _swap_error()
	if not raised or not _loaded():return "Land the neck ring"
	if driver.feeding or not fit.active.is_empty() or hangers.moving:return Refusal.MOVING
	if not driver.active.is_empty():return Driver.RELOAD
	var frame: Node = game.equipment.get_equipment("engine_frame")
	if frame != null and frame.striking(bell_id):return Refusal.MOVING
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
		blocked_reason = hangers.physics(delta,game.assembly_node(bell_id),game.player)
		return
	if not fit.active.is_empty():
		fit.physics(delta)
		if fit.active.is_empty():hangers.sync(game.model.assemblies[bell_id].slots)
	if not raised:
		if common==null and _engine_ready():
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
	# Cargo and the rider belong to the single physical table.
	var platen: Node = common if common!=null else self
	for member in [game.assembly_node(bell_id)]+platen.passengers():
		MotionSweep.collect_rids(member,ignored)
		MotionSweep.collect_shapes(member,from.affine_inverse(),shapes)
	var angle := (next-offset)*QUARTER
	var hit := MotionSweep.sweep(get_world_3d().direct_space_state,[{"shapes":shapes,"error":Refusal.IN_THE_WAY}],
		maxi(1,ceili(absf(angle)/.02)),func(t):return from.rotated_local(Vector3.UP,angle*t),PhysicsLayers.ALL,ignored,equipment_id)
	if hit.is_empty():return ""
	return Refusal.STEP_BACK if hit.collider==game.player else Refusal.IN_THE_WAY

func _first_proved() -> bool:
	var bed: Node = game.equipment.get_equipment("bell_bed")
	return bed!=null and bed.locked and bed.proved and bed._landed() and game.model.milestone("booster_bell_1","ready")

## Offer the exchange on the upper edge of the seated neck. A part in
## hand can always be aimed at its seat without striking the Swap control.
func _offer() -> bool:
	return unit==2 and _loaded() and game.model.assemblies[bell_id].history.is_empty() and _first_proved() \
		and _crane().manual_proves({"task":"bell_neck_2","phase":"released"})

func _swap_entry() -> Dictionary:
	var neck: Node3D = game.assembly_node(bell_id)
	var radial: Vector3 = (game.camera.global_position-neck.global_position).slide(Vector3.UP).normalized()
	var point := neck.global_position+radial*.445+Vector3.UP*.19
	return control_entry(neck,"swap","Finished bell",.065,{"verb":"Swap","allowed":[neck],
		"on_build":bell_id,"on_work":true,"point":point})

func _copy() -> RefCounted:
	var copy := FinishedCopy.new(game,game.runtime.definition(bell_id).milestones.lipped)
	copy.racked = [upper_id,lower_id]
	return copy

func _swap_error() -> String:
	if not _offer():return Refusal.FITTED
	var crane := _crane()
	if moving or crane.moving or not crane.motion.is_empty() or crane.attached_count()>0 or crane.ride.docked():return Refusal.MOVING
	if crane.ride.flying() and (crane.task!="bell_neck_2" or not crane.ride.velocity.is_zero_approx()):return Refusal.MOVING
	if crane.task=="bell_neck_2" and not crane.raised:return Refusal.RAISE_CRANE
	if game.model.hands_occupied():return Refusal.HANDS_FULL
	if game.model.items[upper_id].location!=game.part_defs[upper_id].location:return "Upper ring missing"
	if game.model.items[lower_id].location!=game.part_defs[lower_id].location:return "Lower ring missing"
	var copy := _copy()
	var missing: String = copy.shortage(bell_id)
	return missing if not missing.is_empty() else _swap_clearance(copy)

## The seated neck stays put. Build just the added solids, in their final
## poses through the lip. Keep the open bore and the spaces between fittings.
func _swap_clearance(copy: RefCounted) -> String:
	if swap_solids.is_empty():
		var definition: Dictionary = game.runtime.definition(bell_id)
		for sid in definition.milestones.lipped:
			if sid==definition.root_slot:continue
			var slot: Dictionary = definition.slots[sid]
			var part: Dictionary = game.model.definitions.parts[slot.accepts]
			var profile: Array = slot.get("collision_shapes",part.get("collision_shapes",[]))
			if profile.is_empty() and part.carry_class=="pocket":continue
			var pose: Transform3D = game.runtime.local_slot_pose(bell_id,sid,false)
			for entry in SolidHandling.authored_shapes(profile,game.source[slot.pose_source].mesh.get_aabb()):
				swap_solids.append({"shape":entry.shape,"transform":pose*entry.transform})
		swap_proxy = MotionSweep.coarse_proxy(swap_solids)
	var neck: CollisionObject3D = game.assembly_node(bell_id)
	var ignored: Array[RID] = hardware.duplicate()
	ignored.append(neck.get_rid())
	if not game.loose.is_empty():
		for uid in copy.lying_stock(bell_id):
			if game.loose.has(uid):ignored.append(game.loose[uid].get_rid())
	var space := get_world_3d().direct_space_state
	var at := neck.global_transform
	if not swap_proxy.is_empty() and not swap_proxy.any(func(box):
		return not MotionSweep.overlap(space,box.shape,at*box.transform,PhysicsLayers.ALL,ignored,.001).is_empty()):return ""
	for entry in swap_solids:
		var hit := MotionSweep.overlap(space,entry.shape,at*entry.transform,PhysicsLayers.ALL,ignored,.001)
		if not hit.is_empty():return Refusal.STEP_BACK if hit.collider==game.player else Refusal.IN_THE_WAY
	return ""

func request(action: String) -> String:
	var error := action_error(action)
	if not error.is_empty() or action!="swap":return error
	var copy := _copy()
	var result: String = copy.exchange([bell_id],func():
		# Supply to the relief valve, prove the filled loop, then close
		# the ports. Both crane deliveries are proved by their real slots.
		copy.fill(bell_id)
		flask.supply()
		return copy.fill(bell_id))
	if result.is_empty():_crane()._refresh()
	return result

func manual_control_entries(objective: Dictionary) -> Array[Dictionary]:
	if objective.get("op")=="fit" and objective.get("command")=="swap":
		if not _swap_error().is_empty() or objective.slots.any(func(sid):return game.model.slot_definition(bell_id,sid).accepts in kinds_in_hand()):return []
		var offer := _swap_entry()
		offer.leads = true
		return [offer]
	return super(objective)

func manual_commands() -> Array:
	var commands := ["home","fill","lock_outer","lock_inner"]
	if unit==2:commands.append("swap")
	return commands
func manual_control_actions(objective: Dictionary) -> Array:
	if objective.get("command")=="fill" and index!=1:return ["home"]
	if objective.get("command") in ["lock_outer","lock_inner"]:return ["lock"]
	return super(objective)
func action_effect(action: String) -> Dictionary:
	if action.begins_with("rim:") or action.begins_with("turn:"):return {"home":null}
	if action=="lock":return {"stud":false}
	return super(action)
func command_label(action: String, _task: String = "") -> String:
	if action=="swap":return "Swap in the finished bell"
	if action in ["lock_outer","lock_inner","lock"]:return Stud.TURN
	return "Tip the flask" if action=="fill" else HOME

func _locked(group: String) -> bool:
	if game==null or not game.model.milestone(bell_id,group):return false
	return stud==null or stud.active not in game.runtime.definition(bell_id).milestones[group]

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
	if game.manual_control_guidance.objective.get("command")=="swap":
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
		if data.get("driver",{})!={} or data.get("fit",{})!={} or hangers==null or not hangers.valid(data.hangers,model.assemblies[bell_id]):return ["Invalid hoop support."]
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
		hangers.apply(game.model.assemblies[bell_id].slots,fit.active,data.get("hangers",{}))
	pulling = false
	offset = 0.0
	want = 0.0
	settle()
