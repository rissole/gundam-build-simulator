extends CraneParticipant
## The leg rig, operated mechanism by mechanism (design/game/leg-holder-and-gantry-grip.md,
## Revision 3.1). One outboard strongback grips the leg's outer pads; the bare leg
## turns over on a headstock cup at the ball and a tailstock fork on the sole
## pallet while the holder stays parked; fixed towers at each bay stop tilt and
## raise the leg into the hip. Each control moves exactly one mechanism and sits
## beside it: E taps on the tailstock and headstock grips (players see "Foot
## clamp" and "Hip clamp"), a turnover box at the foot end, the transfer stick, a
## lever on each gallery deck ("Walkway lever"), the bogie box on the table, a
## RISE/LOWER box on each tower and the clamps switch on the bogie. Controls refuse
## with one short reason; they never operate another machine. Model ownership
## changes only at a supported mount/unmount.
signal changed
const Sweep = preload("res://scripts/motion_sweep.gd")
const Codec = preload("res://scripts/pose_codec.gd")
const RigPanel = preload("res://scripts/leg_rig_panel.gd")
const Interlocks = preload("res://scripts/leg_rig_interlocks.gd")
const RigTarget = preload("res://scripts/rig_target.gd")
const LegCradle = preload("res://scripts/leg_cradle.gd")
const SolePallets = preload("res://scripts/sole_pallets.gd")
const SAVE_SHAPE = 4
const LEGS = ["left_leg","right_leg"]
## Constant rates (per second).
const TRAVEL_SPEED = 1.38
const TILT_SPEED = 10.8
const RISE_SPEED = .144
const LIFT_SPEED = .375
const ROLL_SPEED = 20.0
const TABLE_SPEED = .8
const RELEASE_SPEED = .6
const CARRIAGE_SPEED = .9
const QUILL_SPEED = .3
const HEAD_SPEED = .25
const GALLERY_SPEED = .35
const LEVER_GATE_HEIGHT = .64
const LEVER_DETENT_DEPTH = -.115
const HOLDS = ["travel+","travel-","rise+","rise-","lift+","lift-","roll+","roll-"]
const DRAGS = ["lever","gallery_l","gallery_r"]
## The tailstock and headstock taps run the one stroke their state allows.
const TAPS = ["clamps","next_leg","tailstock","headstock"]
const FIELDS = ["index_x","travel_z","tilt_deg","rise_m","roll_deg","roll_height_m","release","headstock","tail_carriage","tail_quill","gallery_l","gallery_r"]
const GALLERY_STOPS = ["stow","low","high"]
const MANUAL_COMMANDS = ["headstock:grip","headstock:park","support:under","support:away","support:open","lift:up","lift:down","roll:180","roll:0",
	"gallery_l:stow","gallery_l:low","gallery_l:high","gallery_r:stow","gallery_r:low","gallery_r:high",
	"table:hip","table:build","table:park","travel:bay","travel:home","rise","lower","clamps:release","clamps:grab","next_leg"]
## Exact mechanical stops only.
const EPS = .0005
var layout: Node3D
var active_assembly = "left_leg"
var receiver = "pelvis"
var receiver_slot = "left_leg"
var support = "leg_holder"
var lane = "left"
var index_x: float = 14.1
var travel_z: float = 14.5
var tilt_deg: float = 0.0
var rise_m: float = 0.0
var roll_deg: float = 0.0
var roll_height_m: float = 0.0
## Clamp linkage, 0 gripping to 5 released: pins out, noses in (3), struts folded (5).
var release: float = 0.0
## The holder supports the active leg (carrying it, or gripping it at the dock).
var engaged = true
## 0 parked on its cross-track .. 1 cup closed on the ball.
var headstock: float = 0.0
## Tailstock spindle carriage: 0 at the leg axis, 1 parked high. Quill in metres
## (0 OPEN, 0.25 HOLD, 0.85 ENGAGED). Latched: the fork holds the pallet.
var tail_carriage: float = 1.0
var tail_quill: float = 0.0
var tail_latched := false
## Galleries: 0 STOW, 1 LOW, 2 HIGH.
var gallery_l: float = 1.0
var gallery_r: float = 1.0
## Transient input and motion; never saved.
var jog = ""
var jog_done = false
var drag: Dictionary = {}
var table_goal: float = -1.0
var service_goal: float = -1.0
var head_goal: float = -1.0
var tail_plan: Array = []
var tail_stroke := ""
var gallery_goal: Dictionary = {}
var lever_angle: float = 0.0
var gallery_angles: Dictionary = {"gallery_l":0.0,"gallery_r":0.0}
var moving = false
var blocked_reason = ""
var buttons: Array[Dictionary] = []
var labels: Array[Label3D] = []
var lever_pivot: Node3D
var gallery_levers: Dictionary = {}
var tower_boxes: Dictionary = {}
var bogie_box: Node3D
var clamp_switch: Node3D
var ghost: Node3D
var load_geometry = Sweep.RigidGeometry.new()

func save_version() -> int:return SAVE_SHAPE

func setup(workshop: Node3D, scene_layout: Node3D) -> void:
	game=workshop;layout=scene_layout;spec=layout.layout().workshop.rail;equipment_id="leg_rail"
	index_x=spec.station_x;travel_z=spec.home_z
	build_controls()
	ghost=RigTarget.new(game.runtime);game.add_child(ghost)
	game.model.changed.connect(_model_changed)
	_pose()
	_follow_guidance.call_deferred()

## The manual guidance is built after equipment. A new objective re-aims the
## ghost at once, before any control moves.
func _follow_guidance() -> void:
	var guide=game.get("manual_control_guidance")
	if guide is Object and guide.has_signal("objective_changed"):guide.objective_changed.connect(_refresh);_refresh()

## Physical controls, each beside its mechanism (layout `rail.controls`).
func build_controls() -> void:
	RigPanel.build(self)

func hand() -> int:return -1 if lane=="left" else 1

## Single source for slot offsets, stick angles and destination X. Slot gaps
## are exactly 1:2; the stick intersects the gate at each corresponding offset.
func notches() -> Array:
	var result=[{"name":"LEFT HIP","x":float(spec.lanes.left),"offset":-.42,"place":"right end"},
		{"name":"RIGHT HIP · BUILD","x":float(spec.station_x),"offset":-.14,"place":"middle detent"},
		{"name":"PARK","x":float(spec.lanes.parking),"offset":.42,"place":"far left"}]
	for notch in result:notch.angle=rad_to_deg(atan2(notch.offset,LEVER_GATE_HEIGHT))
	return result

func _detent_label(x: float) -> String:
	var notch=_notch_for(x)
	return notch.place+" ("+notch.name+")"

func _notch_for(x: float) -> Dictionary:
	var best: Dictionary={}
	for notch in notches():
		if best.is_empty() or absf(notch.x-x)<absf(best.x-x):best=notch
	return best

## A tower box's own action names its lane ("rise+_left"); it runs RISE or
## LOWER only for the leg at that tower.
static func _base(action: String) -> String:return action.trim_suffix("_left").trim_suffix("_right") if action.begins_with("rise") else action
func _tower_error(action: String) -> String:
	if action==_base(action):return ""
	return "" if action.ends_with("_"+lane) else "Use the "+lane+" tower."

func _hold(held: bool, _delta: float, action: String) -> void:
	if action!=_base(action):
		var error: String=_tower_error(action) if held else ""
		if not error.is_empty():blocked_reason=error;_refresh();return
		action=_base(action)
	if action in DRAGS:
		if held:_drag_tick(action)
		else:_drag_end()
		return
	set_jog(action if held else "")
	# A refusal answers one press: releasing E clears it, so the next press
	# reports again (the registry toasts a reason only when it changes).
	if not held and not moving and not blocked_reason.is_empty():blocked_reason="";_refresh()

## The one held arrow. Automation drives the same input as Hold E.
func set_jog(action: String) -> void:
	action=_base(action)
	if action==jog:return
	jog=action;jog_done=false;blocked_reason="";motion_obstruction={}
	if not action.is_empty():load_geometry.invalidate()
	_sync_moving();_refresh()

## Reached a stop or detent with nothing waiting. Release E to continue.
func jog_settled() -> bool:return not jog.is_empty() and jog_done and blocked_reason.is_empty()

func _sync_moving() -> void:
	moving=not jog.is_empty() or not drag.is_empty() or table_goal>=0 or service_goal>=0 or head_goal>=0 or not tail_plan.is_empty() or not gallery_goal.is_empty()

