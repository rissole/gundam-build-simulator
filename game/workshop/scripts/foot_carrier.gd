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
## Hand controls (rig control kit, rig_controls.gd, foot design decision 2):
## three spring-centred jog levers on a console at the kit table's end, one
## mechanism each (lift, drive, turn); see the hand controls section. The
## route's segments are those mechanisms: path 0-1 the lift to TRAVEL, 1-2 the
## bogie's drive to the leg rig, 2-3 the cradle's turn onto the leg.
## Automation holds the same jogs (request() / set_jog()).
signal changed
const Layout = preload("res://scripts/hangar_layout.gd")
const EquipmentMotion = preload("res://scripts/equipment_motion.gd")
const Sweep = preload("res://scripts/motion_sweep.gd")
const Codec = preload("res://scripts/pose_codec.gd")
const SolePallets = preload("res://scripts/sole_pallets.gd")
const PlayerNames = preload("res://scripts/player_names.gd")
const Look = preload("res://scripts/foot_rig_look.gd")
## Manual rows, by the state each leaves (manual_effect).
const MANUAL_COMMANDS = ["lift:sole","lift:travel","drive:rig","turn:seat","drive:back_off","lift:low","turn:upright","drive:home","lift:home","turn:under","lift:pallet","drive:in","lift:handover"]
const EFFECTS = {
	"lift:sole":["handover","dispatch","upright"],"lift:handover":["handover","dispatch","upright"],
	"lift:travel":["travel","dispatch","upright"],"drive:rig":["travel","rig","upright"],"turn:seat":["travel","rig","turned"],
	"drive:back_off":["travel","back_off","turned"],"lift:low":["low","back_off","turned"],"turn:upright":["travel","rig","upright"],
	"drive:home":["travel","dispatch","upright"],"lift:home":["home","dispatch","upright"],"turn:under":["low","back_off","turned"],
	"lift:pallet":["travel","back_off","turned"],"drive:in":["travel","rig","turned"]}
const LABELS = {"lift:sole":"up to the sole","lift:handover":"down to handover","lift:travel":"up","drive:rig":"to the leg rig","turn:seat":"tip it",
	"drive:back_off":"back off","lift:low":"down under the clamp","turn:upright":"back","drive:home":"home","lift:home":"down",
	"turn:under":"under the pallet","lift:pallet":"up to the pallet","drive:in":"onto the pallet"}
## The console's three levers and the jogs each runs (+: up, toward the leg rig, turned).
const KIT = {"lift":["lift+","lift-"],"drive":["drive+","drive-"],"turn":["turn+","turn-"]}
const LEVER_LABELS = {"lift":"Foot rig lift","drive":"Foot rig drive","turn":"Foot rig turn"}
const JOGS = ["lift+","lift-","drive+","drive-","turn+","turn-"]
## The sole support parks flush in the rig base while the foot jig builds the
## left foot (park 1), and rises to the handover pose (park 0), the dispatch stop.
const SOLE_SPEED = .25
const EPS = .0001
## The console: footprint corners, the operator's stand and the levers' z.
## Joined to the kit table's south end (the old panel's place), so it adds no
## island or narrow gap (layout limits); from the stand the seat shows past
## the tailstock portal's north end and dispatch over the table.
const CONSOLE = {"min":Vector3(11.2,0,5.43),"max":Vector3(11.55,0,6.03),"stand":Vector3(10.37,.05,5.76),"levers":[5.51,5.76,5.86]}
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
var kit: RigControls
## The jog held now (a lever, or automation), whether it reached its stop, and
## the lever's throw (1 for automation).
var jog := ""
var jog_done := false
var jog_rate := 1.0
## A request()ed run lets go of its jog at the stop by itself.
var jog_auto := false
## The stop each mechanism last left, so the manual keeps a row ticked while
## the next lever moves its own mechanism (and does not tick ahead mid-way).
var departed := {}
## Drop that takes the withdrawn support's top below 1.0 m at the seat.
var lower_m := 0.0
var ghost: Node3D
## The rig's drawn structure (foot_rig_look.gd), posed from the solids.
var look: RefCounted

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
	var chassis: Vector3 = AssemblyRuntime.vec(spec.bogie)
	_support_box(cradle,"SoleCrossbar",AssemblyRuntime.vec(spec.bearing),Vector3(chassis.x,.16,.18),steel)
	bogie = _support_box(self,"FootCarrierBogie",AssemblyRuntime.vec(spec.source_pose.position),chassis,steel)
	mast = _support_box(self,"FootCarrierMast",AssemblyRuntime.vec(spec.source_pose.position),Vector3(.16,.6,.16),steel)
	# The boxes above are the rig's swept solids (collision and clearance) and
	# are not drawn: foot_rig_look.gd draws the structure, posed from them. Its
	# flush guides keep the dispatch-to-rail route clear for walking.
	for piece in moving_pieces:piece.visual.visible = false
	look = Look.new();look.build(self)
	_hand_controls(steel)
	game.model.changed.connect(_load_changed)
	game.zones.changed.connect(func(_zone):_sync_zone())
	lower_m = maxf(0.0,_seat_top()-.95)
	ghost = preload("res://scripts/rig_target.gd").new(game.runtime);game.add_child(ghost)
	_pose()
	_follow_guidance.call_deferred()

