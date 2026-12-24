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
## Hand controls (rig control kit, rig_controls.gd; rig-redesign/controls.md,
## round three): a different input for each mechanism. Up and Down palm buttons
## run the lift to its next stop, a push-pull lever beside them drives, and the
## cradle's own piece of roll ring tips it; see the hand controls section. The
## route's segments are those mechanisms: path 0-1 the lift to TRAVEL, 1-2 the
## bogie's drive to the leg rig, 2-3 the cradle's turn onto the leg.
## Automation holds the same jogs (request() / set_jog()).
signal changed
const Layout = preload("res://scripts/hangar_layout.gd")
const EquipmentMotion = preload("res://scripts/equipment_motion.gd")
const Sweep = preload("res://scripts/motion_sweep.gd")
const Codec = preload("res://scripts/pose_codec.gd")
const SolePallets = preload("res://scripts/sole_pallets.gd")
const RigTarget = preload("res://scripts/rig_target.gd")
const PlayerNames = preload("res://scripts/player_names.gd")
const Look = preload("res://scripts/foot_rig_look.gd")
const RigSounds = preload("res://scripts/rig_sounds.gd")
const RigKit = preload("res://scripts/rig_kit.gd")
## Manual rows, by the state each leaves (manual_effect).
const MANUAL_COMMANDS = ["lift:sole","lift:travel","drive:rig","turn:seat","drive:back_off","lift:low","turn:upright","drive:home","lift:home","turn:under","lift:pallet","drive:in","lift:handover"]
const EFFECTS = {
	"lift:sole":["handover","dispatch","upright"],"lift:handover":["handover","dispatch","upright"],
	"lift:travel":["travel","dispatch","upright"],"drive:rig":["travel","rig","upright"],"turn:seat":["travel","rig","turned"],
	"drive:back_off":["travel","back_off","turned"],"lift:low":["low","back_off","turned"],"turn:upright":["travel","rig","upright"],
	"drive:home":["travel","dispatch","upright"],"lift:home":["home","dispatch","upright"],"turn:under":["low","back_off","turned"],
	"lift:pallet":["travel","back_off","turned"],"drive:in":["travel","rig","turned"]}
const LABELS = {"lift:sole":"raise it to the sole","lift:handover":"lower it","lift:travel":"raise it","drive:rig":"drive it to the leg rig","turn:seat":"tip it",
	"drive:back_off":"back it off","lift:low":"lower it under the clamp","turn:upright":"tip it upright","drive:home":"drive it home","lift:home":"lower it",
	"turn:under":"tip it under the pallet","lift:pallet":"raise it to the pallet","drive:in":"drive it onto the pallet"}
