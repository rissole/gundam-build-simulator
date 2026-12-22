extends CraneParticipant
## Guided sole cradle: dispatch -> raised -> turned onto the horizontal leg rail.
## Foot ownership stays with the carrier until the receiving sole pads touch.
## The sole support carries sole pallet #1 (leg-holder Revision 3.1): it stays
## bolted to the pallet at the seat until the tailstock comes in and the shin is
## bolted, then withdraws (foot T05) and returns low under the portal carriage,
## leaving the pallet on the fork. After the leg has left the station it runs
## back in low, rises to the pallet's back and bolts on (foot T06); once the
## tailstock opens it carries the pallet home. Revision 3.3: the crane takes
## empty pallet #1 off there to its rest (the back bolts draw as the hook takes
## it: this is the `empty_pallet` trip's source station), and the right foot
## then lands on the bare support on its own pallet #2 (sole_pallets.gd).
## Hand controls (rig control kit, rig_controls.gd) on a pedestal west of the
## pit: the foot rig lever is a spring-centred jog lever that drives the
## carrier along its whole route while you hold it thrown (toward the leg rig
## to the seat, back to dispatch; let go and it stops), and the sole support
## lever lifts the support out of its pit. At the clamp page (T05) pulling back
## withdraws the support, then carries on home. Automation keeps request().
signal changed
const Layout = preload("res://scripts/hangar_layout.gd")
const EquipmentMotion = preload("res://scripts/equipment_motion.gd")
const Sweep = preload("res://scripts/motion_sweep.gd")
const Codec = preload("res://scripts/pose_codec.gd")
const SolePallets = preload("res://scripts/sole_pallets.gd")
const MANUAL_COMMANDS = ["advance:3","return:home","sole:handover","recover"]
## The sole support parks flush in the rig base while the foot jig builds the
## left foot (park 1), and rises to the handover pose (park 0), the dispatch stop.
const SOLE_HOLDS = ["sole+","sole-"]
const SOLE_SPEED = .25
## Sole pallet #1's model record: the crane's empty_pallet load (Revision 3.3).
const PALLET = "sole_pallet"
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
var kit: RigControls
## The foot rig lever's throw while it drives the carrier (0: automation, full speed).
var drive_rate := 0.0
## The lever's run ended at a stop (dispatch, the seat, or a hand-off's end).
var drive_done := false
var sole_rate := 1.0
## Drop that takes the withdrawn support's top below 1.0 m at the seat.
var lower_m := 0.0
var ghost: Node3D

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
	var guide_z: Vector2=Vector2(float(spec.source_pose.position[2])-.6,10.7)
	for side in [-1,1]:game.box(self,Vector3(spec.source_pose.position[0]+side*.62,.012,(guide_z.x+guide_z.y)/2),Vector3(.08,.024,guide_z.y-guide_z.x),steel)
	_hand_controls(steel)
	game.model.changed.connect(_load_changed)
	game.zones.changed.connect(func(_zone):_sync_zone())
	lower_m = maxf(0.0,_seat_top()-.95)
	ghost = preload("res://scripts/rig_target.gd").new(game.runtime);game.add_child(ghost)
	_pose()
	_follow_guidance.call_deferred()

## A slim pedestal where the panel stood, in line with the kit table's end:
## the foot rig lever moves the way the rig drives (toward the leg rig, north),
## the sole support lever sticks out toward you (knob up, support up).
func _hand_controls(slate: Material) -> void:
	var at: Vector3 = AssemblyRuntime.vec(spec.panel)
	var base := Vector3(at.x+.1,0,at.z-.475)
	var pedestal := Node3D.new();pedestal.name = "FootRigPedestal";add_child(pedestal);pedestal.position = base
	game.box(pedestal,Vector3(0,.375,0),Vector3(.2,.75,.7),slate,true).name = "Pedestal"
	game.box(pedestal,Vector3(0,.01,0),Vector3(.32,.02,.82),game.material(Color("39464b"))).name = "PedestalPlinth"
	game.sign_panel(pedestal,"FOOT RIG",Vector3(-.116,.55,0),Vector2(.62,.13),26,.0015,-PI/2)
	kit = RigControls.new();add_child(kit);kit.setup(game,self)
	var stand := Vector3(base.x-.95,.05,base.z)
	kit.add({"id":"drive","type":"jog","label":"Foot rig lever","mount":self,"at":base+Vector3(0,.78,-.17),"basis":Basis(Vector3.BACK,Vector3.UP,Vector3.LEFT),
		"length":.32,"lamp":base+Vector3(-.05,.75,-.31),"stand":stand})
	# The sole support lever's valve block stands on a riser at the pedestal top.
	game.box(pedestal,Vector3(.05,.835,.18),Vector3(.12,.17,.15),slate).name = "SoleLeverRiser"
	kit.add({"id":"sole","type":"jog","label":"Sole support lever","mount":self,"at":base+Vector3(-.02,1.0,.18),"basis":Basis(Vector3.UP,Vector3.LEFT,Vector3.BACK),
		"length":.34,"lamp":base+Vector3(-.05,.75,.31),"stand":stand})

