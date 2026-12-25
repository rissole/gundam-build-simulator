extends CraneParticipant
## The leg rig, operated mechanism by mechanism (design/game/leg-holder-and-gantry-grip.md,
## Revision 3.1). One outboard strongback grips the leg's outer pads; the bare leg
## turns over on a headstock cup at the ball and a tailstock fork on the sole
## pallet while the holder stays parked; fixed towers at each bay stop tilt and
## raise the leg into the hip. Each control moves exactly one mechanism and sits
## beside it, as kit handles (leg_rig_panel.gd; rig redesign leg.md): a grab
## handle on the foot clamp's fork arm, a hand chain for the foot clamp lift, jog
## levers for each strongback's clamps, selectors for the table and each walkway, a
## drive bar on the leg cart's step, which the player rides, and one dock button per
## tower. The turnover and the hip clamp are parked with no control.
## Controls refuse with one short reason; they never operate another machine. Model ownership
## changes only at a supported mount/unmount.
signal changed
const PlayerNames=preload("res://scripts/player_names.gd")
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
const TRAVEL_SPEED = 2.0
const TILT_SPEED = 10.8
const RISE_SPEED = .144
const LIFT_SPEED = .375
const ROLL_SPEED = 20.0
const TABLE_SPEED = .8
## Clamp linkage steps a second: 2 s end to end, pins .4, noses .8, struts .8.
const RELEASE_SPEED = 2.5
const CARRIAGE_SPEED = 1.3
const QUILL_SPEED = .3
## The leg is far heavier than the empty foot clamp: metres of lift chain for
## one metre of leg, against one for the clamp.
const LEG_GEAR = CARRIAGE_SPEED/LIFT_SPEED
const HEAD_SPEED = .25
const GALLERY_SPEED = .35
const LEVER_GATE_HEIGHT = .64
const LEVER_DETENT_DEPTH = -.115
const HOLDS = ["travel+","travel-","rise+","rise-","lift+","lift-","roll+","roll-","carriage+","carriage-"]
const DRAGS = ["lever","gallery_l","gallery_r"]
## The leg cart slows over its last metres to a stop, never below this share of
## its speed.
const TRAVEL_SLOW = 1.5
const TRAVEL_CREEP = .3
## A leg on its way up stops this far short of the hip; a second hold seats it.
const SEAT_GAP = .1
## The tailstock and headstock taps run the one stroke their state allows.
const TAPS = ["clamps","next_leg","tailstock","headstock"]
const FIELDS = ["index_x","travel_z","tilt_deg","rise_m","roll_deg","roll_height_m","release","headstock","tail_carriage","tail_quill","gallery_l","gallery_r"]
const GALLERY_STOPS = ["stow","low","high"]
const MANUAL_COMMANDS = ["headstock:grip","headstock:park","support:under","support:away","support:open","lift:up","lift:down","roll:180","roll:0",
	"gallery_l:stow","gallery_l:low","gallery_l:high","gallery_r:stow","gallery_r:low","gallery_r:high",
	"table:hip","table:build","table:park","travel:bay","travel:home","rise","lower","clamps:release","clamps:grab","next_leg",
	"carriage:lower","carriage:raise","clamps:grab_right"]
## The kit handles (leg_rig_panel.gd) and the rail actions each one runs: a jog
## lever's or chain's [positive, negative], the cart's [W, S], a dock button's
## [up, down]; a selector, a grab handle or a clamp handle its own.
const KIT = {"lift":["carriage+","carriage-"],"roll":["roll+","roll-"],"cart":["travel+","travel-"],"tower_left":["rise+","rise-"],"tower_right":["rise+","rise-"]}
## A rider is swept this far above the step they stand on.
const RIDER_LIFT = .02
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
## Both walkways rest at STOW (rig redesign B7): the dock's stow row is
## already met; LOW slides the leaf out for work over the leg.
var gallery_l: float = 0.0
var gallery_r: float = 0.0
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
var gallery_angles: Dictionary = {"gallery_l":-30.0,"gallery_r":-30.0}
var moving = false
var blocked_reason = ""
var buttons: Array[Dictionary] = []
var labels: Array[Label3D] = []
## The hand controls (rig_controls.gd), built by leg_rig_panel.gd.
var kit: RigControls
## The foot clamp's grab handle chases this quill position (m); -1 none.
var quill_goal: float = -1.0
var jog_rate: float = 1.0
## Transient, never saved: the way the tower last ran (1 up, -1 down, 0 not
## since loading), and whether the seated leg is being taken off its hip.
var tower_run: int = 0
var taking_off := false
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

## The one held arrow. Automation drives the same input as Hold E.
func set_jog(action: String) -> void:
	action=_base(action)
	if action==jog:return
	jog=action;jog_done=false;blocked_reason="";motion_obstruction={};jog_rate=1.0
	if not action.is_empty():load_geometry.invalidate();quill_goal=-1.0
	_sync_moving();_refresh()

## Reached a stop or detent with nothing waiting. Release E to continue.
func jog_settled() -> bool:return not jog.is_empty() and jog_done and blocked_reason.is_empty()

func _sync_moving() -> void:
	moving=not jog.is_empty() or not drag.is_empty() or table_goal>=0 or service_goal>=0 or head_goal>=0 or not tail_plan.is_empty() or not gallery_goal.is_empty() or quill_goal>=0

## The tailstock tap's stroke: IN unless the fork is in; then OPEN where the
## pallet may leave it, otherwise AWAY.
func tap_stroke() -> String:
	var engaged_now: bool=tail_latched and absf(tail_quill-float(spec.tailstock.quill.engaged))<=EPS
	return _pull_stroke() if engaged_now else "in"

## Pulling the tailstock: OPEN where it may leave the pallet, otherwise AWAY.
func _pull_stroke() -> String:return "open" if _tail_error("open").is_empty() else "away"

## The headstock tap's stroke: grip, or park once it grips.
func head_tap() -> String:return "park" if headstock>=.5 else "grip"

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

## A leg raised or rolled goes back down one control at a time: the next one that
## can go. Empty once it lies lowered, front up.
func lower_next() -> String:
	if maxf(gallery_l,gallery_r)>=1+EPS:return "Lower the walkways from HIGH first."
	if roll_deg!=0:return "Roll the leg front up first."
	return "Lower the leg with the foot clamp lift first." if roll_height_m!=0 else ""

func _gallery_error(side: String, stop: int) -> String:
	# The leaf cuts line up with the struts only with the bogie home on the table.
	if side==_strongback_gallery() and stop!=0 and not on_table():return _station_first()
	return _rear_up_next() if stop==2 else ""

## What still stands between the leg at the build station and rear up, raised: the
## next control that can go. Empty once it is there.
func _rear_up_next() -> String:
	if roll_height_m<_lift_max()-EPS:return _raise_first()
	return _first("Roll the leg rear up first.","roll",1) if absf(roll_deg-180)>EPS else ""

## A slot fitted only with the leg rear up asks for the roll: the same way there.
func gate_refusal(reason: String) -> String:
	if reason!="Roll the leg rear up first.":return reason
	return "Wait for the leg rig to stop." if moving else _rear_up_next()