## The hand controls and the jogs each runs (+: up, toward the leg rig, turned),
## and the mechanism each works.
const KIT = {"up":["lift+"],"down":["lift-"],"drive":["drive+","drive-"],"turn":["turn+","turn-"]}
const MECHANISM = {"up":"lift","down":"lift","drive":"drive","turn":"turn"}
const JOGS = ["lift+","lift-","drive+","drive-","turn+","turn-"]
## Every control is the foot rig's; its verb says which way it goes.
const NAME = "Foot rig"
## The sole support parks flush in the rig base while the foot jig builds the
## left foot (park 1), and rises to the handover pose (park 0), the dispatch stop.
const EPS = .0001
## Seconds of each run, stop to stop: the pit lift, the lift at the seat, the
## 0.45 m back-off, and the lift at dispatch with the support already lowered
## (its mast is collapsed: only its last centimetres show). The route's own
## three are the layout's `durations`.
const RUNS = {"park":5.5,"lower":3.0,"back_off":1.6,"settle":1.6}
## How each mechanism starts and stops (seconds): the hydraulics take the load
## slowly and set it down; the drive eases at both ends; the ring in your hand
## eases the turn itself. CREEP is the least share of full speed near a stop.
const EASE = {"lift":[1.3,.8],"drive":[.8,.8],"turn":[0.0,0.0]}
const CREEP = .06
## The hand controls' post (layout `foot_carrier.controls`), south of the leg
## rig's portal leg on the side away from the kit table: from its stand the
## foot rises ahead of you, drives toward you and stops beside you, with
## nothing between, and the cradle's ring is in reach (robot-workshop-playtest
## -checklist.md, "Foot rig: buttons, lever and ring"). Measured from the
## post's middle: the buttons' box and the drive lever's pivot, and how far
## back the box's face leans from upright.
const BUTTONS = {"at":Vector3(.07,1.06,.01),"lean":40.0}
const LEVER = {"at":Vector3(-.17,.80,.045),"length":.42}
## Metres you may walk from a button while the lift runs on by itself.
const LEASH = 8.0
## The ring: its hub's back on the cradle's shaft, out from the lane's centre
## (between the pallet's lift lugs and the pit's edge).
const RING_AT = .965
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
## The jog held now (a hand control, or automation), whether it reached its
## stop, the hand's rate (1 for automation), and the share of full speed the
## mechanism has got up to.
var jog := ""
var jog_done := false
var jog_rate := 1.0
var jog_speed := 0.0
## The mechanism something held up last (its lamp is red), "" when none.
var held_up := ""
## A request()ed run lets go of its jog at the stop by itself.
var jog_auto := false
## The stop each mechanism last left, so the manual keeps a row ticked while
## the next control moves its own mechanism (and does not tick ahead mid-way).
var departed := {}
## Drop that takes the withdrawn support's top below 1.0 m at the seat.
var lower_m := 0.0
var ghost: RigTarget
## The rig's drawn structure (foot_rig_look.gd), posed from the solids.
var look: RefCounted
## The control post's solid.
var post_body: StaticBody3D
## The rig's own voice, on its bogie: the pump, the valve, and one-shots.
var voices: Dictionary = {}
var _lift_heard := false
var _stage_heard := 0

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
	_hand_controls()
	game.model.changed.connect(_load_changed)
	game.zones.changed.connect(func(_zone):_sync_zone())
	lower_m = maxf(0.0,_seat_top()-.95)
	ghost = RigTarget.new(game.runtime);game.add_child(ghost)
	_pose()

## The post's middle on the floor (world).
func post_at() -> Vector3:return AssemblyRuntime.vec(spec.controls.post)
## Where you stand to work the buttons and the lever; the ring is in reach too.
func post_stand() -> Vector3:return AssemblyRuntime.vec(spec.controls.stand)
## The buttons' box: the middle of its back, +y out of its face, +z down it.
func buttons_frame() -> Transform3D:
	var lean := deg_to_rad(BUTTONS.lean)
	var face := Basis(Vector3.RIGHT,Vector3(0,sin(lean),cos(lean)),Vector3(0,-cos(lean),sin(lean)))
	return Transform3D(face,post_at()+BUTTONS.at)