func _follow_guidance() -> void:
	var guide = game.get("manual_control_guidance")
	if guide is Object and guide.has_signal("objective_changed"):guide.objective_changed.connect(func():_pose());_pose()

## Highest point of the support at the seat after the 0.45 m back-off.
func _seat_top() -> float:
	var top := -INF
	for record in motion_geometry(last_phase,.5,0):
		var half: Vector3 = record.shape.size/2
		for x in [-1,1]:
			for y in [-1,1]:
				for z in [-1,1]:top = maxf(top,(record.world*Vector3(x*half.x,y*half.y,z*half.z)).y)
	return top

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

## A foot arrives on its own pallet (3.3): the sole support must be bare, the
## empty pallet stowed and the fork empty.
func can_receive(assembly: String) -> bool:
	if not spec.assignments.has(assembly):return false
	var rail=game.equipment.get_equipment("leg_rail")
	return path==0 and withdrawal==0 and park==0 and not moving and handoff.is_empty() and not _fork_holds() and _rig_pallet()==0 and game.model.support_occupant(spec.support).is_empty() and rail.can_construct() and rail.active_assembly==spec.assignments[assembly]

## The crane sets a foot on the empty carrier at dispatch, and lifts it off again only there.
func receiving_error(uid: String = "", _destination: String = "") -> String:
	if carrying(null,uid):return "" if path==0 and withdrawal==0 and not moving else "Return the receiving carrier to dispatch first."
	if path==0 and _fork_holds():return "Recover the sole pallet first."
	if path==0 and _rig_pallet()==1:return "Stow the empty pallet first."
	if can_receive(uid):return ""
	# At dispatch, name the sole support's or the leg rig's next step.
	var rail=_rail()
	if spec.assignments.has(uid) and path==0 and withdrawal==0 and park>0 and not moving and handoff.is_empty():return "Raise the sole support first."
	if spec.assignments.has(uid) and rail!=null and path==0 and withdrawal==0 and park==0 and not moving and handoff.is_empty():
		if not rail.at_station() or rail.moving or rail.roll_deg!=0 or rail.roll_height_m!=0:return "Bring the leg rig home first."
		var leg: String=spec.assignments[uid]
		if rail.active_assembly!=leg:return "Use NEXT LEG to choose the "+leg.replace("_"," ")+" first."
		if not rail.can_construct():return "GRAB the empty clamps first."
	return "Return the empty foot rig to dispatch first."

## Empty pallet #1 leaves for its rest only after foot T06: the left foot is on
## its leg and the foot rig is home at HANDOVER with the pallet bolted on.
func source_error(uid: String = "") -> String:
	if uid!=PALLET:return ""
	if _rig_pallet()!=1 or _fork_holds() or game.model.assemblies.foot.parent!="left_leg":return "Recover the sole pallet first."
	if carrying() or not at_handover():return "Return the empty foot rig to dispatch first."
	return ""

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

func controls() -> Array[Dictionary]:return kit.controls()

## The lever each command uses: every handle is an on-rig control and is cued.
func manual_control_actions(objective: Dictionary) -> Array:
	return ["kit:sole"] if str(objective.get("command",""))=="sole:handover" else ["kit:drive"]

func manual_commands() -> Array:return MANUAL_COMMANDS
func command_label(action: String, _task: String = "") -> String:
	match action:
		"advance:3","recover":return "push it toward the leg rig"
		"return:home":return "pull it back"
		"sole:handover":return "lift it"
	return ""