## How far along its gate the player's aim has carried the grabbed knob: the
## point on the knob's travel line nearest the aim ray, measured from where the
## grab started. Any stand that sees the gate across or at a slant works (the
## stick across the gate, a gallery lever fore and aft); null when the aim runs
## along the gate or points away from it.
func _drag_travel() -> Variant:
	var camera=game.get("camera")
	if not is_instance_valid(camera):return null
	var origin: Vector3=camera.global_position;var ray: Vector3=-camera.global_transform.basis.z
	var axis: Vector3=drag.axis;var w: Vector3=drag.start-origin
	var b: float=axis.dot(ray);var denominator: float=1.0-b*b
	if denominator<.02:return null
	var along: float=(b*ray.dot(w)-axis.dot(w))/denominator
	var depth: float=(ray.dot(w)-b*axis.dot(w))/denominator
	return along if depth>0 else null

## A drag grabs the stick or a gallery lever where it stands; the knob then
## follows the aim along its gate to a notch, released on E up.
func _drag_tick(action: String) -> void:
	if drag.is_empty():
		var error=action_error(action)
		if not error.is_empty():blocked_reason=error;_refresh();return
		blocked_reason=""
		var pivot: Node3D=lever_pivot if action=="lever" else gallery_levers[action]
		var angle: float=deg_to_rad(lever_angle if action=="lever" else float(gallery_angles[action]))
		var radius: float=1.02 if action=="lever" else .82
		var frame: Basis=pivot.get_parent().global_transform.basis.orthonormalized()
		drag={"kind":action,"start":_grab_point(action),"axis":frame.x if action=="lever" else frame.z,"height":radius*cos(angle),"offset":radius*sin(angle)}
		var start=_drag_travel()
		drag.zero=start if start!=null else 0.0
		_sync_moving()
	var travel=_drag_travel()
	if travel==null:return
	var angle: float=rad_to_deg(atan2(float(drag.offset)+float(travel)-float(drag.zero),float(drag.height)))
	if action=="lever":
		var stops=notches()
		lever_angle=clampf(angle,stops.front().angle,stops.back().angle)
	else:gallery_angles[action]=clampf(angle,-30,30)
	_refresh()

## The tailstock tap's stroke: IN unless the fork is in; then OPEN where the
## pallet may leave it, otherwise AWAY.
func tap_stroke() -> String:
	var engaged_now: bool=tail_latched and absf(tail_quill-float(spec.tailstock.quill.engaged))<=EPS
	return _pull_stroke() if engaged_now else "in"

## Pulling the tailstock: OPEN where it may leave the pallet, otherwise AWAY.
func _pull_stroke() -> String:return "open" if _tail_error("open").is_empty() else "away"

## The headstock tap's stroke: grip, or park once it grips.
func head_tap() -> String:return "park" if headstock>=.5 else "grip"

func _grab_point(action: String) -> Vector3:
	match action:
		"lever":return lever_pivot.global_transform*Vector3(0,1.02,0)
	return gallery_levers[action].global_transform*Vector3(0,.82,0)

func _drag_end() -> void:
	var kind: String=drag.get("kind","")
	drag={}
	_sync_moving()
	# Releasing a stick leaves it in the nearest notch and starts its mechanism;
	# a refused notch springs back and says why (the registry toasts it once,
	# and the next grab clears it). A grab that was refused clears its reason.
	var error: String=""
	if kind=="lever":
		var best: Dictionary={}
		for notch in notches():
			if best.is_empty() or absf(notch.angle-lever_angle)<absf(best.angle-lever_angle):best=notch
		error=throw_lever(best.x)
	elif kind in ["gallery_l","gallery_r"]:
		var stop: int=clampi(roundi(gallery_angles[kind]/30.0)+1,0,2)
		error=throw_gallery(kind,stop)
	if not moving:blocked_reason=error
	_refresh()

## Selects a notch; the table drives there and stops. A locked lever refuses.
func throw_lever(x: float) -> String:
	var error=action_error("lever") if drag.is_empty() else ""
	if not error.is_empty():lever_angle=_notch_for(index_x).angle;_refresh();return error
	var notch=_notch_for(x);lever_angle=notch.angle
	table_goal=-1.0 if absf(notch.x-index_x)<=EPS else notch.x
	_sync_moving();_refresh()
	return ""

## Moves one gallery to STOW (0), LOW (1) or HIGH (2).
func throw_gallery(side: String, stop: int) -> String:
	var error: String=action_error(side)
	if error.is_empty():error=_gallery_error(side,stop)
	if not error.is_empty():gallery_angles[side]=(float(get(side))-1)*30;_refresh();return error
	gallery_angles[side]=(stop-1)*30.0
	if absf(float(get(side))-stop)>EPS:gallery_goal={"side":side,"goal":float(stop)}
	_sync_moving();_refresh()
	return ""

## The gallery on the active strongback's side (the leg's outer side).
func _strongback_gallery() -> String:return "gallery_l" if lane=="left" else "gallery_r"

func _gallery_error(side: String, stop: int) -> String:
	# The leaf cuts line up with the struts only with the bogie home on the table.
	if side==_strongback_gallery() and stop!=0 and not on_table():return "Drive the leg cart back onto the table first."
	if stop==2 and (absf(roll_deg-180)>EPS or roll_height_m<_lift_max()-EPS):return "Roll the leg to 180 and raise it before HIGH."
	return ""

## Tailstock strokes: in, away, open. Each runs to its end. The tap runs
## tap_stroke(); stages and tests may name the stroke.
func stroke_tailstock(kind: String) -> String:
	var error: String=_ready_error("tailstock")
	if error.is_empty():error=_tail_error(kind)
	if not error.is_empty():return error
	var q: Dictionary=spec.tailstock.quill
	match kind:
		"in":tail_plan=[["tail_carriage",0.0],["tail_quill",float(q.engaged)]]
		"away":tail_plan=[["tail_quill",float(q.hold)]]
		"open":tail_latched=false;tail_plan=[["tail_quill",float(q.open)],["tail_carriage",1.0]]
	tail_stroke=kind;blocked_reason="";load_geometry.invalidate()
	_sync_moving();_pose();changed.emit()
	return ""

func _tail_error(kind: String) -> String:
	var q: Dictionary=spec.tailstock.quill
	var engaged_now: bool=tail_latched and absf(tail_quill-float(q.engaged))<=EPS
	var hold_now: bool=tail_latched and absf(tail_quill-float(q.hold))<=EPS
	match kind:
		"in":
			if engaged_now:return "Pull back the foot clamp instead."
			if _leg_at_station():
				if roll_deg!=0 or roll_height_m!=0:return "Lower the turnover first."
				if not hold_now and not _pallet_seated():return "Seat the foot on the foot rig first."
				return ""
			# A carried leg away from the station keeps its pallet at HOLD:
			# only the build station takes the clamp back in.
			if hold_now and _loaded() and not at_station():return "Return the leg to the build station first."
			return "" if hold_now else "Dock the foot first."
		"away":
			if not engaged_now:return "Push the foot clamp in first."
			# It holds the pallet under the leg from S03 until the leg is
			# built (D01); `hold` on an unbuilt leg is not a valid state.
			if _leg_at_station() and not game.model.milestone(active_assembly,"structural_ready"):return "Finish the leg first."
			if _carrier_bolted():return "Back the foot rig off first."
			if _leg_at_station() and release!=0:return "GRAB the leg first."
			return ""
		"open":
			if not engaged_now:return "Push the foot clamp in first."
			if not _carrier_bolted():return "Drive the foot rig onto the pallet first."
			if _leg_at_station() and not _foot_only():return "Take the leg off the station first."
			return ""
	return "Unknown foot clamp stroke."

## Headstock: grip closes the cup on the ball; park opens it and backs off.
func stroke_headstock(kind: String) -> String:
	var error: String=_ready_error("headstock")
	if error.is_empty():error=_head_error(kind)
	if not error.is_empty():return error
	head_goal=1.0 if kind=="grip" else 0.0
	blocked_reason="";_sync_moving();_refresh()
	return ""

func _head_error(kind: String) -> String:
	if kind=="grip":
		if headstock>=1-EPS:return "Open the hip clamp instead."
		# The empty hand at the station waits for a leg with its beam.
		if not _leg_at_station():return "Fit the upper-leg beam first." if at_station() and not _mounted() else "Bring a leg to the build station first."
		if roll_deg!=0 or roll_height_m!=0:return "Lower the turnover first."
		if not _spar_fitted():return "Fit the upper-leg beam first."
		return ""
	if headstock<=EPS:return "Close the hip clamp first."
	if _leg_at_station() and release!=0:return "GRAB the leg first."
	return ""

