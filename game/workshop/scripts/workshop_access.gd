extends "res://scripts/equipment.gd"
## Player-operated independent gantry fronts. Fingers retract before wing swing; rear
## guards collapse, inner leaves fold upward, then outer leaves rise. Every
## front can reverse at any intermediate phase. The gantry's access
## platforms deliberately clip through loose parts and players instead of
## sweeping for clearance (user decision, 2026-10-26): a whole-route sweep
## stalled each delivery for ~0.4 s. Retained lower decks still carry riders;
## the upper rope leaves wait until nobody is aboard and their ropes are recalled.
## A front counts as open from the moment its leaves start to open, and as closed
## from the moment they start to close (user decision, 2026-12-19): the manual
## ticks, and machines may cross the swinging leaves, as the motion starts.
const Codec = preload("res://scripts/pose_codec.gd")
## One control station per level (models/gantry-button): a mushroom button and a
## mimic display whose leaves show the front in plan view, across when closed
## and raised when open, following the leaves live.
const StationModel = preload("res://assets/gantry-button.glb")
const PRESS_TRAVEL = .012
const PRESS_TIME = .2
## The head's aim point, ahead of the button origin, in station metres.
const HEAD = Vector3(0,0,.108)
var blockout: Node3D
var spec: Dictionary
var channels: Dictionary = {}
const FRONTS = {"upper":["20.6"],"lower":["8.4","rear"]}
const MANUAL_COMMANDS = ["upper_open","upper_close","lower_open","lower_close"]
var moving = false
var blocked_reason = ""
## Per front: button, rest, head, lamp, leaves, press, sound, shown (the
## phase the leaves last drew).
var stations: Dictionary = {}
## Fronts whose trip is held (rope, rider, occupant), as front: true.
var held_fronts: Dictionary = {}
var _lamps: Dictionary = {}
## Moving blockout groups of each front, for the machine sweeps.
var front_groups: Dictionary = {"upper":[],"lower":[]}

func setup(workshop: Node3D, geometry: Node3D) -> void:
	game = workshop;blockout = geometry;spec = geometry.spec.access
	equipment_id = "workshop_access"
	for level in spec.levels:channels[str(level)] = {"value":0.0,"goal":0.0}
	channels["rear"] = {"value":0.0,"goal":0.0}
	for id in blockout.spec.groups:
		var record: Dictionary = blockout.spec.groups[id]
		if not record.has("joint") or record.joint == "clamp":continue
		front_groups["upper" if str(record.get("level","")) in FRONTS.upper else "lower"].append(id)
	_make_upper_controls()
	_pose()

## A station saddle-clamped on the guard rail of each fixed left hinge apron,
## beside the left lift. It stands over the rail, so nothing stands on the
## walkway, and faces the apron with the robot and the near wing beyond it; its
## display turns toward the lift doorway.
func _make_upper_controls() -> void:
	if not blockout.spec.has("elevators"):return
	var origin=Codec.to_vector(blockout.spec.elevators.left.origin)
	var colours := {"green":Color("7fd47a"),"red":Color("e0402f"),"dark":Color("2a2f33")}
	for state in colours:
		var lens=StandardMaterial3D.new();lens.albedo_color=colours[state];lens.roughness=.3
		if state!="dark":lens.emission_enabled=true;lens.emission=colours[state];lens.emission_energy_multiplier=.75
		_lamps[state]=lens
	for row in [["lower","LOWER GANTRY",8.4],["upper","UPPER GANTRY",20.6]]:
		var bank=StaticBody3D.new();add_child(bank)
		# The rail's apron-side face, on the deck: the model's origin.
		bank.position=Vector3(origin.x+2.02,row[2],origin.z-.75)
		var model: Node3D=StationModel.instantiate();bank.add_child(model)
		var display: Node3D=model.get_node("Display")
		# The enclosure stands on the rail top; the display head swivels on it.
		for member in [[Transform3D(Basis(),Vector3(0,1.26,-.04)),Vector3(.34,.32,.20)],[display.transform*Transform3D(Basis(),Vector3(0,.087,-.005)),Vector3(.31,.18,.08)]]:
			var shape=CollisionShape3D.new();shape.shape=BoxShape3D.new();shape.shape.size=member[1];shape.transform=member[0];bank.add_child(shape)
		var label=Label3D.new();bank.add_child(label);label.position=Vector3(0,1.1675,.0605)
		label.text=row[1];label.font_size=32;label.pixel_size=.0008;label.outline_size=0;label.modulate=Color("c8cec4")
		var button: MeshInstance3D=model.get_node("Button")
		button.set_meta("control_bank",bank)
		bank.set_meta("button_faces",[button,display.get_node("Housing")])
		var sound=AudioStreamPlayer3D.new();sound.stream=_clunk_stream();sound.unit_size=4;bank.add_child(sound);sound.position=button.position
		var head: Vector3=bank.to_global(button.position+HEAD) if is_inside_tree() else transform*bank.transform*(button.position+HEAD)
		stations[row[0]]={"button":button,"rest":button.position,"head":head,"lamp":model.get_node("Lamp"),
			"leaves":[display.get_node("LeafLeft"),display.get_node("LeafRight")],"press":0.0,"sound":sound,"shown":-1.0}
	_show_stations()