func manual_subject(objective: Dictionary) -> String:
	return str(kit.specs["sole" if str(objective.get("command",objective.get("via",{}).get("command","")))=="sole:handover" else "drive"].label) if kit!=null else "Foot rig"
# One tap runs each command to its end (pass 2): no "repeat" hints.
func manual_hint(_objective: Dictionary) -> String:return ""
func manual_state() -> Dictionary:return {"stop":int(floorf(path+.0001)),"receiver":receiving_assembly,"sole_up":park<=.0001,"bolted":holds_pallet() and withdrawal<=.0001 and handoff.is_empty()}
func manual_effect(objective: Dictionary) -> Dictionary:
	var action: String=objective.get("command","")
	if action=="return:home":return {"stop":0}
	if action=="sole:handover":return {"sole_up":true}
	if action=="recover":return {"bolted":true}
	return {"stop":action.get_slice(":",1).to_int()} if action in MANUAL_COMMANDS else {}

func mounted(model: AssemblyModel = null) -> bool:
	return (game.model if model == null else model).assemblies[assembly_id].parent == receiving_assembly

func status_text() -> String:
	if not blocked_reason.is_empty():return blocked_reason
	return ""

func _rail() -> Node:return game.equipment.get_equipment("leg_rail") if game!=null and game.get("equipment")!=null else null
## The tailstock fork holds the pallet (the rail's latched fork).
func _fork_holds() -> bool:
	var rail=_rail()
	return rail!=null and rail.get("tail_latched")==true
## The sole support is bolted to the pallet's back at the seat.
func bolted_at_seat() -> bool:return path>=last_phase-.0001 and withdrawal<=.0001 and not moving and handoff.is_empty()
## Which pallet the foot rig or fork has: 1, 2 or 0 (bare; sole_pallets.gd).
func _rig_pallet() -> int:return SolePallets.rig_pallet_of(game.model)
## The sole support carries a pallet (bolted on): pallet #1 until the hook takes
## it after T06, pallet #2 from the right foot's landing; never while the fork
## has it, except bolted at the seat.
func holds_pallet() -> bool:
	if _fork_holds() and not (path>=last_phase-.0001 and withdrawal<=.0001):return false
	return _rig_pallet()!=0
## The crane is attached to empty pallet #1 on the support.
func _pallet_on_hook() -> bool:
	var crane=game.equipment.get_equipment("service_crane") if game!=null and game.get("equipment")!=null else null
	return crane!=null and crane.uid==PALLET and crane.attached_count()>0 and _rig_pallet()==1
## Home at dispatch and stopped: clear of a leg at the build station.
func clear_of_leg() -> bool:return path<=.0001 and not moving

func _shin_bolted() -> bool:
	var leg: Dictionary=game.model.assemblies[receiving_assembly]
	var definition: Dictionary=game.runtime.definition(receiving_assembly)
	return not definition.get("milestones",{}).has("shin_secured") or game.model.milestone(receiving_assembly,"shin_secured") or leg.slots.get("shin","")==null

## The support at the seat still carries the mounted foot's leg on the
## holder at the build station (before T05): Back returns the foot onto it.
func _seat_holds_foot() -> bool:
	var rail=_rail()
	return mounted() and withdrawal<=.0001 and rail!=null and rail.active_assembly==receiving_assembly and rail._leg_at_station()

func _fork_engaged() -> bool:
	var rail=_rail()
	return rail!=null and rail.tailstock_state()=="engaged"

# ------------------------------------------------------------------ hand controls (rig_controls.gd)
## The foot rig lever: +1 drives toward the leg rig (Next's run), -1 back
## (Back's run). Its own run never refuses it: the kit owns no moving flag.
func kit_error(id: String, direction: int) -> String:
	if direction==0:
		var reasons: Array = []
		for d in [1,-1]:
			var reason := kit_error(id,d)
			if reason.is_empty():return ""
			if kit_at_end(id,d):reasons.append(reason)
			else:reasons.push_front(reason)
		return reasons[0]
	if id=="sole":return sole_error("sole+" if direction>0 else "sole-")
	if drive_rate!=0 and signf(drive_rate)==signf(direction) and moving:return ""
	return action_error("advance" if direction>0 else "return")