func controls() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	var other := "right" if active_assembly=="left_leg" else "left"
	for button in buttons:
		var entry: Dictionary=button.duplicate();entry.point=entry.node.global_position
		var action: String=_base(entry.action)
		entry.label={"travel+":"Leg cart: to the bay","travel-":"Leg cart: to the table","rise+":"Tower: rise","rise-":"Tower: lower","next_leg":"Next leg: "+other,
			"lift+":"Turnover: raise","lift-":"Turnover: lower","roll+":"Turnover: roll to 180","roll-":"Turnover: roll to 0","lever":"Table lever",
			"clamps":"Leg clamps: "+("grab" if release>=2.5 else "release"),"tailstock":"Foot clamp","headstock":"Hip clamp",
			"gallery_l":"Walkway lever","gallery_r":"Walkway lever"}.get(action,action)
		# The two clamp grips: their name, and the one stroke a tap runs.
		if action=="tailstock":entry.verb={"in":"Push in","away":"Pull back","open":"Open"}[tap_stroke()]
		elif action=="headstock":entry.verb="Open" if head_tap()=="park" else "Close"
		result.append(entry)
	return result

## The control that does a manual row. Every one glows while cued (decision
## A6, 2026-12-23, replacing the 2026-10-28 rule that left the stick, walkway
## levers and box keys dark: the player could not find the leg cart's TO BAY,
## playtest 2026-12-23); the base class cues it only while it can move.
func manual_control_actions(objective: Dictionary) -> Array:
	var command: String=objective.get("command","")
	if command.begins_with("support:"):return ["tailstock"]
	if command.begins_with("headstock:"):return ["headstock"]
	if command.begins_with("table:"):return ["lever"]
	if command.begins_with("gallery_"):return [command.get_slice(":",0)]
	return {"clamps:release":["clamps"],"clamps:grab":["clamps"],"travel:bay":["travel+"],"travel:home":["travel-"],
		"rise":["rise+_"+lane],"lower":["rise-_"+lane],"lift:up":["lift+"],"lift:down":["lift-"],"roll:180":["roll+"],"roll:0":["roll-"],
		"next_leg":["next_leg"]}.get(command,[])

## The stage runner holds "rise+"; the control the player uses is the tower's
## own key (geometry review: the reach check judges that control).
func control_action(action: String) -> String:
	return action+"_"+lane if action in ["rise+","rise-"] else action

func manual_commands() -> Array:return MANUAL_COMMANDS
func command_label(action: String, _task: String = "") -> String:
	if action.begins_with("gallery_"):return "set it to "+action.get_slice(":",1).to_upper()
	return {"headstock:grip":"close it","headstock:park":"open it","support:under":"push it in","support:away":"pull it back","support:open":"open it",
		"lift:up":"hold RAISE","lift:down":"hold LOWER","roll:180":"hold ROLL to 180","roll:0":"hold ROLL to 0",
		"table:hip":"move it to the "+_detent_label(_lane_x()),"travel:bay":"hold TO BAY","rise":"hold RISE","clamps:release":"tap RELEASE",
		"lower":"hold LOWER","travel:home":"hold TO TABLE","table:build":"move it to the "+_detent_label(float(spec.station_x)),"clamps:grab":"tap GRAB","next_leg":"tap NEXT LEG","table:park":"push it to the "+_detent_label(_parking_x())}.get(action,"")
func manual_subject(objective: Dictionary) -> String:
	var command: String=objective.get("command","")
	if command.begins_with("support:"):return "Foot clamp"
	if command.begins_with("headstock:"):return "Hip clamp"
	if command.begins_with("gallery_"):return "Walkway lever"
	if command.begins_with("lift:") or command.begins_with("roll:"):return "Turnover box"
	if command in ["rise","lower"]:return "Tower box"
	return {"table:hip":"Table lever","table:build":"Table lever","table:park":"Table lever","clamps:release":"Leg clamps switch","clamps:grab":"Leg clamps switch"}.get(command,"Leg cart box")
func manual_hint(objective: Dictionary) -> String:
	return {"rise":"until it seats in the hip","clamps:release":"after hip retention and both lock pins",
		"clamps:grab":"to extend the empty holder"}.get(str(objective.get("command","")),"")
## Arrival evidence from coordinates and model ownership only.
func manual_state() -> Dictionary:
	var load: Dictionary=game.model.assemblies.get(active_assembly,{})
	var mounted: bool=load.get("parent","")==receiver and load.get("parent_slot","")==receiver_slot
	return {"active_assembly":active_assembly,"engaged":engaged,"clamps":"closed" if release<=EPS else ("released" if release>=5-EPS else "moving"),
		"tailstock":tailstock_state(),"headstock":"gripping" if headstock>=1-EPS else ("parked" if headstock<=EPS else "moving"),
		"gallery_l":_gallery_name(gallery_l),"gallery_r":_gallery_name(gallery_r),"lifted":roll_height_m>=_lift_max()-EPS,"roll":int(round(roll_deg)) if is_equal_approx(roll_deg,round(roll_deg)) else -1,
		"at_hip":absf(index_x-_lane_x())<=EPS,"at_bay":absf(travel_z-float(spec.bay_z))<=EPS,
		"seated":mounted and _at_dock(),"lying":tilt_deg<=EPS and rise_m<=EPS,"on_table":on_table(),"at_station":at_station(),"home":at_home(),"parked":parked()}
func _parking_x() -> float:return float(spec.lanes.parking)
func manual_effect(objective: Dictionary) -> Dictionary:
	var command: String=objective.get("command","")
	if command.begins_with("gallery_"):return {command.get_slice(":",0):command.get_slice(":",1)}
	return {"headstock:grip":{"headstock":"gripping"},"headstock:park":{"headstock":"parked"},"support:under":{"tailstock":"engaged"},"support:away":{"tailstock":"hold"},"support:open":{"tailstock":"open"},
		"lift:up":{"lifted":true},"lift:down":{"lifted":false,"roll":0},"roll:180":{"roll":180},"roll:0":{"roll":0},
		"table:hip":{"at_hip":true},"travel:bay":{"at_bay":true},"rise":{"seated":true},"clamps:release":{"clamps":"released"},
		"lower":{"lying":true},"travel:home":{"on_table":true},"table:build":{"at_station":true},"clamps:grab":{"clamps":"closed"},
		"next_leg":{"active_assembly":"right_leg"},"table:park":{"parked":true}}.get(command,{})

func _gallery_name(value: float) -> String:
	var stop: int=roundi(value)
	return GALLERY_STOPS[stop] if absf(value-stop)<=EPS else "moving"

## The tailstock's rest state: open, engaged or hold (moving between).
func tailstock_state() -> String:
	var q: Dictionary=spec.tailstock.quill
	if not tail_latched:return "open" if tail_quill<=EPS and tail_carriage>=1-EPS else "moving"
	if absf(tail_quill-float(q.engaged))<=EPS and tail_carriage<=EPS:return "engaged"
	if absf(tail_quill-float(q.hold))<=EPS and tail_carriage<=EPS:return "hold"
	return "moving"

## Slot state gates: the manual_state() keys a control may change, as null
## (motion ends at a stop chosen by the hold, so the result is not predicted).
const POSITION_KEYS = ["at_hip","at_bay","seated","lying","on_table","at_station","home","parked","lifted","roll"]
func action_effect(action: String) -> Dictionary:
	action=_base(action)
	var keys: Array = []
	match action:
		"lever":keys = ["at_hip","at_station","parked","home","on_table"]
		"clamps":keys = ["engaged","clamps","home"]
		"tailstock":keys = ["tailstock"]
		"headstock":keys = ["headstock"]
		"gallery_l","gallery_r":keys = [action]
		"next_leg":keys = manual_state().keys()
		_:if action in HOLDS:keys = POSITION_KEYS
	var effect: Dictionary = {}
	for key in keys:effect[key] = null
	return effect

## Peer queries. Each accepts a capture()-shaped snapshot, defaulting to live state.
func on_table(state: Dictionary = {}) -> bool:
	if state.is_empty():return absf(travel_z-float(spec.home_z))<=EPS and tilt_deg<=EPS and rise_m<=EPS
	return absf(float(state.travel_z)-float(spec.home_z))<=EPS and float(state.tilt_deg)<=EPS and float(state.rise_m)<=EPS
func at_station(state: Dictionary = {}) -> bool:
	return on_table(state) and absf((index_x if state.is_empty() else float(state.index_x))-float(spec.station_x))<=EPS
func parked(state: Dictionary = {}) -> bool:
	return on_table(state) and absf((index_x if state.is_empty() else float(state.index_x))-_parking_x())<=EPS
## Home: stopped at the build station, lying and unrolled, clamps at rest
## (closed with a leg; closed or released when empty).
func at_home() -> bool:
	if moving or not at_station() or roll_deg!=0 or roll_height_m!=0:return false
	return release==0 or (release==5 and not _loaded())
func can_construct() -> bool:
	return engaged and not moving and at_station() and roll_deg==0 and roll_height_m==0 and release==0