## What a walkway waits for before the leg can be raised for it: a leg at the build
## station with its beam on, held at both ends, then whatever the lift waits for.
func _raise_first() -> String:
	if not at_station():return _station_first()
	if _mounted():return _first("Close the right leg clamps first.","clamps_right",1) if lane=="left" else "Bring a leg to the build station first."
	if not _spar_fitted():return _beam_first()
	if _hip_gripping() and not _foot_gripping():return _first("Push the foot clamp in first.","clamp",1)
	return gripping_refusal() if not _heads_gripping() else _first("Raise the leg and roll it rear up first.","lift",1)

## The next part on the way to the upper-leg beam, which the hip clamp grips.
func _beam_first() -> String:
	return game.model.fit_first(game.model.slot_definition(active_assembly,game.model.next_connection(active_assembly,"spar")))

func _station_first() -> String:
	return _first("Move the table to the build station first.","table",2) if on_table() else _first("Drive the leg cart back onto the table first.","cart",-1)

## Tailstock strokes: in, away, open. Each runs to its end. The tap runs
## tap_stroke(); stages and tests may name the stroke. OPEN stops with the
## fork open and its carriage down (`lowered`), as the player's pull does; the
## foot clamp lift raises it (carriage+).
func stroke_tailstock(kind: String) -> String:
	var error: String=_ready_error("tailstock")
	if error.is_empty():error=_tail_error(kind)
	if not error.is_empty():return error
	var q: Dictionary=spec.tailstock.quill
	match kind:
		"in":tail_plan=[["tail_carriage",0.0],["tail_quill",float(q.engaged)]]
		"away":tail_plan=[["tail_quill",float(q.hold)]]
		"open":tail_latched=false;tail_plan=[["tail_quill",float(q.open)]]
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
				if not lower_next().is_empty():return lower_next()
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
			if _leg_at_station() and not game.model.milestone(active_assembly,"structural_ready"):return game.model.finish_first(active_assembly,"structural_ready")
			if _leg_at_station() and not _latch_error().is_empty():return _latch_error()
			if _carrier_bolted():return "Back the foot rig off first."
			if _leg_at_station() and release!=0:return _close_next()
			return ""
		"open":
			# Carried to its hip, the leg keeps the clamp back: say what pushing it in waits for.
			if not engaged_now:return "Push the foot clamp in first." if _tail_error("in").is_empty() else _tail_error("in")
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
		if not _leg_at_station():return _beam_first() if at_station() and not _mounted() else "Bring a leg to the build station first."
		if not lower_next().is_empty():return lower_next()
		if not _spar_fitted():return _beam_first()
		return ""
	if headstock<=EPS:return "Close the hip clamp first."
	if _leg_at_station() and release!=0:return _close_next()
	return ""

## The leg clamps close on the leg only once it lies back between them.
func _close_next() -> String:return "Close the leg clamps first." if lower_next().is_empty() else lower_next()

func controls() -> Array[Dictionary]:
	var result: Array[Dictionary]=kit.controls() if kit!=null else []
	for entry in result:
		# The foot clamp's next stroke: in while open or at HOLD, out once in.
		if entry.action=="kit:clamp":entry.verb="Pull" if _foot_gripping() else "Push"
		# The leg lies behind the ring's pins: aimed at, a pin beats a hole for the bolts in hand.
		if entry.action=="kit:roll":entry["on_work"]=true
	return result

## The handle a manual row uses, and the way it must go (decision A6: a cued
## handle glows only once it can move that way).
func _row_control(objective: Dictionary) -> Array:
	var command: String=str(objective.get("command",""))
	match command:
		"headstock:grip":return ["hip",1]
		"headstock:park":return ["hip",-1]
		"lift:up":return ["lift",1]
		"lift:down":return ["lift",-1]
		"roll:180":return ["roll",1]
		"roll:0":return ["roll",-1]
		"support:under":return ["clamp",1]
		"support:away","support:open":return ["clamp",-1]
		"carriage:lower":return ["lift",-1]
		"carriage:raise":return ["lift",1]
		"travel:bay":return ["cart",1]
		"travel:home":return ["cart",-1]
		"rise":return ["tower_"+lane,1]
		"lower":return ["tower_"+lane,-1]
		"clamps:release":return ["clamps_"+lane,-1]
		"clamps:grab":return ["clamps_"+lane,1]
		"clamps:grab_right":return ["clamps_right",1]
		"table:park":return ["table",1]
		"table:build":return ["table",2]
		"table:hip":return ["table",3]
	if command.begins_with("gallery_"):
		return ["walkway_"+command.substr(8,1),GALLERY_STOPS.find(command.get_slice(":",1))+1]
	return []

func manual_control_actions(objective: Dictionary) -> Array:
	var row: Array=_row_control(objective)
	return [] if row.is_empty() else ["kit:"+str(row[0])]

func manual_control_entries(objective: Dictionary) -> Array[Dictionary]:
	var row: Array=_row_control(objective)
	var result: Array[Dictionary]=[]
	if row.is_empty() or kit==null or not kit_error(row[0],row[1]).is_empty():return result
	var entry: Dictionary=kit.entry_for(row[0])
	if not entry.is_empty():result.append(entry)
	return result

## The stage runner holds a mechanism's action ("rise+"); the player's control
## is a kit handle (geometry review: the reach check judges that handle).
func control_action(action: String) -> String:
	match _base(action):
		"rise+","rise-":return "kit:tower_"+lane
		"travel+","travel-":return "kit:cart"
		"carriage+","carriage-","lift+","lift-":return "kit:lift"
		"roll+","roll-":return "kit:roll"
		"headstock":return "kit:hip"
		"tailstock":return "kit:clamp"
		"lever":return "kit:table"
		"gallery_l":return "kit:walkway_l"
		"gallery_r":return "kit:walkway_r"
		"clamps":return "kit:clamps_"+lane
		"next_leg":return "kit:clamps_"+("right" if lane=="left" else "left")
	return action


# ------------------------------------------------------------------ hand controls (rig_controls.gd)
## The tower buttons and clamp handles belong to one lane each; the other
## lane's names the one to use. Closing the right clamps, with the left leg
## released at home, first makes the right leg active (NEXT LEG is cut).
func _lane_of(id: String) -> String:
	if id.ends_with("_left"):return "left"
	if id.ends_with("_right"):return "right"
	return ""

func _switches(id: String, direction: int) -> bool:
	return id.begins_with("clamps_") and direction>0 and _lane_of(id)!=lane and _ready_error("next_leg").is_empty() and action_error("next_leg").is_empty()

## What closing the next leg's clamps still waits for at the build station.
func _next_leg_error() -> String:
	var why: String=action_error("next_leg")
	return why if not why.is_empty() else _ready_error("next_leg")

## A refusal that sends the player to another handle names it only while that one
## can go; otherwise it is what that one waits for itself (foot_carrier.gd `_first`).
func _first(reason: String, id: String, direction: int) -> String:
	var own: String=kit_error(id,direction)
	return reason if own.is_empty() else own