func kit_at_end(id: String, direction: int) -> bool:
	if id=="sole":return park<=.0001 if direction>0 else park>=1-.0001
	if direction<0:return path<=.0001 and handoff.is_empty()
	return path>=last_phase-.0001 and handoff.is_empty() and (withdrawal>0 or not _seat_holds_foot())

func kit_rate(id: String, rate: float) -> void:
	if id=="sole":
		if is_zero_approx(rate):
			if not sole_jog.is_empty():set_jog("")
			return
		var action := "sole+" if rate>0 else "sole-"
		if sole_jog!=action:set_jog(action)
		sole_rate = absf(rate)
		return
	if is_zero_approx(rate):
		# Let go: the rig stops where it is (a stopped hand-off resumes on the next throw).
		if drive_rate!=0:
			drive_rate = 0.0
			if moving:request("stop")
		return
	if drive_rate==0 or signf(drive_rate)!=signf(rate):
		drive_done = false
		var error := request("advance" if rate>0 else "return")
		if not error.is_empty():drive_done = true;drive_rate = 0.0;return
	drive_rate = rate

func kit_status(id: String) -> String:
	if id=="sole":return "stop" if not sole_jog.is_empty() and sole_done and blocked_reason.is_empty() else ""
	return "stop" if drive_done else ""

func kit_value(_id: String) -> float:return 0.0

func kit_lamp(id: String) -> int:
	if not blocked_reason.is_empty() and (moving if id=="drive" else not sole_jog.is_empty()):return -1
	if id=="sole":return 1 if (park<=.0001 or park>=1-.0001) and sole_jog.is_empty() else 0
	return 1 if not moving and handoff.is_empty() and (path<=.0001 or path>=last_phase-.0001) else 0

func action_error(action: String) -> String:
	if game.paused:return "Resume first."
	if action=="kit:drive" or action=="kit:sole":return kit_error(action.trim_prefix("kit:"),0)
	if action in SOLE_HOLDS:return sole_error(action)
	if action not in ["advance","stop","return"]:return "Unknown foot rig command."
	if park>0 and action!="stop":return "Raise the sole support first."
	if action == "stop":return "" if moving else "The foot rig is stopped."
	if moving:return "Stop the foot rig first."
	var rail = _rail()
	var at_seat: bool=path>=last_phase-.0001
	# A stopped hand-off resumes on Next; a stopped T05 withdrawal also on Back.
	if not handoff.is_empty():return "" if action == "advance" or (action=="return" and handoff=="withdraw" and at_seat) else "Drive toward the leg rig to finish."
	if action=="advance":
		if at_seat:
			# T05: withdraw once the shin is bolted and the tailstock holds the pallet.
			if not _seat_holds_foot():return "The foot rig is at the seat."
			if withdrawal>0:return "The foot rig has withdrawn."
			return _withdraw_error()
		if carrying():
			if rail != null and (not rail.can_construct() or rail.active_assembly!=receiving_assembly):return "Bring the matching leg rig home first."
			if path<.0001 and not game.model.milestone(assembly_id,"complete"):return "Finish the foot first."
		elif _fork_holds():
			# T06: run in low under the portal carriage to take the pallet back.
			# Pallet #2 stays on the fork to the end (3.3).
			if _rig_pallet()==2:return "The pallet stays on the foot clamp."
			if not _fork_engaged():return "Push the foot clamp in first."
			if rail!=null and rail._leg_at_station():return "Take the leg off the station first."
		else:return "Crane the prepared foot onto the foot rig first."
	if action == "return":
		if path <= .0001:return "The foot rig is at dispatch."
		if at_seat and _seat_holds_foot():
			# With the leg's later parts on and the foot clamp in (the clamp
			# page, T05), Back withdraws the support and sends it home. Without
			# the clamp, those parts come off before Back returns the foot.
			if _later_parts():return _withdraw_error() if _fork_holds() else "Remove the leg's later parts first."
			if _fork_holds():return "Open the foot clamp first."
		elif at_seat and withdrawal<=.0001 and _fork_holds():return "Open the foot clamp first."
	return game.equipment.busy_reason("foot_transfer",equipment_id)

## T05's withdrawal (Next, or Back on the way home) needs the bolted shin and
## the foot clamp in on the pallet.
func _withdraw_error() -> String:
	if not _shin_bolted():return "Bolt the shin flange first."
	if not _fork_engaged():return "Push the foot clamp in first."
	return ""