func supports_seated(assembly: String) -> bool:
	return active_assembly==assembly and engaged and release==0 and not moving and _at_dock()
## Braces work on the lying leg at build height, gripped by the clamps or the heads.
func supports_construction(assembly: String) -> bool:
	return active_assembly==assembly and engaged and not moving and at_station() and roll_deg==0 and roll_height_m==0 and (release==0 or release==5 and _heads_gripping())
## A leg still on the rig and tilted up stands inside the lower front's swing.
func gantry_occupant(front: String) -> String:
	return "leg on the leg rig" if front=="lower" and _carrying() and tilt_deg>EPS else ""

func _lane_x() -> float:return float(spec.lanes[lane])
func _at_dock(any_rise: bool = false, state: Dictionary = {}) -> bool:
	var s: Dictionary=_state() if state.is_empty() else state
	var docked=absf(float(s.index_x)-float(spec.lanes[s.lane]))<=EPS and absf(float(s.travel_z)-float(spec.bay_z))<=EPS and absf(float(s.tilt_deg)-90)<=EPS
	return docked and (any_rise or absf(float(s.rise_m)-float(spec.dock_rise))<=EPS)
func _lift_max() -> float:return float(spec.roll_axis_y)-float(spec.lying_y)
func _carrying() -> bool:return engaged and game.model.assemblies[active_assembly].parent.is_empty()
## A carried leg with any structure on it (the empty holder has none).
func _loaded() -> bool:
	return _carrying() and game.model.assemblies[active_assembly].slots.values().any(func(uid):return not str(uid).is_empty())
func _leg_at_station() -> bool:return _loaded() and at_station()
func _foot_only() -> bool:
	var slots: Dictionary=game.model.assemblies[active_assembly].slots
	return slots.keys().all(func(sid):return sid=="foot" or str(slots[sid]).is_empty())
func _spar_fitted() -> bool:
	var slots: Dictionary=game.model.assemblies[active_assembly].slots
	return not slots.has("spar") or not str(slots.spar).is_empty()
func _heads_gripping() -> bool:return _hip_gripping() and _foot_gripping()
func _hip_gripping() -> bool:return headstock>=1-EPS
func _foot_gripping() -> bool:
	return tail_latched and absf(tail_quill-float(spec.tailstock.quill.engaged))<=EPS and tail_carriage<=EPS
## Gripping/parked refusals name only the clamp still in the wrong state.
func gripping_refusal() -> String:
	if not _hip_gripping() and not _foot_gripping():return "Close the hip and foot clamps first."
	return "Close the hip clamp first." if not _hip_gripping() else "Push the foot clamp in first."
func parked_refusal() -> String:
	var hip_open: bool=headstock<=EPS
	var foot_back: bool=_foot_parked()
	if not hip_open and not foot_back:return "Open the hip clamp and pull back the foot clamp first."
	return "Open the hip clamp first." if not hip_open else "Pull back the foot clamp first."
func _heads_parked() -> bool:return headstock<=EPS and _foot_parked()
func _foot_parked() -> bool:
	if not tail_latched:return tail_carriage>=1-EPS
	if tail_carriage>EPS:return false
	if absf(tail_quill-float(spec.tailstock.quill.hold))<=EPS:return true
	return not _leg_at_station() and absf(tail_quill-float(spec.tailstock.quill.engaged))<=EPS
func _carrier() -> Node:return game.equipment.get_equipment("foot_carrier")
## The foot rig's sole support bolted to the pallet's back at the seat.
func _carrier_bolted() -> bool:
	var carrier=_carrier()
	return carrier!=null and carrier.has_method("bolted_at_seat") and carrier.bolted_at_seat()
## The pallet sits in the seat pose on the foot rig (the tailstock may come in).
func _pallet_seated() -> bool:return _carrier_bolted()
func _carrier_clear() -> bool:
	var carrier=_carrier()
	return carrier==null or not carrier.has_method("clear_of_leg") or carrier.clear_of_leg()
func _mounted() -> bool:
	var load: Dictionary=game.model.assemblies[active_assembly]
	return load.parent==receiver and load.parent_slot==receiver_slot

func retention_state(model: AssemblyModel = null, controls_state: Dictionary = {}, assembly: String = "") -> String:
	var m: AssemblyModel=game.model if model==null else model
	var selected=active_assembly if assembly.is_empty() else assembly
	var milestone: String=selected+"_secured"
	var required: Array=m.definitions.assemblies[m.assemblies[receiver].definition].milestones[milestone]
	var controls=game.equipment.get_equipment("captive_controls")
	if m.milestone(receiver,milestone) and controls!=null and controls.group_ready(selected+"_neutral",controls_state):return "complete"
	if required.any(func(sid):return sid!=selected and not m.assemblies[receiver].slots[sid].is_empty()):return "partial"
	return "none"

## The conditions one control needs right now (leg_rig_interlocks.gd).
func _needs(action: String) -> Array:
	return Interlocks.needs(self,action)

## The refusals every control shares: pause, the wrong tower, a moving rig or a
## busy peer.
func _ready_error(action: String) -> String:
	if game.paused:return "Resume the workshop first."
	var tower: String=_tower_error(action)
	if not tower.is_empty():return tower
	action=_base(action)
	if action not in HOLDS and action not in DRAGS and action not in TAPS:return "Unknown leg rig control."
	if action==jog or drag.get("kind","")==action:return ""
	var retarget: bool=(action=="clamps" and service_goal>=0) or (action=="lever" and table_goal>=0)
	if moving and not retarget:return "Wait for the leg rig to stop."
	return game.equipment.busy_reason("rail",equipment_id)

func action_error(action: String) -> String:
	var ready: String=_ready_error(action)
	if not ready.is_empty() or _base(action)==jog or drag.get("kind","")==_base(action):return ready
	action=_base(action)
	match action:
		"lift+","lift-","roll+","roll-":
			if not _loaded():return "Turn over a leg only."
			var reason: String=game.equipment.busy_reason("source_roll",equipment_id)
			if not reason.is_empty():return reason
		"rise-":
			if engaged and _mounted() and retention_state()!="none":return "Remove hip retention first."
		"rise+":
			if engaged and _mounted():return "The leg is seated; use LOWER instead."
		"clamps":return _clamp_error()
		"tailstock":return _tail_error(tap_stroke())
		"headstock":return _head_error(head_tap())
		"next_leg":
			if not at_station() or roll_deg!=0 or roll_height_m!=0:return "Bring the rig to the build station first."
			if _loaded():return "Finish or park this leg first."
			if not _heads_parked():return parked_refusal()
			if release!=5:return "RELEASE the empty clamps first."
			return ""
	for need in _needs(action):
		if not need.ok:return need.refusal
	return ""

func _clamp_error() -> String:
	if service_goal>=0:return ""
	if _mounted():
		if not _at_dock():return "Raise the holder fully to the hip first."
		if engaged and release==0:return "" if retention_state()=="complete" else "Fit the hip retention and lock pins first."
		return ""
	if not at_station():return "Release only at the build station or the docked leg."
	if _loaded():
		if roll_deg!=0 or roll_height_m!=0:return "Lower the turnover first."
		if not _heads_gripping():return gripping_refusal()
	return ""

func request(action: String) -> String:
	if action.begins_with("tailstock:"):return stroke_tailstock(action.get_slice(":",1))
	if action.begins_with("headstock:"):return stroke_headstock(action.get_slice(":",1))
	var error=action_error(action)
	if not error.is_empty():return error
	if action=="tailstock":return stroke_tailstock(tap_stroke())
	if action=="headstock":return stroke_headstock(head_tap())
	if action in HOLDS:return "Hold E on this control to operate it."
	if action in DRAGS:return "Look at it and hold E to move it."
	load_geometry.invalidate();blocked_reason="";motion_obstruction={}
	match action:
		"clamps":
			if service_goal>=0:service_goal=0.0 if service_goal>0 else 5.0
			elif release>=2.5:service_goal=0.0
			else:service_goal=5.0
		"next_leg":
			# Both transfers first: a refused switch leaves the hand and the model as they were.
			var next: String="right_leg" if active_assembly=="left_leg" else "left_leg"
			var queue: String="leg_queue_"+active_assembly.trim_suffix("_leg")
			var parks: bool=game.model.assemblies[active_assembly].parent.is_empty()
			var loads: bool=game.model.assemblies[next].parent.is_empty()
			if parks:
				error=game.model.transfer_supported_assembly(active_assembly,support,queue)
				if not error.is_empty():return error
			if loads:
				error=game.model.transfer_supported_assembly(next,"leg_queue_"+next.trim_suffix("_leg"),support)
				if not error.is_empty():
					if parks:game.model.transfer_supported_assembly(active_assembly,queue,support)
					return error
			active_assembly=next;receiver_slot=next;lane=next.trim_suffix("_leg");engaged=loads
			# Nothing moves, so the registry would keep the other hand as this rig's rest.
			game.equipment.record_rest(self)
	_sync_moving();_pose();changed.emit()
	return ""

