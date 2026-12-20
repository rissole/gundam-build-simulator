extends CraneParticipant
## Guided sole cradle: dispatch -> raised -> turned onto the horizontal leg rail.
## Foot ownership stays with the carrier until the receiving sole pads touch.
signal changed
const Layout = preload("res://scripts/hangar_layout.gd")
const EquipmentMotion = preload("res://scripts/equipment_motion.gd")
const Sweep = preload("res://scripts/motion_sweep.gd")
const Codec = preload("res://scripts/pose_codec.gd")
const MANUAL_COMMANDS = ["advance:1","advance:2","advance:3","return:home","sole:handover"]
## The sole support parks flush in the rig base while the foot jig builds the
## left foot (park 1), and rises to the handover pose (park 0), the dispatch stop.
const SOLE_HOLDS = ["sole+","sole-"]
const SOLE_SPEED = .25
var layout: Node3D
var assembly_id = "foot"
var receiving_assembly = "left_leg"
var slot = "foot"
var last_phase = 3.0
var path = 0.0
var goal = 0.0
var moving = false
var blocked_reason = ""
var cradle: Node3D
var mast: MeshInstance3D
var bogie: MeshInstance3D
var moving_pieces: Array[Dictionary] = []
var handoff = ""
var withdrawal = 0.0
var park = 1.0
var sole_jog = ""
var sole_done = false
var buttons: Array[Dictionary] = []
var label: Label3D

func setup(workshop: Node3D, scene_layout: Node3D) -> void:
	game = workshop;layout = scene_layout;equipment_id = "foot_carrier";spec = Layout.layout().foot_carrier
	assembly_id=spec.assembly;receiving_assembly=spec.receiver_owner;slot=spec.receiver_slot;last_phase=spec.route.size()-1
	var steel = game.material(Color("506971"),.45)
	var yellow = game.material(Color("e8b46b"),.3)
	cradle = Node3D.new();cradle.name = "GuidedSoleCradle";add_child(cradle)
	for contact in spec.contacts:
		var at = AssemblyRuntime.vec(contact)-Vector3(0,.035,0)
		_support_box(cradle,"SolePad",at,AssemblyRuntime.vec(spec.sole_pad_size),yellow)
	for at in spec.end_stop.centers:
		_support_box(cradle,"LocatedSoleEndStop",AssemblyRuntime.vec(at),AssemblyRuntime.vec(spec.end_stop.size),yellow)
	_support_box(cradle,"SoleCrossbar",AssemblyRuntime.vec(spec.bearing),Vector3(1.4,.16,.18),steel)
	bogie = _support_box(self,"FootCarrierBogie",AssemblyRuntime.vec(spec.source_pose.position),Vector3(1.5,.28,1.4),steel)
	mast = _support_box(self,"FootCarrierMast",AssemblyRuntime.vec(spec.source_pose.position),Vector3(.16,.6,.16),steel)
	# Flush guides keep the dispatch-to-rail route clear for walking.
	for side in [-1,1]:game.box(self,Vector3(spec.source_pose.position[0]+side*.62,.012,8.2),Vector3(.08,.024,5),steel)
	var panel = Node3D.new();add_child(panel);panel.position = AssemblyRuntime.vec(spec.panel)
	game.box(panel,Vector3(.1,.6,0),Vector3(.14,1.2,1.65),steel,true)
	for index in range(2):
		var action: String = SOLE_HOLDS[index]
		var key = preload("res://scripts/equipment_button.gd").make(game,panel,Vector3(-.02,.9-index*.22,-.26),["SOLE UP","SOLE DOWN"][index],-PI/2,false)
		preload("res://scripts/equipment_button.gd").set_hold_handler(key,_sole_hold.bind(action))
		buttons.append(control_entry(key,action,["Sole support: up","Sole support: down"][index],.11))
	for index in range(3):
		var action: String = ["advance","stop","return"][index]
		var at = Vector3(-.02,1.2,-.52+index*.52)
		var button = preload("res://scripts/equipment_button.gd").make(game,panel,at,["NEXT","STOP","BACK"][index],-PI/2,index == 0)
		buttons.append(control_entry(button,action,["Foot rig: Next","Foot rig: Stop","Foot rig: Back"][index],.11))
	label = game.sign_panel(panel,"FOOT RIG",Vector3(-.04,2,0),Vector2(1.6,.5),28,.0015,-PI/2)
	label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART;label.width = 1000
	game.model.changed.connect(_load_changed)
	game.zones.changed.connect(func(_zone):_sync_zone())
	_pose()