## The button toggles: Open while the front is shut or closing, Close while it is
## open or opening, so a press mid-travel reverses it. A held Open (a clipped
## rope, a leaf rider) keeps offering Open and its manual cue: once the cause
## is gone, one more press sends it. A held Close offers Open, the way out when
## the crane's cables hold it.
func button_action(front: String) -> String:
	return front+("_open" if channels[FRONTS[front][0]].goal==0.0 or held_fronts.has(front) else "_close")

func controls() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	for front in stations:
		var action := button_action(front)
		result.append(control_entry(stations[front].button,action,manual_subject({"command":action})+" · "+command_label(action),.11,{"point":stations[front].head}))
	return result

## How far the front is from closed (0) to open (1).
func front_phase(front: String) -> float:
	var total := 0.0
	for key in FRONTS[front]:total+=channels[key].value
	return total/FRONTS[front].size()

func _front_moving(front: String) -> bool:
	return FRONTS[front].any(func(key):return not is_equal_approx(channels[key].value,channels[key].goal))

## Green at a stop, dark while the leaves move, red while the trip is held
## (language.md: red is held up). A refused press keeps its reason on the
## prompt and leaves the lamp alone.
func lamp_state(front: String) -> String:
	if held_fronts.has(front):return "red"
	return "dark" if _front_moving(front) else "green"

## Leaves, press stroke and lamp follow the live state; each is written only
## when it changes.
func _show_stations(delta: float = 0.0) -> void:
	for front in stations:
		var station: Dictionary=stations[front]
		var phase := front_phase(front)
		if phase!=station.shown:
			station.shown=phase
			station.leaves[0].rotation.z=PI/2*phase
			station.leaves[1].rotation.z=-PI/2*phase
		if station.press>0.0:
			station.press=maxf(0.0,station.press-delta)
			var stroke := minf(1.0,(PRESS_TIME-station.press)/.04)*minf(1.0,station.press/.08)
			station.button.position=station.rest-Vector3(0,0,PRESS_TRAVEL*stroke)
		var lens: Material=_lamps[lamp_state(front)]
		if station.lamp.material_override!=lens:station.lamp.material_override=lens

func _pressing() -> bool:
	for front in stations:
		if stations[front].press>0.0:return true
	return false

func _press(front: String) -> void:
	stations[front].press=PRESS_TIME
	if stations[front].sound.is_inside_tree():stations[front].sound.play()

## A short metallic click over a low thump: the button bottoming out.
static func _clunk_stream() -> AudioStreamWAV:
	var samples = PackedFloat32Array();samples.resize(5512)
	for i in samples.size():
		var t := float(i)/22050.0
		samples[i] = (.55*sin(TAU*95*t)*exp(-t*28)+.35*sin(TAU*1840*t)*exp(-t*160)+.2*sin(TAU*3120*t)*exp(-t*220))*minf(1,t*900)*.5
	var stream = AudioStreamWAV.new();stream.format = AudioStreamWAV.FORMAT_16_BITS;stream.mix_rate = 22050
	var bytes = PackedByteArray();bytes.resize(samples.size()*2)
	for i in samples.size():bytes.encode_s16(i*2,int(clampf(samples[i],-1,1)*32767))
	stream.data = bytes
	return stream

func frames_at(values: Dictionary) -> Dictionary:
	var result = {}
	for id in blockout.spec.groups:
		var record: Dictionary = blockout.spec.groups[id]
		if not record.has("joint") or record.joint == "clamp":continue
		var frame: Transform3D = blockout.authored_pose(record)
		var p: float = values.get(str(record.get("level",0)),0.0)
		var r: float = values.get("rear",0.0)
		match record.joint:
			"wing":frame.basis *= Basis(Vector3.UP,deg_to_rad(90)*clampf((p-.25)/.75,0,1)*(1 if record.side=="left" else -1))
			"finger":
				var extended = 1-clampf(p/.25,0,1)
				frame.origin.z += record.extension*extended*(1 if record.side=="left" else -1)
			"gate":
				# Stow inboard behind the closed wing, preserving the measured
				# outboard crane-line bypass. Close before the deck unlocks.
				frame.origin.x += record.stow_x*(1-clampf(p/.02,0,1))
			"rear_guard":frame.basis = frame.basis.scaled(Vector3(1,lerpf(1,.07,clampf(r/.15,0,1)),1))
			"rear_inner":frame.basis *= Basis(Vector3.BACK,PI*clampf((r-.15)/.45,0,1))
			"rear_outer":frame.basis *= Basis(Vector3.BACK,PI/2*clampf((r-.6)/.4,0,1))
		result[id] = frame
	return result