## Height of the trunnion in the bay tower's carriage for a tilt and rise.
func trunnion_y(tilt: float, rise: float) -> float:
	return float(spec.tilt.low)+(float(spec.tilt.stand)-float(spec.tilt.low))*sin(deg_to_rad(tilt))+rise

## Independent joints. The holder frame keeps the trunnion on the bay tower's
## carriage (lying on the bogie at tilt 0). The leg frame equals it except at
## the build station with the clamps released, where the heads hold the bare
## leg and lift and roll it.
func snapshot_pose(state: Dictionary) -> Dictionary:
	var h: Dictionary=spec.holder
	var tilt: float=state.tilt_deg;var theta=deg_to_rad(90-tilt)
	var basis=Basis(Vector3.RIGHT,theta)
	var trunnion=Vector3(state.index_x,trunnion_y(tilt,state.rise_m),state.travel_z)
	var holder=Transform3D(basis,trunnion-basis*Vector3(0,float(h.trunnion.y),float(h.trunnion.z)))
	var frame: Transform3D=holder
	if state.engaged and (state.roll_height_m>0 or state.roll_deg!=0):
		frame=Transform3D(basis*Basis(Vector3.UP,deg_to_rad(state.roll_deg)),holder.origin+Vector3(0,state.roll_height_m,0))
	var axis: float=float(spec.lying_y)+state.roll_height_m
	var tail_axis: float=lerpf(axis,float(spec.tailstock.parked_axis),state.tail_carriage)
	var towers: Dictionary={}
	if absf(float(state.travel_z)-float(spec.bay_z))<=EPS:towers[state.lane]={"y":trunnion.y,"tilt":tilt}
	# Whichever pallet the fork or the foot rig has (3.3: #1, then #2 under
	# the right foot); none while the foot rig is bare.
	var pallet: Variant=null
	if state.get("latched",false):pallet=layout.cradle.slide_frame(tail_axis,state.tail_quill,state.roll_deg)
	else:
		var carrier=_carrier()
		if carrier!=null and carrier.has_method("pallet_frame") and (not carrier.has_method("holds_pallet") or carrier.holds_pallet()):pallet=carrier.pallet_frame()
	return {"frame":frame,"holder":holder,"hand":-1 if state.lane=="left" else 1,"release":state.release,"bogie_x":state.index_x,"bogie_z":state.travel_z,
		"table_x":state.index_x if absf(float(state.travel_z)-float(spec.home_z))<=EPS else _table_x(state),"galleries":[state.gallery_l,state.gallery_r],
		"tail":{"axis":tail_axis,"quill":state.tail_quill,"roll":state.roll_deg},"head":{"travel":state.headstock,"axis":axis,"roll":state.roll_deg},
		"towers":towers,"pallet":pallet}

## The table stays at its notch while the bogie is out along a lane.
func _table_x(state: Dictionary) -> float:return float(state.index_x)

func physics(delta: float) -> void:
	if game.paused:return
	motion_obstruction={}
	if not jog.is_empty():_jog_tick(delta)
	elif table_goal>=0:
		if _axis_tick("index_x",table_goal,TABLE_SPEED,delta,"lever"):table_goal=-1.0;_sync_moving();_refresh()
	elif service_goal>=0:_service_tick(delta)
	elif not tail_plan.is_empty():_tail_tick(delta)
	elif head_goal>=0:
		if _axis_tick("headstock",head_goal,HEAD_SPEED,delta,""):head_goal=-1.0;_sync_moving();_refresh()
	elif not gallery_goal.is_empty():
		if _axis_tick(gallery_goal.side,gallery_goal.goal,GALLERY_SPEED,delta,""):gallery_goal={};_sync_moving();_refresh()

func _tail_tick(delta: float) -> void:
	var step: Array=tail_plan.front()
	var speed: float=CARRIAGE_SPEED/(float(spec.tailstock.parked_axis)-float(spec.lying_y)) if step[0]=="tail_carriage" else QUILL_SPEED
	if _axis_tick(step[0],step[1],speed,delta,""):
		tail_plan.pop_front()
		if tail_plan.is_empty():
			if tail_stroke=="in":tail_latched=true
			tail_stroke="";_sync_moving();_pose();changed.emit()
		_refresh()

## Moves one joint toward a goal with the shared guarded sweep. Prerequisites are
## rechecked every tick; obstacles wait and resume. Returns true on arrival.
func _axis_tick(field: String, goal: float, speed: float, delta: float, action: String) -> bool:
	var refusal: String=""
	if not action.is_empty():
		for need in _needs(action):
			if not need.ok:refusal=need.refusal;break
	if not refusal.is_empty():blocked_reason=refusal;_refresh();return false
	var before=_state();var current: float=before[field]
	if absf(current-goal)<=EPS:
		set(field,goal);blocked_reason="";_pose();return true
	var next=before.duplicate(true);next[field]=move_toward(current,goal,speed*delta)
	if absf(next[field]-goal)<=EPS:next[field]=goal
	var ahead=before.duplicate(true)
	ahead[field]=EquipmentRegistry.Motion.ahead(current,goal,next[field]-current,_travel_scale(field))
	blocked_reason=motion_error(before,ahead)
	if not blocked_reason.is_empty():_refresh();return false
	set(field,next[field]);_pose();changed.emit()
	return next[field]==goal

## The joint and goal a held control drives now. RISE stands the leg up on the
## tower, then lifts it; LOWER reverses. ROLL runs between its stops at 0 and 180.
func _jog_plan(action: String) -> Array:
	var up=action.ends_with("+")
	match action.left(-1):
		"travel":return ["travel_z",float(spec.bay_z) if up else float(spec.home_z),TRAVEL_SPEED]
		"lift":return ["roll_height_m",_lift_max() if up else 0.0,LIFT_SPEED]
		"roll":return ["roll_deg",180.0 if up else 0.0,ROLL_SPEED]
		"rise":
			if up:
				if tilt_deg<90-EPS:return ["tilt_deg",90.0,TILT_SPEED]
				# The empty strongback also rises to regrip its docked leg.
				if (_carrying() or _mounted()) and rise_m<float(spec.dock_rise)-EPS:return ["rise_m",float(spec.dock_rise),RISE_SPEED]
			else:
				if rise_m>EPS:return ["rise_m",0.0,RISE_SPEED]
				if tilt_deg>EPS:return ["tilt_deg",0.0,TILT_SPEED]
	return []

func _jog_tick(delta: float) -> void:
	if jog_done:return
	blocked_reason=action_error(jog)
	if not blocked_reason.is_empty():_refresh();return
	if jog=="rise-" and engaged and _mounted():
		var unseat=_unseat()
		if not unseat.is_empty():blocked_reason=unseat;_refresh();return
	var plan=_jog_plan(jog)
	if plan.is_empty():jog_done=true;_refresh();return
	if _axis_tick(plan[0],plan[1],plan[2],delta,jog):
		if plan[0]=="rise_m" and plan[1]==float(spec.dock_rise) and _carrying():
			_seat();jog_done=true
		elif plan[0] in ["roll_deg","travel_z","roll_height_m"]:jog_done=true
		_refresh()

## Arrival at the top of RISE installs the supported leg exactly once.
func _seat() -> void:
	var result: Dictionary=game.model.install_supported(receiver,receiver_slot,active_assembly,support)
	if result.ok:game.runtime.mount(receiver,receiver_slot,active_assembly);game.refresh_assembly_collision(receiver)
	else:blocked_reason=result.error
	changed.emit()

## LOWER from the top: the supported undo, only with no hip retention fitted.
func _unseat() -> String:
	var previous: Transform3D=game.runtime.node(active_assembly).global_transform
	var result: Dictionary=game.model.undo_supported(receiver,support)
	if not result.ok:return result.error
	game.runtime.node(active_assembly).reparent(game);game.runtime.node(active_assembly).global_transform=previous
	game.refresh_assembly_collision(receiver);game.refresh_assembly_collision(active_assembly)
	return ""