## The foot rig console (foot design, decision 2): a small slate pedestal
## where the foot leaves the jig, its top sloped toward you. Three levers left
## to right in the order you use them, each moving the way its mechanism goes
## as you face the rig: lift (knob up/down), drive (tiller toward the leg rig
## on your right) and turn (tips right to turn the foot toward the leg).
func _hand_controls(slate: Material) -> void:
	var lo: Vector3 = CONSOLE.min;var hi: Vector3 = CONSOLE.max
	var size := Vector3(hi.x-lo.x,0,hi.z-lo.z);var mid := (lo+hi)/2
	var pedestal := Node3D.new();pedestal.name = "FootRigConsole";add_child(pedestal)
	var body_top := .88
	game.box(pedestal,Vector3(mid.x,body_top/2,mid.z),Vector3(size.x,body_top,size.z),slate,true).name = "ConsoleBody"
	game.box(pedestal,Vector3(mid.x,.01,mid.z),Vector3(size.x+.1,.02,size.z+.1),game.material(Color("39464b"))).name = "ConsolePlinth"
	# The sloped top: 15° down toward the operator (west), its low edge on the body.
	var slope := deg_to_rad(15.0)
	var normal := Vector3(-sin(slope),cos(slope),0)
	var cap_mid := Vector3(mid.x,body_top+.02+size.x/2*tan(slope),mid.z)
	var cap: MeshInstance3D = game.box(pedestal,cap_mid,Vector3(size.x/cos(slope),.04,size.z),slate);cap.name = "ConsoleTop"
	cap.basis = Basis(Vector3.BACK,slope)
	# Steps fill the wedge under the slope, so the top never floats over the body.
	for k in range(1,6):
		var x0: float = lo.x+size.x*k/6.0
		var rise: float = (x0-lo.x)*tan(slope)
		game.box(pedestal,Vector3((x0+hi.x)/2,body_top+rise/2,mid.z),Vector3(hi.x-x0,rise,size.z),slate).name = "ConsoleStep"
	game.sign_panel(pedestal,"FOOT RIG",Vector3(mid.x,.55,hi.z+.016),Vector2(.3,.09),22,.0012)
	kit = RigControls.new();add_child(kit);kit.setup(game,self)
	var stand: Vector3 = CONSOLE.stand
	var zs: Array = CONSOLE.levers
	var top_at := func(z: float, x: float) -> Vector3:
		return Vector3(x,cap_mid.y+.02/cos(slope)+(x-mid.x)*tan(slope),z)
	# Lift and drive stand out of the top's front edge, raised 30° toward you,
	# their knobs at about 1.1 m: from the stand you look down about 45° and the
	# knob moves across your view, not toward you.
	var rake := deg_to_rad(30.0)
	var shaft := Vector3(-cos(rake),sin(rake),0)
	var pivot_x: float = lo.x+.1
	kit.add({"id":"lift","type":"jog","label":LEVER_LABELS.lift,"mount":self,"at":top_at.call(zs[0],pivot_x),"basis":Basis(Vector3(sin(rake),cos(rake),0),shaft,Vector3.BACK),
		"length":.35,"lamp":top_at.call(zs[0],mid.x+.12),"lamp_normal":normal,"stand":stand})
	kit.add({"id":"drive","type":"jog","label":LEVER_LABELS.drive,"mount":self,"at":top_at.call(zs[1],pivot_x),"basis":Basis(Vector3.BACK,shaft,Vector3.BACK.cross(shaft)),
		"length":.35,"lamp":top_at.call(zs[1],mid.x+.12),"lamp_normal":normal,"stand":stand})
	# Turn stands up out of the sloped top, behind the other two.
	kit.add({"id":"turn","type":"jog","label":LEVER_LABELS.turn,"mount":self,"at":top_at.call(zs[2],mid.x+.06),"basis":Basis(Vector3.BACK,normal,Vector3.BACK.cross(normal)),
		"length":.35,"lamp":top_at.call(zs[2]+.12,mid.x+.12),"lamp_normal":normal,"stand":stand})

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
	if path>EPS or moving or not handoff.is_empty():
		if game.zones.holder("limb_station") in ["",equipment_id]:game.zones.claim("limb_station",equipment_id)
	else:game.zones.release("limb_station",equipment_id)

