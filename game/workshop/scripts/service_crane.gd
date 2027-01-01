extends "res://scripts/equipment.gd"
## Canonical LG-120 handling. Robot inventory never owns a cable endpoint.
## Model ownership: rack -> crane -> leg. Assistance remains a contact, not an owner.
signal changed
const Sweep = preload("res://scripts/motion_sweep.gd")
const Layout = preload("res://scripts/hangar_layout.gd")
const Codec = preload("res://scripts/pose_codec.gd")
const CraneRoute = preload("res://scripts/crane_route.gd")
const CraneSave = preload("res://scripts/crane_save.gd")
const PlayerNames = preload("res://scripts/player_names.gd")
const VERSION = 2
# Each removable adapter hangs outside the bell at x ±433 mm. At the
# magnet switch its tongue reaches in to x ±335, bearing on BOTH steel
# LG-453 ears where the chamber joins the bell. Retract before lifting away.
const FLANGE_BAR := Vector3(.019,.5895,.040)
const FLANGE_TOE := Vector3(.0885,.036,.040)
const BAR_DROP := .045+FLANGE_BAR.y/2
const TOE_DROP := .045+FLANGE_BAR.y-FLANGE_TOE.y/2
const TOE_REACH := (FLANGE_BAR.x+FLANGE_TOE.x)/2
var shoes := {}
var tongues := {}
var END_IDS: Array = []
var POINT_IDS: Array = []
var points: Array[Vector3] = []
var load_owner: String
var slot: String
var secured_milestone: String
var fastener_slots: Array = []
var park_position: Vector3
var approach_offset: Vector3
const STATIONS = ["source","receiver","park"]
const TITLES = {"source":"Limb Bay","receiver":"Limb Bay","park":"Parking bay"}
const MANUAL_COMMANDS = ["pickup","down","up","go:source","go:receiver","go:park","connect","detach","ride_call","ride_pickup","ride_engage","ride_carry","ride_land","ride_seat","ride_release","ride_clear"]
var up_y: float
var layout: Layout
var config: Dictionary
var support = "crane_rigging"
var source_support = "leg_spar_rack"
var uid = "LG-120__001"
var source_pose: Transform3D
var receiver_pose: Transform3D
var route: Array[Transform3D] = []
var excluded: Array[RID] = []
var station = "park"
var raised = true
var motion = ""
var progress: float = 0.0
var moving = false
# Load path is derived from station, motion and progress; never a saved waypoint.
var path: float:
	get:return _path(station,raised,motion,progress)
var endpoints: Dictionary = {}
var load_body: PhysicsBody3D
## The load's sweep geometry (load_geometry), reused until it changes.
var _geometry := Sweep.RigidGeometry.new()
var stock_bodies: Dictionary = {}
var beam: Node3D
var rig_bar: Node3D
var rig_size: Vector3
var rig_center = 1.7
var end_nodes: Dictionary = {}
var cables: Dictionary = {}
var markers: Dictionary = {}
var mast_cable: MeshInstance3D
## The one control on the floor: crane_teleporter.gd, its button, and the point
## on it the player aims at.
var teleporter: Node3D
var console_node: MeshInstance3D
var console_hand: Node3D
## A press shows before the cut: the button goes down and the lamps flare for
## this long, then the player stands on the crane platform.
const SEND_SECONDS = .25
## How often the button's light looks again at whether E would work.
const LOOK_SECONDS = .1
## Seconds left of a press, 0 with none under way.
var sending := 0.0
var _look_in := 0.0
var _from_anywhere := false
## The rider platform on the hook; it drives the beam on ridden routes.
var ride: Node3D

var tasks: Dictionary = {}
var task = ""
var assembly_payload = false
var receiver_support = ""
# Routes are hidden: an empty crane serves the first ready load in crane.order, and
# travels to it from its current beam pose.
var travel_from: Variant = null
## with_route_memo(): the shared next route while a scope is open.
var _route_memo: Variant = null
var _route_memo_depth := 0
## Set when the crane lowers a load onto a rig or connection. The magnetic
## connectors then release themselves as soon as detaching is allowed: at once on
## a rig, or after the retaining hardware on a connection.
var release_pending = false
## _refresh_signature() at the last _refresh.
var _refresh_key: Array = []
var required_ends: int:
	get:return END_IDS.size()

var assisting: bool:
	get:return _installed() and attached_count() > 0

func setup(workshop: Node3D, scene_layout: Node3D, contract: Dictionary = {}) -> void:
	game = workshop;layout = scene_layout;config = contract;equipment_id = "service_crane"
	support = contract.get("support",support);source_support = contract.get("source_support",source_support);uid = contract.get("uid",uid)
	var crane_spec: Dictionary = preload("res://scripts/hangar_layout.gd").layout().crane
	tasks = crane_spec.tasks;task = crane_spec.task
	_configure_task(contract)
	_make_load();_make_rig();_make_console(contract.console_position,contract.get("console_yaw",0.0))
	ride = preload("res://scripts/crane_ride.gd").new();add_child(ride);ride.setup(self)
	# The platform's upper gantry switch works the workshop access gantry.
	performs_for = ["workshop_access"]
	game.model.changed.connect(_refresh)
	game.model.changed.connect(_geometry.invalidate)
	_refresh()


func _configure_task(contract: Dictionary) -> void:
	config=contract
	var spec: Dictionary = contract.spec
	support = spec.support;source_support = spec.source_support;uid = spec.load_uid
	load_owner = spec.owner;slot = spec.slot;secured_milestone = spec.secured.milestone
	assembly_payload=spec.get("payload","")=="assembly";receiver_support=spec.get("receiver_support","")
	fastener_slots = [] if secured_milestone.is_empty() else game.runtime.definition(load_owner).milestones[secured_milestone].filter(func(sid):return sid != slot)
	# A receiver may already carry its own pilot and fastening hardware.
	# Only the screws added to the landed part count towards retention.
	if spec.secured.has("after"):
		var fitted: Array = game.runtime.definition(load_owner).milestones[spec.secured.after]
		fastener_slots = fastener_slots.filter(func(sid):return sid not in fitted)
	END_IDS = spec.endpoint_ids.duplicate();POINT_IDS = spec.magnetic_points.keys();points.clear();endpoints.clear()
	for id in END_IDS:endpoints[id] = {"state":"stowed","point":""}
	for id in POINT_IDS:points.append(AssemblyRuntime.vec(spec.magnetic_points[id]))
	up_y = spec.up_y;park_position = AssemblyRuntime.vec(spec.park_position)
	approach_offset = -AssemblyRuntime.vec(spec.approach.axis)*spec.approach.distance
	source_pose = contract.source_pose;receiver_pose = contract.receiver_pose
	route.assign(contract.route);excluded.assign(contract.get("excluded",[]))

func _make_load() -> void:
	load_body = _stock_body(uid)
	for spec in tasks.values():_stock_body(spec.load_uid)

func _stock_body(item_uid: String) -> PhysicsBody3D:
	if stock_bodies.has(item_uid):return stock_bodies[item_uid]
	if game.model.assemblies.has(item_uid):
		stock_bodies[item_uid]=game.runtime.node(item_uid)
		# Supported assemblies follow explicit poses. Kinematic targets only reach
		# Jolt on the next physics tick, leaving same-tick collision queries stale.
		for owner in game.runtime.descendants(item_uid):
			var body=game.runtime.node(owner)
			if body is AnimatableBody3D:PhysicsServer3D.body_set_mode(body.get_rid(),PhysicsServer3D.BODY_MODE_STATIC)
			body.force_update_transform();PhysicsServer3D.body_set_state(body.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM,body.global_transform)
		return stock_bodies[item_uid]
	var body = AnimatableBody3D.new();body.name = "CraneLoad_"+item_uid
	body.sync_to_physics = false;body.collision_layer = PhysicsLayers.LOOSE_PARTS;body.collision_mask = 0;add_child(body)
	body.set_meta("equipment_item_uid",item_uid);body.add_child(game._mesh(item_uid))
	var source: Dictionary = game.source[game.source_uid(item_uid)]
	for record in SolidHandling.authored_shapes(game.model.definitions.parts[game.model.items[item_uid].kind].get("collision_shapes",[]),source.mesh.get_aabb()):
		var shape = CollisionShape3D.new();shape.shape = record.shape;shape.transform = record.transform;body.add_child(shape)
	stock_bodies[item_uid] = body
	return body

const Finish = preload("res://scripts/crane_finish.gd")

func _member(parent: Node3D, kind: String) -> MeshInstance3D:
	var part := MeshInstance3D.new()
	part.mesh = Finish.mesh(kind)
	parent.add_child(part)
	return part

func _make_rig() -> void:
	var green = game.material(Color("7cc7a7"),.25)
	beam = Node3D.new();beam.name = "LoweredMagneticBeam";add_child(beam)
	rig_bar = Node3D.new();rig_bar.name = "Spreader";beam.add_child(rig_bar)
	for member in ["Left","Right","Front","Back","Cross"]:
		_member(rig_bar,"long" if member in ["Left","Right"] else "across").name = member
	_configure_rig_bar()
	var all_ends: Array=END_IDS.duplicate();var all_points: Array=POINT_IDS.duplicate()
	for spec in tasks.values():
		for id in spec.endpoint_ids:
			if id not in all_ends:all_ends.append(id)
		for id in spec.magnetic_points:
			if id not in all_points:all_points.append(id)
	for id in all_ends:
		var end = _member(self,"magnet");end.name = id;end_nodes[id] = end
		shoes[id] = game.box(end,Vector3.DOWN*BAR_DROP,FLANGE_BAR,game.material(Color("caa761"),.6))
		shoes[id].name = "FlangeAdapter"
		tongues[id] = game.box(end,Vector3.ZERO,FLANGE_TOE,game.material(Color("7b8286"),.8))
		tongues[id].name = "FlangeTongue"
		cables[id] = _member(self,"cable")
	for id in all_points:
		var marker = game.box(self,Vector3.ZERO,Vector3(.17,.012,.17),green);marker.name = id;markers[id] = marker
	mast_cable = _member(self,"mast")