## The seated foot's leg has parts installed after the foot.
func _later_parts() -> bool:
	var history: Array=game.model.assemblies[receiving_assembly].history
	return history.is_empty() or history.back().slot!=slot

## SOLE UP/DOWN: one hold-E jog between parked (deep in the pit) and handover.
func sole_error(action: String) -> String:
	if path>.0001 or withdrawal!=0 or moving and sole_jog.is_empty() or not handoff.is_empty():return "Return the foot rig to dispatch first."
	if _pallet_on_hook():return "Detach the crane first."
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
	sole_jog=action;sole_done=false;blocked_reason="";sole_rate=1.0
	# The rising or sinking support is machine motion: others wait for it.
	moving=not sole_jog.is_empty()
func jog_settled() -> bool:return not sole_jog.is_empty() and sole_done and blocked_reason.is_empty()

func _sole_tick(delta: float) -> void:
	if sole_done:return
	blocked_reason=sole_error(sole_jog)
	if not blocked_reason.is_empty():_pose();return
	var goal: float=0.0 if sole_jog=="sole+" else 1.0
	var next: float=move_toward(park,goal,delta*sole_rate*SOLE_SPEED/float(spec.get("park_drop",.45)))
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
	var at_seat: bool=path>=last_phase-.0001
	if not handoff.is_empty():
		# Resuming a stopped hand-off: Back carries a T05 withdrawal on home,
		# Next the T06 drop at dispatch on to the seat; otherwise it ends there.
		goal = 0.0 if action=="return" else (last_phase if handoff=="withdraw" and path<=.0001 else path)
		moving = true;blocked_reason = "";return ""
	if action=="advance" and at_seat:
		handoff = "withdraw";moving = true;goal = path;blocked_reason = "";_sync_zone();return ""
	if action == "return" and at_seat and _seat_holds_foot():
		if _later_parts():
			# T05: withdraw off the pallet, then carry on home (see physics).
			handoff = "withdraw";moving = true;goal = 0.0;blocked_reason = "";_sync_zone();_pose();return ""
		# Back before the shin: the foot returns onto the still-bolted support.
		var previous: Transform3D = game.runtime.node(assembly_id).global_transform
		var result: Dictionary = game.model.undo_supported(receiving_assembly,spec.support)
		if not result.ok:blocked_reason = result.error;_pose();return result.error
		game.runtime.node(assembly_id).reparent(game);game.runtime.node(assembly_id).global_transform = previous;game.refresh_assembly_collision(receiving_assembly)
	# One tap runs to the end of the route: no page needs the raise or travel stop.
	goal = last_phase if action == "advance" else 0.0
	# T06 runs in with the empty support low, below the lowered portal carriage:
	# the drop at dispatch first, then on to the seat in the same tap.
	if action=="advance" and path<=.0001 and not carrying() and _fork_holds() and withdrawal<1:
		handoff = "withdraw";moving = true;blocked_reason = "";_pose();return ""
	moving = true;blocked_reason = "";_pose();return ""

## The foot's root pose riding the sole support at route position `value`.
## Every pose that carries the foot (the jig's handover home, travel and the leg
## seat) derives from here and from `sole_route`; nothing else bakes those heights.
## The sole pallet's thickness lies in `load_offset` only.
func pose_at(value: float) -> Transform3D:return sole_load_pose(spec,value)

static func sole_load_pose(carrier_spec: Dictionary, value: float) -> Transform3D:
	var index = mini(carrier_spec.route.size()-2,floori(value))
	var sole = Layout.authored_pose(carrier_spec.sole_route[index]).interpolate_with(Layout.authored_pose(carrier_spec.sole_route[index+1]),value-index)
	return sole*Transform3D(Basis.IDENTITY,AssemblyRuntime.vec(carrier_spec.root_offset))

## The sole support sits the pallet's thickness below the sole; the foot's
## poses do not change.
static func load_offset(carrier_spec: Dictionary) -> Vector3:return Vector3(0,float(carrier_spec.get("pallet_offset",0.0)),0)