func _sync_zone() -> void:
	# The cradle owns their intentional shared foot handoff. If it parks while
	# the carrier remains out, the release signal transfers the occupancy claim.
	if path>0 or moving or not handoff.is_empty():
		if game.zones.holder("limb_station") in ["",equipment_id]:game.zones.claim("limb_station",equipment_id)
	else:game.zones.release("limb_station",equipment_id)

func carrying(model: AssemblyModel = null, selected: String = "") -> bool:
	var m: AssemblyModel=game.model if model==null else model
	return m.assemblies[assembly_id if selected.is_empty() else selected].location=="support:"+spec.support

func _load_changed() -> void:
	var occupant: String=game.model.support_occupant(spec.support)
	if occupant.is_empty() or occupant==assembly_id:return
	if path!=0 or moving or withdrawal!=0:return
	assembly_id=occupant;receiving_assembly=spec.assignments[occupant]
	_pose()

func can_receive(assembly: String) -> bool:
	if not spec.assignments.has(assembly):return false
	var rail=game.equipment.get_equipment("leg_rail")
	return path==0 and withdrawal==0 and park==0 and not moving and handoff.is_empty() and game.model.support_occupant(spec.support).is_empty() and rail.can_construct() and rail.active_assembly==spec.assignments[assembly]

## The crane sets a foot on the empty carrier at dispatch, and lifts it off again only there.
func receiving_error(uid: String = "", _destination: String = "") -> String:
	if carrying(null,uid):return "" if path==0 and withdrawal==0 and not moving else "Return the receiving carrier to dispatch first."
	return "" if can_receive(uid) else "Return the empty foot rig to dispatch first."

## A crane still attached to the foot it set down holds the carrier at dispatch.
func validate_crane(_crane_state: Dictionary, _model: AssemblyModel, state: Dictionary = {}) -> Array[String]:
	var data: Dictionary = capture() if state.is_empty() else state
	if data.path!=0 or data.withdrawal!=0 or data.moving or not data.handoff.is_empty():return ["Attached crane requires the receiving carrier stopped at dispatch."]
	return []

func _support_box(parent: Node3D, id: String, at: Vector3, size: Vector3, mat: Material) -> MeshInstance3D:
	var visual = game.box(parent,at,size,mat,true);visual.name = id
	var body: StaticBody3D = parent.get_child(parent.get_child_count()-1);body.name = id+"Collision"
	hardware.append(body.get_rid());moving_pieces.append({"id":id,"visual":visual,"body":body,"size":size})
	return visual

func controls() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	for button in buttons:
		var entry = button.duplicate();entry.point = entry.node.global_position;result.append(entry)
	return result

# Every foot rig command is a panel button, and rig panel buttons get no cue.
func manual_control_actions(_objective: Dictionary) -> Array:
	return []

func manual_commands() -> Array:return MANUAL_COMMANDS
func command_label(action: String, _task: String = "") -> String:
	match action:
		"advance:1","advance:2","advance:3":return "Next"
		"return:home":return "Back"
		"sole:handover":return "hold SOLE UP"
	return ""
func manual_subject(_objective: Dictionary) -> String:return "Foot rig"
func manual_hint(objective: Dictionary) -> String:
	match str(objective.get("command","")):
		"advance:1":return "raises the foot"
		"advance:2":return "moves it to the leg rig"
		"return:home":return "repeat until it is back at dispatch"
	return ""