func _make_console(at: Vector3, yaw: float) -> void:
	teleporter = preload("res://scripts/crane_teleporter.gd").new();add_child(teleporter);teleporter.setup(at,yaw)
	console_node = teleporter.button;console_hand = teleporter.hand

## The task's receiver, which takes the load at its own connection.
func _guide() -> CraneParticipant:
	return game.equipment.get_equipment(config.spec.guided_receiver) as CraneParticipant if config.spec.has("guided_receiver") else null
## The task's rig adapter, which shapes the rig over the load.
func _adapter() -> CraneParticipant:
	return game.equipment.get_equipment(config.spec.rig_adapter) as CraneParticipant if config.spec.has("rig_adapter") else null
## The stations holding the load on the source and receiving supports.
func _source_station() -> CraneParticipant:
	return game.equipment.get_equipment(config.spec.source_equipment) as CraneParticipant if config.spec.has("source_equipment") else null
func _receiver_station() -> CraneParticipant:
	return game.equipment.get_equipment(config.spec.receiver_equipment) as CraneParticipant if config.spec.has("receiver_equipment") else null
## Whoever shapes the rig over the load: the adapter, else the receiver.
func _rig_participant() -> CraneParticipant:
	var adapter := _adapter()
	return adapter if adapter != null else _guide()
func _guided_live() -> bool:
	var guide=_guide()
	return guide!=null and guide.active and station=="receiver" and not raised and motion.is_empty()

func hand_payload() -> String:
	for id in END_IDS:
		if endpoints[id].state == "held":return id
	return ""

static func snapshot_has_hand_payload(data: Dictionary) -> bool:
	for end in data.get("endpoints",{}).values():
		if end is Dictionary and end.get("state","") == "held":return true
	return false

func attached_count() -> int:
	var count = 0
	for end in endpoints.values():
		if end.state == "attached":count += 1
	return count

func save_version() -> int:return VERSION

func controls() -> Array[Dictionary]:
	var entries: Array[Dictionary] = console_entries()
	if ride != null:entries.append_array(ride.controls())
	if raised or not motion.is_empty() or station == "park":return entries
	for id in END_IDS:
		var state: String = endpoints[id].state
		if state == "held":continue
		entries.append(control_entry(end_nodes[id],("detach:" if state == "attached" else "pick:")+id,("Detach" if state == "attached" else "Pick up")+" "+config.spec.get("endpoint_labels",{}).get(id,"magnetic connector")+" · E",.16,{"point":end_nodes[id].global_position,"input":"pickup","allowed":[load_body,receiver_mating_body()],"allow_body_hit":true}))
	if not hand_payload().is_empty():
		for id in POINT_IDS:
			entries.append(control_entry(markers[id],"attach:"+id,"Attach magnetic connector · click",.20,{"point":handle_position(id),"input":"place","allowed":[load_body,receiver_mating_body()],"allow_body_hit":true}))
	return entries

## The console's one control: the player stands on the crane platform, wherever
## it hangs (user, 2026-12-24).
func console_entries() -> Array[Dictionary]:
	return [control_entry(console_node,"ride:teleport","Crane teleporter",.28,{"point":console_hand.global_position,"input":"use","verb":command_label("ride_call"),"success_toast":false})]

## A machine stopped by the crane sends the player to the teleporter that takes it away (refusal.gd).
func way_controls(way: Array) -> Array[Dictionary]:
	if way == ["ride:teleport"]:return console_entries()
	# With the platform's controls in hand, Operate would only take them away again.
	return super(way).filter(func(entry):return entry.action != "ride:operate" or not ride.controls_ui.is_open)

## E at the button. A second one while it goes down adds nothing.
func _press_teleporter() -> String:
	if sending > 0:return ""
	var error: String = ride.action_error("teleport")
	if error.is_empty():sending = SEND_SECONDS;teleporter.pressed = true
	return error

## What refuses the teleporter wherever the player stands: a press they were
## given still sends them when they have stepped off the pad in it.
func _way_error() -> String:
	_from_anywhere = true
	var error: String = ride.action_error("teleport")
	_from_anywhere = false
	return error

func _teleporter_physics(delta: float) -> void:
	if sending > 0:
		sending = maxf(0,sending-delta)
		if sending == 0:
			teleporter.pressed = false
			var error := Refusal.asked(_way_error)
			if error.is_empty():ride.teleport()
			else:game.hud.tell(error)
	_look_in -= delta
	if _look_in <= 0:
		_look_in = LOOK_SECONDS
		if not with_route_memo(_way_error).is_empty():teleporter.state = teleporter.State.REFUSED
		else:teleporter.state = teleporter.State.READY if console_access_error().is_empty() else teleporter.State.IDLE
	teleporter.physics(delta)

func console_access_error() -> String:
	if _from_anywhere:return ""
	if game.camera.global_position.distance_to(console_hand.global_position)>game.REACH:return Refusal.CLOSER
	if not game._visible(console_hand.global_position,[]):return Refusal.UNSEEN
	return ""

func _interaction_error(point: Vector3, allowed: Array = []) -> String:
	if game.camera.global_position.distance_to(point)>game.REACH:return Refusal.CLOSER
	if not game._visible(point,allowed,true):return Refusal.UNSEEN
	return ""

func manual_target(objective: Dictionary) -> Variant:
	return ride.manual_target() if ride != null and str(objective.get("command","")).begins_with("ride_") else null

func manual_control_entries(objective: Dictionary) -> Array[Dictionary]:
	var op := str(objective.get("op",""))
	var result: Array[Dictionary] = []
	# Ridden steps cue the platform's own controls, or the console while the
	# platform is out of the player's reach.
	if op=="operate":
		var command := str(objective.get("command",""))
		if ride != null and command.begins_with("ride_") and command != "ride_call":
			var barring: Array[Dictionary] = game.equipment.answer_controls(ride.held_up())
			return barring if not barring.is_empty() else ride.manual_control_entries(command)
		return console_entries() if command == "ride_call" and not game.paused else result
	for entry in controls():
		var action := str(entry.action)
		var matches := (op=="connect" and (action.begins_with("pick:") or action.begins_with("attach:"))) or (op=="detach" and action.begins_with("detach:"))
		if not matches:continue
		if op=="detach" and objective.has("point") and endpoints[action.get_slice(":",1)].point!=str(objective.point):continue
		if action_error(action).is_empty():result.append(entry)
	return result

## A platform switch hanging out of the player's reach hands its cue for another
## machine (the upper gantry) to the console.
func cue_entry(entry: Dictionary) -> Dictionary:
	return console_entries()[0] if ride != null and ride.out_of_reach() else entry

func manual_commands() -> Array:return MANUAL_COMMANDS

## The single player wording for a crane command. Places come from the route:
## the console's prompt shows "ride_call" as is; the manual prefixes "Crane teleporter: ".
func command_label(action: String, route: String = "") -> String:
	if action.begins_with("detach:"):return "Detach and stow the "+_point_label(action.get_slice(":",1),route)+" magnetic connector"
	match action:
		# The user's wording (2026-12-24).
		"ride_call":return "Teleport to crane"
		"ride_pickup":return "Ride the hook onto the "+str(tasks.get(route if not route.is_empty() else task,{}).get("title","load")).to_lower()
		# Requested by the user (2026-12-22): seat the hook, engage the magnets,
		# carry the load to where the ghost shows, then hold C.
		"ride_engage":return "Engage the magnets"
		"ride_carry":return "Carry the load into position"
		"ride_land":return "Hold C to land it"
		# Read as "Crane: Hold C to seat the …" on a seat objective.
		"ride_seat":return "Hold C"
		"ride_release":return "Release the magnets"
		"ride_clear":return "Fly clear of the "+Layout.place_title(place_of("receiver",route if not route.is_empty() else task)).to_lower()
		"down":return "Lower crane"
		"up":return "Raise crane"
		"connect":return "Attach magnetic connectors"
		"detach":return "Detach and stow magnetic connectors"
		"go:park":return "Move to "+TITLES.park
		"pickup":
			var key: String = route if not route.is_empty() else next_route()
			return "Move to "+Layout.place_title(place_of("source",key)) if not key.is_empty() else ""
	if action in ["go:receiver","go:source"]:return "Move to "+Layout.place_title(place_of(action.get_slice(":",1),route))
	return ""

## Endpoint labels win ("forward magnetic connector" → "forward"). Otherwise the
## point id supplies forward/aft, as core_front → forward.
func _point_label(point_id: String, route: String) -> String:
	var spec: Dictionary = {}
	var key: String = route if not route.is_empty() else str(task)
	if tasks.has(key) and tasks[key] is Dictionary:spec = tasks[key]
	elif config is Dictionary and config.get("spec",{}) is Dictionary:spec = config.spec
	var named := ""
	var point_labels: Dictionary = spec.get("point_labels",{}) if spec.get("point_labels") is Dictionary else {}
	if point_labels.has(point_id):named = str(point_labels[point_id])
	else:
		var ends: Dictionary = spec.get("point_ends",{}) if spec.get("point_ends") is Dictionary else {}
		var labels: Dictionary = spec.get("endpoint_labels",{}) if spec.get("endpoint_labels") is Dictionary else {}
		if ends.has(point_id) and labels.has(str(ends[point_id])):named = str(labels[ends[point_id]])
	if named.ends_with(" magnetic connector"):named = named.trim_suffix(" magnetic connector")
	if not named.is_empty():return named
	var id := point_id.to_lower()
	if "aft" in id or "rear" in id:return "aft"
	return "forward"

func manual_subject(objective: Dictionary) -> String:
	var command := str(objective.get("command",""))
	return "Crane" if objective.get("op","") in ["connect","detach"] or command.begins_with("ride_") and command != "ride_call" else "Crane teleporter"

func manual_state() -> Dictionary:
	var state := {"task":task,"station":station,"raised":raised,"attached":attached_count(),"loaded":attached_count()>0,"held":not hand_payload().is_empty(),"called":called(),"hooked":_hooked(),"over":_over_landing(),"clear":ride != null and ride.clear()}
	for id in POINT_IDS:state["point:"+str(id)] = _point_attached(str(id))
	return state

## The spreader sits on the waiting load's lifting points, or the load hangs on
## the magnets: a ridden pickup stays done from the snap until the release.
func _hooked() -> bool:
	if attached_count() > 0:return true
	if ride != null:return ride.docked()
	return station == "source" and not raised and motion.is_empty() and tasks.has(task) and _waiting(task)