## Withdrawal 0..0.5 backs the support 0.45 m off the pallet; 0.5..1 lowers it
## (world down) until its top is below 1.0 m at the seat.
func _back(pullback: float) -> float:return clampf(pullback*2,0,1)*.45
func _lower(pullback: float) -> float:return clampf(pullback*2-1,0,1)*lower_m
## Support drop below the route frame: parked in the rig base or backed off.
func support_drop() -> float:return _back(withdrawal)+park*float(spec.get("park_drop",.45))

## The support's frame at route position `value`, withdrawal and park.
func support_frame(value: float, pullback: float, parked: float) -> Transform3D:
	var local: float=_back(pullback)+parked*float(spec.get("park_drop",.45))
	return Transform3D(Basis.IDENTITY,Vector3(0,-_lower(pullback),0))*pose_at(value)*Transform3D(Basis.IDENTITY,-load_offset(spec)+Vector3(0,-local,0))

## Sole pallet #1's sole frame (its top at the sole datum) while the support
## carries it; the rail poses it on the fork instead once the tailstock latches.
func pallet_frame() -> Transform3D:return _pallet_on(support_frame(path,withdrawal,park))
func _pallet_on(support: Transform3D) -> Transform3D:
	return support*Transform3D(Basis.IDENTITY,load_offset(spec)-AssemblyRuntime.vec(spec.root_offset))

## Raised to handover at dispatch, still: the jig may release the foot onto it.
func at_handover() -> bool:return park<=.0001 and path<=.0001 and withdrawal==0 and not moving and handoff.is_empty()

## The jig opens its rear clamps over the raised support: the foot changes
## hands without moving. The pallet is the receiving support's top.
func take_from(support: String) -> String:
	var error: String=game.model.transfer_supported_assembly(assembly_id,support,spec.support)
	if error.is_empty():_pose()
	return error

func _pose() -> void:
	_sync_zone()
	cradle.global_transform = support_frame(path,withdrawal,park)
	if game.model.assemblies[assembly_id].location == "support:"+spec.support:game.runtime.node(assembly_id).global_transform = pose_at(path)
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
	var rail=_rail()
	if rail!=null and rail.has_method("sync_pallet"):rail.sync_pallet()
	_ghost()

## The current objective's target, green once the support is there: at the
## seat on the pallet's back (T06), or home at dispatch, low and bare after T05
## or carrying the pallet after T06.
func _ghost() -> void:
	if not is_instance_valid(ghost):return
	var guide = game.get("manual_control_guidance")
	var command: String = str(guide.objective.get("command","")) if guide is Object and guide.get("machine")==self else ""
	var target: Variant = null
	match command:
		"recover":target = support_frame(last_phase,0.0,0)
		"return:home":target = support_frame(0.0,0.0 if _rig_pallet()!=0 and not _fork_holds() else 1.0,0)
	if target is Transform3D:
		ghost.show_node(cradle,"sole_support",target)
		preload("res://scripts/rig_target.gd").show_ready(ghost.material,cradle.global_transform.is_equal_approx(target))
	else:ghost.clear()

## A lever-driven run goes at its throw; programmatic runs at full speed.
func _drive_scale() -> float:return absf(drive_rate) if drive_rate!=0 else 1.0

func physics(delta: float) -> void:
	if game.paused:return
	if not sole_jog.is_empty():_sole_tick(delta);return
	if not moving:
		if drive_rate!=0:drive_done = true
		return
	if not handoff.is_empty():
		var target = 1.0 if handoff == "withdraw" else 0.0
		var next_withdrawal = move_toward(withdrawal,target,delta*_drive_scale()/4)
		blocked_reason = motion_error(path,path,next_withdrawal)
		# Held: under the lever it pauses and resumes once clear; a programmatic run ends here.
		if not blocked_reason.is_empty():
			if drive_rate==0:moving = false;goal = path
			_pose();return
		withdrawal = next_withdrawal
		if is_equal_approx(withdrawal,target):
			# A hand-off that began a longer tap carries on along the route.
			withdrawal = target;handoff = "";moving = not is_equal_approx(path,goal)
		_pose();changed.emit();return
	# Each segment keeps its own duration, also when one tap crosses several.
	var segment: int = floori(path+.0001) if goal > path else ceili(path-.0001)-1
	var next = move_toward(path,goal,delta*_drive_scale()/float(spec.durations[clampi(segment,0,spec.durations.size()-1)]))
	blocked_reason = motion_error(path,next)
	if not blocked_reason.is_empty():
		if drive_rate==0:moving = false;goal = path
		_pose();return
	path = next
	if is_equal_approx(path,goal):
		path = goal;moving = false
		if path >= last_phase-.0001:
			if carrying() and not mounted():
				# SEAT: the foot joins the leg; the support stays bolted to the
				# pallet until the tailstock is in and the shin is bolted (T05).
				var result: Dictionary = game.model.install_supported(receiving_assembly,slot,assembly_id,spec.support)
				if not result.ok:blocked_reason = result.error;_pose();return
				game.runtime.mount(receiving_assembly,slot,assembly_id);game.refresh_assembly_collision(receiving_assembly)
			elif not carrying() and withdrawal>0 and _fork_holds():
				# T06 capture: rise to the pallet's back and shoot the bolts.
				handoff = "capture";moving = true
	_pose();changed.emit()