func carrying(model: AssemblyModel = null, selected: String = "") -> bool:
	var m: AssemblyModel=game.model if model==null else model
	return m.assemblies[assembly_id if selected.is_empty() else selected].location=="support:"+spec.support

func _load_changed() -> void:
	var occupant: String=game.model.support_occupant(spec.support)
	if occupant.is_empty() or occupant==assembly_id:return
	if path>EPS or moving or withdrawal>EPS:return
	assembly_id=occupant;receiving_assembly=spec.assignments[occupant]
	_pose()

## A foot arrives on its own pallet (3.3): the sole support must be bare, the
## empty pallet stowed and the fork empty.
func can_receive(assembly: String) -> bool:
	if not spec.assignments.has(assembly):return false
	var rail=game.equipment.get_equipment("leg_rail")
	return path<=EPS and withdrawal<=EPS and park<=EPS and not moving and handoff.is_empty() and not _fork_holds() and _rig_pallet()==0 and game.model.support_occupant(spec.support).is_empty() and rail.can_construct() and rail.active_assembly==spec.assignments[assembly]

## The crane sets a foot on the empty carrier at dispatch, and lifts it off again only there.
func receiving_error(uid: String = "", _destination: String = "") -> String:
	if carrying(null,uid):return "" if path<=EPS and withdrawal<=EPS and not moving else "Return the receiving carrier to dispatch first."
	if path<=EPS and _fork_holds():return "Recover the sole pallet first."
	if path<=EPS and _rig_pallet()==1:return "Stow the empty pallet first."
	if can_receive(uid):return ""
	# At dispatch, name the sole support's or the leg rig's next step.
	var rail=_rail()
	if spec.assignments.has(uid) and path<=EPS and withdrawal<=EPS and park>EPS and not moving and handoff.is_empty():return "Raise the sole support first."
	if spec.assignments.has(uid) and rail!=null and path<=EPS and withdrawal<=EPS and park<=EPS and not moving and handoff.is_empty():
		if not rail.at_station() or rail.moving or rail.roll_deg!=0 or rail.roll_height_m!=0:return "Bring the leg rig home first."
		var leg: String=spec.assignments[uid]
		if rail.active_assembly!=leg or not rail.can_construct():return "Close the "+leg.replace("_"," ")+" clamps first."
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
	if data.path>EPS or data.withdrawal>EPS or data.moving or not data.handoff.is_empty():return ["Attached crane requires the receiving carrier stopped at dispatch."]
	return []

func _support_box(parent: Node3D, id: String, at: Vector3, size: Vector3, mat: Material) -> MeshInstance3D:
	var visual = game.box(parent,at,size,mat,true);visual.name = id
	var body: StaticBody3D = parent.get_child(parent.get_child_count()-1);body.name = id+"Collision"
	hardware.append(body.get_rid());moving_pieces.append({"id":id,"visual":visual,"body":body,"size":size})
	return visual

func controls() -> Array[Dictionary]:return kit.controls()

## Every handle glows when cued, the console's levers included (rig redesign
## A6, 2026-12-23, replacing the 2026-10-28 exceptions): the lever the row's
## command uses, once it can go the way the row needs. The cone still points
## at the ghost of the support at that lever's stop.
func manual_control_actions(objective: Dictionary) -> Array:
	var id := _command_lever(objective)
	return [] if id.is_empty() else ["kit:"+id]
## The lever a row's command moves, and the way it moves it (+: up, toward the
## leg rig, turned).
func _command_lever(objective: Dictionary) -> String:
	var command := str(objective.get("command",objective.get("via",{}).get("command","")))
	return command.get_slice(":",0) if command in MANUAL_COMMANDS and KIT.has(command.get_slice(":",0)) else ""