## The carried load is over its landing, or on its way down to the seat.
func _over_landing() -> bool:
	if ride != null:return ride.over_landing()
	return attached_count() > 0 and station == "receiver"

## Whether the player was brought to the crane platform for this trip, and the
## hook has not been parked since.
func called() -> bool:
	return ride != null and ride.flying() or station != "park" or attached_count() > 0

func _point_attached(id: String) -> bool:
	for end in endpoints.values():
		if str(end.get("state","")) == "attached" and str(end.get("point","")) == id:return true
	return false

func manual_effect(objective: Dictionary) -> Dictionary:
	match objective.get("op",""):
		"connect":return {"attached":required_ends,"held":false}
		"detach":
			# One connector released: the others stay attached.
			if not str(objective.get("point","")).is_empty():return {"point:"+str(objective.point):false,"attached":required_ends-1,"held":false}
			return {"attached":0,"held":false}
	var action: String = objective.get("command","")
	match action:
		# Riding: the spreader seats on the lifting points, the magnets engage,
		# the load flies over its landing, then lands at the receiver.
		"ride_call":return {"task":objective.get("task",""),"called":true}
		# No station: the spreader stays hooked while the load flies and lands.
		"ride_pickup":return {"task":objective.get("task",""),"hooked":true}
		# On the magnets, however many: a guided core lets its forward one go.
		"ride_engage":return {"loaded":true,"held":false}
		"ride_carry":return {"over":true}
		"ride_land","ride_seat":return {"station":"receiver","raised":false}
		# The rider lets the landed load go with the platform's magnet switch.
		"ride_release":return {"attached":0,"held":false}
		# Where the next work needs the room the hook hangs in.
		"ride_clear":return {"clear":true}
		"pickup":return {"task":objective.get("task",""),"station":objective.get("at","source")}
		"down":return {"raised":false}
		# Raising after a delivery leaves the load behind: the connectors
		# released themselves once it was retained.
		"up":return {"raised":true,"attached":0,"held":false} if objective.get("released",false) else {"raised":true}
	if action.begins_with("go:"):return {"station":action.get_slice(":",1)}
	return {}

func manual_count(objective: Dictionary) -> Vector2i:
	return Vector2i(attached_count(),required_ends) if objective.get("op","")=="connect" else Vector2i(-1,-1)

## Transport evidence is derived from the actual load and route graph. A different
## selected task alone proves nothing: the old load must still be delivered.
func manual_proves(condition: Dictionary) -> bool:
	var route := str(condition.get("task",""))
	var phase := str(condition.get("phase",""))
	if not tasks.has(route):return false
	# Some receivers (the core guide) finish mounting after the crane lowers.
	if phase == "arrived" and task == route and station == "receiver" and not raised:return true
	if not _manual_delivered(route,[]):return false
	if phase == "arrived":return true
	if phase == "delivered":return true
	if phase not in ["released","parked","cleared"]:return false
	if task != route:return true
	if attached_count() != 0 or not hand_payload().is_empty():return false
	if phase == "released":return true
	if phase == "cleared":return ride != null and ride.clear()
	return station == "park" and raised and motion.is_empty()

func _manual_delivered(route: String, visited: Array) -> bool:
	if route in visited:return false
	visited = visited.duplicate();visited.append(route)
	var spec: Dictionary = tasks[route]
	var owner := str(spec.get("owner",""))
	var slot := str(spec.get("slot",""))
	if not slot.is_empty():
		return game.model.assemblies.has(owner) and not str(game.model.assemblies[owner].slots.get(slot,"")).is_empty()
	var load := str(spec.get("load_uid",""))
	if not game.model.assemblies.has(load):return false
	var assembly: Dictionary = game.model.assemblies[load]
	# Returning the proof tool to
	# its cradle must not reopen the completed ball page.
	if load=="socket_ball":
		var joint: String = spec.get("hand","")+"chest_turn"
		if game.model.assemblies.has(joint):
			var slots: Dictionary = game.model.assemblies[joint].slots
			if not str(slots.get("OR-754__CH002" if spec.has("hand") else "OR-754__CH001","")).is_empty():return true
			if spec.has("hand") and not game.model.milestone(joint,"cup_set"):return false
	if load.trim_prefix("left_") in ["socket_half_1","socket_half_2"] and game.model.milestone(load,"ready"):return true
	var receiver := str(spec.get("receiver_support",""))
	if not receiver.is_empty() and str(assembly.location) == "support:"+receiver:return true
	# The foot progresses from its dispatch rig into its specific leg.
	var follow := str(spec.get("follow_owner",""))
	if not follow.is_empty() and str(assembly.parent) == follow:return true
	# A load can have consecutive crane trips, e.g. store -> module rig -> robot.
	for next in tasks:
		var successor: Dictionary = tasks[next]
		if successor.has("trial"):continue
		if str(successor.get("load_uid","")) != load or receiver.is_empty() or str(successor.get("source_support","")) != receiver:continue
		if str(next) == task and (station != "park" or attached_count() > 0):return true
		if _manual_delivered(str(next),visited):return true
	return false

func action_error(action: String) -> String:
	if action.begins_with("ride:"):return ride.action_error(action.trim_prefix("ride:"))
	if game.paused:return Refusal.PAUSED
	if task.ends_with("trial_pull") and action=="up" and attached_count()>0:return "Ease the rope"
	if action in ["up","down","pickup","resume"] or action.begins_with("go:"):
		var braces=game.equipment.get_equipment("joint_restraints")
		if braces!=null and braces.moving:return "Wait for the brace"
	if action.begins_with("guide:"):
		return _guide().action_error(action.trim_prefix("guide:")) if _guided_live() else Refusal.LOWER_CRANE
	if action.begins_with("task:"):
		if action.get_slice(":",1) not in tasks:return "Unknown crane task."
		if station != "park" or not raised or not motion.is_empty() or attached_count()>0 or not hand_payload().is_empty():return "Park the crane"
		return ""
	if action == "stop":return ""  # a stop with nothing moving does nothing
	if action == "resume":return "" if not moving and not motion.is_empty() else "Nothing to resume"
	if action == "stow":return "" if not hand_payload().is_empty() else "Grab a magnet"
	if action.begins_with("pick:") or action.begins_with("detach:"):
		var id = action.get_slice(":",1)
		if not END_IDS.has(id):return "Unknown magnetic connector."
		if raised or not motion.is_empty() or station == "park":return Refusal.LOWER_CRANE
		if not hand_payload().is_empty():return Refusal.HANDS_FULL
		var error = game.hands.error(equipment_id)
		if not error.is_empty():return error
		if action.begins_with("pick:") and endpoints[id].state != "stowed":return "Magnet already attached"
		if action.begins_with("detach:"):
			var rule_error := _detach_rule_error(id)
			if not rule_error.is_empty():return rule_error
		return _interaction_error(end_nodes[id].global_position,[load_body,receiver_mating_body()])
	if action.begins_with("attach:"):
		var point = action.get_slice(":",1)
		if not POINT_IDS.has(point):return "Unknown magnet point."
		if hand_payload().is_empty():return "Grab a magnet"
		if config.spec.get("point_ends",{}).has(point) and config.spec.point_ends[point]!=hand_payload():return "Wrong magnet"
		if _guided_live():
			var guide_error: String=_guide().rig_error("attach",point)
			if not guide_error.is_empty():return guide_error
		if raised or not motion.is_empty() or station == "park":return Refusal.LOWER_CRANE
		var held_by: String = game.equipment.busy_reason("rig:"+load_owner,equipment_id)
		if not held_by.is_empty():return held_by
		if station == "receiver":
			var receiver_error = _receiver_error()
			if not receiver_error.is_empty():return receiver_error
		if station=="source" and not _waiting(task) or station=="receiver" and not _installed() and not _guided_live():return Refusal.LOAD_DOWN
		for end in endpoints.values():
			if end.point == point:return "Magnet already there"
		return _interaction_error(handle_position(point),[load_body,receiver_mating_body()])
	if not motion.is_empty():return Refusal.MOVING
	if not hand_payload().is_empty():return "Put the magnet back"
	if action == "up":
		if _guided_live():return _guide().departure_error()
		if raised:return Refusal.OTHER_WAY
		if attached_count()>0 and attached_count()!=required_ends:return attach_all()
		if attached_count()==required_ends:
			# An incomplete bench load no longer counts as waiting. A pickup
			# must still pass the start check, while a return stays free.
			if station=="source" and not _crane_owned():
				var held := _start_error(config.spec)
				if not held.is_empty():return held
			if station=="source" and config.spec.has("source_equipment"):
				var source_error: String=_source_station().source_error(uid)
				if source_error.is_empty():source_error=_source_station().lift_error(uid)
				if not source_error.is_empty():return source_error
			if hardware_count()>0:return _retention_block(true)
			if _installed():return _beam_undo_error()
			if not game.model.support_occupant(support).is_empty():return Refusal.LOAD_DOWN
		return ""
	if action == "pickup":
		var next: String = next_route() if _empty() else ""
		if next.is_empty():return "Nothing to lift yet" if _empty() else Refusal.LOAD_DOWN
		if next == task:
			var held := _start_error(config.spec)
			return action_error("go:source") if held.is_empty() else held
		if not raised:return Refusal.RAISE_CRANE
		return why_not(next)
	if action == "down":
		if station=="source" and config.spec.has("source_equipment"):
			var source_error: String=_source_station().source_error(uid)
			if not source_error.is_empty():return source_error
		if station == "receiver":
			var receiver_error = _receiver_error()
			if not receiver_error.is_empty():return receiver_error
		if not raised:return Refusal.OTHER_WAY
		if station == "park":return "Move the crane"
		if _crane_owned():
			if station == "source":
				if config.spec.get("source_station",false):return game.model.station_return_error(uid,support,source_support)
				if not game.model.support_occupant(source_support).is_empty():return game.model.occupied_error(source_support)
				return game.model.support_error(uid,source_support)
			if station == "receiver":
				var error: String = _placement_error()
				if not error.is_empty():return error
		return ""
	if action.begins_with("go:"):
		var destination = action.get_slice(":",1)
		if destination not in STATIONS:return "Unknown crane location."
		if destination != "park":
			var rail_error = _receiver_error()
			if not rail_error.is_empty():return rail_error
		if not raised:return Refusal.RAISE_CRANE
		if destination == station:return "Already there"
		if _crane_owned():
			if destination == "park":return Refusal.LOAD_DOWN
			if destination == "source" and not game.model.support_occupant(source_support).is_empty():return game.model.occupied_error(source_support)
			if destination == "receiver":
				var error=_placement_error()
				if not error.is_empty():return error
		return ""
	return "Unknown crane command."