## A carried leg is let go only in its hip: the docking, or what the next machine
## on the way there waits for.
func _dock_first() -> String:
	var next: Array=["table",3 if lane=="left" else 2]
	if absf(travel_z-float(spec.bay_z))<=EPS:next=["tower_"+lane,1]
	elif absf(index_x-_lane_x())<=EPS:next=["cart",1]
	return _first("Dock the leg in the hip first.",next[0],next[1])

## Held at both ends, the leg hangs on the portal's screws and the hip clamp's
## ram: the lift's chain raises and lowers the leg then, and the empty foot
## clamp otherwise. W is up and S is down either way.
func _leg_on_heads() -> bool:return _heads_gripping() and _leg_at_station()
func _kit_actions(id: String) -> Array:return ["lift+","lift-"] if id=="lift" and _leg_on_heads() else KIT.get(id,[])

func kit_error(id: String, direction: int) -> String:
	if id.begins_with("tower_"):return _tower_kit_error(id,direction)
	if direction==0:
		var reasons: Array=[]
		for d in _directions(id):
			# A selector's own notch is no way to go.
			if (id=="table" or id.begins_with("walkway_")) and is_equal_approx(kit_value(id),float(d-1)):continue
			if id=="hip" and kit_at_end(id,d):continue
			var reason: String=kit_error(id,d)
			if reason.is_empty():return "" if kit_aboard(id) else "Step onto the leg cart first."
			if kit_at_end(id,d):reasons.append(reason)
			else:reasons.push_front(reason)
		return reasons[0] if not reasons.is_empty() else ""
	var owner: String=_lane_of(id)
	if not owner.is_empty() and owner!=lane:
		if _switches(id,direction):return ""
		# At the build station with the holder empty (its leg docked) the other
		# leg's clamps are the next step: say what still stands in their way.
		# The fresh rig's empty left holder is still the left build's.
		if id.begins_with("clamps_") and at_station() and not _carrying():
			var why: String=_next_leg_error()
			if not why.is_empty():return why
		return _first("Use the "+lane+" leg clamps.","clamps_"+lane,0)
	if id.begins_with("clamps_"):
		if kit_at_end(id,direction):return "Release the leg clamps instead." if direction>0 else "Close the leg clamps instead."
		# Back at the table with the left leg on its hip, the right one is next.
		if lane=="left" and _mounted() and on_table():
			if not at_station():return _first("Move the table to the build station first.","table",2)
			var why: String=_next_leg_error()
			return why if not why.is_empty() else "Use the right leg clamps."
		return action_error("clamps")
	match id:
		"clamp":return _clamp_kit_error(direction)
		"hip":
			if kit_at_end(id,direction):return ""
			var ready: String=_ready_error("headstock")
			return ready if not ready.is_empty() else _head_error("grip" if direction>0 else "park")
		"table":
			var x: float=_kit_notch_x(direction-1)
			if absf(x-index_x)<=EPS and table_goal<0:return ""
			return action_error("lever")
		"walkway_l","walkway_r":
			var side: String="gallery_"+id.right(1)
			var stop: int=direction-1
			if absf(float(get(side))-stop)<=EPS and gallery_goal.is_empty():return ""
			var error: String=action_error(side)
			return error if not error.is_empty() else _gallery_error(side,stop)
	var action: String=_kit_actions(id)[0 if direction>0 else 1]
	if jog==action and not jog_done:return ""
	var error: String=action_error(action)
	if not error.is_empty():return error
	return _end_reason(action) if kit_at_end(id,direction) else ""

## The dock button's one way from where the tower stands: up with a leg to seat
## (or, empty, back up to its docked leg), down once that leg is retained and
## released, or is being taken off. 0 while the seated leg's own work is next.
func kit_way(id: String) -> int:
	if _lane_of(id)!=lane:return 0
	if engaged and _mounted():return -1 if taking_off else 0
	if tilt_deg<=EPS and rise_m<=EPS:return 1
	if _at_dock():return -1
	# Let go part way, an empty tower can always go back down.
	if not _carrying() and (jog.is_empty() or jog_done):return -1
	if tower_run!=0:return tower_run
	return 1 if _carrying() else -1

func _tower_kit_error(id: String, direction: int) -> String:
	if _lane_of(id)!=lane:return "Use the "+lane+" tower."
	var asked: String=KIT[id][0 if direction>0 else 1]
	if direction!=0 and jog==asked and not jog_done:return action_error(asked)
	var way: int=kit_way(id)
	if way==0:return _seated_next()
	if direction==-way:return "Raise the tower first." if way>0 else "Lower the tower first."
	if way>0 and _mounted() and not _hung_armour(active_assembly).is_empty():return "Remove the %s first."%_hung_armour(active_assembly)
	return action_error(KIT[id][0 if way>0 else 1])

## What a leg seated in its hip still waits for before its tower may move.
func _seated_next() -> String:
	return "Release the leg clamps first." if retention_state()=="complete" else "Fit the hip retention and lock pins first."

## What the tower must do before the leg cart can leave it.
func tower_next() -> String:
	var way: int=kit_way("tower_"+lane)
	if way==0:return _seated_next()
	if not _carrying():return "Lower the tower first."
	return "Seat the leg in the hip first." if way>0 else "Lower the leg on the tower first."

## The leg rises to just short of its hip before a fresh press seats it.
func _short_rise() -> float:return float(spec.dock_rise)-SEAT_GAP

## The leg cart drives only with the player on its step, which carries them.
func kit_aboard(id: String) -> bool:
	return id!="cart" or _step_piece(EquipmentRegistry.rider_floor(game))==LegCradle.STEP

func kit_verb(id: String) -> String:
	if id.begins_with("clamps_"):return "Release" if kit_value(id)>=.5 else "Close"
	if not id.begins_with("tower_") or _lane_of(id)!=lane:return ""
	if kit_way(id)<0:return "Lower"
	return "Seat" if _carrying() and rise_m>=_short_rise()-EPS else "Raise"

func _directions(id: String) -> Array:
	if id=="table":return [1,2,3]
	if id.begins_with("walkway_"):return [1,2,3]
	return [1,-1]

## The reason an end stop gives (only clacks: the kit shows no toast there).
func _end_reason(action: String) -> String:
	return {"carriage+":"Lower the foot clamp lift instead.","carriage-":"Raise the foot clamp lift instead.","travel+":"Drive the leg cart to the table instead.",
		"travel-":"Drive the leg cart to the bay instead.","lift+":"Lower the leg instead.","lift-":"Raise the leg instead.","roll+":"Roll the leg front up instead.","roll-":"Roll the leg rear up instead."}.get(action,"")