func manual_state() -> Dictionary:return {"stop":int(floorf(path+.0001)),"receiver":receiving_assembly,"sole_up":park<=.0001}
func manual_effect(objective: Dictionary) -> Dictionary:
	var action: String=objective.get("command","")
	if action=="return:home":return {"stop":0}
	if action=="sole:handover":return {"sole_up":true}
	return {"stop":action.get_slice(":",1).to_int()} if action in MANUAL_COMMANDS else {}

func mounted(model: AssemblyModel = null) -> bool:
	return (game.model if model == null else model).assemblies[assembly_id].parent == receiving_assembly

func status_text() -> String:
	if not blocked_reason.is_empty():return "FOOT RIG / "+blocked_reason
	if moving:return "GUIDED TRANSFER / "+("Retracting the empty foot rig from the receiving pads" if handoff == "withdraw" else ("Reacquiring foot support before reverse" if handoff == "capture" else "The foot rig supports the foot"))
	if not carrying() and path==0:return "FOOT RIG / Empty at dispatch · crane a prepared foot onto its sole pads."
	if mounted():return "FOOT SEATED / The leg rig holds the foot.\nBack reverses the empty leg's foot handoff."
	return "FOOT DISPATCH / "+("Next raises the foot" if path < .999 else "Next moves it to the leg rig" if path < 1.999 else "Next turns and seats the foot")

func action_error(action: String) -> String:
	if game.paused:return "Resume before operating the foot rig."
	if action in SOLE_HOLDS:return sole_error(action)
	if action not in ["advance","stop","return"]:return "Unknown foot rig command."
	if park>0 and action!="stop":return "Raise the sole support first."
	if action == "stop":return "" if moving else "The foot rig is stopped."
	if moving:return "Stop the foot rig before changing direction."
	if not handoff.is_empty():return "" if action == "advance" else "Next resumes the interrupted support transfer."
	var rail = game.equipment.get_equipment("leg_rail")
	if carrying() or action=="advance":
		if rail != null and (not rail.can_construct() or rail.active_assembly!=receiving_assembly):return "Bring the matching leg rig home first."
		if action=="advance" and not carrying() and not mounted():return "Crane the prepared foot onto the empty foot rig first."
		if action=="advance" and carrying() and path<.0001 and not game.model.milestone(assembly_id,"complete"):return "Finish the foot first."
	if action == "advance" and path >= last_phase-.0001:return "The foot is already seated on the leg rig."
	if action == "return":
		if path <= .0001 and withdrawal==0:return "The foot rig is already at dispatch."
	return game.equipment.busy_reason("foot_transfer",equipment_id)

## SOLE UP/DOWN: one hold-E jog between parked (flush) and handover.
func sole_error(action: String) -> String:
	if path>.0001 or withdrawal!=0 or moving and sole_jog.is_empty() or not handoff.is_empty():return "Return the foot rig to dispatch first."
	var jig=game.equipment.get_equipment("foot_jig")
	if action=="sole+":
		if park<=.0001:return "The sole support is at handover."
		if jig!=null and jig.foot_on_jig() and jig._rear_rails():
			if jig.roll_stop()!="0":return "Roll the jig upright first."
			if jig.prop_stop()!="retracted":return "Retract the core prop first."
			if not game.model.milestone("foot","sole_complete"):return "Fit all six sole pads first."
		return ""
	if park>=1-.0001:return "The sole support is parked."
	if carrying():return "The sole support carries the foot."
	return ""

func _sole_hold(held: bool, _delta: float, action: String) -> void:set_jog(action if held else "")
func set_jog(action: String) -> void:
	if action==sole_jog:return
	sole_jog=action;sole_done=false;blocked_reason=""
	# The rising or sinking support is machine motion: others wait for it.
	moving=not sole_jog.is_empty()
func jog_settled() -> bool:return not sole_jog.is_empty() and sole_done and blocked_reason.is_empty()