func values() -> Dictionary:
	var result = {}
	for key in channels:result[key] = channels[key].value
	return result

func _front_at(front: String, target: float) -> bool:
	if not FRONTS.has(front):return false
	for key in FRONTS[front]:
		if not channels.has(key) or not is_equal_approx(channels[key].value,target) or not is_equal_approx(channels[key].goal,target):return false
	return true

## Fully at an end stop and settled.
func front_open(front: String) -> bool:return _front_at(front,1.0)
func front_closed(front: String) -> bool:return _front_at(front,0.0)

## Open, or opening and already moving: open for the manual and for passage.
## A trip still held at its start (rope, leaf rider) has not opened anything.
func front_opened(front: String) -> bool:
	return FRONTS.has(front) and FRONTS[front].all(func(key):return channels[key].goal==1.0) and FRONTS[front].any(func(key):return channels[key].value>0.0)

## Closed, or closing and already moving. Closing restores the leaves as
## obstacles at once; Close itself is refused while anything occupies the front.
func front_shut(front: String) -> bool:
	return FRONTS.has(front) and FRONTS[front].all(func(key):return channels[key].goal==0.0) and FRONTS[front].any(func(key):return channels[key].value<1.0)

## Solids of fronts that are opening but not yet open. Machine sweeps ignore
## them, so a crane or rig may pass the swinging leaves.
func opening_rids() -> Array[RID]:
	var ids: Array = []
	for front in FRONTS:
		if front_opened(front) and not front_open(front):ids.append_array(front_groups[front])
	var result: Array[RID] = []
	if not ids.is_empty():result = blockout.rids_for_groups(ids)
	return result

func _occupant_error(front: String) -> String:
	for equipment in game.equipment.all():
		var occupant: String=equipment.gantry_occupant(front)
		if not occupant.is_empty():return "Move the %s out of the gantry before closing the %s." % [occupant,manual_subject({"command":front+"_close"}).to_lower()]
	return ""

func action_error(action: String) -> String:
	if action not in MANUAL_COMMANDS:return "Unknown access control."
	if game.paused:return "Resume the workshop before moving access platforms."
	return _occupant_error(action.get_slice("_",0)) if action.ends_with("_close") else ""

func request(action: String) -> String:
	var error = action_error(action)
	if not error.is_empty():return error
	var rope = game.equipment.get_equipment("rope_access")
	if action.begins_with("upper_") and rope!=null:rope.stow_free_front()
	var front := action.get_slice("_",0)
	for key in FRONTS[front]:channels[key].goal=1.0 if action.ends_with("_open") else 0.0
	moving=channels.values().any(func(channel):return not is_equal_approx(channel.value,channel.goal))
	_update_holds()
	# Only the player's own press moves the mushroom; a remote request (the
	# crane ride's switch, stage setup) leaves it still and only the display moves.
	var aimed: Variant=game.get("target")
	if stations.has(front) and aimed is Dictionary and aimed.get("controller")==self and aimed.get("action")==action:_press(front)
	_show_stations()
	return ""

func manual_commands() -> Array:return MANUAL_COMMANDS
func command_label(action: String, _task: String = "") -> String:return "Open" if action.ends_with("_open") else "Close"
func manual_subject(objective: Dictionary) -> String:return "Upper gantry" if str(objective.get("command","")).begins_with("upper_") else "Lower gantry"
## Each gantry's panel stands on its own level, in view of what it moves.
func manual_hint(objective: Dictionary) -> String:
	return ("20.6" if str(objective.get("command","")).begins_with("upper_") else "8.4")+" m, left lift"
## OPEN and CLOSE tick as the leaves start to move.
func manual_state() -> Dictionary:
	return {"upper_open":front_opened("upper"),"upper_closed":front_shut("upper"),"lower_open":front_opened("lower"),"lower_closed":front_shut("lower")}