const COMMAND_DIRECTION = {"lift:sole":1,"lift:travel":1,"drive:rig":1,"turn:seat":1,"drive:back_off":-1,"lift:low":-1,"turn:upright":-1,
	"drive:home":-1,"lift:home":-1,"turn:under":1,"lift:pallet":1,"drive:in":1,"lift:handover":-1}
func manual_control_entries(objective: Dictionary) -> Array[Dictionary]:
	var id := _command_lever(objective)
	var result: Array[Dictionary] = []
	var command := str(objective.get("command",objective.get("via",{}).get("command","")))
	if id.is_empty() or not kit_error(id,int(COMMAND_DIRECTION.get(command,0))).is_empty():return result
	var entry: Dictionary = kit.entry_for(id)
	if not entry.is_empty():result.append(entry)
	return result
## The console stands at the kit table, away from the rig's ghost: the marker
## points at the cued lever until the player finds it.
func manual_target(objective: Dictionary) -> Variant:
	return manual_target_after_control(objective,preload("res://scripts/manual_cue_marker.gd").bounds_of(ghost))

func manual_commands() -> Array:return MANUAL_COMMANDS
func command_label(action: String, _task: String = "") -> String:return str(LABELS.get(action,""))
func manual_subject(objective: Dictionary) -> String:
	var command := str(objective.get("command",objective.get("via",{}).get("command","")))
	var id := command.get_slice(":",0)
	return str(LEVER_LABELS.get(id,"Foot rig"))
func manual_hint(_objective: Dictionary) -> String:return ""
func manual_state() -> Dictionary:
	return {"stop":int(floorf(path+.0001)),"receiver":receiving_assembly,"sole_up":park<=.0001,"bolted":holds_pallet() and withdrawal<=.0001 and handoff.is_empty(),
		"lift":_reading("lift"),"drive":_reading("drive"),"turn":_reading("turn")}
## A mechanism mid-way reads as the stop it left.
func _reading(id: String) -> String:
	var stop := axis_stop(id)
	if stop!="between":return stop
	if departed.has(id):return str(departed[id])
	# Not seen leaving (a loaded or supplied pose): the stop on the dock's side.
	match id:
		"lift":
			if path<=EPS or (path>=1-EPS and path<last_phase-EPS):return "parked"
			if path<1-EPS:return "handover" if withdrawal<=EPS else "home"
			return "travel"
		"drive":return "dispatch" if path<2-EPS else "rig"
	return "upright"
## Each row leaves all three mechanisms named, so rows tick in order.
func manual_effect(objective: Dictionary) -> Dictionary:
	var stops: Array = EFFECTS.get(str(objective.get("command","")),[])
	return {} if stops.is_empty() else {"lift":stops[0],"drive":stops[1],"turn":stops[2]}
## A lever's hold changes only its own mechanism's stop.
func action_effect(action: String) -> Dictionary:
	if action.begins_with("kit:") and KIT.has(action.trim_prefix("kit:")):return {action.trim_prefix("kit:"):null}
	if action in JOGS:return {action.get_slice("+",0).get_slice("-",0):null}
	return {}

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
## The three console levers, one mechanism each, worked like any jog: held
## thrown, its mechanism runs to the next stop and the lever kicks back there;
## let go and it stops where it is.
## - Foot rig lift (knob up/down): the support's height. At dispatch: PARKED in
##   the pit, HANDOVER, then up to TRAVEL. At the seat: down to LOW once backed
##   off the pallet, and back up to it.
## - Foot rig drive (tiller toward the leg rig/back): the bogie, dispatch to the
##   leg rig at TRAVEL; at the seat the 0.45 m back-off off the pallet's back
##   and the advance onto it (the back bolts draw and shoot with it).
## - Foot rig turn (tips toward the leg/back): the cradle's 90° turn; arriving
##   turned seats a carried foot, and turning back before the shin returns it.

## The jog a lever runs in its direction.
func _kit_action(id: String, direction: int) -> String:return KIT[id][0 if direction>0 else 1]

func kit_error(id: String, direction: int) -> String:
	if direction==0:
		var reasons: Array = []
		for d in [1,-1]:
			var reason := kit_error(id,d)
			if reason.is_empty():return ""
			if kit_at_end(id,d):reasons.append(reason)
			else:reasons.push_front(reason)
		return reasons[0]
	var action := _kit_action(id,direction)
	# Its own run never refuses the lever that holds it.
	if jog==action and not jog_done:return ""
	var reason := jog_error(action)
	if not reason.is_empty():return reason
	return _end_reason(action) if _jog_plan(action).is_empty() else ""