## The clamp linkage: pins, noses and struts. Contact rules change at each
## integer, so each boundary is reached first.
func _service_tick(delta: float) -> void:
	var before=_state();var next=before.duplicate(true)
	var phase_goal = minf(service_goal,floorf(release+.00001)+1) if service_goal>release else maxf(service_goal,ceilf(release-.00001)-1)
	next.release=move_toward(release,phase_goal,RELEASE_SPEED*delta)
	if is_equal_approx(next.release,phase_goal):next.release=phase_goal
	var ahead=before.duplicate(true)
	ahead.release=EquipmentRegistry.Motion.ahead(release,phase_goal,next.release-release,_travel_scale("release"))
	blocked_reason=motion_error(before,ahead,true)
	if not blocked_reason.is_empty():_refresh();return
	release=next.release;_pose()
	if is_equal_approx(release,service_goal):
		release=service_goal;service_goal=-1.0
		# Released at the dock, the hip carries the leg; the strongback stays.
		if release==5 and _mounted():engaged=false
		elif release==0 and not engaged and _mounted() and _at_dock():engaged=true
		_sync_moving();_pose()
	_refresh();changed.emit()

## Conservative surface metres per joint unit, including the long leg's rotation.
func _travel_scale(field: String) -> float:
	match field:
		"tilt_deg":return deg_to_rad(1.0)*11.0
		"roll_deg":return deg_to_rad(1.0)*10.0
		"release":return 1.0
		"headstock":return 4.0
		"tail_carriage":return float(spec.tailstock.parked_axis)-float(spec.lying_y)
		"gallery_l","gallery_r":return 1.7
	return 1.0

## Holder members each joint moves (by id prefix); a sweep checks only those.
func _moving_prefixes(fields: Array) -> Array:
	var result: Array=[]
	var strongback=["CradleBeam_"+("L" if lane=="left" else "R"),"CradleTrunnion_"+("L" if lane=="left" else "R"),"CradleStrut_"+("L" if lane=="left" else "R"),"CradleHead_"+("L" if lane=="left" else "R"),"CradleNose_"+("L" if lane=="left" else "R")]
	for field in fields:
		match field:
			"index_x":result.append_array(["TransferTable","Gallery","CradleBogie","CradleWheel","CradleSeat","CradleWall","CradleBeam","CradleTrunnion","CradleStrut","CradleHead","CradleNose"])
			"travel_z":result.append_array(["CradleBogie","CradleWheel","CradleSeat","CradleWall","CradleBeam","CradleTrunnion","CradleStrut","CradleHead","CradleNose"])
			"tilt_deg","rise_m":result.append_array(strongback+["BayTowerCarriage_"+lane,"BayTowerSlew_"+lane])
			"release":result.append_array(strongback.slice(2))
			"roll_deg","roll_height_m":result.append_array(["TailstockCarriage","TailstockFace","TailstockArm","Pallet","HeadstockColumn","HeadstockArm","HeadstockCup"])
			# The faceplate and arm sleeves ride the carriage; the slides carry the pallet.
			"tail_carriage":result.append_array(["TailstockCarriage","TailstockFace","TailstockArm"]+(["Pallet"] if tail_latched else []))
			"tail_quill":result.append_array(["TailstockArm_"]+(["Pallet"] if tail_latched else []))
			"headstock":result.append_array(["HeadstockCarriage","HeadstockColumn","HeadstockArm","HeadstockCup"])
			"gallery_l":result.append("GalleryL")
			"gallery_r":result.append("GalleryR")
	return result

func motion_error(from: Dictionary, to: Dictionary, contact: bool = false) -> String:
	var a=snapshot_pose(from);var b=snapshot_pose(to)
	var changed_fields=FIELDS.filter(func(field):return not is_equal_approx(float(from[field]),float(to[field])))
	var prefixes: Array=_moving_prefixes(changed_fields)
	var moves=func(id: String) -> bool:return prefixes.any(func(prefix):return id.begins_with(prefix))
	# The table slides in its floor recess and the gallery towers and stairs
	# stand on it: they are not swept against the floor they run in.
	var swept=func(id: String) -> bool:return moves.call(id) and not LegCradle.grounded(id)
	var body: Node3D=game.runtime.node(active_assembly)
	var turning: bool=changed_fields.any(func(field):return field in ["roll_deg","roll_height_m"])
	# Turnover sweeps the bare leg against the parked holder and galleries;
	# every other motion excludes the holder's own members.
	var excluded: Array[RID]=[]
	if turning:
		for id in layout.cradle.pieces:
			var piece: Dictionary=layout.cradle.pieces[id]
			if piece.solid and moves.call(str(id)):excluded.append(piece.body.get_rid())
	else:
		excluded=layout.cradle.hardware.duplicate()
		# A gallery leaf meets the active strongback's struts and heads: they
		# stay obstacles to it.
		if changed_fields.any(func(field):return field in ["gallery_l","gallery_r"]):
			var strongback: String="Cradle%s_"+("L" if lane=="left" else "R")
			for id in layout.cradle.pieces:
				var piece: Dictionary=layout.cradle.pieces[id]
				if piece.solid and ["Beam","Strut","Head","Nose","Trunnion"].any(func(part):return str(id).begins_with(strongback%part)):excluded.erase(piece.body.get_rid())
	var shapes: Array[Dictionary]=[]
	var carried: bool=game.model.assemblies[active_assembly].parent.is_empty() and from.engaged
	var leg_moves: bool=carried and changed_fields.any(func(field):return field in ["index_x","travel_z","tilt_deg","rise_m","roll_deg","roll_height_m"])
	if carried:
		# The carried leg is the holder's load: its own solids never block the holder.
		load_geometry.read(body)
		excluded.append_array(load_geometry.rids)
		if leg_moves:shapes = load_geometry.shapes
	# Receiver support and a mated load are excluded only during their intentional
	# contact withdrawal. Empty travel continues to collide with the mounted leg.
	if contact and from.release<3 and to.release<=3:Sweep.collect_rids(body,excluded)
	var carrier=_carrier()
	if carrier!=null:excluded.append_array(carrier.hardware)
	# The rig's own control boxes, levers and grips ride its table, bogie and
	# headstock (or stand clear on the towers): never obstacles to the rig.
	Sweep.collect_rids(self,excluded)
	var samples=maxi(Sweep.steps(a.frame,b.frame,10,.025),Sweep.steps(a.holder,b.holder,4,.025))
	samples=maxi(samples,ceili(absf(to.release-from.release)*2/.025))
	for field in ["tail_carriage","tail_quill","headstock","gallery_l","gallery_r","index_x"]:
		samples=maxi(samples,ceili(absf(float(to[field])-float(from[field]))*_travel_scale(field)/.025))
	var state_at=func(t: float) -> Dictionary:
		var state=from.duplicate(true)
		for field in FIELDS:state[field]=lerpf(from[field],to[field],t)
		return snapshot_pose(state)
	var rig=func(_frame: Transform3D,t: float) -> Array:
		return layout.cradle.query_geometry(state_at.call(t),swept)
	# Index and lying travel translate every moving member rigidly: endpoints
	# plus a continuous cast suffice. Tilt, rise, turnover, clamps and the
	# heads use sampled geometry.
	var neutral: bool=from.roll_deg==0 and to.roll_deg==0 and from.roll_height_m==0 and to.roll_height_m==0
	var linear: bool=neutral and not changed_fields.is_empty() and changed_fields.all(func(field):return field=="index_x" or (field=="travel_z" and from.tilt_deg==0 and to.tilt_deg==0))
	var load_linear: bool=linear or (changed_fields==["rise_m"] and from.engaged and to.engaged and from.release==0 and to.release==0)
	var groups=[{"shapes_at":rig,"linear":linear}]
	if not shapes.is_empty():groups.append({"shapes":shapes,"margin":.001,"linear":load_linear})
	return EquipmentRegistry.Motion.sweep(self,groups,maxi(1,samples),func(t):return state_at.call(t).frame,_with_moving_passengers(excluded,moves,changed_fields)).get("error","")

## `excluded` plus the passengers this motion carries. A rider and their hand
## load ride only when the motion moves the deck, leaf, stair or table under
## them (index moves them all, a gallery lever its own gallery); loose parts
## ride only a moving gallery or table. In a roll, fold, lift or stroke they
## are in the way, and the motion waits for them.
func _with_moving_passengers(excluded: Array[RID], moves: Callable, fields: Array) -> Array[RID]:
	var result: Array[RID]=excluded.duplicate()
	var floor=EquipmentRegistry.rider_floor(game)
	if floor!=null and carries(floor) and moves.call(str(floor.get_meta("layout_piece",""))):
		Sweep.collect_rids(game.player,result)
		var held=carried_body()
		if held!=null:Sweep.collect_rids(held,result)
	if fields.any(func(field):return field in ["index_x","gallery_l","gallery_r"]) and game.get("equipment")!=null:
		for body in game.equipment.loose_passengers(self):Sweep.collect_rids(body,result)
	return result