func kit_at_end(id: String, direction: int) -> bool:
	match id:
		"clamp":
			if direction>0:return tail_latched and absf(tail_quill-float(spec.tailstock.quill.engaged))<=EPS
			if tail_latched:return absf(tail_quill-float(spec.tailstock.quill.hold))<=EPS and not _tail_error("open").is_empty()
			return tail_quill<=EPS
		"hip":return headstock>=1-EPS if direction>0 else headstock<=EPS
		"lift":
			if _leg_on_heads():return roll_height_m>=_lift_max()-EPS if direction>0 else roll_height_m<=EPS
			return tail_carriage>=1-EPS if direction>0 else tail_carriage<=EPS
		"roll":return roll_deg>=180-EPS if direction>0 else roll_deg<=EPS
		"cart":return absf(travel_z-(float(spec.bay_z) if direction>0 else float(spec.home_z)))<=EPS and jog!=KIT.cart[0 if direction>0 else 1]
		"clamps_left","clamps_right":return _lane_of(id)==lane and (direction>0)==(kit_value(id)>=.5)
	return false

## The foot clamp's fork, worked by its handle: in (+) onto the pallet's pins,
## where it latches; out (-) to HOLD with the pallet, or open, leaving the
## pallet on a foot rig bolted to it.
func _clamp_kit_error(direction: int) -> String:
	var ready: String=_ready_error("tailstock") if quill_goal<0 else ""
	if not ready.is_empty():return ready
	var q: Dictionary=spec.tailstock.quill
	if direction>0:
		if tail_latched and absf(tail_quill-float(q.engaged))<=EPS:return "Pull back the foot clamp instead."
		if tail_carriage>EPS:
			var lift: String=action_error("carriage-")
			return lift if not lift.is_empty() else "Lower the foot clamp lift first."
		if tail_latched:return _tail_error("in") if absf(tail_quill-float(q.hold))<=EPS else ""
		return _tail_error("in") if not _pallet_seated() or not _leg_at_station() else lower_next()
	if not tail_latched:return "" if tail_quill>EPS else "Push the foot clamp in first."
	var at_hold: bool=tail_quill<=float(q.hold)+EPS
	if absf(tail_quill-float(q.engaged))<=EPS:
		var away: String=_tail_error("away")
		return "" if away.is_empty() or _tail_error("open").is_empty() else away
	if at_hold:return _tail_error("open") if not _tail_error("open").is_empty() else ""
	return ""

func kit_rate(id: String, rate: float) -> void:
	if not KIT.has(id):return
	if is_zero_approx(rate):
		if jog in _kit_actions(id):set_jog("")
		return
	var direction: int=1 if rate>0 else -1
	if _lane_of(id)!="" and _lane_of(id)!=lane:return
	var action: String=_kit_actions(id)[0 if direction>0 else 1]
	if jog!=action:set_jog(action)
	jog_rate=absf(rate)

## A clamp handle went over centre: its clamps run to that end by themselves.
## Closing the other leg's first makes that leg the active one.
func kit_set(id: String, closed: bool) -> String:
	var error: String=kit_error(id,1 if closed else -1)
	if error.is_empty() and _switches(id,1 if closed else -1):error=request("next_leg")
	return request("clamps") if error.is_empty() else error

func kit_status(id: String) -> String:return "stop" if jog in _kit_actions(id) and (lane==_lane_of(id) or _lane_of(id).is_empty()) and jog_settled() else ""

func kit_value(id: String) -> float:
	match id:
		"clamp":return tail_quill/float(spec.tailstock.quill.engaged)
		"hip":return headstock
		"lift":return tail_carriage+roll_height_m*LEG_GEAR/(float(spec.tailstock.parked_axis)-float(spec.lying_y))
		"roll":return roll_deg
		"cart":return travel_z-float(spec.home_z)
		"tower_left","tower_right":return 1.0 if _lane_of(id)==lane and engaged and _mounted() else 0.0
		# Closed (1) or open: what was asked for, not how far the clamps have got.
		"clamps_left","clamps_right":return 1.0 if _lane_of(id)==lane and (service_goal if service_goal>=0 else release)<2.5 else 0.0
		"table":
			var x: float=table_goal if table_goal>=0 else index_x
			var best: int=0
			for k in 3:
				if absf(_kit_notch_x(k)-x)<absf(_kit_notch_x(best)-x):best=k
			return float(best)
		"walkway_l","walkway_r":
			var side: String="gallery_"+id.right(1)
			return float(gallery_goal.goal) if gallery_goal.get("side","")==side else float(clampi(roundi(float(get(side))),0,2))
	return 0.0

## The selector's notches, left to right from its stand: PARK, BUILD, LEFT HIP.
func _kit_notch_x(notch: int) -> float:
	return [_parking_x(),float(spec.station_x),float(spec.lanes.left)][clampi(notch,0,2)]

## The handle's position: the fork, or the hip clamp behind its wheel, chases it
## through its guarded sweep.
func kit_goal(id: String, value: float) -> void:
	if id=="hip" and jog.is_empty() and tail_plan.is_empty():
		var at: float=clampf(value,0.0,1.0)
		if head_goal<0 and at!=headstock:load_geometry.invalidate()
		head_goal=at if at!=headstock else -1.0
		if head_goal<0:blocked_reason=""
		_sync_moving()
		return
	if id!="clamp" or not jog.is_empty() or not tail_plan.is_empty():return
	var q: Dictionary=spec.tailstock.quill
	var goal: float=clampf(value*float(q.engaged),0.0,float(q.engaged))
	if absf(goal-tail_quill)<=EPS*2:
		if quill_goal>=0:quill_goal=-1.0;_sync_moving()
		return
	quill_goal=goal
	_sync_moving()

func kit_select(id: String, notch: int) -> String:
	if notch<0:return ""
	if id=="table":return throw_lever(_kit_notch_x(notch))
	if id.begins_with("walkway_"):return throw_gallery("gallery_"+id.right(1),notch)
	return ""

## One lamp per mechanism, on its handle: green at a stop, red while held up.
func kit_lamp(id: String) -> int:
	var running: bool=jog in _kit_actions(id) and (lane==_lane_of(id) or _lane_of(id).is_empty())
	if running and not blocked_reason.is_empty():return -1
	if running and not jog_done:return 0
	match id:
		"clamp":
			if quill_goal>=0:return 0
			return 1 if tailstock_state()!="moving" else 0
		"hip":
			if head_goal>=0:return 0 if blocked_reason.is_empty() else -1
			return 1 if headstock<=EPS or headstock>=1-EPS else 0
		"lift","roll":return 1 if kit_at_end(id,1) or kit_at_end(id,-1) else 0
		"cart":return 1 if absf(travel_z-float(spec.home_z))<=EPS or absf(travel_z-float(spec.bay_z))<=EPS else 0
		"table":return 1 if table_goal<0 and notches().any(func(n):return absf(float(n.x)-index_x)<=EPS) else 0
		"walkway_l","walkway_r":
			var side: String="gallery_"+id.right(1)
			return 1 if gallery_goal.get("side","")!=side and _gallery_name(float(get(side)))!="moving" else 0
		"tower_left","tower_right":
			if _lane_of(id)!=lane:return 1
			if tilt_deg<=EPS:return 1
			return 1 if absf(rise_m-float(spec.dock_rise))<=EPS or (_carrying() and absf(rise_m-_short_rise())<=EPS) else 0
		"clamps_left","clamps_right":
			if _lane_of(id)!=lane:return 1
			if service_goal>=0:return 0 if blocked_reason.is_empty() else -1
			return 1 if release<=EPS or release>=5-EPS else 0
	return 0