func kit_at_end(id: String, direction: int) -> bool:
	var action := _kit_action(id,direction)
	return _jog_plan(action).is_empty() and (jog!=action or jog_done)

func kit_rate(id: String, rate: float) -> void:
	if is_zero_approx(rate):
		if jog in KIT[id]:set_jog("")
		return
	var action := _kit_action(id,1 if rate>0 else -1)
	if jog!=action:set_jog(action)
	jog_rate = absf(rate)

func kit_status(id: String) -> String:return "stop" if jog in KIT[id] and jog_settled() else ""
func kit_value(_id: String) -> float:return 0.0

func kit_lamp(id: String) -> int:
	if not blocked_reason.is_empty() and jog in KIT[id]:return -1
	if jog in KIT[id] and not jog_done:return 0
	return 0 if axis_stop(id)=="between" else 1

## Where each mechanism stands, by its named stops ("between" mid-way).
func axis_stop(id: String) -> String:
	var seat: bool = path>=last_phase-EPS
	match id:
		"lift":
			if path<=EPS:
				if park>=1-EPS:return "parked"
				if park>EPS:return "between"
				return "handover" if withdrawal<=EPS else "home"
			if path<1-EPS:return "between"
			if not seat:return "travel"
			return "travel" if withdrawal<=.5+EPS else ("low" if withdrawal>=1-EPS else "between")
		"drive":
			if path<=1+EPS:return "dispatch"
			if path<2-EPS:return "between"
			if not seat:return "rig"
			return "rig" if withdrawal<=EPS else ("back_off" if withdrawal>=.5-EPS else "between")
		"turn":
			if path<=2+EPS:return "upright"
			return "turned" if seat else "between"
	return ""

## The motion a jog makes from here: [field, target, units a second], or []
## where that lever is at its end of travel.
func _jog_plan(action: String) -> Array:
	var seat: bool = path>=last_phase-EPS
	var lift_rate: float = 1.0/float(spec.durations[0])
	match action:
		"lift+":
			if path<=EPS and park>EPS:return ["park",0.0,SOLE_SPEED/float(spec.get("park_drop",.45))]
			if seat:return ["withdrawal",.5,.25] if withdrawal>.5+EPS else []
			if path<1-EPS:return ["path",1.0,lift_rate]
		"lift-":
			if seat:return ["withdrawal",1.0,.25] if withdrawal<1-EPS else []
			if path>EPS and path<=1+EPS:return ["path",0.0,lift_rate]
			if path<=EPS and park<1-EPS and withdrawal<=EPS:return ["park",1.0,SOLE_SPEED/float(spec.get("park_drop",.45))]
		"drive+":
			if seat:return ["withdrawal",0.0,.25] if withdrawal>EPS and withdrawal<=.5+EPS else []
			if path>=1-EPS and path<2-EPS:return ["path",2.0,1.0/float(spec.durations[1])]
		"drive-":
			if seat:return ["withdrawal",.5,.25] if withdrawal<.5-EPS else []
			if path>1+EPS and path<=2+EPS:return ["path",1.0,1.0/float(spec.durations[1])]
		"turn+":
			if path>=2-EPS and path<last_phase-EPS:return ["path",float(last_phase),1.0/float(spec.durations[2])]
		"turn-":
			if path>2+EPS:return ["path",2.0,1.0/float(spec.durations[2])]
	return []

## A lever at its end of travel: the clack's reason (never toasted).
## A lever at the end of its travel says what to do instead (user rule,
## 2026-12-23: a verb and the thing): move it the other way if that runs,
## otherwise use the next lever that can move, otherwise the foot clamp at
## the seat or the foot cradle at dispatch.
const WAYS = {"lift+":"up","lift-":"down","drive+":"toward the leg rig","drive-":"back","turn+":"over","turn-":"back"}
func _end_reason(action: String) -> String:
	var id := action.left(-1)
	var other: String = KIT[id][1] if action.ends_with("+") else KIT[id][0]
	if _runs(other):return "Move the "+str(LEVER_LABELS[id]).to_lower()+" "+str(WAYS[other])+"."
	for next in ["lift","drive","turn"]:
		if next!=id and (_runs(KIT[next][0]) or _runs(KIT[next][1])):return "Use the "+str(LEVER_LABELS[next]).to_lower()+" next."
	return "Use the foot clamp next." if axis_stop("drive") in ["rig","back_off"] else "Finish the foot cradle work first."