## The hand controls: one post with the lift's Up and Down buttons over each
## other and the drive's lever beside them (foot_rig_look.gd draws the post),
## and the ring on the cradle's own shaft. The lever moves as the rig does:
## pull it toward you and the foot comes to the leg rig, push and it goes home.
func _hand_controls() -> void:
	kit = RigControls.new();add_child(kit);kit.setup(game,self)
	var box := Node3D.new();box.name = "LiftButtons";add_child(box);box.global_transform = buttons_frame()
	RigKit.add(box,"lift_buttons","LiftButtons").cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	var lens: MeshInstance3D = RigKit.lens(box,"lift_buttons","Lamp")
	var stand := post_stand()
	for id in ["up","down"]:
		var spot := {"id":id,"type":"run","label":NAME,"mount":box,"at":RigKit.at("lift_buttons","Cap"+id.capitalize()).origin,
			"pair":"down" if id=="up" else "up","cap":"Cap"+id.capitalize(),"hand":"Hand"+id.capitalize(),"leash":LEASH,"radius":.10,"stand":stand}
		if id=="up":spot.merge({"lamp":true,"lamp_node":lens})
		kit.add(spot)
	kit.add({"id":"drive","type":"jog","label":NAME,"mount":self,"at":post_at()+LEVER.at,"basis":Basis(Vector3.BACK,Vector3.UP,Vector3.LEFT),
		"length":LEVER.length,"seat":"plate","lamp":true,"stand":stand})
	kit.add({"id":"turn","type":"ring","model":"tip_ring","label":NAME,"mount":look.cradle_look,"at":AssemblyRuntime.vec(spec.bearing)+Vector3(RING_AT,0,0),
		"basis":Basis(Vector3.FORWARD,Vector3.UP,Vector3.RIGHT),"speed":90.0/float(spec.durations[2]),"range":[0.0,90.0],"down":1.0,"radius":.14,"lamp":true,
		"stand":stand,"keep":func():return [cradle.global_transform*(AssemblyRuntime.vec(spec.bearing)+Vector3(0,.3,-.8))]})
	# The post's solid: its column and the box and valve block it carries.
	post_body = StaticBody3D.new();post_body.name = "ControlPost";add_child(post_body)
	for solid in look.post_solids(self):
		var shape := CollisionShape3D.new();shape.shape = BoxShape3D.new();shape.shape.size = solid.size;post_body.add_child(shape)
		shape.global_transform = solid.xf
	for voice in ["pump","valve","one"]:
		var player := AudioStreamPlayer3D.new();player.unit_size = 6;player.max_distance = 40;look.bogie.add_child(player);voices[voice] = player
	voices.pump.stream = RigSounds.stream("hum");voices.pump.volume_db = -80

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
	if carrying(null,uid):return _crane_beams_error() if path<=EPS and withdrawal<=EPS and not moving else "Return the receiving carrier to dispatch first."
	if path<=EPS and _fork_holds():return "Recover the sole pallet first."
	if path<=EPS and _rig_pallet()==1:return "Stow the empty pallet first."
	if can_receive(uid):return _crane_beams_error()
	# At dispatch, name the sole support's or the leg rig's next step.
	var rail=_rail()
	if spec.assignments.has(uid) and path<=EPS and withdrawal<=EPS and park>EPS and not moving and handoff.is_empty():return _first("Raise the foot rig first.","lift+")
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
	# A second Down took it into the pit.
	if path<=EPS and withdrawal<=EPS and park>EPS and not carrying():return _first("Raise the foot rig first.","lift+")
	if carrying() or not at_handover():return "Return the empty foot rig to dispatch first."
	return _crane_beams_error()

## The crane lands a foot on the foot rig, and lifts a pallet off it, between
## the Foot cradle's clamp beams: only while they stand up out of the way. They
## spring up by themselves, so the reason is the cradle's: what holds them, or
## the step they wait for.
func _crane_beams_error() -> String:
	var jig=game.equipment.get_equipment("foot_jig")
	return "" if jig==null else jig.beams_error(true)

## A pallet, and the foot on it, is wider than the gap between the clamp
## beams: it comes home from the leg rig, and passes between HANDOVER and
## TRAVEL, only while they stand up. The bare sole support fits between them.
func _beams_error() -> String:
	var jig=game.equipment.get_equipment("foot_jig")
	return "" if jig==null or not (carrying() or holds_pallet()) else jig.beams_error(true)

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

## Every handle glows when cued (rig redesign A6, 2026-12-23, replacing the
## 2026-10-28 exceptions): the one the row's command uses, once it can go the
## way the row needs. The cone still points at the ghost of the support at the
## stop the row runs it to.
func manual_control_actions(objective: Dictionary) -> Array:
	var id := _command_control(objective)
	return [] if id.is_empty() else ["kit:"+id]
## The control a row's command uses, and the way it goes (+: up, toward the leg
## rig, turned).
func _command_control(objective: Dictionary) -> String:
	var command := _command(objective)
	if not command in MANUAL_COMMANDS:return ""
	return control_action(command.get_slice(":",0)+("+" if int(COMMAND_DIRECTION[command])>0 else "-")).trim_prefix("kit:")
func _command(objective: Dictionary) -> String:return str(objective.get("command",objective.get("via",{}).get("command","")))
const COMMAND_DIRECTION = {"lift:sole":1,"lift:travel":1,"drive:rig":1,"turn:seat":1,"drive:back_off":-1,"lift:low":-1,"turn:upright":-1,
	"drive:home":-1,"lift:home":-1,"turn:under":1,"lift:pallet":1,"drive:in":1,"lift:handover":-1}
func manual_control_entries(objective: Dictionary) -> Array[Dictionary]:
	var id := _command_control(objective)
	var result: Array[Dictionary] = []
	if id.is_empty() or not kit_error(id,int(COMMAND_DIRECTION[_command(objective)])).is_empty():return result
	var entry: Dictionary = kit.entry_for(id)
	if not entry.is_empty():result.append(entry)
	return result
## The controls stand away from the rig's ghost: the marker points at the cued
## one until the player finds it.
func manual_target(objective: Dictionary) -> Variant:
	return manual_target_after_control(objective,ghost.bounds())