## Whether the load's support lets this attached connector go, ignoring reach.
func _detach_rule_error(id: String, together: bool = false) -> String:
	if task.ends_with("trial_pull") and not game.equipment.get_equipment(config.spec.get("hand","")+"socket_fork")._done("slack"):return "Ease the rope"
	if endpoints[id].state != "attached":return "Magnet isn't attached"
	if _guided_live():
		var guide = _guide()
		var guide_error: String = guide.release_all_error() if together and guide.has_method("release_all_error") else guide.rig_error("detach",endpoints[id].point)
		if not guide_error.is_empty():return guide_error
	if config.spec.has("source_equipment"):
		var support_error: String=_source_station().release_error(uid)
		if not support_error.is_empty():return support_error
	if _installed() and not secured() and not _end_retained(id) and not _seat_holds():return _retention_block(false)
	if _installed():
		var hold_error: String=game.equipment.detach_error(load_owner,secured_milestone)
		if not hold_error.is_empty():return hold_error
	return ""

## Release every attached connector together once all of them may go. Some
## connectors staying (the core's aft lift while it is guided) keeps them all.
func _auto_release() -> void:
	if not release_pending:return
	if attached_count()==0:release_pending=false;return
	if raised or not motion.is_empty() or station=="park" or _crane_owned() or not hand_payload().is_empty():return
	for id in END_IDS:
		if endpoints[id].state=="attached" and not _detach_rule_error(id).is_empty():return
	for id in END_IDS:
		if endpoints[id].state=="attached":endpoints[id]={"state":"stowed","point":""}
	release_pending=false
	_refresh()
	if is_instance_valid(game.hud):
		game.hud.refresh()

func request(action: String) -> String:
	_route_memo = null
	if action == "ride:teleport":return _press_teleporter()
	if action.begins_with("ride:"):return ride.request(action.trim_prefix("ride:"))
	var error = action_error(action)
	if not error.is_empty():return error
	# Stage travel takes an empty hook back from free flight.
	if ride != null and ride.flying() and (action == "pickup" or action.begins_with("go:")):
		if travel_from == null:travel_from = _beam_pose()
		ride.end_flight()
	if action.begins_with("guide:"):
		error=_guide().request(action.trim_prefix("guide:"));_refresh();return error
	if action.begins_with("task:"):
		_select_route(action.get_slice(":",1));_refresh();return ""
	if action == "pickup":
		var next: String = next_route()
		if next != task:
			# The empty beam travels from where it hangs to the next load.
			travel_from = _beam_pose();_select_route(next);station = "park"
		action = "go:source"
	if action == "stop":moving = false
	elif action == "resume":moving = true;blocked_reason = ""
	elif action == "stow":endpoints[hand_payload()] = {"state":"stowed","point":""}
	elif action.begins_with("pick:") or action.begins_with("detach:"):endpoints[action.get_slice(":",1)] = {"state":"held","point":""}
	elif action.begins_with("attach:"):
		endpoints[hand_payload()] = {"state":"attached","point":action.get_slice(":",1)};release_pending = false
	else:
		if action=="up" and _guided_live():_guide().depart()
		if action == "up" and _installed() and attached_count()==required_ends and not config.spec.get("receiver_contact",false):
			error = _undo_beam()
			if not error.is_empty():return error
		if action == "up":release_pending = false
		motion = action;progress = 0;moving = true;blocked_reason = ""
	_refresh()
	if is_instance_valid(game.hud):game.hud.refresh()
	return ""

func cancel_hand() -> String:
	if ride != null and ride.controls_ui.is_open:ride.controls_ui.shut();return ""
	return request("stow")

func _installed(model: AssemblyModel = null) -> bool:
	var m: AssemblyModel = game.model if model == null else model
	if not receiver_support.is_empty():return _record(m).location=="support:"+receiver_support
	if assembly_payload:return m.assemblies[uid].parent==load_owner and m.assemblies[uid].parent_slot==slot
	return m.items[uid].location == "installed" and m.items[uid].owner == load_owner and m.items[uid].slot == slot and m.assemblies[load_owner].slots[slot] == uid

func _record(model: AssemblyModel = null, identity: String = "") -> Dictionary:
	var m: AssemblyModel=game.model if model==null else model
	var id=uid if identity.is_empty() else identity
	return m.assemblies[id] if m.assemblies.has(id) else m.items[id]

func _transfer(from: String, to: String) -> String:
	if config.spec.get("source_station",false):
		if from == source_support:
			var error: String = game.model.station_to_support(uid,from,to)
			if error.is_empty():load_body.reparent(game)
			return error
		if to == source_support:
			var error: String = game.model.support_to_station(uid,from,to)
			if error.is_empty():game.suspend_build(uid,to)
			return error
	return game.model.transfer_supported_assembly(uid,from,to) if assembly_payload else game.model.transfer_supported_item(uid,from,to)

func _placement_error() -> String:
	var gate: String = _slot_gate_error(config.spec)
	if not gate.is_empty():return gate
	if _guide()!=null:return _guide().receiving_error(uid)
	if receiver_support.is_empty():return game.model.placement_error(load_owner,slot,uid,support)
	var error: String=game.model.support_error(uid,receiver_support)
	if not error.is_empty():return error
	return game.model.occupied_error(receiver_support) if not game.model.support_occupant(receiver_support).is_empty() else ""

func _seat() -> String:
	var gate: String = _slot_gate_error(config.spec)
	if not gate.is_empty():return gate
	# Publish the exact contact pose before ownership changes. A supported
	# assembly may stop following the crane during the model's changed signal.
	if assembly_payload:load_body.global_transform=receiver_pose
	if _guide()!=null:return _guide().accept()
	if not receiver_support.is_empty():return _transfer(support,receiver_support)
	var result: Dictionary=game.model.install_supported(load_owner,slot,uid,support)
	if not result.ok:return result.error
	if assembly_payload:game.runtime.mount(load_owner,slot,uid)
	else:game.components.sync(load_owner)
	game.refresh_assembly_collision(load_owner)
	return ""

func hardware_count(model: AssemblyModel = null) -> int:
	var m: AssemblyModel = game.model if model == null else model
	var count = 0
	for sid in fastener_slots:
		if not m.assemblies[load_owner].slots[sid].is_empty():count += 1
	return count

## Fastener slots belong to their nearest lifting point. Before the load is
## secured, a connector may come off once its own hardware is in, while
## another connector still holds; guided and fixture supports keep their rule.
func _end_retained(end_id: String) -> bool:
	if _guide()!=null or not receiver_support.is_empty() or fastener_slots.is_empty() or attached_count()<=1:return false
	var own: String=endpoints[end_id].point
	if not POINT_IDS.has(own):return false
	var owned=false
	for sid in fastener_slots:
		var at: Vector3=_fastener_position(sid)
		var nearest=""
		for point in POINT_IDS:
			if nearest.is_empty() or at.distance_to(point_position(point))<at.distance_to(point_position(nearest)):nearest=point
		if nearest!=own:continue
		if str(game.model.assemblies[load_owner].slots[sid]).is_empty():return false
		owned=true
	return owned

## Whether the seat already holds the landed load by itself: every ridden
## route's seat does (user decision, 2026-12-19), and some stations always do.
func _seat_holds(model: AssemblyModel = null) -> bool:
	if not _installed(model):return false
	if ride != null and ride.seat_holds(task):return true
	var receiver := _receiver_station()
	return receiver!=null and receiver.seat_holds(uid)

func _fastener_position(sid: String) -> Vector3:return game.components.slot_point(load_owner,sid)

func secured(model: AssemblyModel = null) -> bool:
	var m: AssemblyModel = game.model if model == null else model
	if _guide()!=null:return _installed(m) and _guide().secured({},m)
	if not receiver_support.is_empty():
		var receiver := _receiver_station()
		return _installed(m) and (receiver==null or receiver.support_secured(uid,m))
	return _installed(m) and m.milestone(load_owner,secured_milestone)

func busy_reason(subject: String) -> String:
	if subject in ["rail","foot_transfer"]:
		if attached_count()>0 or not motion.is_empty() and _crane_owned():return Refusal.crane("Finish the crane lift")
		for key in tasks:
			var spec: Dictionary = tasks[key]
			if not spec.get("receiver_support","").is_empty():continue
			var seated: bool = game.model.assemblies[spec.owner].slots[spec.slot] == spec.load_uid if spec.get("flange_shoes",false) else _record(game.model,spec.load_uid).location=="installed"
			if seated and not game.model.milestone(spec.owner,spec.secured.milestone):
				# On the rear of the leg the rider lifts the empty hook clear before fastening.
				if key==task and spec.get("leg_pose","")=="rear_up" and station=="receiver" and not raised and motion.is_empty() and hand_payload().is_empty():return Refusal.crane(Refusal.RAISE_CRANE)
				return "Fasten the %s"%PlayerNames.brief(spec.title)
		return ""
	if subject != "rail":return ""
	if attached_count()>0:return Refusal.crane(Refusal.MAGNETS_OFF)
	if _installed() and not secured():return "Beam bolts first"
	return ""

func access_error(subject: String) -> String:
	if subject == load_owner and not motion.is_empty():return "Wait for the crane"
	return ""

func drop() -> Dictionary:
	if hand_payload().is_empty() and not (ride != null and ride.controls_ui.is_open):return {"handled":false,"error":""}
	return {"handled":true,"error":cancel_hand()}

func attach_all() -> String:return "Attach both magnets" if required_ends == 2 else "Attach all four magnets"