## The fork follows its handle: at the quill's speed through the guarded sweep.
## Pulled from ENGAGED onto a foot rig bolted to the pallet, it lets the pallet
## go; pushed home onto a seated pallet, it latches. Latched, it stops at HOLD.
func _quill_tick(delta: float) -> void:
	var q: Dictionary=spec.tailstock.quill
	var goal: float=quill_goal
	var direction: float=signf(goal-tail_quill)
	if direction<0 and tail_latched and absf(tail_quill-float(q.engaged))<=EPS and not _tail_error("away").is_empty() and _tail_error("open").is_empty():
		tail_latched=false;load_geometry.invalidate();changed.emit()
	if tail_latched:goal=maxf(goal,float(q.hold))
	if absf(goal-tail_quill)<=EPS:quill_goal=-1.0;_sync_moving();_refresh();return
	if _axis_tick("tail_quill",goal,QUILL_SPEED,delta,""):
		quill_goal=-1.0
		if not tail_latched and absf(tail_quill-float(q.engaged))<=EPS and tail_carriage<=EPS and _pallet_seated():tail_latched=true;load_geometry.invalidate()
		_sync_moving();_pose();changed.emit()

func manual_commands() -> Array:return MANUAL_COMMANDS
func command_label(action: String, _task: String = "") -> String:
	if action.begins_with("gallery_"):return "set it to "+action.get_slice(":",1).to_upper()
	return {"headstock:grip":"turn the wheel clockwise","headstock:park":"turn the wheel back","support:under":"push it in","support:away":"pull it back","support:open":"open it",
		"carriage:lower":"haul it down with S","carriage:raise":"run it up with W",
		"lift:up":"run it up with W","lift:down":"haul it down with S","roll:180":"roll it rear up","roll:0":"roll it front up",
		"table:hip":"move it to the "+_detent_label(_lane_x()),"travel:bay":"ride it to the bay","rise":"raise it","clamps:release":"pull the handle down" if _mounted() else "push the handle up",
		"lower":"lower it","travel:home":"ride it to the table","table:build":"move it to the "+_detent_label(float(spec.station_x)),"clamps:grab":"pull the handle down","clamps:grab_right":"pull the handle down",
		"next_leg":"right","table:park":"push it to the "+_detent_label(_parking_x())}.get(action,"")
func manual_subject(objective: Dictionary) -> String:
	var command: String=objective.get("command","")
	if command.begins_with("support:"):return "Foot clamp"
	if command.begins_with("carriage:") or command.begins_with("lift:"):return "Foot clamp lift"
	if command.begins_with("headstock:"):return "Hip clamp"
	if command.begins_with("gallery_"):return ("Left" if command.begins_with("gallery_l") else "Right")+" walkway lever"
	if command.begins_with("roll:"):return "Leg roll"
	if command in ["rise","lower"]:return "Tower"
	if command=="clamps:grab_right":return "Right leg clamps"
	if command.begins_with("clamps:"):return lane.capitalize()+" leg clamps"
	if command=="next_leg":return "Next leg"
	return {"table:hip":"Table lever","table:build":"Table lever","table:park":"Table lever"}.get(command,"Leg cart")
func manual_hint(objective: Dictionary) -> String:
	return "after hip retention and both lock pins" if objective.get("command","")=="clamps:release" and _mounted() else ""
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
## The fork's open stroke leaves the carriage down (`lowered`); raising the
## foot clamp lift then parks it high (`open`).
func manual_effect(objective: Dictionary) -> Dictionary:
	var command: String=objective.get("command","")
	if command.begins_with("gallery_"):return {command.get_slice(":",0):command.get_slice(":",1)}
	return {"headstock:grip":{"headstock":"gripping"},"headstock:park":{"headstock":"parked"},"support:under":{"tailstock":"engaged"},"support:away":{"tailstock":"hold"},"support:open":{"tailstock":"lowered"},
		"carriage:lower":{"tailstock":"lowered"},"carriage:raise":{"tailstock":"open"},
		"lift:up":{"lifted":true},"lift:down":{"lifted":false,"roll":0},"roll:180":{"roll":180},"roll:0":{"roll":0},
		"table:hip":{"at_hip":true},"travel:bay":{"at_bay":true},"rise":{"seated":true},"clamps:release":{"clamps":"released"},
		"lower":{"lying":true},"travel:home":{"on_table":true},"table:build":{"at_station":true},"clamps:grab":{"clamps":"closed"},
		"clamps:grab_right":{"active_assembly":"right_leg","clamps":"closed"},
		"next_leg":{"active_assembly":"right_leg"},"table:park":{"parked":true}}.get(command,{})

func _gallery_name(value: float) -> String:
	var stop: int=roundi(value)
	return GALLERY_STOPS[stop] if absf(value-stop)<=EPS else "moving"

## The tailstock's rest state: open, engaged or hold (moving between).
func tailstock_state() -> String:
	var q: Dictionary=spec.tailstock.quill
	if not tail_latched:
		if tail_quill<=EPS and tail_carriage>=1-EPS:return "open"
		return "lowered" if tail_quill<=EPS and tail_carriage<=EPS else "moving"
	if absf(tail_quill-float(q.engaged))<=EPS and tail_carriage<=EPS:return "engaged"
	if absf(tail_quill-float(q.hold))<=EPS and tail_carriage<=EPS:return "hold"
	return "moving"

## Slot state gates: the manual_state() keys a control may change, as null
## (motion ends at a stop chosen by the hold, so the result is not predicted).
const POSITION_KEYS = ["at_hip","at_bay","seated","lying","on_table","at_station","home","parked","lifted","roll"]
func action_effect(action: String) -> Dictionary:
	if action.begins_with("kit:"):
		var id: String=action.trim_prefix("kit:")
		if id.begins_with("clamps_"):return action_effect("next_leg")
		return action_effect({"clamp":"tailstock","hip":"headstock","roll":"roll+","lift":"lift+" if _leg_on_heads() else "tailstock","table":"lever","walkway_l":"gallery_l","walkway_r":"gallery_r","cart":"travel+","tower_left":"rise+","tower_right":"rise+"}.get(id,id))
	action=_base(action)
	var keys: Array = []
	match action:
		"lever":keys = ["at_hip","at_station","parked","home","on_table"]
		"clamps":keys = ["engaged","clamps","home"]
		"tailstock","carriage+","carriage-":keys = ["tailstock"]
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
	if not _hip_gripping() and _leg_at_station() and not _spar_fitted():return _beam_first()
	if not _hip_gripping() and not _foot_gripping():return "Close the hip and foot clamps first."
	return "Close the hip clamp first." if not _hip_gripping() else "Push the foot clamp in first."