func manual_commands() -> Array:return MANUAL_COMMANDS
func command_label(action: String, _task: String = "") -> String:return str(LABELS.get(action,""))
func manual_subject(_objective: Dictionary) -> String:return NAME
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
## A control changes only its own mechanism's stop.
func action_effect(action: String) -> Dictionary:
	if action.begins_with("kit:") and KIT.has(action.trim_prefix("kit:")):return {MECHANISM[action.trim_prefix("kit:")]:null}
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
## One mechanism each, and the lift a button for each way:
## - Up and Down (press; rig_run_button.gd): the support's height. At dispatch:
##   PARKED in the pit, HANDOVER, then up to TRAVEL. At the seat: down to LOW
##   once backed off the pallet, and back up to it. A press runs it to the next
##   stop; a press of either button stops it, and so do an obstruction and
##   walking off.
## - Drive (hold; pulled toward the leg rig, pushed home): the bogie, dispatch
##   to the leg rig at TRAVEL; at the seat the 0.45 m back-off off the pallet's
##   back and the advance onto it (the back bolts draw and shoot with it).
## - The cradle's ring (haul): its 90 degree turn; arriving turned seats a
##   carried foot, and turning back before the shin returns it.

## The jog a control runs in its direction; a button has one.
func _kit_action(id: String, direction: int) -> String:return KIT[id][0 if direction>0 or KIT[id].size()==1 else 1]
func kit_way(id: String) -> int:return -1 if id=="down" else 1
## A pressed lift is on its way: either button stops it.
func _lifting() -> bool:return kit.own.up.running or kit.own.down.running

func kit_error(id: String, direction: int) -> String:
	if direction==0:
		if MECHANISM[id]=="lift" and _lifting():return ""
		var reasons: Array = []
		for d in ([1,-1] if KIT[id].size()==2 else [kit_way(id)]):
			var reason := kit_error(id,d)
			if reason.is_empty():return ""
			if kit_at_end(id,d):reasons.append(reason)
			else:reasons.push_front(reason)
		return reasons[0]
	var action := _kit_action(id,direction)
	# Its own run never refuses the control that drives it.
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
## The ring's angle: the cradle's own.
func kit_value(id: String) -> float:return clampf(path-(last_phase-1),0.0,1.0)*90.0 if id=="turn" else 0.0
func kit_verb(id: String) -> String:
	match id:
		"up","down":return "Stop" if _lifting() else ("Raise" if id=="up" else "Lower")
		"drive":return "Drive"
	return "Tip"

## A pressed lift: what holds it up now, why it stops when you leave it, and
## the stop itself, which keeps its reason and a red lamp until it runs again.
func kit_blocked(id: String) -> String:return blocked_reason if jog in KIT[id] else ""
func kit_left(_id: String) -> String:return "Stay by the foot rig while it moves."
func kit_halt(id: String, reason: String) -> void:
	set_jog("");blocked_reason = reason;held_up = MECHANISM[id]

## Review: what a control's own sweep passes by design: the post the buttons
## and the lever stand on, and all that the ring turns with it.
func kit_sweep_exclusions(id: String) -> Array[RID]:
	if id!="turn":return [post_body.get_rid()]
	var result: Array[RID] = hardware.duplicate()
	if carrying():Sweep.collect_rids(game.runtime.node(assembly_id),result)
	# Parked, the ring waits in the pit with the support (pit_rids).
	if park>EPS:result.append_array(pit_rids())
	return result

func kit_lamp(id: String) -> int:
	if not blocked_reason.is_empty() and (jog in KIT[id] or held_up==MECHANISM[id]):return -1
	if jog in KIT[id] and not jog_done:return 0
	return 0 if axis_stop(MECHANISM[id])=="between" else 1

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