func manual_effect(objective: Dictionary) -> Dictionary:
	var command: String=objective.get("command","")
	if command not in MANUAL_COMMANDS:return {}
	# Opening and closing are opposite end states; each clears the other so a
	# page that opens then closes a front never expects both at once.
	var front: String=command.get_slice("_",0)
	return {front+"_open":command.ends_with("_open"),front+"_closed":command.ends_with("_close")}

## At rest with no press in flight, nothing is written.
func physics(delta: float) -> void:
	if game.paused or not (moving or not held_fronts.is_empty() or _pressing()):return
	if moving:_travel(delta)
	else:held_fronts.clear()
	_show_stations(delta)

## Which fronts' trips are held now, and the reason shown for the first.
func _update_holds() -> void:
	held_fronts.clear();blocked_reason=""
	if not moving:return
	var upper_error = rope_motion_error()
	var lower_error = _occupant_error("lower") if channels["8.4"].goal<channels["8.4"].value else ""
	if not upper_error.is_empty():held_fronts.upper=true
	if not lower_error.is_empty():held_fronts.lower=true
	blocked_reason=upper_error if not upper_error.is_empty() else lower_error

func _travel(delta: float) -> void:
	_update_holds()
	var next = values()
	for key in channels:
		if key=="20.6" and held_fronts.has("upper"):continue
		if key in FRONTS.lower and held_fronts.has("lower"):continue
		next[key] = move_toward(channels[key].value,channels[key].goal,delta/spec.duration)
	for key in channels:channels[key].value = next[key]
	_pose()
	moving = channels.values().any(func(channel):return not is_equal_approx(channel.value,channel.goal))

## Check current occupancy before moving the leaves, independent of the crane's
## later physics tick. A stopped crane can still have cables through the opening.
func rope_motion_error() -> String:
	var channel: Dictionary = channels.get("20.6",{})
	if channel.is_empty() or is_equal_approx(channel.value,channel.goal):return ""
	if channel.goal<channel.value:
		var occupied = _occupant_error("upper")
		if not occupied.is_empty():return occupied
	var rope = game.equipment.get_equipment("rope_access")
	if rope!=null and not rope.front_ropes_clear():return rope.LEAF_REASON
	var crane=game.equipment.get_equipment("service_crane")
	if channel.goal<channel.value and crane!=null and crane.has_method("upper_crossing_occupied") and crane.upper_crossing_occupied():
		return "Wait for the crane cables to clear the upper gantry."
	var floor=EquipmentRegistry.rider_floor(game)
	if floor!=null:
		for side in ["left","right"]:
			var leaf: Node=blockout.groups.get("wing_"+side+"_20.6")
			if leaf!=null and (floor==leaf or leaf.is_ancestor_of(floor)):
				return "Step off the upper gantry before it moves."
	return ""

func _pose() -> void:
	blockout.apply_frames(frames_at(values()))

func busy_reason(subject: String) -> String:
	return "Wait for the shared work platforms to lock." if moving and subject in ["rail","crane","workshop_access"] else ""

func status_text() -> String:
	if not blocked_reason.is_empty():return blocked_reason
	return "Gantry fronts"+(" · moving" if moving else " · stopped")

func capture() -> Dictionary:
	return {"version":2,"channels":channels.duplicate(true),"moving":moving}

func validate(data: Variant, _candidate: AssemblyModel = null, _world: Dictionary = {}) -> Array[String]:
	if not Codec.same_keys(data,["version","channels","moving"]) or data.version!=2:return ["Invalid access-platform snapshot."]
	if not data.moving is bool:return ["Invalid access-platform motion."]
	if not Codec.same_keys(data.channels,channels.keys()):return ["Access-platform identities changed."]
	for key in channels:
		var channel: Variant = data.channels[key]
		if not Codec.same_keys(channel,["value","goal"]):return ["Invalid platform phase."]
		for field in ["value","goal"]:
			if not Codec.number(channel[field]) or channel[field]<0 or channel[field]>1:return ["Platform phase out of range."]
		if channel.goal not in [0.0,1.0]:return ["Invalid front goal."]
	if data.channels["8.4"]!=data.channels.rear:return ["Lower gantry channels disagree."]
	if data.moving!=data.channels.values().any(func(channel):return not is_equal_approx(channel.value,channel.goal)):return ["Front motion disagrees with its phases."]
	return []

func apply(data: Dictionary) -> void:
	if not validate(data).is_empty():return
	channels = data.channels.duplicate(true);moving = data.moving
	blocked_reason = "";held_fronts.clear();_pose()
	for front in stations:
		stations[front].press=0.0;stations[front].shown=-1.0;stations[front].button.position=stations[front].rest
	_show_stations()