func _sole_tick(delta: float) -> void:
	if sole_done:return
	blocked_reason=sole_error(sole_jog)
	if not blocked_reason.is_empty():_pose();return
	var goal: float=0.0 if sole_jog=="sole+" else 1.0
	var next: float=move_toward(park,goal,delta*SOLE_SPEED/float(spec.get("park_drop",.45)))
	# Obstructions pause the support; it resumes once they are cleared.
	blocked_reason=motion_error(path,path,-1,next,true)
	if not blocked_reason.is_empty():_pose();return
	park=next
	if is_equal_approx(park,goal):park=goal;sole_done=true;moving=false
	_pose();changed.emit()

func request(action: String) -> String:
	if action in SOLE_HOLDS:
		var refusal=sole_error(action)
		if refusal.is_empty():set_jog(action)
		return refusal
	var error = action_error(action)
	if not error.is_empty():blocked_reason = error;_pose();return error
	if action == "stop":moving = false;goal = path;blocked_reason = "";_pose();return ""
	if not handoff.is_empty():moving = true;blocked_reason = "";return ""
	if action == "return" and mounted() and path==last_phase:
		var history: Array=game.model.assemblies[receiving_assembly].history
		var rail=game.equipment.get_equipment("leg_rail")
		if rail.can_construct() and rail.active_assembly==receiving_assembly and not history.is_empty() and history.back().slot==slot:
			handoff = "capture";moving = true;goal = path;blocked_reason = "";_sync_zone();return ""
	if action=="return" and path==0 and withdrawal>0:
		handoff="extend";moving=true;goal=path;blocked_reason="";_sync_zone();return ""
	goal = minf(last_phase,floorf(path+.0001)+1) if action == "advance" else maxf(0,ceilf(path-.0001)-1)
	moving = true;blocked_reason = "";_pose();return ""

## The foot's root pose riding the sole support at route position `value`.
## Every pose that carries the foot (the jig's handover home, travel and the leg
## seat) derives from here and from `sole_route`; nothing else bakes those heights.
## A future sole pallet adds its thickness in `load_offset` only.
func pose_at(value: float) -> Transform3D:return sole_load_pose(spec,value)

static func sole_load_pose(carrier_spec: Dictionary, value: float) -> Transform3D:
	var index = mini(carrier_spec.route.size()-2,floori(value))
	var sole = Layout.authored_pose(carrier_spec.sole_route[index]).interpolate_with(Layout.authored_pose(carrier_spec.sole_route[index+1]),value-index)
	return sole*Transform3D(Basis.IDENTITY,AssemblyRuntime.vec(carrier_spec.root_offset)+load_offset(carrier_spec))

## Height of whatever sits between the sole support's top and the foot's sole.
static func load_offset(_carrier_spec: Dictionary) -> Vector3:return Vector3.ZERO

## Support drop below the route frame: parked in the rig base, or withdrawn after the leg seat.
func support_drop() -> float:return withdrawal*.45+park*float(spec.get("park_drop",.45))

## Raised to handover at dispatch, still: the jig may release the foot onto it.
func at_handover() -> bool:return park<=.0001 and path<=.0001 and withdrawal==0 and not moving and handoff.is_empty()

## The jig opens its rear clamps over the raised support: the foot changes
## hands without moving. A pallet would be the receiving support here.
func take_from(support: String) -> String:
	var error: String=game.model.transfer_supported_assembly(assembly_id,support,spec.support)
	if error.is_empty():_pose()
	return error