func parked_refusal() -> String:
	if _leg_at_station() and release!=0:return _close_next()
	var hip_open: bool=headstock<=EPS
	# The fork already open with its carriage down parks only by the lift.
	var foot: String="" if _foot_parked() else ("raise the foot clamp lift" if not tail_latched and tail_quill<=EPS else "pull back the foot clamp")
	if not hip_open and not foot.is_empty():return "Open the hip clamp and "+foot+" first."
	if not hip_open:return "Open the hip clamp first."
	return "" if foot.is_empty() else foot.substr(0,1).to_upper()+foot.substr(1)+" first."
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
	var retarget: bool=(action=="clamps" and service_goal>=0) or (action=="lever" and table_goal>=0) or (action=="tailstock" and quill_goal>=0) or (action=="headstock" and head_goal>=0)
	if moving and not retarget:return "Wait for the leg rig to stop."
	return game.equipment.busy_reason("rail","service_crane" if action in ["gallery_l","gallery_r"] and _rear_load_waits() else equipment_id)

## A load let go on the leg's rear and not bolted yet. It holds the leg still, but not the
## walkways: its holes are reached only from a HIGH one, and the player gets up there only
## by riding it.
func _rear_load_waits() -> bool:
	return _crane().tasks.values().any(func(task):return task.get("leg_pose","")=="rear_up" and not str(game.model.assemblies[task.owner].slots[task.slot]).is_empty() and not game.model.milestone(task.owner,task.secured.milestone)) and _crane().attached_count()==0

func action_error(action: String) -> String:
	if action.begins_with("kit:"):return kit_error(action.trim_prefix("kit:"),0) if kit!=null and kit.specs.has(action.trim_prefix("kit:")) else "Unknown leg rig control."
	var ready: String=_ready_error(action)
	if not ready.is_empty() or _base(action)==jog or drag.get("kind","")==_base(action):return ready
	action=_base(action)
	match action:
		"lift+","lift-","roll+","roll-":
			if not _leg_at_station():return "Bring a leg to the build station first."
			var reason: String=game.equipment.busy_reason("source_roll",equipment_id)
			if reason.is_empty():reason=_cylinder_error()
			if not reason.is_empty():return reason
		"rise-":
			if engaged and _mounted() and retention_state()!="none":return "Remove hip retention first."
		"rise+":
			if engaged and _mounted():return "Lower the tower instead."
		"clamps":return _clamp_error()
		"carriage+","carriage-":
			# Under a leg built past its foot the fork stays, and the chain raises both.
			if tail_latched and _leg_at_station() and not _foot_only() and not _heads_gripping():return gripping_refusal()
			if tail_latched or tail_quill>EPS:return _first("Open the foot clamp first.","clamp",-1)
			if action=="carriage-":
				if not _leg_at_station():return "Dock the foot first."
				if not lower_next().is_empty():return lower_next()
				if not _pallet_seated():return "Seat the foot on the foot rig first."
		"tailstock":return _tail_error(tap_stroke())
		"headstock":return _head_error(head_tap())
		"next_leg":
			if not at_station() or roll_deg!=0 or roll_height_m!=0:return "Bring the rig to the build station first."
			if _loaded():return "Finish or park this leg first."
			if not _heads_parked():return parked_refusal()
			if release!=5:return "Release the empty leg clamps first."
			return ""
	for need in _needs(action):
		# The leg cart waits for the table; the table waits for a leg still raised or rolled.
		if not need.ok:return need.refusal if need.label!="TABLE AT HIP" else _first(need.refusal,"table",3 if lane=="left" else 2)
	return ""

## A knee cylinder standing in its brackets without both eye pins would fall out of a leg that moves.
func _cylinder_error() -> String:
	var slots: Dictionary=game.model.assemblies[active_assembly].slots
	for side in ["outer","inner"]:
		var hung: String=side+"_cylinder"
		if slots.get(hung,"")!="" and (slots[hung+"/upper_pin"]=="" or slots[hung+"/lower_pin"]==""):return "Pin the %s knee cylinder before moving the leg."%side
	return ""

func _clamp_error() -> String:
	if service_goal>=0:return ""
	if _mounted():
		if not _at_dock():return _first("Raise the tower fully first.","tower_"+lane,1)
		if engaged and release==0:return "" if retention_state()=="complete" else "Fit the hip retention and lock pins first."
		return ""
	if not at_station():
		return _dock_first() if _loaded() else _station_first()
	if _loaded():
		if not lower_next().is_empty():return lower_next()
		# A built leg is let go at its hip; one still being built, once both ends are held.
		if not _heads_gripping():return _dock_first() if headstock<=EPS and game.model.milestone(active_assembly,"structural_ready") else gripping_refusal()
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
		"towers":towers,"pallet":pallet,"rams":_rams_out()}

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
	elif quill_goal>=0:_quill_tick(delta)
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
		"carriage":
			var goal: float=1.0 if up else 0.0
			return [] if absf(tail_carriage-goal)<=EPS else ["tail_carriage",goal,CARRIAGE_SPEED/(float(spec.tailstock.parked_axis)-float(spec.lying_y))]
		"lift":return ["roll_height_m",_lift_max() if up else 0.0,LIFT_SPEED]
		"roll":return ["roll_deg",180.0 if up else 0.0,ROLL_SPEED]
		"rise":
			if up:
				if tilt_deg<90-EPS:return ["tilt_deg",90.0,TILT_SPEED]
				# A leg stops short of its hip: the next hold seats it.
				if _carrying() and rise_m<_short_rise()-EPS:return ["rise_m",_short_rise(),RISE_SPEED]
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
	if jog.begins_with("rise"):tower_run=1 if jog=="rise+" else -1
	var speed: float=plan[2]*jog_rate
	# Even braking into the lane's stops.
	if plan[0]=="travel_z":speed*=clampf(sqrt(absf(float(plan[1])-travel_z)/TRAVEL_SLOW),TRAVEL_CREEP,1.0)
	if _axis_tick(plan[0],plan[1],speed,delta,jog):
		if plan[0]=="rise_m" and plan[1]>0 and _carrying():
			if plan[1]==float(spec.dock_rise):_seat()
			jog_done=true
		elif plan[0] in ["roll_deg","travel_z","roll_height_m","tail_carriage"] or _jog_plan(jog).is_empty():jog_done=true
		_refresh()

## Arrival at the top of RISE installs the supported leg exactly once.
func _seat() -> void:
	var result: Dictionary=game.model.install_supported(receiver,receiver_slot,active_assembly,support)
	if result.ok:game.runtime.mount(receiver,receiver_slot,active_assembly);game.refresh_assembly_collision(receiver);taking_off=false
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