func _beam_undo_error() -> String:
	if raised or not motion.is_empty() or station != "receiver" or attached_count()!=required_ends:return attach_all()
	if hardware_count()>0:return _retention_block(true)
	if not slot.is_empty() and receiver_support.is_empty():
		var gate: String=game.equipment.removal_gate_error(load_owner,slot)
		if not gate.is_empty():return gate
	if config.spec.has("source_equipment"):return _source_station().reacquire_error(uid)
	# Only the heavy module rig judges lifting off its receiving support: the arm
	# rig answers for the arm as a source, so right_arm_store keeps its free lift.
	if config.spec.get("receiver_equipment","")=="module_supports":return _receiver_station().reacquire_error(uid)
	return ""

func _undo_beam() -> String:
	if not receiver_support.is_empty():return _transfer(receiver_support,support)
	var previous: Transform3D=load_body.global_transform
	var result: Dictionary = game.model.undo_supported(load_owner,support,slot)
	if not result.ok:return result.error
	if assembly_payload:load_body.reparent(game);load_body.global_transform=previous
	else:game.components.sync(load_owner)
	game.refresh_assembly_collision(load_owner)
	return ""

func _crane_owned(model: AssemblyModel = null) -> bool:
	return _record(model).location == "support:"+support

## Route and beam math lives in crane_route.gd.
func _path(at: String, up: bool, action: String, p: float) -> float:
	return CraneRoute.path(self,at,up,action,p)

func load_pose(at: float = -1.0) -> Transform3D:
	if at < 0 and ride != null and ride.carrying():return ride.load_pose()
	return CraneRoute.load_pose(self,at)

## The load where it hangs now: the ride's free pose, else its route pose.
func current_load_pose() -> Transform3D:
	return ride.load_pose() if ride != null and ride.carrying() else load_pose(path)

func point_position(id: String) -> Vector3:
	return load_pose()*points[POINT_IDS.find(id)]

func _end_transform(frame: Transform3D,index: int) -> Transform3D:
	var participant := _rig_participant()
	return participant.end_transform(frame,index) if participant!=null else default_end_transform(frame,index)

## Connector pose at a bare lifting point; rig participants may replace it.
func default_end_transform(frame: Transform3D,index: int) -> Transform3D:
	if config.spec.has("magnetic_normal"):
		return Transform3D(frame.basis,frame*(points[index]+AssemblyRuntime.vec(config.spec.magnetic_normal)*.045))
	return Transform3D(Basis.IDENTITY,frame*points[index])

func _cable_position(frame: Transform3D,index: int) -> Vector3:
	var participant := _rig_participant()
	return participant.cable_position(frame,index) if participant!=null else default_cable_position(frame,index)

## Cable contact at a bare lifting point; rig participants may replace it.
func default_cable_position(frame: Transform3D,index: int) -> Vector3:
	return frame*(points[index]+AssemblyRuntime.vec(config.spec.get("magnetic_normal",[0,0,0]))*.09)

func handle_position(id: String) -> Vector3:return load_pose()*handle_offset(id)

## Where a magnet takes hold, in the load's frame.
func handle_offset(id: String) -> Vector3:
	return AssemblyRuntime.vec(config.spec.handle_points[id]) if config.spec.get("handle_points",{}).has(id) else points[POINT_IDS.find(id)]

func _station_beam(at: String, up: bool) -> Transform3D:
	return CraneRoute.station_beam(self,at,up)

static func empty_route(from: Transform3D, to: Transform3D) -> Array[Transform3D]:
	return CraneRoute.empty_route(from,to)

static func route_pose(frames: Array[Transform3D], weight: float) -> Transform3D:
	return CraneRoute.route_pose(frames,weight)

func _upper_envelope(frame: Transform3D, head: Transform3D, loaded: bool) -> AABB:
	return CraneRoute.upper_envelope(self,frame,head,loaded)

func _upper_crossing(next: float) -> bool:
	return CraneRoute.upper_crossing(self,next)

func upper_crossing_occupied() -> bool:
	return CraneRoute.upper_crossing_occupied(self)

func gantry_occupant(front: String) -> String:
	return CraneRoute.gantry_occupant(self,front)

func _access_error(next: float) -> String:
	var access=game.equipment.get_equipment("workshop_access")
	if access==null:return ""
	# A front that has started to open is open for the crossing.
	if attached_count()==required_ends:
		for front in config.spec.get("needs_front",[]):
			if not access.front_opened(front):return Refusal.gantry(front,"open")
	if _upper_crossing(next) and not access.front_opened("upper"):return Refusal.gantry("upper","open")
	return ""

func _load_beam(frame: Transform3D) -> Transform3D:
	var adapter := _adapter()
	return adapter.beam_for_load(frame) if adapter!=null else default_beam_for_load(frame)

## Beam over the load's lifting points at its rig clearance; rig adapters may replace it.
func default_beam_for_load(frame: Transform3D) -> Transform3D:
	return CraneRoute.default_beam_for_load(self,frame)

func _beam_pose() -> Transform3D:
	if ride != null and ride.flying():return ride.beam_pose()
	return CraneRoute.beam_at(self,station,raised,motion,progress)

func physics(delta: float) -> void:
	if game.paused:return
	if ride != null:
		_teleporter_physics(delta)
		with_route_memo(func():ride.physics(delta))
	if moving:
		motion_obstruction = {}
		var next = minf(1,progress+delta/5.0)
		var access_error=_access_error(next)
		if not access_error.is_empty():blocked_reason=access_error;_refresh();return
		# A slot gate can close during the descent (its machine is not held
		# until the slot fills): stop like a contact error before landing.
		if motion=="down" and station=="receiver" and _crane_owned():
			var gate: String=_slot_gate_error(config.spec)
			if not gate.is_empty():blocked_reason=gate;moving=false;_refresh();return
		if attached_count()==required_ends:
			if station=="source" and config.spec.has("source_equipment") and motion in ["up","down"]:
				var release=clampf(next/.1,0,1) if motion=="up" else 1-clampf((next-.9)/.1,0,1)
				var contact_error: String=_source_station().source_contact(release,uid)
				if not contact_error.is_empty():blocked_reason=contact_error;moving=false;return
			if station=="receiver" and config.spec.get("receiver_contact",false) and motion in ["up","down"]:
				var value=clampf(next/.1,0,1) if motion=="up" else 1-clampf((next-.9)/.1,0,1)
				var contact_error: String=_receiver_station().source_contact(value,uid)
				if not contact_error.is_empty():blocked_reason=contact_error;moving=false;return
			var ahead = EquipmentRegistry.Motion.path_ahead(route,path,_path(station,raised,motion,1.0),_path(station,raised,motion,next),float(config.spec.get("sweep_radius",4)))
			var error = _route_error(path,ahead)
			if not error.is_empty():blocked_reason = error;_refresh();return
			if motion=="up" and station=="receiver" and config.spec.get("receiver_contact",false) and next>=.1 and not _crane_owned():
				error=_undo_beam()
				if not error.is_empty():blocked_reason=error;moving=false;return
			if motion == "up" and station == "source" and next >= .1 and not _crane_owned():
				error = _transfer(source_support,support)
				if not error.is_empty():blocked_reason = error;moving = false;return
		progress = next;blocked_reason = ""
		if progress >= 1:
			if motion == "down" and _crane_owned():
				if station == "source":
					if assembly_payload:load_body.global_transform=source_pose
					var error: String = _transfer(support,source_support)
					if not error.is_empty():blocked_reason = error;moving = false;return
				else:
					var error=_seat()
					if not error.is_empty():blocked_reason=error;moving=false;return
				# A ridden load stays on the magnets until the rider releases it.
				release_pending = ride == null or not ride.ridden(task)
			if motion.begins_with("go:"):station = motion.get_slice(":",1);travel_from = null
			else:raised = motion == "up"
			motion = "";progress = 0;moving = false
	_auto_release()
	# Idle ticks change nothing _refresh shows unless one of its inputs moved.
	# Model changes refresh through model.changed; other machines that move the
	# rig call _refresh themselves, and their poses also enter the signature.
	if moving or not hand_payload().is_empty() or _refresh_signature() != _refresh_key:_refresh()

## Everything besides the model that _refresh reflects: crane state, the load and
## beam poses (which follow guides, adapters and carried assemblies) and a guide's rig.
func _refresh_signature() -> Array:
	if not is_instance_valid(load_body):return []
	var guide = _guide()
	return [game.paused,moving,motion,progress,station,raised,blocked_reason,task,uid,travel_from,release_pending,
		endpoints,load_pose(),load_body.global_transform,_beam_pose(),
		guide.get("active") if guide != null else null,guide.get("rig") if guide != null else null]

func _route_error(from_path: float, destination: float) -> String:
	var cursor = from_path
	var direction = 1 if destination>from_path else -1
	while absf(cursor-destination)>.0001:
		var next = minf(destination,floorf(cursor+.0001)+1) if direction>0 else maxf(destination,ceilf(cursor-.0001)-1)
		var error = _sweep(load_pose(cursor),load_pose(next),maxf(cursor,next)<=1)
		if not error.is_empty():return error
		cursor = next
	return ""

## Whether the load at `frame` is straight over `seat`, turned as there and no higher than `height`.
func _level_over(frame: Transform3D, seat: Transform3D, height: float) -> bool:
	var delta := frame.origin-seat.origin
	return delta.y>=-.001 and delta.y<=height and Vector2(delta.x,delta.z).length()<.001 and frame.basis.is_equal_approx(seat.basis)