func _pose() -> void:
	_sync_zone()
	var frame = pose_at(path)
	cradle.global_transform = frame*Transform3D(Basis.IDENTITY,-load_offset(spec)+Vector3(0,-support_drop(),0))
	if game.model.assemblies[assembly_id].location == "support:"+spec.support:game.runtime.node(assembly_id).global_transform = frame
	# A grounded telescoping mast follows the real cradle rather than floating.
	var bearing: Vector3 = cradle.global_transform*AssemblyRuntime.vec(spec.bearing)
	# Parked, the bogie and mast sink into the rig-base pit with the cradle.
	var sink: float = park*float(spec.get("park_drop",.45))
	bogie.global_position = Vector3(bearing.x,.152-sink,bearing.z)
	mast.global_position = Vector3(bearing.x,(maxf(.30-sink,bearing.y)+.28-sink)/2,bearing.z)
	mast.scale.y = maxf(.02,bearing.y-.28+sink)/.6
	for piece in moving_pieces:
		piece.body.transform = Transform3D(piece.visual.basis.orthonormalized(),piece.visual.position)
		piece.body.get_child(0).shape.size = piece.size*piece.visual.scale
		piece.body.force_update_transform()
		PhysicsServer3D.body_set_state(piece.body.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM,piece.body.global_transform)
	for id in game.runtime.descendants(assembly_id):
		var body: CollisionObject3D = game.runtime.node(id)
		if body is AnimatableBody3D:PhysicsServer3D.body_set_mode(body.get_rid(),PhysicsServer3D.BODY_MODE_STATIC)
		body.force_update_transform();PhysicsServer3D.body_set_state(body.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM,body.global_transform)

func physics(delta: float) -> void:
	if game.paused:return
	if not sole_jog.is_empty():_sole_tick(delta);return
	if not moving:return
	if not handoff.is_empty():
		var target = 1.0 if handoff == "withdraw" else 0.0
		var next_withdrawal = move_toward(withdrawal,target,delta/2)
		blocked_reason = motion_error(path,path,next_withdrawal)
		if not blocked_reason.is_empty():moving = false;_pose();return
		withdrawal = next_withdrawal
		if is_equal_approx(withdrawal,target):
			withdrawal = target
			if handoff == "capture":
				var previous: Transform3D = game.runtime.node(assembly_id).global_transform
				var result: Dictionary = game.model.undo_supported(receiving_assembly,spec.support)
				if not result.ok:blocked_reason = result.error;moving = false;_pose();return
				game.runtime.node(assembly_id).reparent(game);game.runtime.node(assembly_id).global_transform = previous;game.refresh_assembly_collision(receiving_assembly)
				goal = last_phase-1
			else:moving = false
			handoff = ""
		_pose();changed.emit();return
	var next = move_toward(path,goal,delta/float(spec.durations[clampi(floori(minf(path,goal)),0,spec.durations.size()-1)]))
	blocked_reason = motion_error(path,next)
	if not blocked_reason.is_empty():moving = false;goal = path;_pose();return
	path = next
	if is_equal_approx(path,goal):
		path = goal;moving = false
		if path==0 and not carrying() and withdrawal>0:handoff="extend";moving=true
		if path >= last_phase-.0001 and not mounted():
			var result: Dictionary = game.model.install_supported(receiving_assembly,slot,assembly_id,spec.support)
			if not result.ok:blocked_reason = result.error;_pose();return
			game.runtime.mount(receiving_assembly,slot,assembly_id);game.refresh_assembly_collision(receiving_assembly)
			handoff = "withdraw";moving = true
	_pose();changed.emit()

## The rig's swept solids, posed exactly as _pose() poses them.
func motion_geometry(value: float, pullback: float = -1, park_value: float = -1) -> Array[Dictionary]:
	var parked: float = park if park_value < 0 else park_value
	var sink: float = parked*float(spec.get("park_drop",.45))
	var frame = pose_at(value)*Transform3D(Basis.IDENTITY,-load_offset(spec)+Vector3(0,-(withdrawal if pullback < 0 else pullback)*.45-sink,0))
	var bearing = frame*AssemblyRuntime.vec(spec.bearing)
	var result: Array[Dictionary] = []
	for piece in moving_pieces:
		var pose: Transform3D = frame*Transform3D(Basis.IDENTITY,piece.visual.position)
		var size: Vector3 = piece.size
		if piece.id == "FootCarrierBogie":pose = Transform3D(Basis.IDENTITY,Vector3(bearing.x,.152-sink,bearing.z))
		elif piece.id == "FootCarrierMast":
			pose = Transform3D(Basis.IDENTITY,Vector3(bearing.x,(maxf(.30-sink,bearing.y)+.28-sink)/2,bearing.z));size.y = maxf(.02,bearing.y-.28+sink)
		var shape = BoxShape3D.new();shape.size = size
		result.append({"id":piece.id,"shape":shape,"world":pose,"visual":piece.visual})
	return result