func _pose() -> void:
	var at=snapshot_pose(_state())
	var body: Node3D=game.runtime.node(active_assembly)
	if game.model.assemblies[active_assembly].location=="support:"+support:body.global_transform=at.frame
	layout.cradle.apply_geometry(layout.cradle.geometry(at))
	for id in game.runtime.descendants(active_assembly):
		var node: CollisionObject3D=game.runtime.node(id)
		if node is AnimatableBody3D:PhysicsServer3D.body_set_mode(node.get_rid(),PhysicsServer3D.BODY_MODE_STATIC)
		node.force_update_transform();PhysicsServer3D.body_set_state(node.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM,node.global_transform)
	var braces=game.equipment.get_equipment("joint_restraints")
	if braces!=null:braces.sync_pose()
	_refresh()

## The foot rig moved: the pallet it carries follows.
func sync_pallet() -> void:
	if tail_latched:return
	layout.cradle.apply_geometry(layout.cradle.geometry(snapshot_pose(_state())))

## The player standing on a deck, leaf, stair or the table rides the rig.
func carries(body: CollisionObject3D) -> bool:
	return is_ancestor_of(body) or (is_instance_valid(layout) and layout.cradle.walk_surface(body))

## Loose parts resting on a gallery deck or leaf ride it (and the table's index).
func cargo_decks() -> Array[Dictionary]:
	var result: Array[Dictionary]=[]
	if not is_instance_valid(layout) or layout.get("cradle")==null:return result
	for id in layout.cradle.pieces:
		var name: String=str(id)
		if not name.begins_with("Gallery") or not (name.ends_with("_Deck") or name.contains("_Leaf_")):continue
		var piece: Dictionary=layout.cradle.pieces[id]
		if not piece.get("solid",false):continue
		var size: Vector3=piece.shape.shape.size
		result.append({"body":piece.body,"bounds":AABB(Vector3(-size.x/2,size.y/2-.01,-size.z/2),Vector3(size.x,.06,size.z))})
	return result

## The ghost shows only the current manual objective's target, fixed until that
## objective is done, whatever control is pressed. The cone points at the cued
## control until the player aims at it or holds it, then at the ghost: the
## leg's ghost at the bay is 13 m from the leg cart's control, and a cone
## there sent the player down the lane looking for it (playtest 2026-12-23).
func manual_target(objective: Dictionary) -> Variant:
	return manual_target_after_control(objective,preload("res://scripts/manual_cue_marker.gd").bounds_of(ghost))

## The current objective's target: the leg at its target pose, or a holder
## member (gallery deck, tailstock fork, headstock cup) at its next stop. Green
## once it is there.
func objective_target() -> Variant:
	var guide=game.get("manual_control_guidance")
	if guide==null or guide.get("machine")!=self:return null
	var command: String=str(guide.objective.get("command",""))
	var state=_state()
	var member: String=""
	match command:
		"headstock:grip","headstock:park":state.headstock=1.0 if command.ends_with("grip") else 0.0;member="HeadstockCup"
		"support:under","support:away","support:open":
			var q: Dictionary=spec.tailstock.quill
			state.tail_quill={"support:under":float(q.engaged),"support:away":float(q.hold),"support:open":float(q.open)}[command]
			state.tail_carriage=1.0 if command=="support:open" else 0.0;member="TailstockArm_-1"
		"gallery_l:stow","gallery_l:low","gallery_l:high","gallery_r:stow","gallery_r:low","gallery_r:high":
			var side: String=command.get_slice(":",0)
			state[side]=float(GALLERY_STOPS.find(command.get_slice(":",1)));member=("GalleryL" if side=="gallery_l" else "GalleryR")+"_Deck"
	# The empty holder's moves show its strongback beam at the next stop.
	var empty: Dictionary={"lower":{"tilt_deg":0.0,"rise_m":0.0},"travel:home":{"travel_z":float(spec.home_z),"tilt_deg":0.0,"rise_m":0.0},
		"travel:bay":{"travel_z":float(spec.bay_z)},"table:build":{"index_x":float(spec.station_x)},"table:hip":{"index_x":_lane_x()},"table:park":{"index_x":_parking_x()}}
	if member.is_empty() and not _carrying() and empty.has(command):
		state.merge(empty[command],true);member="CradleBeam_"+("L" if lane=="left" else "R")
	if not member.is_empty():
		var records: Array=layout.cradle.geometry(snapshot_pose(state))
		for record in records:
			if record.id==member:return {"member":member,"pose":Transform3D(record.pose.basis*Basis.from_scale(record.size),record.pose.origin)}
		return null
	if not _carrying():return null
	var coords={"index_x":_lane_x(),"travel_z":float(spec.home_z),"tilt_deg":0.0,"rise_m":0.0}
	match command:
		"table:hip":pass
		"travel:bay":coords.travel_z=float(spec.bay_z)
		"table:build":coords.index_x=float(spec.station_x)
		"table:park":coords.index_x=_parking_x()
		"lift:up":coords={"roll_height_m":_lift_max(),"roll_deg":roll_deg}
		"lift:down":coords={"roll_height_m":0.0,"roll_deg":0.0}
		"roll:180":coords={"roll_deg":180.0,"roll_height_m":_lift_max()}
		"roll:0":coords={"roll_deg":0.0,"roll_height_m":_lift_max()}
		"rise":return game.runtime.mount_pose(receiver,receiver_slot,active_assembly)
		_:return null
	state.merge(coords,true)
	if not command.begins_with("lift") and not command.begins_with("roll"):state.roll_deg=0.0;state.roll_height_m=0.0
	return snapshot_pose(state).frame

func _refresh() -> void:
	if parked() and not moving:game.zones.release("limb_station",equipment_id)
	else:game.zones.claim("limb_station",equipment_id)
	RigPanel.sync(self)
	if is_instance_valid(ghost):
		var target=objective_target()
		if target is Transform3D:
			ghost.show_target(active_assembly,target)
			RigTarget.show_ready(ghost.material,game.runtime.node(active_assembly).global_transform.is_equal_approx(target))
		elif target is Dictionary:
			var visual: MeshInstance3D=layout.cradle.pieces[target.member].visual
			ghost.show_node(visual,target.member,target.pose)
			RigTarget.show_ready(ghost.material,visual.global_transform.origin.distance_to(target.pose.origin)<.01)
		else:ghost.clear()

func _model_changed() -> void:
	load_geometry.invalidate();_refresh()

## Explicit articulation of the carried leg (braces) invalidates cached copies.
func articulation_changed() -> void:
	load_geometry.invalidate()
	if is_instance_valid(ghost):ghost.invalidate()

func status_text() -> String:
	if not blocked_reason.is_empty():return blocked_reason
	return ""

func busy_reason(subject: String) -> String:
	if subject in ["mobile_platform","foot_transfer",active_assembly,"rail","crane"] and moving:return "Wait for the leg rig to stop."
	return ""

## The crane delivers or reacquires a leg member only over the engaged rig at
## home, in construction roll, building that member's leg.
func receiving_error(uid: String = "", _destination: String = "") -> String:
	if not on_table() or moving or not engaged:return "Bring the leg rig home first."
	if not can_construct():return "Return the leg rig to the build station, unrolled."
	var leg := _crane_owner(uid)
	if active_assembly!=leg:return "Use NEXT LEG to choose the "+leg.replace("_"," ")+" first."
	return ""

## The leg a crane load is built into, from the crane task carrying it.
func _crane_owner(uid: String) -> String:
	for task in _crane().tasks.values():
		if task.load_uid==uid:return task.owner
	return ""

## A crane attached to an installed member holds the engaged rig home.
func validate_crane(_crane_state: Dictionary, _model: AssemblyModel, state: Dictionary = {}) -> Array[String]:
	if not on_table(state) or not (engaged if state.is_empty() else state.engaged):return ["Attached crane task requires the engaged rail home."]
	return []

func access_error(owner: String) -> String:
	if owner in [active_assembly,receiver] and moving:return "Wait for the leg rig to lock."
	if owner==active_assembly and game.model.assemblies[owner].parent.is_empty() and not at_station():return "Return the leg to the build station first."
	return ""

func undo(owner: String) -> Dictionary:
	if owner==receiver and not game.model.assemblies[owner].history.is_empty():
		var sid: String=game.model.assemblies[owner].history.back().slot
		for build in LEGS:
			if sid in game.runtime.definition(receiver).milestones[build+"_secured"] and not supports_seated(build):return {"handled":true,"error":"GRAB the leg before removing its retention."}
	return {"handled":false,"error":""}

## Internal joint state for poses and sweeps.
func _state() -> Dictionary:
	return {"index_x":index_x,"travel_z":travel_z,"tilt_deg":tilt_deg,"rise_m":rise_m,"roll_deg":roll_deg,"roll_height_m":roll_height_m,"release":release,"engaged":engaged,"lane":lane,
		"headstock":headstock,"tail_carriage":tail_carriage,"tail_quill":tail_quill,"latched":tail_latched,"gallery_l":gallery_l,"gallery_r":gallery_r}