## The rig's swept solids, posed exactly as _pose() poses them.
func motion_geometry(value: float, pullback: float = -1, park_value: float = -1) -> Array[Dictionary]:
	var parked: float = park if park_value < 0 else park_value
	var sink: float = parked*float(spec.get("park_drop",.45))
	var frame = support_frame(value,withdrawal if pullback < 0 else pullback,parked)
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
	# The pallet rides the support or the fork; the rest of the leg rig (the
	# tailstock portal, its carriage and fork) is a real obstacle in the portal.
	# The bogie rolls over the transfer table's flush lip at the seat.
	var rail=_rail()
	if rail!=null:
		ignored.append_array(layout.cradle.pallet_rids())
		ignored.append(layout.cradle.pieces.TransferTable.body.get_rid())
	if carrying():Sweep.collect_shapes(game.runtime.node(assembly_id),game.runtime.node(assembly_id).global_transform.affine_inverse(),solids)
	# The support sweeps the pallet only while it carries it alone; once the
	# fork has it, its lug pins sit in the fork's slots by design. Bare (3.3),
	# there is none.
	var with_pallet: bool=not _fork_holds() and _rig_pallet()!=0
	var rig = func(_pose: Transform3D, weight: float) -> Array:
		var w: float=withdrawal if pullback < 0 else lerpf(withdrawal,pullback,weight)
		var p: float=park if park_to < 0 else lerpf(park,park_to,weight)
		var v: float=lerpf(from,to,weight)
		var shapes: Array=motion_geometry(v,w,p)
		if with_pallet and w<=.0001:shapes.append_array(layout.cradle.pallet_query(_pallet_on(support_frame(v,w,p))))
		return shapes
	var groups = [{"shapes":solids,"margin":.001,"error":"Clear the guided foot route ({collider})."},{"shapes_at":rig,"margin":.001,"error":"Clear the foot rig route ({collider})."}]
	var samples: int=Sweep.steps(pose_at(from),pose_at(to),3,.025)+ceili(absf((withdrawal if pullback<0 else pullback)-withdrawal)*(lower_m+.45)/.025)
	if plain:
		# Machine-motion wording for who or what is in the way (EquipmentMotion).
		for group in groups:group.erase("error")
		return str(EquipmentMotion.sweep(self,groups,samples+2,func(weight: float) -> Transform3D:return pose_at(lerpf(from,to,weight)),ignored).get("error",""))
	return Sweep.sweep(get_world_3d().direct_space_state,groups,samples,func(weight: float) -> Transform3D:return pose_at(lerpf(from,to,weight)),PhysicsLayers.ALL,ignored,equipment_id).get("error","")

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
	if subject in ["rail",receiving_assembly] and moving:return "Wait for the foot rig to stop."
	return ""

func undo(subject: String) -> Dictionary:
	# The left foot is built on the jig and armoured on the sole support at
	# dispatch; once it leaves dispatch for the leg, the prepared foot stays assembled.
	var foot_parts: Array = ["foot","ring","forefoot","adapter","pitch","roll_drive","toe_drive","junction_box"]
	if subject in foot_parts and assembly_id=="foot" and (path>0 or mounted()):return {"handled":true,"error":"The prepared foot stays assembled."}
	if subject == receiving_assembly and not game.model.assemblies[receiving_assembly].history.is_empty() and game.model.assemblies[receiving_assembly].history.back().slot == "foot":return {"handled":true,"error":"Pull the foot rig lever back to return the foot."}
	return {"handled":false,"error":""}