## The motion a jog makes from here: [field, target, units a second at full
## speed], or [] where that mechanism is at its end of travel.
func _jog_plan(action: String) -> Array:
	var seat: bool = path>=last_phase-EPS
	var lift_rate := _full("lift",1.0,float(RUNS.settle) if withdrawal>=1-EPS else float(spec.durations[0]))
	var park_rate := _full("lift",1.0,RUNS.park);var lower_rate := _full("lift",.5,RUNS.lower)
	var drive_rate := _full("drive",1.0,float(spec.durations[1]));var back_rate := _full("drive",.5,RUNS.back_off)
	match action:
		"lift+":
			if path<=EPS and park>EPS:return ["park",0.0,park_rate]
			if seat:return ["withdrawal",.5,lower_rate] if withdrawal>.5+EPS else []
			if path<1-EPS:return ["path",1.0,lift_rate]
		"lift-":
			if seat:return ["withdrawal",1.0,lower_rate] if withdrawal<1-EPS else []
			if path>EPS and path<=1+EPS:return ["path",0.0,lift_rate]
			if path<=EPS and park<1-EPS and withdrawal<=EPS:return ["park",1.0,park_rate]
		"drive+":
			if seat:return ["withdrawal",0.0,back_rate] if withdrawal>EPS and withdrawal<=.5+EPS else []
			if path>=1-EPS and path<2-EPS:return ["path",2.0,drive_rate]
		"drive-":
			if seat:return ["withdrawal",.5,back_rate] if withdrawal<.5-EPS else []
			if path>1+EPS and path<=2+EPS:return ["path",1.0,drive_rate]
		"turn+":
			if path>=2-EPS and path<last_phase-EPS:return ["path",float(last_phase),_full("turn",1.0,float(spec.durations[2]))]
		"turn-":
			if path>2+EPS:return ["path",2.0,_full("turn",1.0,float(spec.durations[2]))]
	return []

## The speed at which `units` take `seconds`, stop to stop, eased as EASE says.
func _full(id: String, units: float, seconds: float) -> float:return units/(seconds-(float(EASE[id][0])+float(EASE[id][1]))/2)

## A mechanism at the end of its travel says what to do instead (user rule,
## 2026-12-23: a verb and the thing): carry the work on the same way with the
## next mechanism that runs, otherwise go back, otherwise what the way on
## waits for: off the pallet at the seat, up at dispatch.
func _end_reason(action: String) -> String:
	var id := action.left(-1);var way := action.right(1);var back := "-" if way=="+" else "+"
	var others: Array = ["lift","drive","turn"].filter(func(other):return other!=id)
	for next in others.map(func(other):return other+way)+[id+back]+others.map(func(other):return other+back):
		if _runs(next):return _ask(next)
	return jog_error("drive-" if path>=last_phase-EPS else "lift+")
func _runs(jog_action: String) -> bool:return jog_error(jog_action).is_empty() and not _jog_plan(jog_action).is_empty()
## What a jog asks for, in the player's words, from where the foot rig stands.
func _ask(action: String) -> String:
	var seat: bool = path>=last_phase-EPS
	match action:
		"lift+":return "Raise the foot rig."
		"lift-":return "Lower the foot rig."
		"drive+":return "Drive the foot rig onto the pallet." if seat else "Drive the foot rig to the leg rig."
		"drive-":return "Back the foot rig off the pallet." if seat else "Drive the foot rig home."
		"turn+":return "Tip the foot rig onto the leg rig."
	return "Tip the foot rig upright."

## A refusal that sends the player to another control names it only while that
## one can run; otherwise it is what that one waits for itself, so the player
## always hears something to do now (playtest 2026-12-24: a goose chase from the
## lever to the core prop to the ankle pins).
func _first(reason: String, action: String) -> String:
	var own := jog_error(action)
	return reason if own.is_empty() else own
## The control a refusal that names one of the foot rig's own moves sends the player to.
func refusal_controls(reason: String) -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	for action in JOGS:
		if _ask(action)!=reason.replace(" first.",".") or not _runs(action) or kit==null:continue
		var entry: Dictionary = kit.entry_for(control_action(action).trim_prefix("kit:"))
		if not entry.is_empty():result.append(entry)
	return result
## The same for a handle of the leg rig (its foot clamp) or the foot cradle.
func _theirs(reason: String, machine: Node, id: String, direction: int) -> String:
	var own: String = machine.kit_error(id,direction) if machine!=null and machine.get("kit")!=null else ""
	return reason if own.is_empty() else own
func _clamp_in() -> String:return _theirs("Push the foot clamp in first.",_rail(),"clamp",1)
func _clamp_open() -> String:return _theirs("Open the foot clamp first.",_rail(),"clamp",-1)