## A snapshot's joint state, as _state() returns it.
func _state_from(data: Dictionary) -> Dictionary:
	var q: Dictionary=spec.tailstock.quill
	var state={"index_x":float(data.index_x),"travel_z":float(data.travel_z),"tilt_deg":float(data.tilt_deg),"rise_m":float(data.rise_m),"roll_deg":float(data.roll_deg),
		"roll_height_m":float(data.roll_height_m),"release":float(data.clamps)*5.0,"engaged":data.engaged,"lane":str(data.assembly).trim_suffix("_leg"),
		"headstock":1.0 if data.headstock=="gripping" else 0.0,"tail_carriage":1.0 if data.tailstock=="open" else 0.0,
		"tail_quill":{"open":float(q.open),"engaged":float(q.engaged),"hold":float(q.hold)}.get(str(data.tailstock),0.0),"latched":data.tailstock!="open",
		"gallery_l":float(GALLERY_STOPS.find(str(data.gallery_l))),"gallery_r":float(GALLERY_STOPS.find(str(data.gallery_r)))}
	return state

## At-rest coordinates only: no held control, drag, goal or refusal text. The
## pallets' places follow from `tailstock`, the foot rig and the model (not
## saved; sole_pallets.gd).
func capture() -> Dictionary:
	return {"version":SAVE_SHAPE,"assembly":active_assembly,"receiver":receiver,"slot":receiver_slot,"index_x":index_x,"travel_z":travel_z,"tilt_deg":tilt_deg,"rise_m":rise_m,
		"roll_deg":roll_deg,"roll_height_m":roll_height_m,"clamps":release/5.0,"engaged":engaged,"headstock":"gripping" if headstock>=.5 else "parked",
		"tailstock":tailstock_state() if tailstock_state()!="moving" else ("open" if not tail_latched else "engaged"),"gallery_l":GALLERY_STOPS[clampi(roundi(gallery_l),0,2)],"gallery_r":GALLERY_STOPS[clampi(roundi(gallery_r),0,2)]}

func validate(data: Variant, candidate: AssemblyModel = null, world: Dictionary = {}) -> Array[String]:
	if not Codec.same_keys(data,capture().keys()) or data.version!=SAVE_SHAPE:return ["Invalid leg rig snapshot."]
	var model: AssemblyModel=game.model if candidate==null else candidate
	if data.assembly not in LEGS or data.receiver!=receiver or data.slot!=data.assembly:return ["Unknown leg rig destination or load."]
	if not data.engaged is bool:return ["Invalid leg rig support state."]
	for field in ["index_x","travel_z","tilt_deg","rise_m","roll_deg","roll_height_m","clamps"]:
		if not Codec.number(data[field],360):return ["Invalid leg rig coordinates."]
	if data.headstock not in ["parked","gripping"] or data.tailstock not in ["open","engaged","hold"] or data.gallery_l not in GALLERY_STOPS or data.gallery_r not in GALLERY_STOPS:return ["Invalid leg rig mechanism state."]
	var state=_state_from(data)
	var lanes: Array=spec.lanes.values()
	if data.index_x<float(lanes.min())-EPS or data.index_x>float(lanes.max())+EPS or data.travel_z<float(spec.home_z)-EPS or data.travel_z>float(spec.bay_z)+EPS or data.tilt_deg<0 or data.tilt_deg>90 or data.rise_m<0 or data.rise_m>float(spec.dock_rise)+EPS:return ["Leg rig joint exceeds its range."]
	if data.roll_deg<0 or data.roll_deg>180 or data.roll_height_m<0 or data.roll_height_m>_lift_max()+EPS or data.clamps<0 or data.clamps>1:return ["Holder construction joint out of range."]
	var table: bool=on_table(data)
	var at_build: bool=at_station(data)
	if (data.roll_deg!=0 or data.roll_height_m!=0) and not at_build:return ["Turnover is only supported at the build station."]
	if data.roll_deg!=0 and absf(data.roll_height_m-_lift_max())>EPS:return ["Raise the turnover before rolling."]
	if (data.gallery_l=="high" or data.gallery_r=="high") and (data.roll_deg!=180 or absf(data.roll_height_m-_lift_max())>EPS):return ["A gallery is HIGH only at roll 180, raised."]
	if not table and data.get("gallery_l" if str(data.assembly)=="left_leg" else "gallery_r")!="stow":return ["The strongback-side gallery is stowed while the bogie is off the table."]
	var load: Dictionary=model.assemblies[data.assembly]
	var occupant: String=model.support_occupant(support)
	if not occupant.is_empty() and occupant!=data.assembly:return ["The leg rig carries a different selected leg."]
	for owner in LEGS:
		var queued: Dictionary=model.assemblies[owner]
		if queued.location.begins_with("support:leg_queue_") and queued.slots.values().any(func(value):return not value.is_empty()):return ["A leg with physical construction cannot wait in the empty-build queue."]
	if not table:
		if absf(data.index_x-float(spec.lanes[state.lane]))>EPS:return ["The bogie leaves the table only from its leg's hip notch."]
		if data.tilt_deg>EPS and absf(data.travel_z-float(spec.bay_z))>EPS:return ["The leg rig tilts only at the bay stop."]
		if data.rise_m>EPS and absf(data.tilt_deg-90)>EPS:return ["The leg rig rises only upright below the hip."]
	var loaded: bool=load.parent.is_empty() and data.engaged and load.slots.values().any(func(value):return not str(value).is_empty())
	var gripping: bool=data.headstock=="gripping" and data.tailstock=="engaged"
	if data.headstock=="gripping" and not (loaded and at_build):return ["The headstock grips only a leg at the build station."]
	if load.parent.is_empty():
		if load.location!="support:"+support or not data.engaged:return ["Uninstalled leg has no engaged leg rig."]
		if loaded:
			if state.release>0 and not (at_build and gripping):return ["Leg clamps release on a carried leg only with the heads gripping at the build station."]
			if data.roll_height_m>0 and not gripping:return ["The turnover holds the leg only on the heads."]
			if not table and not model.milestone(data.assembly,"structural_ready"):return ["Incomplete leg cannot leave the table."]
			if not at_build and data.tailstock=="engaged":return ["The tailstock holds the leg only at the build station."]
		elif state.release<5 and not at_build:return ["An empty holder leaves the build station only fully released."]
	elif load.parent!=receiver or load.parent_slot!=data.slot:return ["Holder load is mounted elsewhere."]
	elif data.engaged and not _at_dock(state.release>0,state):return ["Mounted leg contact is only available at its dock."]
	if not data.engaged and data.rise_m>EPS and (load.parent.is_empty() or not _at_dock(true,state)):return ["An empty holder rises only at the docked leg."]
	if not data.engaged and not table and state.release!=5:return ["An empty holder leaves the table only fully released."]
	if not load.parent.is_empty() and (not data.engaged or state.release>0) and retention_state(model,world.get("equipment",{}).get("captive_controls",{}),data.assembly)!="complete":return ["Leg clamp release requires full hip retention and lock pins."]
	# `hold` only after that leg's D01: the pallet waits on the fork once the leg is built.
	if data.tailstock=="hold" and loaded and at_build and not model.milestone(data.assembly,"structural_ready"):return ["The tailstock holds the pallet off a leg only once it is built."]
	# Where the two sole pallets are follows from the model and `tailstock` (3.3).
	var pallets: Array[String]=SolePallets.errors(model,data.tailstock)
	if not pallets.is_empty():return pallets
	if world.has("fixtures") and load.parent.is_empty() and not Codec.to_pose(world.fixtures[data.assembly]).is_equal_approx(snapshot_pose(state).frame):return ["Leg pose disagrees with its leg rig."]
	return []

## Restores coordinates and supported pose; input and motion reset.
func apply(data: Dictionary) -> void:
	load_geometry.invalidate()
	motion_obstruction = {}
	active_assembly=data.assembly;receiver=data.receiver;receiver_slot=data.slot;lane=active_assembly.trim_suffix("_leg")
	for field in ["index_x","travel_z","tilt_deg","rise_m","roll_deg","roll_height_m","engaged"]:set(field,data[field])
	release=float(data.clamps)*5.0
	var state=_state_from(data)
	headstock=state.headstock;tail_carriage=state.tail_carriage;tail_quill=state.tail_quill;tail_latched=state.latched
	gallery_l=state.gallery_l;gallery_r=state.gallery_r
	jog="";jog_done=false;drag={};table_goal=-1.0;service_goal=-1.0;head_goal=-1.0;tail_plan=[];tail_stroke="";gallery_goal={}
	blocked_reason="";_sync_moving();_pose()