func capture() -> Dictionary:
	return {"version":4,"assembly":assembly_id,"receiver":receiving_assembly,"path":path,"goal":goal,"moving":moving,"blocked_reason":blocked_reason,"handoff":handoff,"withdrawal":withdrawal,"park":park}

func validate(data: Variant, candidate: AssemblyModel = null, world: Dictionary = {}) -> Array[String]:
	if not Codec.same_keys(data,capture().keys()) or not Codec.number(data.version) or data.version != 4:return ["Invalid foot carrier state."]
	if not Codec.number(data.park,1) or data.park < 0:return ["Invalid foot carrier sole support."]
	if not data.assembly is String or not spec.assignments.has(data.assembly) or data.receiver!=spec.assignments[data.assembly]:return ["Unknown prepared-foot handoff."]
	if not data.moving is bool or not data.blocked_reason is String or data.handoff not in ["","withdraw","capture"] or not Codec.number(data.withdrawal,1) or data.withdrawal < 0:return ["Invalid foot carrier flags."]
	for key in ["path","goal"]:
		if not Codec.number(data[key],last_phase) or data[key] < 0:return ["Invalid foot carrier progress."]
	if not data.moving and absf(data.path-data.goal)>.0001:return ["Stopped foot carrier has a target."]
	# One tap may cross several stops (pass 2); a moving goal is still a stop.
	if data.handoff.is_empty() and data.moving and (is_equal_approx(data.path,data.goal) or data.goal != floorf(data.goal)):return ["Invalid guided carrier motion."]
	if not data.handoff.is_empty() and data.moving and data.goal != floorf(data.goal):return ["Invalid guided carrier motion."]
	var model: AssemblyModel = game.model if candidate == null else candidate
	var foot: Dictionary = model.assemblies[data.assembly]
	var payload=carrying(model,data.assembly)
	var seated: bool=foot.parent==data.receiver
	var occupant: String=model.support_occupant(spec.support)
	if not occupant.is_empty() and occupant!=data.assembly:return ["Carrier load identity disagrees with ownership."]
	if payload and (data.withdrawal!=0 or not data.handoff.is_empty()):return ["A carried foot requires extended sole pads."]
	if data.handoff=="withdraw" and data.path!=last_phase and data.path!=0:return ["The sole support withdraws only at the seat or dispatch."]
	if data.handoff=="capture" and data.path!=last_phase:return ["The sole support bolts to the pallet only at the seat."]
	# The pallet is never nowhere: a withdrawn support leaves it on the tailstock.
	var tail: Variant = world.get("equipment",{}).get("leg_rail",{}).get("tailstock") if world.get("equipment",{}).get("leg_rail") is Dictionary else null
	if tail is String and tail=="open" and data.withdrawal>0:return ["A withdrawn sole support leaves the pallet on the tailstock."]
	if world.has("equipment") and payload:
		var peer = world.equipment.get("leg_rail")
		if not peer is Dictionary or not ["index_x","travel_z","tilt_deg","rise_m","roll_deg","roll_height_m"].all(func(field):return Codec.number(peer.get(field),360)) or not peer.get("engaged") is bool:return ["Invalid peer leg rig state."]
		var rail: Dictionary = peer
		if not game.equipment.get_equipment("leg_rail").at_station(rail) or not rail.engaged or rail.assembly!=data.receiver or rail.roll_deg!=0 or rail.roll_height_m!=0:return ["Foot rig transfer requires the matching engaged leg rig stopped in the Limb Bay."]
	if payload and world.has("fixtures") and not Codec.to_pose(world.fixtures[data.assembly]).is_equal_approx(pose_at(data.path)):return ["Foot transform disagrees with its foot rig."]
	return []

func apply(data: Dictionary) -> void:
	assembly_id=data.assembly;receiving_assembly=data.receiver
	path = data.path;goal = data.goal;moving = data.moving;blocked_reason = data.blocked_reason;handoff = data.handoff;withdrawal = data.withdrawal;park = float(data.park);sole_jog = "";sole_done = false
	drive_rate = 0.0;drive_done = false;sole_rate = 1.0;_pose()