func _runs(jog_action: String) -> bool:return jog_error(jog_action).is_empty() and not _jog_plan(jog_action).is_empty()

## Why a jog may not run from here (empty: it may, or it is at its end).
func jog_error(action: String) -> String:
	if game.paused:return "Resume first."
	if action not in JOGS:return "Unknown foot rig command."
	if moving and jog!=action and not jog.is_empty():return "Wait for the foot rig to stop."
	if _pallet_on_hook():return "Detach the crane first."
	var seat: bool = path>=last_phase-EPS
	match action:
		"lift+":
			if path<=EPS and park>EPS:return _rise_error()
			if seat:return _recover_error() if withdrawal>.5+EPS else ""
			if path<=EPS:return _travel_error()
		"lift-":
			if seat:return "Back off the pallet first." if withdrawal<.5-EPS else ""
			if path>1+EPS:return "Drive home first."
			if path<=EPS and withdrawal<=EPS and park<1-EPS and carrying():return _end_reason(action)
		"drive+":
			if seat:
				if withdrawal>.5+EPS:return "Lift up to the pallet first."
				return _recover_error() if withdrawal>EPS else ""
			if path<1-EPS:return "Lift the foot to travel height first."
			if path<2-EPS:return _travel_error()
			if path>2+EPS:return "Turn the foot back first."
		"drive-":
			if seat:
				if withdrawal>=.5-EPS:return ""
				if withdrawal<=EPS and mounted():return _withdraw_error()
				return "" if _fork_holds() else "Push the foot clamp in first."
			if path<1-EPS:return "Lift the foot to travel height first."
			if path>2+EPS:return "Turn the foot back first."
		"turn+":
			if path<2-EPS:return "Drive to the leg rig first."
			if not seat:return _travel_error()
		"turn-":
			if seat:
				if withdrawal>EPS and withdrawal<1-EPS:return "Lower the foot rig first."
				if withdrawal<=EPS:
					if _seat_holds_foot():
						if _later_parts():return "Back off the pallet first." if _fork_holds() else "Remove the leg's later parts first."
						if _fork_holds():return "Open the foot clamp first."
					elif _fork_holds():return "Open the foot clamp first."
					# T06: the fork opened low over the pallet; its lift raises it clear.
					if _fork_low():return "Raise the foot clamp lift first."
	return ""

## The tailstock fork open but still down at the pallet (`lowered`): the foot
## rig cannot turn out under it.
func _fork_low() -> bool:
	var rail=_rail()
	return rail!=null and rail.tailstock_state()=="lowered"

## Off HANDOVER toward the leg rig: a finished foot with its leg rig home, or
## (T06) the empty support for pallet #1 once the leg has left the station.
func _travel_error() -> String:
	var rail = _rail()
	if carrying():
		if rail != null and (not rail.can_construct() or rail.active_assembly!=receiving_assembly):return "Bring the matching leg rig home first."
		if path<EPS and not game.model.milestone(assembly_id,"complete"):return "Finish the foot first."
		return ""
	if _fork_holds():
		# Pallet #2 stays on the fork to the end (3.3).
		if _rig_pallet()==2:return "Leave the pallet on the foot clamp."
		if not _fork_engaged():return "Push the foot clamp in first."
		if rail!=null and rail._leg_at_station():return "Take the leg off the station first."
		return ""
	return "Crane the prepared foot onto the foot rig first."

## T06 at the seat: the fork has brought pallet #1 back in.
func _recover_error() -> String:
	if not _fork_holds() or not _fork_engaged():return "Push the foot clamp in first."
	return ""

## Out of the pit to HANDOVER under a foot on the jig: upright, prop down, pads on.
func _rise_error() -> String:
	var jig=game.equipment.get_equipment("foot_jig")
	if jig!=null and jig.foot_on_jig() and jig._rear_rails():
		if jig.roll_stop()!="0":return "Roll the foot upright first."
		if jig.prop_stop()!="retracted":return "Retract the core prop first."
		if not game.model.milestone("foot","sole_complete"):return "Fit all six sole pads first."
	return ""

## The lever-driven backing off the pallet (T05) needs the bolted shin and the
## foot clamp in on the pallet.
func _withdraw_error() -> String:
	if not _shin_bolted():return "Bolt the shin flange first."
	if not _fork_engaged():return "Push the foot clamp in first."
	return ""