func motion_error(from: float, to: float, pullback: float = -1, park_to: float = -1, plain: bool = false) -> String:
	var solids: Array[Dictionary] = [];var ignored: Array[RID] = hardware.duplicate()
	# The support runs in its rig-base pit; the floor plate there is slotted for it.
	ignored.append_array(pit_rids())
	# Only the transferred foot and its receiving parent share intentional
	# contact. Other prepared assemblies remain real route obstacles.
	Sweep.collect_rids(game.runtime.node(assembly_id),ignored)
	if mounted():Sweep.collect_rids(game.runtime.node(receiving_assembly),ignored)
	ignored.append_array(layout.hardware)
	if carrying():Sweep.collect_shapes(game.runtime.node(assembly_id),game.runtime.node(assembly_id).global_transform.affine_inverse(),solids)
	var rig = func(_pose: Transform3D, weight: float) -> Array:
		return motion_geometry(lerpf(from,to,weight),withdrawal if pullback < 0 else lerpf(withdrawal,pullback,weight),park if park_to < 0 else lerpf(park,park_to,weight))
	var groups = [{"shapes":solids,"margin":.001,"error":"Clear the guided foot route ({collider})."},{"shapes_at":rig,"margin":.001,"error":"Clear the foot rig route ({collider})."}]
	if plain:
		# Machine-motion wording for who or what is in the way (EquipmentMotion).
		for group in groups:group.erase("error")
		return str(EquipmentMotion.sweep(self,groups,Sweep.steps(pose_at(from),pose_at(to),3,.025)+2,func(weight: float) -> Transform3D:return pose_at(lerpf(from,to,weight)),ignored).get("error",""))
	return Sweep.sweep(get_world_3d().direct_space_state,groups,Sweep.steps(pose_at(from),pose_at(to),3,.025),func(weight: float) -> Transform3D:return pose_at(lerpf(from,to,weight)),PhysicsLayers.ALL,ignored,equipment_id).get("error","")

## The floor and the pit's own solids: the support passes through the slotted floor plate.
func pit_rids() -> Array[RID]:
	var result: Array[RID] = []
	var blockout = game.leg_layout.blockout if game.get("leg_layout") != null else null
	if blockout == null:return result
	for id in blockout.pieces:
		var piece: Dictionary = blockout.pieces[id]
		if piece.has("body") and (id == "floor" or str(id).begins_with("foot_sole_pit")):result.append(piece.body.get_rid())
	return result

func busy_reason(subject: String) -> String:
	if subject=="rail" and carrying():return "Seat the foot on the leg rig first."
	if subject in ["rail",receiving_assembly] and moving:return "Wait for the guided foot transfer to stop."
	if subject == "rail" and mounted() and (not handoff.is_empty() or path==last_phase and withdrawal != 1):return "Press Next on the foot rig to finish withdrawing."
	return ""

func undo(subject: String) -> Dictionary:
	# The left foot is built on the jig and armoured on the sole support at
	# dispatch; once it leaves dispatch for the leg, the prepared foot stays assembled.
	var foot_parts: Array = ["foot","ring","forefoot","adapter","pitch","roll_drive","toe_drive","junction_box"]
	if subject in foot_parts and assembly_id=="foot" and (path>0 or mounted()):return {"handled":true,"error":"The prepared foot stays assembled."}
	if subject == receiving_assembly and not game.model.assemblies[receiving_assembly].history.is_empty() and game.model.assemblies[receiving_assembly].history.back().slot == "foot":return {"handled":true,"error":"Use Return on the foot rig to return the foot to dispatch."}
	return {"handled":false,"error":""}