## What each phase of the linkage ends with, by where it stops: pins out, noses
## back, struts folded; and back.
const CLAMP_SOUNDS = {5.0:{1.0:"clunk",3.0:"clunk",5.0:"thud"},0.0:{3.0:"thud",1.0:"clang",0.0:"clunk"}}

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
	if release==phase_goal and kit!=null and CLAMP_SOUNDS[service_goal].has(release):kit._play("clamps_"+lane,CLAMP_SOUNDS[service_goal][release],-6)
	if is_equal_approx(release,service_goal):
		release=service_goal;service_goal=-1.0
		# Released at the dock, the hip carries the leg; the strongback stays.
		if release==5 and _mounted():engaged=false;taking_off=false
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
	# A rider on the cart's step is swept along with it, with what they carry.
	var riding: Array[Dictionary]=[]
	if prefixes.has("CradleBogie") and not _step_piece(EquipmentRegistry.rider_floor(game)).is_empty():
		for body_ridden in [game.player,carried_body()]:
			if body_ridden!=null:Sweep.collect_shapes(body_ridden,a.frame.affine_inverse()*Transform3D(Basis.IDENTITY,Vector3.UP*RIDER_LIFT),riding)
	if not riding.is_empty():groups.append({"shapes":riding,"margin":.001,"linear":linear})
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

## The leg cart's step (or one of its ramps) under a rider's feet, or "".
func _step_piece(floor: CollisionObject3D) -> String:
	var id: String=str(floor.get_meta("layout_piece","")) if floor!=null else ""
	return id if id.begins_with(LegCradle.STEP) else ""

func _pose() -> void:
	var at=snapshot_pose(_state())
	var body: Node3D=game.runtime.node(active_assembly)
	if game.model.assemblies[active_assembly].location=="support:"+support:body.global_transform=at.frame
	layout.cradle.apply_geometry(layout.cradle.geometry(at))
	# The foot rig's guides run on over the table's foot edge: those ends ride it.
	var foot_rig=game.equipment.get_equipment("foot_carrier")
	if foot_rig!=null and foot_rig.get("look")!=null:foot_rig.look.ride_table(at.table_x)
	for id in game.runtime.descendants(active_assembly):
		var node: CollisionObject3D=game.runtime.node(id)
		if node is AnimatableBody3D:PhysicsServer3D.body_set_mode(node.get_rid(),PhysicsServer3D.BODY_MODE_STATIC)
		node.force_update_transform();PhysicsServer3D.body_set_state(node.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM,node.global_transform)
	var braces=game.equipment.get_equipment("joint_restraints")
	if braces!=null:braces.sync_pose()
	var rams=game.equipment.get_equipment("knee_ram")
	if rams!=null:rams.follow()
	_refresh()

## The knee rams out over a leg, left then right: folded, they are the
## walkways' own pieces.
func _rams_out() -> Array:
	var rams=game.equipment.get_equipment("knee_ram") if game.get("equipment")!=null else null
	return rams.out_states() if rams!=null else [false,false]

func _latch_error() -> String:
	var latches=game.equipment.get_equipment("shin_latches") if game.get("equipment")!=null else null
	return latches.open_error(active_assembly) if latches!=null else ""

func sync_rams() -> void:
	layout.cradle.apply_geometry(layout.cradle.geometry(snapshot_pose(_state())))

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

## A walkway's lever stands on its deck, up the stair, and HIGH takes the player along.
func manual_climbs(objective: Dictionary) -> bool:
	var command: String=str(objective.get("command",""))
	return command.begins_with("gallery_") and not command.ends_with(":stow")

## The current objective's target: the leg at its target pose, or a holder
## member (gallery deck, tailstock fork, headstock cup) at its next stop. Green
## once it is there.
func objective_target() -> Variant:
	var guide=game.get("manual_control_guidance")
	if guide==null or guide.get("machine")!=self or guide.fetching():return null
	var command: String=str(guide.objective.get("command",""))
	var state=_state()
	var member: String=""
	match command:
		"headstock:grip","headstock:park":state.headstock=1.0 if command.ends_with("grip") else 0.0;member="HeadstockCup"
		"carriage:lower","carriage:raise":
			state.tail_carriage=0.0 if command=="carriage:lower" else 1.0;member="TailstockCarriage"
		"support:under","support:away","support:open":
			var q: Dictionary=spec.tailstock.quill
			state.tail_quill={"support:under":float(q.engaged),"support:away":float(q.hold),"support:open":float(q.open)}[command]
			state.tail_carriage=0.0;member="TailstockArm_-1"
		"gallery_l:stow","gallery_l:low","gallery_l:high","gallery_r:stow","gallery_r:low","gallery_r:high":
			var side: String=command.get_slice(":",0)
			state[side]=float(GALLERY_STOPS.find(command.get_slice(":",1)));member=("GalleryL" if side=="gallery_l" else "GalleryR")+"_Deck"
		# The clamps: the arm nearest the handle, swung out to the leg or folded away.
		"clamps:release","clamps:grab","clamps:grab_right":
			if command=="clamps:grab_right":state.lane="right"
			state.release=5.0 if command=="clamps:release" else 0.0
			member="CradleStrut_%s_shin"%("L" if state.lane=="left" else "R")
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

func refresh_ghost() -> void:_refresh()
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
			# The ghost copies the drawn part, moved and turned as far as its solid still has to go.
			var visual: MeshInstance3D=layout.cradle.pieces[target.member].visual
			var drawn: Node3D=layout.cradle.drawn(target.member)
			ghost.show_node(drawn,target.member,target.pose if drawn==visual else target.pose.orthonormalized()*visual.global_transform.orthonormalized().affine_inverse()*drawn.global_transform)
			RigTarget.show_ready(ghost.material,visual.global_transform.origin.distance_to(target.pose.origin)<.01)
		else:ghost.clear()

func _model_changed() -> void:
	load_geometry.invalidate()
	# Hip work fitted again: the leg is staying after all.
	if taking_off and retention_state()!="none":taking_off=false
	_refresh()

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
	var leg := _crane_owner(uid)
	if _hung_plate(uid):
		if game.model.assemblies[leg].parent!=receiver:return "Dock the %s first."%leg.replace("_"," ")
		return "" if on_table() or active_assembly!=leg else "Drive the leg rig out from under the leg first."
	if not on_table() or moving or (not engaged and active_assembly==leg):return "Bring the leg rig home first."
	if not at_station():return _station_first()
	if _load_task(uid).get("leg_pose","")=="rear_up":return _rear_up_receiving(leg)
	if not lower_next().is_empty():return lower_next()
	if active_assembly!=leg:return _first("Close the "+leg.replace("_"," ")+" clamps first.","clamps_"+leg.trim_suffix("_leg"),1)
	# The outer calf shell goes on where a leg clamp's nose stands: the hip and foot
	# clamps hold the leg meanwhile. The inner one goes on either way.
	var clamps: String=_load_task(uid).get("leg_clamps","closed")
	var on_heads: bool=release==5 and _heads_gripping()
	if clamps=="open":return "" if on_heads else _first("Release the leg clamps first.","clamps_"+lane,-1)
	return "" if release==0 or clamps=="either" and on_heads else _first("Close the leg clamps first.","clamps_"+lane,1)

## A load for the leg's rear lands on it raised and rolled rear up.
func _rear_up_receiving(leg: String) -> String:
	if active_assembly!=leg:return _first("Close the "+leg.replace("_"," ")+" clamps first.","clamps_"+leg.trim_suffix("_leg"),1)
	return _rear_up_next()