## The seated foot's leg has parts installed after the foot.
func _later_parts() -> bool:
	var history: Array=game.model.assemblies[receiving_assembly].history
	return history.is_empty() or history.back().slot!=slot

func action_error(action: String) -> String:
	if game.paused:return "Resume first."
	if action.begins_with("kit:") and KIT.has(action.trim_prefix("kit:")):return kit_error(action.trim_prefix("kit:"),0)
	if action in JOGS:
		var reason := jog_error(action)
		if reason.is_empty() and _jog_plan(action).is_empty():return _end_reason(action)
		return reason
	return "Unknown foot rig command."

## Automation (and the kit) hold a jog; it runs to the next stop.
func set_jog(action: String) -> void:
	if action==jog:return
	jog = action;jog_done = false;blocked_reason = "";jog_rate = 1.0;jog_auto = false
	moving = not jog.is_empty()
	goal = path
	_sync_zone()
func jog_settled() -> bool:return not jog.is_empty() and jog_done and blocked_reason.is_empty()
## The stage runner holds "lift+"; the player's control is the console lever
## (geometry review: the reach check judges that lever before each use).
func control_action(action: String) -> String:
	for id in KIT:
		if KIT[id].has(action):return "kit:"+id
	return action

## Automation keeps request(): a jog action holds that lever until its stop
## (released by build_stages, which waits on jog_settled()).
func request(action: String) -> String:
	var error := action_error(action)
	if not error.is_empty():blocked_reason = error;_pose();return error
	set_jog("");set_jog(action);jog_auto = true
	return ""

## One tick of the held jog: guarded, it pauses for obstructions and resumes.
func _jog_tick(delta: float) -> void:
	if jog_done:return
	blocked_reason = jog_error(jog)
	if not blocked_reason.is_empty():_pose();return
	var plan := _jog_plan(jog)
	if plan.is_empty():jog_done = true;moving = false;_pose();return
	# Turning back before the shin: the foot returns onto the still-bolted support.
	if jog=="turn-" and path>=last_phase-EPS and _seat_holds_foot():
		var previous: Transform3D = game.runtime.node(assembly_id).global_transform
		var result: Dictionary = game.model.undo_supported(receiving_assembly,spec.support)
		if not result.ok:blocked_reason = result.error;_pose();return
		game.runtime.node(assembly_id).reparent(game);game.runtime.node(assembly_id).global_transform = previous;game.refresh_assembly_collision(receiving_assembly)
	var field: String = plan[0];var target: float = plan[1]
	for id in KIT:
		if axis_stop(id)!="between":departed[id] = axis_stop(id)
	var current: float = float(get(field))
	var next: float = move_toward(current,target,float(plan[2])*jog_rate*delta)
	# Within EPS of its stop it lands there (a slow lever's last step): it never
	# rests a hair short and rolls on to the next leg (into the pit) in one hold.
	if absf(next-target)<=EPS:next = target
	match field:
		"path":blocked_reason = motion_error(path,next)
		"withdrawal":blocked_reason = motion_error(path,path,next)
		"park":blocked_reason = motion_error(path,path,-1,next,true)
	if not blocked_reason.is_empty():_pose();return
	set(field,next)
	if is_equal_approx(next,target):
		set(field,target);jog_done = true;moving = false
		if jog_auto:jog = "";jog_auto = false
		if field=="path" and path>=last_phase-EPS and carrying() and not mounted():
			# SEAT: the foot joins the leg; the support stays bolted to the
			# pallet until the tailstock is in and the shin is bolted (T05).
			var result: Dictionary = game.model.install_supported(receiving_assembly,slot,assembly_id,spec.support)
			if not result.ok:blocked_reason = result.error;_pose();return
			game.runtime.mount(receiving_assembly,slot,assembly_id);game.refresh_assembly_collision(receiving_assembly)
	goal = path
	_pose();changed.emit()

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
	look.pose(cradle.global_transform,sink)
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