func _sweep(from: Transform3D, to: Transform3D, source_leg := false) -> String:
	var ignored: Array[RID] = excluded.duplicate();ignored.append(load_body.get_rid())
	# The rider platform, its rider and their hand load travel with the hook.
	if ride != null and ride.visible:
		ignored.append(ride.body.get_rid())
		if ride.rider() != null:
			ignored.append(ride.rider().get_rid())
			if carried_body() != null:Sweep.collect_rids(carried_body(),ignored)
	var mating_body: CollisionObject3D
	# Receiver contact shapes and its prepared geometry are authored mating surfaces.
	# Other scenery and people remain swept obstacles throughout the route.
	var geometry := load_geometry()
	ignored.append_array(geometry.rids)
	if receiver_support.is_empty():
		if assembly_payload:
			if not config.spec.get("exact_receiver",false):mating_body = receiver_mating_body()
		elif config.spec.has("level_contact"):
			# It may touch its receiver only on the last way straight down on it.
			mating_body = receiver_mating_body()
		else:
			Sweep.collect_rids(game.runtime.node(load_owner),ignored)
			# Opt-in for parts into a nested owner: contact only near the receiver.
			if config.spec.get("mate_top_level",false):mating_body = receiver_mating_body()
	elif _receiver_station()!=_source_station() or from.origin.distance_squared_to(receiver_pose.origin)<from.origin.distance_squared_to(source_pose.origin):
		# A single machine may own both ends (the hip rig and gantry).
		ignored.append_array(_receiver_station().hardware)
	elif config.spec.has("level_contact"):
		# Turning over on the same trestles can put the seat below the
		# pickup. Distance alone then favours the pickup all the way down.
		var height: float = config.spec.level_contact.seat
		if _level_over(from,receiver_pose,height) and _level_over(to,receiver_pose,height):
			ignored.append_array(_receiver_station().hardware)
	# Only the guided first segment mates with the supports. Free flight
	# must sweep them even when the crane still calls its station "source".
	if source_leg:
		ignored.append_array(config.get("rests",[]))
		if config.spec.has("source_equipment"):ignored.append_array(_source_station().source_rests())
	# Captive source equipment is a real part of the moving stock envelope.
	var solids: Array[Dictionary]=geometry.shapes.duplicate()
	var proxy: Array[Dictionary]=geometry.proxy.duplicate()
	var adapter := _adapter()
	if adapter!=null:
		solids.append_array(adapter.transport_shapes())
		if not proxy.is_empty():proxy.append_array(adapter.transport_shapes())
	# load poses below are explicitly interpolated along a straight segment.
	# Articulated rig groups and receiver-dependent exclusions keep sampling.
	var group = {"shapes":solids,"margin":.001,"linear":from.basis == to.basis}
	var groups=[group]
	if adapter!=null:
		ignored.append_array(adapter.sweep_exclusions(from,to))
		ignored.append_array(game.leg_layout.blockout.rids_for_groups(["crane_bridge"]))
		groups.append({"shapes_at":func(frame: Transform3D,_p: float)->Array:return adapter.rig_solids(frame,0),"margin":.001})
	elif config.spec.get("sweep_rig",false):
		ignored.append_array(game.leg_layout.blockout.rids_for_groups(["crane_bridge"]))
		groups.append({"shapes_at":func(frame: Transform3D,_p: float)->Array:return rig_solids(frame),"margin":.001})
	# Evaluate intentional receiver contact at each sampled pose. A look-ahead
	# starting outside the mating zone must not reject permitted contact inside it.
	var contacts = func(frame: Transform3D) -> Array[RID]:
		var result: Array[RID] = ignored.duplicate()
		if config.spec.has("trial") and frame.origin.distance_to(receiver_pose.origin)<.61 and absf(frame.origin.y-receiver_pose.origin.y)<.035:
			# Liner, key, ball and rim mate only in the short final slide.
			var side: String = config.spec.get("hand","")
			for part in [side+"chest_turn","socket_ball",side+"socket_half_1",side+"socket_half_2"]:
				Sweep.collect_rids(game.runtime.node(part),result)
		if mating_body != null:
			var offset := frame.origin-receiver_pose.origin
			# A deep load meets the coarse solids round its seat higher up; its route says from where.
			var mate := offset.length()<float(config.spec.get("mate_within",.30))
			if config.spec.has("level_contact"):
				var level: Dictionary = config.spec.level_contact
				# Straight above it, or the last hand of a slide home from the side.
				mate = _level_over(frame,receiver_pose,level.seat) or offset.length()<.10
				if _level_over(frame,source_pose,level.lift):
					for rest in level.rests:result.append(game.leg_layout.blockout.pieces[rest].body.get_rid())
			elif config.spec.get("flange_shoes",false):
				# The engine enters the cradle's coarse solid before its shoulder
				# seats. Allow only the aligned final slide down the bore.
				var axis := approach_offset.normalized()
				mate = offset.dot(axis)>=-.001 and offset.length()<=approach_offset.length()+.001 and offset.cross(axis).length()<.001 and frame.basis.is_equal_approx(receiver_pose.basis)
			if mate:result.append(mating_body.get_rid())
		return result
	var samples: int = Sweep.steps(from,to,float(config.spec.get("sweep_radius",4)),.04)
	var pose_at := func(weight: float) -> Transform3D:return from.interpolate_with(to,weight)
	var exclusions: Callable = contacts if mating_body != null or config.spec.has("trial") else Callable()
	# A detailed load sweeps its coarse proxy first: clear there is clear for
	# every shape. Only a proxy contact pays for the detailed shapes, which
	# alone decide (and name) an obstruction.
	if not proxy.is_empty():
		var coarse: Array = [group.merged({"shapes":proxy},true)]+groups.slice(1)
		if EquipmentRegistry.Motion.sweep(self,coarse,samples,pose_at,ignored,EquipmentRegistry.Motion.ALL,exclusions).is_empty():return ""
		# What only the coarse shapes met isn't in the way.
		motion_obstruction = {}
	return EquipmentRegistry.Motion.sweep(self,groups,samples,pose_at,ignored,EquipmentRegistry.Motion.ALL,exclusions).get("error","")

## The load's shapes in its own frame, their coarse proxy (empty for a simple
## load) and the RIDs of every body under it. A versioned load (an assembly)
## is collected once per collision revision and model change; the load moves as
## one rigid body. Unversioned stock bodies are collected live.
func load_geometry() -> Sweep.RigidGeometry:
	_geometry.read(load_body)
	return _geometry

## The receiving owner's body: contact with it is allowed within 0.30 m of the
## receiver pose, and connector aim may pass it. A mounted owner's own frame
## has no shapes (its top-level assembly carries the compound), so a route into
## a nested owner may opt in with `mate_top_level` to use the top-level body.
## Never the default: that compound is the whole robot.
func receiver_mating_body() -> CollisionObject3D:
	var owner: String = game.model.top_level(load_owner) if config.get("spec",{}).get("mate_top_level",false) else load_owner
	return game.runtime.node(owner) as CollisionObject3D

func rig_solids(frame: Transform3D,head_offset: Vector3=Vector3.ZERO) -> Array[Dictionary]:
	# Same authored anchors, beam dimensions, magnetic connectors and cable widths as
	# the visible rig. Used for whole-load preflight and loaded transport sweeps.
	var head=_load_beam(frame).translated(head_offset)
	var low=Vector3(INF,INF,INF);var high=-low
	for at in config.spec.spreader_points:
		var anchor=AssemblyRuntime.vec(at);low=low.min(anchor);high=high.max(anchor)
	var bar=BoxShape3D.new();bar.size=Vector3(high.x-low.x+.28,.18,high.z-low.z+.34)
	var result: Array[Dictionary]=[{"shape":bar,"world":head,"rig_kind":"bar"}]
	var pairs=[[head.origin,Vector3(head.origin.x,config.spec.overhead_y,head.origin.z),.035]]
	for i in range(points.size()):
		var anchor=head*AssemblyRuntime.vec(config.spec.spreader_points[i])
		var contact=_cable_position(frame,i)
		pairs.append([anchor,contact,.025])
		var end=BoxShape3D.new();end.size=Vector3(.12,.09,.12)
		var magnet := _end_transform(frame,i)
		result.append({"shape":end,"world":magnet,"rig_kind":"contact"})
		if config.spec.get("flange_shoes",false):
			var arm := BoxShape3D.new()
			arm.size = FLANGE_BAR
			result.append({"shape":arm,"world":magnet.translated_local(Vector3.DOWN*BAR_DROP),"rig_kind":"contact"})
			var toe := BoxShape3D.new()
			toe.size = FLANGE_TOE
			result.append({"shape":toe,"world":magnet.translated_local(_toe_offset(i)),"rig_kind":"contact"})
	for pair in pairs:result.append(line_solid(pair[0],pair[1],pair[2]))
	return result

## A cable, or a rod of the rig, as a solid.
static func line_solid(from: Vector3, to: Vector3, width: float) -> Dictionary:
	var direction := to-from
	var shape := BoxShape3D.new();shape.size = Vector3(width,maxf(.001,direction.length()),width)
	return {"shape":shape,"world":Transform3D(Basis(Quaternion(Vector3.UP,direction.normalized())),(from+to)/2),"rig_kind":"line","from":from,"to":to}

func _toe_offset(index: int) -> Vector3:
	return Vector3(-signf(points[index].x)*TOE_REACH,-TOE_DROP,0)

func _line(mesh: MeshInstance3D, from: Vector3, to: Vector3, width: float) -> void:
	var direction = to-from;var length = direction.length()
	mesh.global_position = (from+to)*.5
	mesh.global_basis = Basis(Quaternion(Vector3.UP,direction.normalized())) if length>.0001 else Basis.IDENTITY
	mesh.scale = Vector3(width,maxf(.001,length),width)