## Whether a crane load goes on its leg at the gantry, off the rig.
func _hung_plate(uid: String) -> bool:
	var task: Dictionary=_load_task(uid)
	return not str(task.get("slot","")).is_empty() and game.model.slot_definition(task.owner,task.slot).get("access_policy","")=="mounted"

## The crane task carrying a load, and the leg it is built into.
func _load_task(uid: String) -> Dictionary:
	for task in _crane().tasks.values():
		if str(task.get("load_uid",""))==uid:return task
	return {}
func _crane_owner(uid: String) -> String:return str(_load_task(uid).get("owner",""))

## A crane attached to an installed member holds the engaged rig home.
func validate_crane(crane_state: Dictionary, _model: AssemblyModel, state: Dictionary = {}) -> Array[String]:
	if _hung_plate(str(_crane().tasks[crane_state.task].load_uid)):return []
	if not on_table(state) or not (engaged if state.is_empty() else state.engaged):return ["Attached crane task requires the engaged rail home."]
	return []

func access_error(owner: String) -> String:
	if owner in [active_assembly,receiver] and moving:return "Wait for the leg rig to lock."
	if owner==active_assembly and game.model.assemblies[owner].parent.is_empty() and not at_station():return "Return the leg to the build station first."
	return ""

func undo(owner: String) -> Dictionary:
	# The hip clamp holds the leg by its beam.
	if owner==active_assembly and headstock>EPS and not game.model.assemblies[owner].history.is_empty() and game.model.assemblies[owner].history.back().slot=="spar":
		return {"handled":true,"error":_first("Open the hip clamp to take off the upper-leg beam.","hip",-1)}
	if owner==receiver and not game.model.assemblies[owner].history.is_empty():
		var sid: String=game.model.assemblies[owner].history.back().slot
		if sid==active_assembly and engaged and _mounted():
			taking_off=true;_refresh()
			return {"handled":true,"error":"Lower the tower to take off the %s."%sid.replace("_"," ")}
		for build in LEGS:
			if sid in game.runtime.definition(receiver).milestones[build+"_secured"] and not supports_seated(build):return {"handled":true,"error":"Close the leg clamps before removing the hip retention."}
	return {"handled":false,"error":""}

## Plates that go on the hanging leg wait for the rig to be out from under it.
func placement_error(owner: String, sid: String) -> String:
	if owner!=active_assembly or on_table() or game.model.slot_definition(owner,sid).get("access_policy","")!="mounted":return ""
	return "Drive the leg rig out from under the leg first."

## The last plate fitted on this leg at the gantry: the rig's rolls and holder
## go where those plates are, so they come off before it comes back up.
func _hung_armour(leg: String) -> String:
	var slots: Dictionary=game.runtime.definition(leg).slots
	for i in range(game.model.assemblies[leg].history.size()-1,-1,-1):
		var sid: String=game.model.assemblies[leg].history[i].slot
		if slots[sid].get("access_policy","")=="mounted" and not sid.contains("/"):return PlayerNames.inline(PlayerNames.short(str(slots[sid].label)))
	return ""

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
		"tail_quill":{"open":float(q.open),"engaged":float(q.engaged),"hold":float(q.hold)}.get(str(data.tailstock),0.0),"latched":data.tailstock not in ["open","lowered"],
		"gallery_l":float(GALLERY_STOPS.find(str(data.gallery_l))),"gallery_r":float(GALLERY_STOPS.find(str(data.gallery_r)))}
	return state

## At-rest coordinates only: no held control, drag, goal or refusal text. The
## pallets' places follow from `tailstock`, the foot rig and the model (not
## saved; sole_pallets.gd).
func capture() -> Dictionary:
	return {"version":SAVE_SHAPE,"assembly":active_assembly,"receiver":receiver,"slot":receiver_slot,"index_x":index_x,"travel_z":travel_z,"tilt_deg":tilt_deg,"rise_m":rise_m,
		"roll_deg":roll_deg,"roll_height_m":roll_height_m,"clamps":release/5.0,"engaged":engaged,"headstock":"gripping" if headstock>=.5 else "parked",
		"tailstock":tailstock_state() if tailstock_state()!="moving" else _tail_rest(),"gallery_l":GALLERY_STOPS[clampi(roundi(gallery_l),0,2)],"gallery_r":GALLERY_STOPS[clampi(roundi(gallery_r),0,2)]}

## A fork or carriage let go mid-way saves at the stop it is nearest.
func _tail_rest() -> String:
	var q: Dictionary=spec.tailstock.quill
	if not tail_latched:return "lowered" if tail_carriage<.5 else "open"
	return "hold" if tail_quill<(float(q.hold)+float(q.engaged))/2 and game.model.milestone(active_assembly,"structural_ready") else "engaged"

func validate(data: Variant, candidate: AssemblyModel = null, world: Dictionary = {}) -> Array[String]:
	if not Codec.same_keys(data,capture().keys()) or data.version!=SAVE_SHAPE:return ["Invalid leg rig snapshot."]
	var model: AssemblyModel=game.model if candidate==null else candidate
	if data.assembly not in LEGS or data.receiver!=receiver or data.slot!=data.assembly:return ["Unknown leg rig destination or load."]
	if not data.engaged is bool:return ["Invalid leg rig support state."]
	for field in ["index_x","travel_z","tilt_deg","rise_m","roll_deg","roll_height_m","clamps"]:
		if not Codec.number(data[field],360):return ["Invalid leg rig coordinates."]
	if data.headstock not in ["parked","gripping"] or data.tailstock not in ["open","engaged","hold","lowered"] or data.gallery_l not in GALLERY_STOPS or data.gallery_r not in GALLERY_STOPS:return ["Invalid leg rig mechanism state."]
	var state=_state_from(data)
	var lanes: Array=spec.lanes.values()
	if data.index_x<float(lanes.min())-EPS or data.index_x>float(lanes.max())+EPS or data.travel_z<float(spec.home_z)-EPS or data.travel_z>float(spec.bay_z)+EPS or data.tilt_deg<0 or data.tilt_deg>90 or data.rise_m<0 or data.rise_m>float(spec.dock_rise)+EPS:return ["Leg rig joint exceeds its range."]
	if data.roll_deg<0 or data.roll_deg>180 or data.roll_height_m<0 or data.roll_height_m>_lift_max()+EPS or data.clamps<0 or data.clamps>1:return ["Holder construction joint out of range."]
	var table: bool=on_table(data)
	var at_build: bool=at_station(data)
	if data.tailstock=="lowered" and not at_build:return ["The foot clamp lift is down only at the build station."]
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
	jog="";jog_done=false;drag={};table_goal=-1.0;service_goal=-1.0;head_goal=-1.0;tail_plan=[];tail_stroke="";gallery_goal={};quill_goal=-1.0;jog_rate=1.0
	tower_run=0;taking_off=false
	# Clamps part-way run on to the nearer end, where kit_value has their handle.
	if release>0 and release<5:service_goal=0.0 if release<2.5 else 5.0
	blocked_reason="";_sync_moving();_pose()