## The current objective's target, green once the support is there: the
## support at the stop the row's lever runs to.
func _ghost() -> void:
	if not is_instance_valid(ghost):return
	var guide = game.get("manual_control_guidance")
	var objective: Dictionary = guide.objective if guide is Object and guide.get("machine")==self else {}
	var command: String = str(objective.get("command",objective.get("via",{}).get("command","")))
	var target: Variant = null
	match command:
		"lift:sole","lift:handover":target = support_frame(0.0,0.0,0)
		"lift:travel":target = support_frame(1.0,withdrawal,0)
		"drive:rig","turn:upright":target = support_frame(2.0,withdrawal,0)
		"turn:seat","drive:in":target = support_frame(last_phase,0.0,0)
		"turn:under":target = support_frame(last_phase,withdrawal,0)
		"drive:back_off","lift:pallet":target = support_frame(last_phase,.5,0)
		"lift:low":target = support_frame(last_phase,1.0,0)
		"drive:home":target = support_frame(1.0,withdrawal,0)
		"lift:home":target = support_frame(0.0,withdrawal,0)
	if target is Transform3D:
		ghost.show_node(cradle,"sole_support",target)
		preload("res://scripts/rig_target.gd").show_ready(ghost.material,cradle.global_transform.is_equal_approx(target))
	else:ghost.clear()

func physics(delta: float) -> void:
	if game.paused:return
	if not jog.is_empty():_jog_tick(delta)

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
	var hit: Dictionary = Sweep.sweep(get_world_3d().direct_space_state,groups,samples,func(weight: float) -> Transform3D:return pose_at(lerpf(from,to,weight)),PhysicsLayers.ALL,ignored,equipment_id)
	# A part or build in the way is named, with what to do (user rule: a verb and the thing).
	var collider: Variant = hit.get("collider")
	if not str(hit.get("error","")).is_empty() and collider is Node:
		var named: String = PlayerNames.body(game.model,collider)
		if not named.is_empty():
			named = PlayerNames.inline(named)
			return "The "+named+" blocks the foot rig. Move the "+named+" clear."
	return str(hit.get("error",""))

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
	if subject in foot_parts and assembly_id=="foot" and (path>EPS or mounted()):return {"handled":true,"error":"Turn the foot back first." if mounted() else "Drive the foot rig back to HANDOVER first."}
	if subject == receiving_assembly and not game.model.assemblies[receiving_assembly].history.is_empty() and game.model.assemblies[receiving_assembly].history.back().slot == "foot":return {"handled":true,"error":"Turn the foot back first."}
	return {"handled":false,"error":""}

## Saved let go and stopped where it is (the save shape is unchanged: goal is
## the position, no hand-off runs on its own any more).
func capture() -> Dictionary:
	return {"version":4,"assembly":assembly_id,"receiver":receiving_assembly,"path":path,"goal":path,"moving":false,"blocked_reason":"","handoff":"","withdrawal":withdrawal,"park":park}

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
	if payload and (data.withdrawal>EPS or not data.handoff.is_empty()):return ["A carried foot requires extended sole pads."]
	if data.handoff=="withdraw" and data.path!=last_phase and data.path!=0:return ["The sole support withdraws only at the seat or dispatch."]
	if data.handoff=="capture" and data.path!=last_phase:return ["The sole support bolts to the pallet only at the seat."]
	# The pallet is never nowhere: a withdrawn support leaves it on the tailstock.
	var tail: Variant = world.get("equipment",{}).get("leg_rail",{}).get("tailstock") if world.get("equipment",{}).get("leg_rail") is Dictionary else null
	if tail is String and tail in ["open","lowered"] and data.withdrawal>EPS:return ["A withdrawn sole support leaves the pallet on the tailstock."]
	if world.has("equipment") and payload:
		var peer = world.equipment.get("leg_rail")
		if not peer is Dictionary or not ["index_x","travel_z","tilt_deg","rise_m","roll_deg","roll_height_m"].all(func(field):return Codec.number(peer.get(field),360)) or not peer.get("engaged") is bool:return ["Invalid peer leg rig state."]
		var rail: Dictionary = peer
		if not game.equipment.get_equipment("leg_rail").at_station(rail) or not rail.engaged or rail.assembly!=data.receiver or rail.roll_deg!=0 or rail.roll_height_m!=0:return ["Foot rig transfer requires the matching engaged leg rig stopped in the Limb Bay."]
	if payload and world.has("fixtures") and not Codec.to_pose(world.fixtures[data.assembly]).is_equal_approx(pose_at(data.path)):return ["Foot transform disagrees with its foot rig."]
	return []

func apply(data: Dictionary) -> void:
	assembly_id=data.assembly;receiving_assembly=data.receiver
	# Levers drive every motion: a loaded rig stands where it was, let go.
	path = data.path;goal = data.path;moving = false;blocked_reason = "";handoff = "";withdrawal = data.withdrawal;park = float(data.park)
	jog = "";jog_done = false;jog_rate = 1.0;departed = {};_pose()