## Why a jog may not run from here (empty: it may, or it is at its end).
func jog_error(action: String) -> String:
	if game.paused:return "Resume first."
	if action not in JOGS:return "Unknown foot rig command."
	if moving and not jog.is_empty() and jog.left(-1)!=action.left(-1):return "Wait for the foot rig to stop."
	if _pallet_on_hook():return "Detach the crane first."
	var seat: bool = path>=last_phase-EPS
	match action:
		"lift+":
			if path<=EPS and park>EPS:return _rise_error()
			if seat:return _recover_error() if withdrawal>.5+EPS else ""
			if path<=EPS:
				var error := _travel_error()
				if not error.is_empty():return error
			if path<1-EPS:return _beams_error()
		"lift-":
			if seat:return _first("Back the foot rig off the pallet first.","drive-") if withdrawal<.5-EPS else ""
			if path>1+EPS:return _first("Drive the foot rig home first.","drive-")
			if path>EPS:return _beams_error()
			if path<=EPS and withdrawal<=EPS and park<1-EPS and carrying():return _end_reason(action)
		"drive+":
			if seat:
				if withdrawal>.5+EPS:return _first("Raise the foot rig to the pallet first.","lift+")
				return _recover_error() if withdrawal>EPS else ""
			if path<1-EPS:return _first("Raise the foot rig first.","lift+")
			if path<2-EPS:return _travel_error()
			if path>2+EPS:return "Tip the foot upright first."
		"drive-":
			if seat:
				if withdrawal>=.5-EPS:return ""
				if withdrawal<=EPS and _seat_holds_foot():return _withdraw_error()
				if _fork_holds():return ""
				# T06: the pallet is bolted on and the foot clamp let go: home with it.
				return _first("Tip the foot rig upright first.","turn-") if withdrawal<=EPS else _clamp_in()
			if path<1-EPS:return _first("Raise the foot rig first.","lift+")
			if path>2+EPS:return "Tip the foot upright first."
			# Home at travel height its load would hang in the clamp beams' way up.
			if path>1+EPS:return _beams_error()
		"turn+":
			if path<2-EPS:return _first("Drive the foot rig to the leg rig first.","drive+")
			if not seat:return _travel_error()
		"turn-":
			if seat:
				if withdrawal>EPS and withdrawal<1-EPS:return _first("Lower the foot rig first.","lift-")
				if withdrawal<=EPS:
					if _seat_holds_foot():
						if _later_parts():return _first("Back the foot rig off the pallet first.","drive-") if _fork_holds() else "Remove the leg's later parts first."
						if _fork_holds():return _clamp_open()
					elif _fork_holds():return _clamp_open()
					# T06: the fork opened low over the pallet; its lift raises it clear.
					if _fork_low():return _theirs("Raise the foot clamp lift first.",_rail(),"lift",1)
	return ""

## The tailstock fork open but still down at the pallet (`lowered`): the foot
## rig cannot turn out under it.
func _fork_low() -> bool:
	var rail=_rail()
	return rail!=null and rail.tailstock_state()=="lowered"

## Off HANDOVER toward the leg rig: a finished foot with its leg rig home, or
## (T06) the empty support for pallet #1 once the leg has left the station.
## Empty and already on its way, what it waits for is only the way home.
func _travel_error() -> String:
	var why := _travel_wait()
	if why.is_empty() or path<=EPS or carrying():return why
	for way in ["turn-","drive-","lift-"]:
		if _runs(way):return _ask(way)
	return why

func _travel_wait() -> String:
	var rail = _rail()
	if carrying():
		if rail != null and (not rail.can_construct() or rail.active_assembly!=receiving_assembly):return "Bring the matching leg rig home first."
		if path<EPS and not game.model.milestone(assembly_id,"complete"):return "Finish the foot first."
		return ""
	if _fork_holds():
		# Pallet #2 stays on the fork to the end (3.3).
		if _rig_pallet()==2:return "Leave the pallet on the foot clamp."
		if not _fork_engaged():return _clamp_in()
		if rail!=null and rail._leg_at_station():return "Take the leg off the station first."
		return ""
	var jig=game.equipment.get_equipment("foot_jig")
	if jig!=null and jig.foot_on_jig():return _theirs("Open the rear clamps first.",jig,"clamps",-1)
	if _rig_pallet()==1:return "Stow the empty pallet first."
	return "Crane the prepared foot onto the foot rig first."