func _refresh() -> void:
	if not is_instance_valid(load_body):return
	# Taken first: anything this refresh or its listeners move shows up as a
	# changed signature next tick and refreshes once more, never less.
	_refresh_key = _refresh_signature().duplicate(true)
	var braces=game.equipment.get_equipment("joint_restraints")
	if braces!=null:braces.sync()
	for spec in tasks.values():
		if spec.load_uid == uid:continue
		var body: PhysicsBody3D = stock_bodies[spec.load_uid]
		if spec.get("payload","")=="assembly":continue
		var at_source = _record(game.model,spec.load_uid).location == "support:"+spec.source_support
		body.visible = at_source;body.collision_layer = PhysicsLayers.LOOSE_PARTS if at_source else 0
		body.global_transform = preload("res://scripts/hangar_layout.gd").authored_pose(spec.source_pose)
		body.force_update_transform();PhysicsServer3D.body_set_state(body.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM,body.global_transform)
	var installed = _installed()
	if not assembly_payload:
		load_body.visible = not installed;load_body.collision_layer = 0 if installed else PhysicsLayers.LOOSE_PARTS
	if not assembly_payload or _crane_owned():
		# Unchanged (a second refresh this tick): re-setting would only re-dirty
		# every mesh under the load. The physics state is still pushed below.
		var pose := load_pose()
		if load_body.global_transform != pose:load_body.global_transform = pose
	load_body.force_update_transform();PhysicsServer3D.body_set_state(load_body.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM,load_body.global_transform)
	if assembly_payload:
		for owner in game.runtime.descendants(uid):
			var body: CollisionObject3D=game.runtime.node(owner)
			body.force_update_transform();PhysicsServer3D.body_set_state(body.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM,body.global_transform)
	if braces!=null:braces.sync_pose()
	beam.global_transform = _beam_pose()
	for id in end_nodes:end_nodes[id].visible=id in END_IDS;cables[id].visible=id in END_IDS
	for id in markers:markers[id].visible=false
	for index in range(required_ends):
		var id: String = END_IDS[index]
		var end: Dictionary = endpoints[id]
		shoes[id].visible = config.spec.get("flange_shoes",false)
		# Cable trolleys align over the selected marked point, so either stable
		# endpoint can use either point without crossing the other load cable.
		var anchor_index = POINT_IDS.find(end.point) if end.state == "attached" else index
		tongues[id].visible = shoes[id].visible and end.state=="attached"
		if tongues[id].visible:tongues[id].position = _toe_offset(anchor_index)
		var anchor = beam.global_position+Vector3(points[anchor_index].x,0,points[anchor_index].y)
		if config.spec.has("rig_clearance"):
			var center=Vector3.ZERO
			for point in points:center+=point
			var offset: Vector3=current_load_pose().basis*(points[anchor_index]-center/points.size())
			if config.spec.has("spreader_points"):offset=AssemblyRuntime.vec(config.spec.spreader_points[anchor_index])
			if _guide()!=null and _guide().active and _guide().spec.get("rig",{}).has("aft_anchors"):offset=offset.lerp(AssemblyRuntime.vec(_guide().spec.rig.aft_anchors[anchor_index]),_guide().rig)
			anchor=beam.global_position+Vector3(offset.x,0,offset.z)
		var point = anchor-Vector3(0,.55,0)
		if end.state == "held":point = game.camera.global_transform*Vector3(0,0,-.65)
		elif end.state == "attached":point = _cable_position(load_pose(),POINT_IDS.find(end.point))
		end_nodes[id].global_transform = _end_transform(load_pose(),POINT_IDS.find(end.point)) if end.state=="attached" and config.spec.has("magnetic_normal") else Transform3D(Basis.IDENTITY,handle_position(end.point) if end.state=="attached" else point)
		# Terminate inside the upper face of an attached magnet, above its lifting point.
		if end.state == "attached" and not config.spec.has("magnetic_normal"):
			point = point.move_toward(anchor,.04)
		_line(cables[id],anchor,point,1)
		markers[POINT_IDS[index]].global_position = handle_position(POINT_IDS[index])+Vector3(0,.008,0)
		markers[POINT_IDS[index]].scale=Vector3(1,15,.07) if config.spec.has("handle_points") else Vector3.ONE
		markers[POINT_IDS[index]].visible = not raised and motion.is_empty() and station != "park" and not hand_payload().is_empty()
	var eye = beam.global_position+Vector3(0,0,0 if config.spec.has("rig_clearance") else rig_center)
	var overhead: float=config.spec.get("overhead_y",20.6)
	if layout!=null:layout.set_crane_anchor(Vector3(eye.x,overhead,eye.z))
	_line(mast_cable,eye,Vector3(eye.x,overhead,eye.z),1)
	var adapter := _adapter()
	if adapter!=null:adapter.refresh_rig()
	if _guide()!=null:_guide().rig_changed()
	changed.emit()

func status_text() -> String:
	var label: String = ("To "+_station_title(motion.get_slice(":",1)) if motion.begins_with("go:") else _station_title(station))+" · "+("Up" if raised else "Down")
	if not motion.is_empty():label += " · "+("Moving" if moving else "Stopped")
	if attached_count()>0:label += "\nMagnetic connectors attached: %d/%d"%[attached_count(),required_ends]
	if _installed() and not receiver_support.is_empty():label+="\nReceiving support has taken the load."
	if not blocked_reason.is_empty():label += "\n"+blocked_reason
	return label

## Player name of the seated connection. A catalog code is not the name, and the
## wording stays generic: bolts, pins, jaws and guides are all retaining work.
func _connection_name() -> String:
	var label := ""
	if not slot.is_empty() and game.model.assemblies.has(load_owner):
		label = str(game.model.slot_definition(load_owner,slot).get("label",""))
		label = label.get_slice(" · ",label.get_slice_count(" · ")-1)
	if label.is_empty() and tasks.has(task):label = _load_title(task)
	return "load" if label.is_empty() else PlayerNames.brief(label)

## One refusal for a blocked release or lift. The manual already lists the work;
## this does not add a second progress count or change who may release.
func _retention_block(lifting: bool) -> String:
	if not lifting:
		var receiver := _receiver_station()
		var job: String = receiver.retention_error(uid) if receiver != null else ""
		return job if not job.is_empty() else "Fasten the %s"%_connection_name()
	return "Load is bolted" if END_IDS.any(func(id):return endpoints[id].state=="attached" and not _detach_rule_error(id).is_empty()) else Refusal.MAGNETS_OFF

func next_route() -> String:
	return next_trip()

## The next trip a rider flies: the load the crane is collecting (travelling to
## it or over it), while that still waits and can go; otherwise the first step
## of crane.order that still has a waiting load. A step is a route or a group of
## routes that may go in any order (the hip before or after the first leg, user
## decision): the first ready one, else the first waiting one, whose pickup says
## why it waits. Never a reacquire: a rider cannot lift a landed load back off,
## so serving one would keep every later trip away.
func next_trip() -> String:
	if _route_memo_depth>0 and _route_memo != null:return _route_memo
	var result: String = _choose_route()
	if _route_memo_depth>0:_route_memo = result
	return result

## Keep an empty chuck on its receiver until its collar is physically
## clear. The ride starts flying on the first press of Space, well before
## the collar is clear, and turning the manual cannot finish that lift.
func still_down() -> bool:
	if station != "receiver":return false
	var rig := _adapter()
	if rig != null and rig.raised_target() != null:return true
	if raised:return false
	var progress: Variant = game.get("manual_progress")
	var page: Dictionary = progress.tracked() if progress != null else {}
	return rig != null and not page.is_empty() and page.definition.get("objectives",[]).any(func(row):return rig.wants_raised(row,task,str(page.owner)))

## The trip the manual's page asks for, while its load still waits; else "".
func _page_trip() -> String:
	var progress: Variant = game.get("manual_progress")
	var page: Dictionary = progress.tracked() if progress != null else {}
	if page.is_empty() or progress.status(str(page.owner),int(page.page)) == "locked":return ""
	var asked: String = page.definition.get("machine_scope",{}).get("service_crane",{}).get("task","")
	return asked if tasks.has(asked) and _waiting(asked) else ""

## The crane.aside trip builds (the chest's base) keep nobody waiting: with the manual on another
## trip whose load waits, the crane goes for that one.
func _passes_aside() -> bool:
	var asked := _page_trip()
	return not asked.is_empty() and asked not in Layout.layout().crane.get("aside",[])

## The trip an empty crane already on its way leaves its own for: the manual was turned from an
## aside trip to another that can go, or back. "" keeps the one under way.
func turned_to() -> String:
	var aside: Array = Layout.layout().crane.get("aside",[])
	if aside.is_empty() or not _empty():return ""
	var asked := _page_trip()
	if asked.is_empty() or (asked in aside) == (task in aside):return ""
	return asked if _ready_error(asked).is_empty() else ""

func _choose_route() -> String:
	for side in ["","left_"]:
		var fork = game.equipment.get_equipment(side+"socket_fork")
		if fork!=null and fork.trial!=null and fork._next() in fork.trial.CRANE:
			var key: String = fork.trial.CRANE[fork._next()]
			if _waiting(key):return key
	if (station != "park" or str(motion).begins_with("go:")) and tasks.has(task) and _waiting(task) and _ready_error(task).is_empty():
		var turned := turned_to()
		return task if turned.is_empty() else turned
	var aside: Array = Layout.layout().crane.get("aside",[])
	if not aside.is_empty() and not _passes_aside():aside = []
	for step in Layout.layout().crane.get("order",tasks.keys()):
		var waiting: Array = (step if step is Array else [step]).filter(func(key):return key not in aside and _waiting(key))
		if waiting.is_empty():continue
		for key in waiting:
			if _ready_error(key).is_empty():return key
		# Nothing in the group can go yet: name the load of the manual's current
		# page if it is waiting here (the ankle cradle while the foot is built),
		# else the first waiting load.
		var progress: Variant = game.get("manual_progress")
		var page: Dictionary = progress.tracked() if progress != null else {}
		var owner: String = str(page.get("owner",""))
		if not owner.is_empty():
			for key in waiting:
				if str(tasks[key].get("owner","")) == owner or str(tasks[key].get("load_uid","")) == owner:return key
		return waiting[0]
	return ""

## Callers that ask for the next route several times without changing anything
## (a ride tick) share one answer; choosing checks every
## waiting load's receiver. Scoped, not per frame: stage automation and other
## machines change readiness between calls within one frame.
func with_route_memo(work: Callable) -> Variant:
	_route_memo_depth += 1
	var result: Variant = work.call()
	_route_memo_depth -= 1
	if _route_memo_depth == 0:_route_memo = null
	return result

func _load_title(key: String) -> String:
	var id: String = tasks[key].load_uid
	return game.runtime.definition(id).get("title",tasks[key].title) if game.model.assemblies.has(id) else tasks[key].title

func _select_route(key: String) -> void:
	_route_memo = null
	task = key;config = layout.crane_contract(task)
	_configure_task(config);_configure_rig_bar();load_body = _stock_body(uid)

## Place holding a route's source or receiver, named for the console.
func place_of(role: String, key: String = "") -> String:
	if role == "park":return "park"
	var spec: Dictionary = config.spec if key.is_empty() else tasks[key]
	var receiver: String = spec.get("receiver_support","")
	if receiver.is_empty():receiver = spec.get("receiver_place",spec.get("guided_receiver",spec.owner))
	return Layout.crane_place(spec.source_support if role == "source" else receiver)