func capture() -> Dictionary:
	return {"version":3,"assembly":assembly_id,"receiver":receiving_assembly,"path":path,"goal":goal,"moving":moving,"blocked_reason":blocked_reason,"handoff":handoff,"withdrawal":withdrawal,"park":park}

func validate(data: Variant, candidate: AssemblyModel = null, world: Dictionary = {}) -> Array[String]:
	if not Codec.same_keys(data,capture().keys()) or not Codec.number(data.version) or data.version != 3:return ["Invalid foot carrier state."]
	if not Codec.number(data.park,1) or data.park < 0:return ["Invalid foot carrier sole support."]
	if not data.assembly is String or not spec.assignments.has(data.assembly) or data.receiver!=spec.assignments[data.assembly]:return ["Unknown prepared-foot handoff."]
	if not data.moving is bool or not data.blocked_reason is String or data.handoff not in ["","withdraw","capture","extend"] or not Codec.number(data.withdrawal,1) or data.withdrawal < 0:return ["Invalid foot carrier flags."]
	for key in ["path","goal"]:
		if not Codec.number(data[key],last_phase) or data[key] < 0:return ["Invalid foot carrier progress."]
	if not data.moving and absf(data.path-data.goal)>.0001:return ["Stopped foot carrier has a target."]
	if data.handoff.is_empty() and data.moving and (is_equal_approx(data.path,data.goal) or data.goal != floorf(data.goal) or absf(data.path-data.goal)>1.001):return ["Invalid guided carrier motion."]
	var model: AssemblyModel = game.model if candidate == null else candidate
	var foot: Dictionary = model.assemblies[data.assembly]
	var payload=carrying(model,data.assembly)
	var seated: bool=foot.parent==data.receiver
	var occupant: String=model.support_occupant(spec.support)
	if not occupant.is_empty() and occupant!=data.assembly:return ["Carrier load identity disagrees with ownership."]
	if payload and (data.withdrawal!=0 or not data.handoff.is_empty()):return ["A carried foot requires extended sole pads."]
	if data.handoff in ["withdraw","capture"] and (not seated or data.path!=last_phase):return ["Foot contact transfer requires the seated receiving foot."]
	if data.handoff=="extend" and (payload or data.path!=0):return ["Only the empty dispatch carrier can reset its sole pads."]
	if world.has("equipment") and (payload or data.handoff in ["withdraw","capture"]):
		var peer = world.equipment.get("leg_rail")
		if not peer is Dictionary or not ["index_x","travel_z","tilt_deg","rise_m","roll_deg","roll_height_m"].all(func(field):return Codec.number(peer.get(field),360)) or not peer.get("engaged") is bool:return ["Invalid peer leg rig state."]
		var rail: Dictionary = peer
		if not game.equipment.get_equipment("leg_rail").at_station(rail) or not rail.engaged or rail.assembly!=data.receiver or rail.roll_deg!=0 or rail.roll_height_m!=0:return ["Foot rig transfer requires the matching engaged leg rig stopped in the Limb Bay."]
		if data.handoff == "capture":
			var history: Array = model.assemblies[data.receiver].history
			if history.is_empty() or history.back().slot != "foot":return ["Foot reacquisition requires all structural work removed."]
	if payload and world.has("fixtures") and not Codec.to_pose(world.fixtures[data.assembly]).is_equal_approx(pose_at(data.path)):return ["Foot transform disagrees with its foot rig."]
	return []

func apply(data: Dictionary) -> void:
	assembly_id=data.assembly;receiving_assembly=data.receiver
	path = data.path;goal = data.goal;moving = data.moving;blocked_reason = data.blocked_reason;handoff = data.handoff;withdrawal = data.withdrawal;park = float(data.park);sole_jog = "";sole_done = false;_pose()