## T06 at the seat: the fork has brought pallet #1 back in.
func _recover_error() -> String:
	if not _fork_holds() or not _fork_engaged():return _clamp_in()
	return ""

## Out of the pit to HANDOVER under a foot on the jig: upright, prop down, pads on.
func _rise_error() -> String:
	var jig=game.equipment.get_equipment("foot_jig")
	if jig!=null and jig.foot_on_jig() and jig._rear_rails():
		if jig.prop_stop()!="retracted":return _theirs("Retract the core prop first.",jig,"prop",-1)
		# The pads go on with the foot on its side: no upright trip before them.
		if not game.model.milestone("foot","sole_complete"):return "Fit all six sole pads first."
		if jig.roll_stop()!="0":return _theirs("Roll the foot upright first.",jig,"roll",-1)
	return ""

## Backing off the pallet (T05) needs the bolted shin and the
## foot clamp in on the pallet.
func _withdraw_error() -> String:
	if not _shin_bolted():return "Bolt the shin flange first."
	if not _fork_engaged():return _clamp_in()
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
	jog = action;jog_done = false;blocked_reason = "";held_up = "";jog_rate = 1.0;jog_speed = 0.0;jog_auto = false
	moving = not jog.is_empty()
	goal = path
	_sync_zone()
func jog_settled() -> bool:return not jog.is_empty() and jog_done and blocked_reason.is_empty()
## The stage runner holds "lift+"; the player's control is the Up button
## (geometry review: the reach check judges that control before each use).
func control_action(action: String) -> String:
	for id in KIT:
		if KIT[id].has(action):return "kit:"+id
	return action

## A press of a lift button; or automation: a jog action runs to its stop
## (released by build_stages, which waits on jog_settled()).
func request(action: String) -> String:
	var error := action_error(action)
	if action in ["kit:up","kit:down"]:
		if error.is_empty():error = kit.press(action.trim_prefix("kit:"))
		if error.is_empty():blocked_reason = ""
		return error
	if not error.is_empty():blocked_reason = error;_pose();return error
	kit.halt();set_jog("");set_jog(action);jog_auto = true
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
	for id in ["lift","drive","turn"]:
		if axis_stop(id)!="between":departed[id] = axis_stop(id)
	var current: float = float(get(field))
	_speed_up(jog.left(-1),absf(target-current)/float(plan[2]),delta)
	var next: float = move_toward(current,target,float(plan[2])*jog_speed*delta)
	# Within EPS of its stop it lands there (its slow last step): it never rests
	# a hair short and rolls on to the next leg (into the pit) in one run.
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

## The mechanism's share of full speed this tick: it picks up as EASE says and
## slows in time for its stop, `left` seconds off at full speed; a hand asking
## for less gets less at once.
func _speed_up(id: String, left: float, delta: float) -> void:
	var up: float = EASE[id][0];var down: float = EASE[id][1]
	jog_speed = jog_rate if up<=0 else minf(jog_rate,maxf(CREEP,jog_speed+delta/up))
	if down>0:jog_speed = minf(jog_speed,maxf(CREEP,sqrt(2.0*left/down)))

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
	refresh_ghost()

## The current objective's target, green once the rig is there: the rig at the
## stop the row runs it to, with the foot or pallet it brings.
func refresh_ghost() -> void:
	if not is_instance_valid(ghost):return
	var guide = game.get("manual_control_guidance")
	var command: String = _command(guide.objective) if guide is Object and guide.get("machine")==self else ""
	# Route position and withdrawal at the stop.
	var stop: Array = []
	match command:
		"lift:sole","lift:handover":stop = [0.0,0.0]
		"lift:travel","drive:home":stop = [1.0,withdrawal]
		"drive:rig","turn:upright":stop = [2.0,withdrawal]
		"turn:seat","drive:in":stop = [last_phase,0.0]
		"turn:under":stop = [last_phase,withdrawal]
		"drive:back_off","lift:pallet":stop = [last_phase,.5]
		"lift:low":stop = [last_phase,1.0]
		"lift:home":stop = [0.0,withdrawal]
	if stop.is_empty():ghost.clear();return
	var target: Transform3D = support_frame(stop[0],stop[1],0)
	var load_parts: Array = _load_parts(stop[0],target)
	var parts: Array = look.ghost_parts(target,command=="lift:sole")+load_parts
	ghost.show_parts(parts,"%s:%s"%[command,load_parts.map(func(part):return part.node.name)])
	RigTarget.show_ready(ghost.material,cradle.global_transform.is_equal_approx(target))