func _empty() -> bool:
	return attached_count()==0 and hand_payload().is_empty() and not _crane_owned()

func _waiting(key: String) -> bool:
	var spec: Dictionary = tasks[key]
	if spec.load_uid=="socket_ball" and not spec.has("trial"):
		var owner = game.equipment.get_equipment(spec.get("hand","")+"socket_fork")
		if owner!=null and owner._done("glide"):return false
	if spec.has("hand"):
		var first = game.equipment.get_equipment("socket_fork")
		if first==null or not first._done("collar"):return false
	if spec.has("trial"):
		var fork = game.equipment.get_equipment(spec.get("hand","")+"socket_fork")
		if fork==null or fork.trial==null or not fork.trial.crane_ready(key):return false
	var at: String = _record(game.model,spec.load_uid).location
	return at == "support:"+spec.source_support or at == "station:"+spec.source_support and game.model.milestone(spec.load_uid,"ready")

## A receiver may hold back starting a delivery without refusing one under way.
func _start_error(spec: Dictionary) -> String:
	if spec.has("trial"):
		var fork = game.equipment.get_equipment(spec.get("hand","")+"socket_fork")
		return "" if fork!=null and fork.trial!=null and fork._next()==spec.trial else "Finish the ring"
	if spec.load_uid=="right_arm" and game.equipment.get_equipment("arm_mast")!=null:
		return "Use the arm delivery stage"
	if spec.get("source_station",false) and _record(game.model,spec.load_uid).location=="station:"+spec.source_support:
		if not game.model.milestone(spec.load_uid,"ready"):return game.model.finish_error(spec.load_uid)
		if spec.has("source_equipment"):return (game.equipment.get_equipment(spec.source_equipment) as CraneParticipant).source_error(spec.load_uid)
		var crank: Node = game.equipment.get_equipment("engine_crank")
		if not crank.engines[spec.load_uid].made.has("index") or not game.runtime.node(spec.load_uid).global_transform.is_equal_approx(Layout.authored_pose(spec.source_pose)):
			return "Turn the bell upright"
	var receiver: Node = game.equipment.get_equipment(spec.get("receiver_equipment",""))
	return receiver.start_error(spec.load_uid) if receiver != null and receiver.has_method("start_error") else ""

## Why a route cannot start now: a receiver's start rule, its receiver, the
## connection's prerequisites, then its source equipment (the arm cassette must be at the station).
func _ready_error(key: String) -> String:
	var spec: Dictionary = tasks[key]
	var held := _start_error(spec)
	if not held.is_empty():return held
	var error: String = _receiver_error(spec)
	if error.is_empty():error = _slot_gate_error(spec)
	if error.is_empty() and spec.get("receiver_support","").is_empty() and not spec.has("guided_receiver") and not spec.slot.is_empty():
		var missing := _missing_before(spec.owner,spec.slot)
		if not missing.is_empty():error = _first(spec.owner,missing)
	return error if not error.is_empty() else _load_error(key)

func _missing_before(owner: String, sid: String) -> String:
	for required in game.model.slot_definition(owner,sid).get("requires",[]):
		if game.model.assemblies[owner].slots[required].is_empty():return required
	return ""

func _first(owner: String, sid: String) -> String:
	return PlayerNames.line(PlayerNames.brief(str(game.model.slot_definition(owner,sid).get("label",sid.replace("_"," ")))))+" first"

## _ready_error() as the player reads it: of all that its place still waits for, what can be done now. Follows the whole
## build back, so only for an answer that is shown.
func why_not(key: String) -> String:
	var error := _ready_error(key);var spec: Dictionary = tasks[key]
	if error.is_empty() or str(spec.get("slot","")).is_empty():return error
	var missing := _missing_before(spec.owner,spec.slot)
	if missing.is_empty() or error != _first(spec.owner,missing):return error
	while true:
		var before := _missing_before(spec.owner,missing)
		if before.is_empty():break
		missing = before
	var held: String = game.equipment.slot_state_error(spec.owner,missing)
	return _first(spec.owner,missing) if held.is_empty() else held

## Why a trip's load isn't ready to leave where it waits.
func _load_error(key: String) -> String:
	var spec: Dictionary = tasks[key]
	if spec.get("source_station",false) and not game.model.milestone(spec.load_uid,"ready"):return game.model.finish_error(spec.load_uid)
	# A part of it still hangs on the floor hoist.
	var hoist: Node = game.equipment.get_equipment("floor_hoist") if game.model.assemblies.has(spec.load_uid) else null
	var error: String = hoist.keeps(spec.load_uid) if hoist != null else ""
	if error.is_empty() and spec.has("source_equipment"):error = (game.equipment.get_equipment(spec.source_equipment) as CraneParticipant).source_error(spec.load_uid)
	return error

## Whether the crane being at a trip means that it has begun. Empty it may only have been moved out of
## the way, before that load is finished.
func trip_begun(key: String) -> bool:return attached_count() > 0 or not tasks.has(key) or _load_error(key).is_empty()

## The save shape and its validation live in crane_save.gd.
func capture() -> Dictionary:
	return CraneSave.capture(self)

## Pickups and transfers happen partway through a move, so a save keeps the crane
## where it is, stopped; Resume continues.
func saves_in_motion() -> bool:return true

func validate(data: Variant, candidate: AssemblyModel = null, world: Dictionary = {}) -> Array[String]:
	return CraneSave.validate(self,data,candidate,world)

func placement_error(owner: String, sid: String) -> String:
	var spec: Dictionary=game.model.slot_definition(owner,sid)
	if spec.get("requires_crane_clear","")==uid and (attached_count()>0 or not hand_payload().is_empty()):return Refusal.crane(Refusal.MAGNETS_OFF)
	return ""

func apply(data: Dictionary) -> void:
	_route_memo = null
	motion_obstruction = {}
	# A restored moment has no press under way.
	sending = 0;teleporter.pressed = false
	if data.task != task:_select_route(data.task)
	station = data.station;raised = data.raised;motion = data.motion;progress = float(data.progress);moving = data.moving;blocked_reason = data.blocked_reason;endpoints = data.endpoints.duplicate(true)
	# A reload starts with empty hands: an end being carried goes back to its stow.
	for id in endpoints:
		if endpoints[id].state == "held":endpoints[id] = {"state":"stowed","point":""}
	release_pending = bool(data.get("release_pending",false))
	travel_from = Codec.to_pose(data.travel_from) if not data.get("travel_from",[]).is_empty() else null
	if ride != null:ride.apply(data.get("ride",{}))
	_refresh()

func _station_title(at: String) -> String:
	if at == "park":return TITLES[at]
	return Layout.place_title(place_of(at))

## Whether a route's receiver accepts its load now; the active route by default.
func _receiver_error(route: Dictionary = {}) -> String:
	var spec: Dictionary = config.spec if route.is_empty() else route
	var receiver := game.equipment.get_equipment(spec.get("receiver_equipment","")) as CraneParticipant
	if receiver==null:return "Wrong spot"
	return receiver.receiving_error(spec.load_uid,spec.get("receiver_support",""))

## A slot state gate on a route's receiving slot while it is still empty: it
## refuses offering, travelling to, lowering into and seating in that slot, but
## never an installed load's lift-off, a return to the source or a reacquire.
func _slot_gate_error(spec: Dictionary) -> String:
	if not str(spec.get("receiver_support","")).is_empty() or str(spec.get("slot","")).is_empty():return ""
	if not str(game.model.assemblies[spec.owner].slots[spec.slot]).is_empty():return ""
	return game.equipment.slot_state_error(spec.owner,spec.slot)

func _configure_rig_bar() -> void:
	if not is_instance_valid(rig_bar):return
	rig_bar.visible=true
	for end in end_nodes.values():end.mesh = Finish.mesh("magnet")
	var bounds := spreader_bounds(config)
	rig_center = bounds.get_center().z
	rig_bar.position = Vector3(0,0,rig_center)
	size_spreader(bounds.size)

## A route's empty spreader about the beam it hangs from.
func spreader_bounds(contract: Dictionary) -> AABB:
	var spec: Dictionary = contract.spec
	var at: Array = spec.magnetic_points.values().map(AssemblyRuntime.vec)
	if spec.has("rig_clearance"):
		if spec.has("spreader_points"):at = spec.spreader_points.map(AssemblyRuntime.vec)
		var low=Vector3(INF,INF,INF);var high=-low
		for point in at:
			var world: Vector3=contract.source_pose*point;low=low.min(world);high=high.max(world)
		var size := Vector3(high.x-low.x+.28,.18,high.z-low.z+.34)
		return AABB(-size/2,size)
	# Each task has its own supported two-point spread. Fork magnets span across
	# X; shin/beam magnets span along the load's canonical length.
	var min_z = minf(at[0].y,at[1].y);var max_z = maxf(at[0].y,at[1].y)
	var size := Vector3(absf(at[0].x-at[1].x)+.28,.18,max_z-min_z+.34)
	return AABB(Vector3(0,0,(min_z+max_z)/2)-size/2,size)

## Keep the full clearance box even as the core guide retracts the frame.
func size_spreader(size: Vector3) -> void:
	if rig_size == size:return
	rig_size = size
	# Cover the anchors inset .14 and .17 from the ends. Narrow two-point
	# rigs keep an opening along their length, with one rib under the mast.
	var x := minf(.16,size.x*.3)
	var z := minf(.18,size.z*.3)
	for side in [-1,1]:
		var upright: MeshInstance3D = rig_bar.get_node("Left" if side < 0 else "Right")
		upright.scale = Vector3(x,size.y,size.z)
		upright.position.x = side*(size.x-x)/2
		var rail: MeshInstance3D = rig_bar.get_node("Front" if side < 0 else "Back")
		rail.scale = Vector3(size.x-2*x,size.y,z)
		rail.position.z = side*(size.z-z)/2
	var cross: MeshInstance3D = rig_bar.get_node("Cross")
	cross.mesh = Finish.mesh("across" if size.z > size.x else "long")
	cross.scale = Vector3(size.x-2*x,size.y,z) if size.z > size.x else Vector3(x,size.y,size.z-2*z)