## What the rig brings along, at the stop: the foot on it, and the pallet unless
## the leg rig's foot clamp holds that.
func _load_parts(route: float, support: Transform3D) -> Array:
	var parts: Array = []
	if carrying():parts.append({"node":game.runtime.node(assembly_id),"pose":pose_at(route)})
	if _rig_pallet()!=0 and not _fork_holds():
		# The pallet is one mesh on its first member (sole_pallets.gd).
		var record: Dictionary = layout.cradle.pallet_records(_pallet_on(support))[0]
		parts.append({"node":layout.cradle.pieces[record.id].visual,"pose":record.pose*Transform3D(Basis.from_scale(record.size),Vector3.ZERO)})
	return parts

func physics(delta: float) -> void:
	if game.paused:return
	if not jog.is_empty():_jog_tick(delta)
	_voice()

## The lift is heard where it moves: the valve opens with a hiss, the pump
## labours up to speed, each mast stage knocks as it comes to the end of its
## stroke, and it lets off pressure and lands with a thud.
func _voice() -> void:
	var lifting: bool = jog.begins_with("lift") and not jog_done and blocked_reason.is_empty()
	var landed: bool = jog_done and (jog.is_empty() or jog.begins_with("lift"))
	if lifting!=_lift_heard:
		_lift_heard = lifting
		_sound("valve","hiss",-9.0 if lifting else -3.0)
		if not lifting and landed:_sound("one","thud",2.0)
		if lifting:voices.pump.play()
		else:voices.pump.stop()
	if lifting:
		var up: bool = jog=="lift+"
		voices.pump.volume_db = lerpf(-20.0,-3.0 if up else -9.0,jog_speed)
		voices.pump.pitch_scale = lerpf(.42,.72 if up else .55,jog_speed)
		if look.out!=_stage_heard:_sound("one","clunk",-2.0)
	_stage_heard = look.out

func _sound(voice: String, sound: String, volume: float) -> void:
	var player: AudioStreamPlayer3D = voices[voice]
	player.stream = RigSounds.stream(sound);player.volume_db = volume;player.play()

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
	var groups = [{"shapes":solids,"margin":.001,"error":"Clear the foot rig route."},{"shapes_at":rig,"margin":.001,"error":"Clear the foot rig route."}]
	var samples: int=Sweep.steps(pose_at(from),pose_at(to),3,.025)+ceili(absf((withdrawal if pullback<0 else pullback)-withdrawal)*(lower_m+.45)/.025)
	if plain:
		# Machine-motion wording for who or what is in the way (EquipmentMotion).
		for group in groups:group.erase("error")
		return str(EquipmentMotion.sweep(self,groups,samples+2,func(weight: float) -> Transform3D:return pose_at(lerpf(from,to,weight)),ignored).get("error",""))
	var hit: Dictionary = Sweep.sweep(get_world_3d().direct_space_state,groups,samples,func(weight: float) -> Transform3D:return pose_at(lerpf(from,to,weight)),PhysicsLayers.ALL,ignored,equipment_id)
	# What is in the way is named, with what to do (user rule: a verb and the thing).
	var collider: Variant = hit.get("collider")
	if not str(hit.get("error","")).is_empty() and collider is Node:
		if collider==game.player:return "Step out from under the foot rig."
		var named: String = PlayerNames.obstacle(game.model,collider)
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
	if subject in foot_parts and assembly_id=="foot" and (path>EPS or mounted()):return {"handled":true,"error":"Tip the foot upright first." if mounted() else "Drive the foot rig back to HANDOVER first."}
	if subject == receiving_assembly and not game.model.assemblies[receiving_assembly].history.is_empty() and game.model.assemblies[receiving_assembly].history.back().slot == "foot":return {"handled":true,"error":"Tip the foot upright first."}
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
	# Hand controls drive every motion: a loaded rig stands where it was, still.
	path = data.path;goal = data.path;moving = false;blocked_reason = "";handoff = "";withdrawal = data.withdrawal;park = float(data.park)
	kit.halt();jog = "";jog_done = false;jog_rate = 1.0;jog_speed = 0.0;held_up = "";departed = {};_pose()
