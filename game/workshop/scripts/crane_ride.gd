extends Node3D
## The rider platform hung beside the service crane's hook block. On a ridden
## route (crane.ride.routes) the crane teleporter puts the player on the
## platform (teleport), wherever it hangs, and the player drives the hook freely.
## Lowering inside the pickup zone snaps the spreader
## onto the lifting points, where the platform's magnet switch engages the
## magnets before Space may lift; holding C inside the landing zone plays the
## route's own final approach. Both ends hand over to the crane's existing up/down
## motions, so ownership, seating and connector release stay the crane's.
## The platform is put away on a route without ride data.
const Model = preload("res://assets/crane-hook-platform.glb")
const GLOW = preload("res://scripts/manual_cue_glow.gdshader")
const RigTarget = preload("res://scripts/rig_target.gd")
## The leg rig's target colour; green when the next press will act.
const GHOST_COLOUR = RigTarget.GHOST_COLOR
const GHOST_READY = RigTarget.GHOST_READY_COLOR
const Sweep = preload("res://scripts/motion_sweep.gd")
const CraneRoute = preload("res://scripts/crane_route.gd")
const Names = preload("res://scripts/player_names.gd")
const Refusal = preload("res://scripts/refusal.gd")
const Codec = preload("res://scripts/pose_codec.gd")
const RigSounds = preload("res://scripts/rig_sounds.gd")
const LiftMarks = preload("res://scripts/lift_marks.gd")
## The GLB origin is the cable seat on top of the hook block; by default it hangs
## this far above the spreader bar the crane already draws. A route may hang the
## block higher on longer slings (`hook_above`) to clear a low receiver.
const HOOK_ABOVE_BEAM = .73
## Where the GLB authors its platform; collision empties are moved from here.
const MODEL_PLATFORM = Vector3(2.8,-1.2,0)
## Load path along the source lift at which the held lift becomes free flight.
const LIFT_OFF_PATH = .05
const GLIDE_SPEED = 1.2
const FLOOR_THICKNESS = .03
const LAMP_COLOURS = {"green":Color("3dff7a"),"amber":Color("ffb020"),"off":Color("3a3f45")}
const DECK_HALF = .75
## Lowest deck top: resting on the hangar floor.
const DECK_REST = .035
## An empty hook is out of the way this near to as far off as its place for that.
const CLEAR_NEAR = .5
## A flown load stops this far over the floor, clear of the sweep's own margin, so
## the floor's one refusal is ours for every load.
const FLOOR_GAP = .005
## Where the teleporter stands the player, out from the hook and along the deck:
## back from the load and across from the controls, which then hide nothing
## under the hook; else clear of whatever lies there, then on top of it.
const STANDING_SPOTS = [Vector2(.25,.15),Vector2(0,0),Vector2(-.3,-.3),Vector2(-.3,.3),Vector2(.3,-.3),Vector2(0,-.3),Vector2(-.3,0)]
## The player arrives looking at the Operate cap, off its middle by this much
## toward the load: E works at once and the load side is in view.
const ARRIVAL_AIM = Vector3(-.1,.06,0)
## Aim radii of the controls on their panel. Neighbours' circles meet, so a
## near miss between two still picks one instead of leaving the drive.
const OPERATE_RADIUS = .18
const SWITCH_RADIUS = .16
const STANDING_HEIGHTS = [.02,.25,.5,.75,1.0]
## A deck this far above or below the player's feet is no step, and one this far
## away is not beside them.
const STEP_HEIGHT = .5
const STEP_REACH = 2.5
const NOT_ABOARD = "Use the crane teleporter"
var crane: Node3D
var game: Node3D
var spec: Dictionary
## "" while the crane's route motion owns the beam; otherwise the ride does:
## fly (driven), dock (empty glide onto the lifting points), lift (held Space plays the route's own lift through
## `lift_through`, e.g. the arm's upend) or approach (loaded glide to the
## route's final approach).
var phase = ""
## The beam origin while flying empty.
var hook = Vector3.ZERO
## The load frame while flying loaded; the beam follows it as the crane rigs it.
var load_frame := Transform3D.IDENTITY
var velocity = Vector3.ZERO
## With the control it sends the rider to, as WorkshopEquipment keeps it.
var blocked_reason: String = "":
	set(words):
		blocked_reason = words
		blocked_way = Refusal.way(words)
var blocked_way: Dictionary = {}
var weight = 0.0
var glide_from = Transform3D.IDENTITY
var glide_to = Transform3D.IDENTITY
## Set while the rider has a crane up/down motion, so held keys drive it; stage
## motions are never touched.
var held_motion = ""
## The route point the landing glide ends on.
var capture_index := 0
var root: Node3D
var platform: Node3D
var body: AnimatableBody3D
## Where to bring the platform next: a glowing copy of the platform and spreader,
## green once lowering (C) will act; while carrying, a copy of the load too.
var ghost: Node3D
var load_ghost: Node3D
var ghost_material := ShaderMaterial.new()
var ghost_key: Array = []
var ghost_ready := false
var operate_cap: MeshInstance3D
var upper_cap: MeshInstance3D
var magnets_cap: MeshInstance3D
var spot: SpotLight3D
var lamp_model: Node3D
## The route's landing lamps, lens and housing in one, where its load lands.
var lamps: Array[Node3D] = []
var lamp_state = ""
var controls_ui: CanvasLayer
var clang: AudioStreamPlayer3D
var clunk: AudioStreamPlayer3D
var glow: StandardMaterial3D
var marks: RefCounted
## Lamp and glow materials, made up front so the browser warm-up compiles them.
var warm_materials: Array = []
var was_seated = false
## The route data the platform was last laid out for; route() moves on to the
## next trip's once the empty crane parks.
var configured: Dictionary = {}
## Trip -> the platform's and empty spreader's shapes at its boarding spot.
var _footprints: Dictionary = {}

func setup(owner_crane: Node3D) -> void:
	crane = owner_crane;game = crane.game;name = "CraneRide"
	var layout: Dictionary = preload("res://scripts/hangar_layout.gd").layout()
	spec = resolve(layout.crane,layout.workshop)
	top_level = true
	root = Model.instantiate()
	preload("res://scripts/crane_finish.gd").platform_parts(root)
	for part in root.find_children("*","",true,false):part.owner = null
	add_child(root)
	platform = root.get_node("Platform")
	operate_cap = platform.get_node("ControlPanel/Operate");upper_cap = platform.get_node("ControlPanel/UpperGantry")
	magnets_cap = platform.get_node("ControlPanel/Magnets")
	lamp_model = root.get_node("LandingLamp");lamp_model.visible = false
	body = AnimatableBody3D.new();body.name = "CraneRidePlatform";body.sync_to_physics = false;add_child(body)
	for empty in root.get_node("Collision").get_children():
		var shape = CollisionShape3D.new();shape.shape = BoxShape3D.new();shape.shape.size = empty.scale
		shape.set_meta("authored",empty.position);shape.name = empty.name;body.add_child(shape)
		# A thin walking floor: resting on the hangar floor it is an easy step.
		if empty.name == "Collision_Floor":
			shape.shape.size.y = FLOOR_THICKNESS;shape.set_meta("authored",empty.position+Vector3.UP*(empty.scale.y-FLOOR_THICKNESS)/2)
	root.get_node("Collision").free()
	for cap in [operate_cap,upper_cap,magnets_cap]:cap.set_meta("control_bank",body)
	spot = SpotLight3D.new();root.get_node("HookBlock/FloorSpot").add_child(spot)
	spot.rotation.x = -PI/2;spot.spot_range = 30;spot.spot_angle = 4.5;spot.light_energy = 6
	spot.light_color = Color("ffe9bd");spot.shadow_enabled = false
	glow = game.material(Color("7cff9a"),0,true)
	marks = LiftMarks.new(crane)
	warm_materials = [glow]
	for colour in LAMP_COLOURS.values():warm_materials.append(game.material(colour,0,colour != LAMP_COLOURS.off))
	ghost_material.shader = GLOW
	ghost_material.set_shader_parameter("dim_alpha",.06)
	RigTarget.show_ready(ghost_material,false)
	warm_materials.append(ghost_material)
	ghost = Node3D.new();ghost.name = "CraneRideGhost";add_child(ghost);ghost.top_level = true;ghost.visible = false
	load_ghost = RigTarget.new(game.runtime);load_ghost.name = "CraneRideLoadGhost";add_child(load_ghost);load_ghost.top_level = true
	clang = _sound(RigSounds.stream("clang"));clunk = _sound(RigSounds.stream("clunk"))
	controls_ui = preload("res://scripts/crane_ride_controls.gd").new();add_child(controls_ui);controls_ui.setup(self)
	crane.changed.connect(_pose)
	_match_rig()
	_configure_route()

func _sound(stream: AudioStreamWAV) -> AudioStreamPlayer3D:
	var player = AudioStreamPlayer3D.new();player.stream = stream;player.unit_size = 8;root.add_child(player)
	return player

## Ride data is stored relative to places (crane.ride.routes): boarding_offset
## from the crane park's floor point and lamp_offsets from the route's receiver
## datum, in world axes. Resolve them once to the world points the ride uses:
## boarding and lamps.
static func resolve(crane_data: Dictionary, workshop: Dictionary) -> Dictionary:
	var result: Dictionary = crane_data.get("ride",{}).duplicate(true)
	var park_at := AssemblyRuntime.vec(workshop.crane.park)
	var park := Vector3(park_at.x,0,park_at.z)
	for key in result.get("routes",{}):
		var data: Dictionary = result.routes[key]
		var receiver := AssemblyRuntime.vec(crane_data.tasks[key].receiver_pose.position)
		var boarding := park+AssemblyRuntime.vec(data.boarding_offset)
		data.boarding = [boarding.x,boarding.y,boarding.z]
		var lamps: Array = []
		for offset in data.get("lamp_offsets",[]):
			var lamp := receiver+AssemblyRuntime.vec(offset)
			lamps.append([lamp.x,lamp.y,lamp.z])
		data.lamps = lamps
	return result

## The current route's ride data, or empty when it has none.
func route() -> Dictionary:
	var routes: Dictionary = spec.get("routes",{})
	var key: String = crane.task
	if crane._empty() and phase.is_empty() and crane.station == "park" and crane.motion.is_empty():
		var next: String = crane.next_trip()
		if routes.has(next):key = next
	return routes.get(key,{})

func ridden(key: String) -> bool:return spec.get("routes",{}).has(key)
## A ridden load's seat holds it once landed, so the rider releases the magnets
## before retention closes (user decision, 2026-12-19). A route may opt out.
func seat_holds(key: String) -> bool:return ridden(key) and bool(spec.routes[key].get("seat_holds",true))
func active() -> bool:return not route().is_empty()
func flying() -> bool:return not phase.is_empty()
func carrying() -> bool:return phase in ["fly","lift","approach"] and crane._crane_owned()

## Platform deck centre from the beam origin, in the world (the hook never turns).
func _deck_offset(data: Dictionary = {}) -> Vector3:
	var r := route() if data.is_empty() else data
	var side: Vector3 = AssemblyRuntime.vec(r.get("side",[1,0,0])).normalized()
	return side*float(r.get("offset",MODEL_PLATFORM.x))+Vector3.UP*float(r.get("deck_y",HOOK_ABOVE_BEAM+MODEL_PLATFORM.y))

func _hook_above(data: Dictionary = {}) -> float:
	return float((route() if data.is_empty() else data).get("hook_above",HOOK_ABOVE_BEAM))

func _yaw(data: Dictionary = {}) -> Basis:
	var r := route() if data.is_empty() else data
	var side: Vector3 = AssemblyRuntime.vec(r.get("side",[1,0,0])).normalized()
	return Basis(Vector3.UP,atan2(-side.z,side.x))

## The deck from the hook block, in the platform's own frame.
func _deck_local(data: Dictionary) -> Vector3:
	return Vector3(float(data.get("offset",MODEL_PLATFORM.x)),float(data.get("deck_y",HOOK_ABOVE_BEAM+MODEL_PLATFORM.y))-_hook_above(data),0)

func _shape_at(shape: CollisionShape3D, deck_local: Vector3) -> Vector3:
	var authored: Vector3 = shape.get_meta("authored")
	return authored if shape.name == "Collision_HookBlock" else authored-MODEL_PLATFORM+deck_local

func _configure_route() -> void:
	var r := route()
	configured = r
	visible = not r.is_empty()
	body.collision_layer = 1 if visible else 0;body.collision_mask = 0
	for lamp in lamps:lamp.queue_free()
	lamps.clear()
	if r.is_empty():return
	var deck_local := _deck_local(r)
	var out: float = deck_local.x
	platform.position = deck_local
	var hanger: Node3D = root.get_node("Hanger")
	# Unit beams start at the block and the header. Only their length changes.
	var arm: MeshInstance3D = hanger.get_node("Arm")
	var header: MeshInstance3D = hanger.get_node("Header")
	var drop: MeshInstance3D = header.get_node("FrontDrop")
	header.position.x = out-DECK_HALF-drop.mesh.get_aabb().size.x/2
	arm.scale.x = header.position.x-arm.position.x
	var floor_mesh: MeshInstance3D = platform.get_node("Floor")
	for post in header.get_children():
		post.scale.y = header.position.y-deck_local.y-floor_mesh.mesh.get_aabb().position.y
	for shape in body.get_children():
		if shape is CollisionShape3D:shape.position = _shape_at(shape,deck_local)
	for at in r.get("lamps",[]):
		var lamp: Node3D = lamp_model.duplicate();add_child(lamp);lamp.top_level = true
		lamp.global_position = AssemblyRuntime.vec(at)
		lamps.append(lamp)
	lamp_state = "?"
	_pose()

## The beam while the ride drives it.
func beam_pose() -> Transform3D:
	match phase:
		"dock":return glide_from.interpolate_with(glide_to,weight)
		"approach":return crane._load_beam(_approach_load())
		"lift":return crane._load_beam(_lift_load())
	if crane._crane_owned():return crane._load_beam(load_frame)
	return Transform3D(Basis.IDENTITY,hook)

func load_pose() -> Transform3D:
	match phase:
		"approach":return _approach_load()
		"lift":return _lift_load()
	return load_frame

## The route's lift waypoints after the first lift, as a load path.
func _lift_through() -> int:return clampi(int(route().get("lift_through",1)),1,maxi(1,crane.route.size()-3))
func _lift_load(at: float = -1) -> Transform3D:
	return crane.load_pose(1+(weight if at < 0 else at)*(_lift_through()-1))

func _approach_load() -> Transform3D:return glide_from.interpolate_with(glide_to,weight)

func _deck_transform(beam: Transform3D, data: Dictionary = {}) -> Transform3D:
	return Transform3D(_yaw(data),beam.origin+Vector3.UP*_hook_above(data))

func _pose() -> void:
	if not is_instance_valid(body):return
	var r := route()
	# Laid out again whenever the route changes, so the platform's place and
	# shapes always match route()'s side and offset: a stage runner closes the
	# upper gantry before the next physics tick re-rigs a parked crane.
	if r.is_empty() != configured.is_empty() or not r.is_empty() and not is_same(r,configured):_configure_route()
	if not visible:return
	var frame := _deck_transform(crane._beam_pose())
	# Crane refreshes can repeat within a tick; an unchanged pose is not re-set.
	if root.global_transform != frame:root.global_transform = frame
	if body.global_transform != frame:body.global_transform = frame
	body.force_update_transform();PhysicsServer3D.body_set_state(body.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM,body.global_transform)
	_update_cues()
	_update_ghost()

## Pickup glow, receiver lamps and the landing clunk follow the crane's state.
func _update_cues() -> void:
	var r := route()
	var waiting: bool = crane._empty() and crane.attached_count()==0 and crane._waiting(crane.task) and crane.task in spec.get("routes",{}) and _load_in_place()
	var lying: Dictionary = marks.poses() if waiting else {}
	for id in crane.markers:
		var marker: MeshInstance3D = crane.markers[id]
		if lying.has(id):
			marker.global_transform = lying[id]
			marker.visible = true;marker.material_override = glow
		elif marker.material_override == glow:
			marker.material_override = game.material(Color("7cc7a7"),.25)
	var seated: bool = crane.station == "receiver" and not crane.raised and crane.motion.is_empty() and crane._installed()
	var state := "green" if seated else "amber" if carrying() and in_landing_zone() or seating() or held_motion == "down" else "off"
	if seated and not was_seated and crane.task in spec.get("routes",{}):clunk.play()
	was_seated = seated
	# Drawn only while a load is on its way to them or just down on its seat, and
	# only on something solid: a walkway folded away since leaves none in the air.
	for lamp in lamps:lamp.visible = (crane._crane_owned() or state == "green") and _stands(lamp.global_position)
	if r.is_empty() or state == lamp_state:return
	lamp_state = state
	var colour: Color = LAMP_COLOURS[state]
	for lamp in lamps:lamp.get_node("Lens").material_override = game.material(colour,0,state != "off")

## Whether the waiting load stands as the crane lifts it. Work on a bench the player turns: a
## finished engine still on its side had its lifting points lit in the air beside it.
func _load_in_place() -> bool:
	if not crane.config.spec.get("source_station",false):return true
	var at: Transform3D = crane.load_body.global_transform;var lifted: Transform3D = crane.source_pose
	return at.origin.distance_to(lifted.origin) < .05 and at.basis.get_rotation_quaternion().angle_to(lifted.basis.get_rotation_quaternion()) < .05

func _stands(at: Vector3) -> bool:
	return not get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(at+Vector3.UP*.02,at+Vector3.DOWN*.03,PhysicsLayers.WORLD_MASK)).is_empty()

## The target: over an empty hook's waiting load, the spreader seated on its
## lifting points; while carrying, the route's final approach with its load.
func target_beam() -> Variant:
	var frame: Variant = target_load()
	if frame is Transform3D:return crane._load_beam(frame)
	if not visible or not ridden(crane.task) or crane.attached_count() > 0:return null
	# Once the player has been brought to it: the pickup is the next step's
	# target. The snap (dock) glides straight onto it, so it stays up through it.
	if phase in ["fly","dock"] and crane._waiting(crane.task):return _pickup_beam()
	if crane._adapter()!=null:
		var own: Variant = crane._adapter().raised_target()
		if own!=null:return own
	var up: Variant = raised_beam()
	if up != null:return up
	return clear_beam() if crane._installed() and not clear() else null

## While the rider is at the controls: where the empty hook goes up to from what it put down, when the
## manual's page wants it raised there or is on to another trip; at least over the rider's head. Else null.
const RAISED_BY := 2.2
func raised_beam() -> Variant:
	if not controls_ui.is_open or not _let_go():return null
	var guide = game.get("manual_control_guidance")
	if not crane.still_down() and not (is_instance_valid(guide) and guide.machine == crane):return null
	var now: Transform3D = crane._beam_pose()
	return now.translated(Vector3.UP*maxf(RAISED_BY,crane._load_beam(landing()).origin.y-now.origin.y))

## The hook hangs empty where it has just put its load down.
func _let_go() -> bool:return phase.is_empty() and crane.station == "receiver" and not crane.raised and crane.motion.is_empty() and crane.attached_count() == 0

## Where a trip's empty hook waits out of the way of the work that goes on under it (route `clear`), or null.
func clear_beam() -> Variant:
	# The trip just made, not route(): that plans the next one, too slow for the manual to ask on every check.
	var at: Array = spec.get("routes",{}).get(crane.task,{}).get("clear",[])
	return null if at.is_empty() else Transform3D(Basis.IDENTITY,Vector3(at[0],at[1],at[2]))

## Whether the empty hook hangs that far off its receiver, whichever side of it.
func clear() -> bool:
	var aside: Variant = clear_beam()
	if aside == null or crane.attached_count() > 0:return false
	var seat: Vector3 = crane.route.back().origin
	return _flat(crane._beam_pose().origin,seat) > _flat(aside.origin,seat)-CLEAR_NEAR

## Where the carried load goes: the landing capture point until the snap starts,
## then the seat itself, until the load is seated. Holding C carries it there.
func target_load() -> Variant:
	if crane.task.ends_with("trial_pull"):return null
	if not visible or not ridden(crane.task) or crane.attached_count() == 0 or crane._installed():return null
	var guide = crane._guide()
	if crane.station == "receiver" and guide != null and guide.has_method("ride_target"):
		var seat: Variant = guide.ride_target()
		if seat != null:return seat
	if seating():return crane.route.back()
	var turning: Variant = _turning()
	return landing() if turning == null else turning

## Where a load its frame has still to turn over goes for that, or null.
func _turning() -> Variant:return crane._adapter().turning_target() if crane._adapter() != null else null

## The route point the rider flies the load to: over its receiver, from where the
## crane's own final approach has only to set it down. That is two points before
## the seat, or the last one when the route has no corner over the receiver (the
## arm rig's four points: two before the seat is still over the pickup). A load
## its receiver takes in from the side or below (the arms) starts out in front.
const OVER_RECEIVER := 1.0
func landing_index() -> int:
	# Enter under the floor from behind before dropping into the shoes.
	if crane.config.spec.has("dock_fork"):return crane.route.size()-3
	var route: Array[Transform3D] = crane.route
	var before := route.size()-3;var seat: Vector3 = route.back().origin;var last: Vector3 = route[before+1].origin
	if _flat(route[before].origin,seat) <= OVER_RECEIVER:return before
	return before+1 if _flat(last,seat) <= OVER_RECEIVER and last.y > seat.y else before
func landing() -> Transform3D:return crane.route[landing_index()]

static func _flat(a: Vector3, b: Vector3) -> float:return Vector2(a.x-b.x,a.z-b.z).length()

## The landing snap and the held-C final approach to the seat.
func seating() -> bool:
	return phase == "approach" or crane.station == "receiver" and (crane.motion == "down" or not crane.raised and crane.attached_count() > 0 and not crane._installed())

func _update_ghost() -> void:
	var beam: Variant = target_beam()
	if beam == null:
		ghost.visible = false;load_ghost.clear();return
	_build_ghost()
	ghost.global_transform = _deck_transform(beam)
	ghost.visible = true
	var loaded: bool = crane.attached_count() > 0
	# Green: lowering here will act. On the way to the seat it is the cyan
	# "move here" target again, so holding C on is clearly still needed.
	var ready: bool = (in_landing_zone() and not seating()) if loaded else in_pickup_zone()
	if not ready:_asked_tick = -ASK_TICKS
	elif phase == "fly":ready = _capture_error().is_empty()
	# High enough for its turn, the load alone shows the way on: the platform stays where it is.
	if loaded and _turning() != null:
		ready = crane._adapter().turn_ready()
		ghost.visible = not ready
	if ready != ghost_ready:
		ghost_ready = ready
		RigTarget.show_ready(ghost_material,ready);RigTarget.show_ready(load_ghost.material,ready)
	if loaded and crane.assembly_payload:load_ghost.show_target(crane.uid,target_load())
	elif loaded:load_ghost.show_node(crane.load_body,crane.uid,target_load())
	else:load_ghost.clear()

## Why holding C in the zone would be refused, asked a few times a second: it
## can take a machine's own sweep.
const ASK_TICKS := 10
var _asked_tick := -ASK_TICKS
var _asked := ""
func _capture_error() -> String:
	var tick := Engine.get_physics_frames()
	if tick-_asked_tick >= ASK_TICKS:
		_asked_tick = tick
		_asked = _landing_error() if crane._crane_owned() else _pickup_error()
		if _asked.is_empty():_asked = _way_down_error()
	return _asked

func _landing_error() -> String:
	var error: String = crane._receiver_error()
	return error if not error.is_empty() else crane._placement_error()

## The machine that stood in the way down when the rider last held C: the manual sends them to it, arrow and light,
## until it has gone or the hook flies on (service_crane.gd manual_control_entries()).
const LOOK_AGAIN := .5
var _barred := {}
func _bar(error: String) -> void:
	var sent := Refusal.way(error)
	_barred = {} if error.is_empty() or sent.get("machine",crane.equipment_id) == crane.equipment_id else {"reason":error,"sent":sent,"at":crane._beam_pose().origin,"left":LOOK_AGAIN}

func _look_again(delta: float) -> void:
	if _barred.is_empty():return
	_barred.left -= delta
	if crane._beam_pose().origin.distance_to(_barred.at) > CARRIED_ON:_barred = {}
	elif _barred.left <= 0:_bar(_way_down_error())

func held_up() -> String:return "" if _barred.is_empty() else Refusal.again(_barred.reason,_barred.sent)

## What was rolled or left on the floor where the platform or the load still has to come down, on
## the glide and the crane's own way after it. That way is swept for the load alone: a trolley there
## stopped the platform short without a word and threw the rider off it (2026-12-26).
func _way_down_error() -> String:
	var loaded: bool = crane._crane_owned()
	var frames: Array[Transform3D] = []
	if loaded and phase.is_empty() and crane.station=="source":frames.append_array([crane.load_pose(),crane.source_pose])
	elif not loaded:frames.append_array([crane._beam_pose(),_pickup_beam()])
	else:
		frames.append(load_frame if phase == "fly" else crane.load_pose())
		var next := landing_index() if phase == "fly" else maxi(landing_index(),ceili(crane.path-.001))
		for i in range(next,crane.route.size()):frames.append(crane.route[i])
	if not _left_near(frames):return ""
	for i in frames.size()-1:
		if loaded:
			crane._sweep(frames[i],frames[i+1],phase.is_empty() and crane.station=="source")
			var met := _left_there(crane.motion_obstruction.get("collider"))
			crane.motion_obstruction = {}
			if not met.is_empty():return met
		var from: Transform3D = crane._load_beam(frames[i]) if loaded else frames[i]
		var to: Transform3D = crane._load_beam(frames[i+1]) if loaded else frames[i+1]
		# A fixed thing it touches (a receiver's own post) must not hide what was left beside it.
		var past: Array[RID] = []
		for tries in 6:
			var body: Object = _platform_hit(from,to,past).get("collider")
			if not body is CollisionObject3D:break
			var met := _left_there(body)
			if not met.is_empty():return met
			past.append(body.get_rid())
	return ""

## Whether anything that rolls, or a loose part, is near these poses at all: the sweeps cost time.
const NEAR := 6.0
const ON_WHEELS := ["parts_trolley","floor_hoist","mobile_platform"]
func _left_near(frames: Array[Transform3D]) -> bool:
	var end: Vector3 = frames.back().origin
	for id in ON_WHEELS:
		var machine: Node3D = game.equipment.get_equipment(id)
		if machine != null and _flat(machine.global_position,end) < NEAR:return true
	var around := BoxShape3D.new();around.size = Vector3(NEAR*2,3,NEAR*2)
	return not Sweep.overlap(get_world_3d().direct_space_state,around,Transform3D(Basis.IDENTITY,Vector3(end.x,1.5,end.z)),PhysicsLayers.LOOSE_PARTS,_teleport_ignored(),.001).is_empty()

func _left_there(body: Object) -> String:
	return EquipmentRegistry.Motion.away(game.model,body) if is_instance_valid(body) else ""

## Copy the platform, hook and spreader meshes once per route and spreader size.
func _build_ghost() -> void:
	var key := [crane.task,crane.rig_size,platform.position]
	if key == ghost_key:return
	ghost_key = key
	for child in ghost.get_children():child.free()
	# The spreader where it hangs over the platform, wherever either stands now (a save just loaded).
	var hung := _deck_transform(Transform3D.IDENTITY).affine_inverse()*Transform3D(Basis.IDENTITY,crane.rig_bar.position)
	for source in [root,crane.rig_bar]:
		var inverse: Transform3D = (Transform3D.IDENTITY if source == root else hung)*source.global_transform.affine_inverse()
		for mesh in source.find_children("*","MeshInstance3D",true,false):
			if lamp_model.is_ancestor_of(mesh) or not mesh.is_visible_in_tree() or mesh.mesh == null:continue
			var copy := MeshInstance3D.new();copy.mesh = mesh.mesh;copy.material_override = ghost_material
			copy.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			ghost.add_child(copy);copy.transform = inverse*mesh.global_transform

func rider() -> CharacterBody3D:
	var floor = EquipmentRegistry.rider_floor(game)
	return game.get("player") if floor == body else null

func controls() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	if not visible:return result
	result.append(crane.control_entry(operate_cap,"ride:operate","Stop operating" if controls_ui.is_open else "Operate",OPERATE_RADIUS,{"point":operate_cap.global_position,"allowed":[body],"success_toast":false}))
	var access = game.equipment.get_equipment("workshop_access")
	if access != null:
		var opening: bool = not access.front_open("upper") and access.channels["20.6"].goal < .5
		result.append(crane.control_entry(upper_cap,"ride:upper","Upper gantry · "+("Open" if opening else "Close"),SWITCH_RADIUS,{"point":upper_cap.global_position,"allowed":[body],"performs":{"machine":"workshop_access","action":"upper_open" if opening else "upper_close"}}))
	# One switch, like the gantry's: it engages an empty spreader, releases a load.
	result.append(crane.control_entry(magnets_cap,"ride:magnets","Magnets · "+("Release" if crane.attached_count() > 0 else "Engage"),SWITCH_RADIUS,{"point":magnets_cap.global_position,"allowed":[body]}))
	return result

## The ghost target while the rider drives (the Operate cap is cued before that): with a load on, where
## the load goes, else where the platform and the empty spreader do.
func manual_target() -> Variant:
	if not controls_ui.is_open:return null
	var load_box: Variant = load_ghost.bounds()
	return load_box if load_box != null else preload("res://scripts/manual_cue_marker.gd").bounds_of(ghost)

## Whether the player cannot walk onto the platform from where they stand: off
## it while it hangs above the floor, unless they are on a deck beside it. The
## crane teleporter is the way back, so cues go there, never to a cap in the air.
func out_of_reach() -> bool:
	if not visible or not is_instance_valid(game.get("player")) or rider() != null:return false
	var deck := _deck_world()
	if deck.y <= STEP_HEIGHT:return false
	var gap: Vector3 = deck-game.player.global_position
	return absf(gap.y) > STEP_HEIGHT or Vector2(gap.x,gap.z).length() > STEP_REACH

## Manual cues for the ride's own steps: the Operate cap until the platform
## controls are open, then the magnet switch to engage and to release; the
## crane teleporter while the platform is out of reach.
func manual_control_entries(command: String) -> Array[Dictionary]:
	if out_of_reach():return crane.console_entries()
	# Like every manual cue this shows at any distance; pressing checks reach.
	var wanted := ""
	match command:
		"ride_pickup","ride_carry","ride_land","ride_seat","ride_clear":if not controls_ui.is_open and not game.paused:wanted = "ride:operate"
		"ride_engage":if engage_error().is_empty():wanted = "ride:magnets"
		"ride_release":if release_error().is_empty():wanted = "ride:magnets"
	var result: Array[Dictionary] = []
	for entry in controls():
		if entry.action == wanted:result.append(entry)
	return result

func action_error(action: String) -> String:
	if game.paused:return Refusal.PAUSED
	match action:
		"teleport":return teleport_error()
		"operate":return operate_error()
		"upper":
			if not visible:return NOT_ABOARD
			return _reach_error(upper_cap)
		"magnets":
			if not visible:return NOT_ABOARD
			var error := release_error() if crane.attached_count() > 0 else engage_error()
			return error if not error.is_empty() else _reach_error(magnets_cap)
	return "Unknown crane control."

## The magnets engage only with the empty spreader seated on the waiting load's
## lifting points, where the pickup glide leaves it (user, 2026-12-22).
func engage_error() -> String:
	if not docked():return Refusal.RAISE_CRANE if _let_go() else Refusal.LOWER_CRANE
	var error := _pickup_error()
	if error.is_empty() and crane._adapter()!=null:return crane._adapter().engagement_error()
	return error

## The empty spreader sits on the waiting load's lifting points, magnets off.
func docked() -> bool:
	return phase.is_empty() and crane.attached_count() == 0 and crane.station == "source" and not crane.raised and crane.motion.is_empty() and ridden(crane.task) and crane._waiting(crane.task)

## The load is over its landing: in the capture zone, or past it on the
## landing glide and the final approach, until the magnets let go.
func over_landing() -> bool:
	return crane.attached_count() > 0 and (crane.station == "receiver" or seating() or in_landing_zone())

## The magnets let go only of a load landed on its receiver, once it holds there.
func release_error() -> String:
	if crane.attached_count() == 0:return "Nothing on the magnets"
	if crane.raised or not crane.motion.is_empty():return Refusal.LOAD_DOWN
	if crane.station!="receiver" and (crane.station!="source" or (not crane.task.ends_with("trial_pull") and not crane._waiting(crane.task))):return Refusal.LOAD_DOWN
	for id in crane.END_IDS:
		if crane.endpoints[id].state == "attached":
			var error: String = crane._detach_rule_error(id,true)
			if not error.is_empty():return error
	return ""

func _release() -> void:
	for id in crane.END_IDS:
		if crane.endpoints[id].state == "attached":crane.endpoints[id] = {"state":"stowed","point":""}
	crane.release_pending = false
	if crane.config.spec.has("trial") and crane._installed():
		var fork = game.equipment.get_equipment(crane.config.spec.get("hand","")+"socket_fork")
		fork.work(fork.ID,crane.config.spec.trial)
	clang.play()
	crane._refresh()
	if is_instance_valid(game.get("hud")):game.hud.refresh()

func request(action: String) -> String:
	var error := action_error(action)
	if not error.is_empty():return error
	match action:
		"teleport":teleport()
		# Operate toggles: pressed while driving, it hands the controls back.
		"operate":
			if controls_ui.is_open:controls_ui.shut();return ""
			return controls_ui.open()
		"upper":
			var access = game.equipment.get_equipment("workshop_access")
			return access.request("upper_close" if access.channels["20.6"].goal > .5 else "upper_open")
		"magnets":
			if crane.attached_count() > 0:_release()
			else:_attach()
	return ""

func _reach_error(cap: Node3D) -> String:
	if game.camera.global_position.distance_to(cap.global_position)>game.REACH:return Refusal.CLOSER
	if not game._visible(cap.global_position,[body]):return Refusal.UNSEEN
	return ""

func operate_error() -> String:
	if not visible or out_of_reach():return NOT_ABOARD
	if rider() == null:return "Get on the platform"
	return _reach_error(operate_cap)

func _boarding(data: Dictionary) -> Vector3:return AssemblyRuntime.vec(data.boarding)
func _deck_world() -> Vector3:return _deck_transform(crane._beam_pose())*platform.position

## The beam pose that rests the deck centre on the boarding spot.
func _boarding_beam(data: Dictionary) -> Transform3D:
	return Transform3D(Basis.IDENTITY,_boarding(data)-_deck_offset(data))

## The trip the teleporter brings the player to: the one the hook is on, while it
## holds a load, a magnet is in hand, the manual still wants it up off what it put
## down, or its load can still be fetched and the manual wasn't turned to another;
## else the next one. With no load left, the hook where it is.
func trip() -> String:
	if not crane._empty() or crane.still_down():return crane.task
	# Space starts free flight before the collar clears the receiver.
	# Reboard that hook until the adapter's lift target is reached.
	var adapter: CraneParticipant = crane._adapter()
	if crane.station == "receiver" and adapter != null and adapter.raised_target() != null:return crane.task
	var turned: String = crane.turned_to()
	if ridden(turned):return turned
	if flying() and crane._waiting(crane.task) and crane._ready_error(crane.task).is_empty():return crane.task
	var next: String = crane.next_trip()
	return next if ridden(next) else crane.task

## Whether the hook stays exactly where it hangs for that trip: it holds a load,
## or it is already out on it. Otherwise it goes to the trip's boarding spot.
func _stays(key: String) -> bool:
	if not crane._empty():return true
	return key == crane.task and (flying() or crane.station != "park") and not crane.motion.begins_with("go:")

## The teleporter's one control (user, 2026-12-24): the player stands on the crane
## platform, wherever it is, so the crane can never be left out of reach. Only
## something standing in the way refuses it. Already aboard, it works the same:
## the hook stays, or goes to the next trip's boarding spot with the player.
func teleport_error() -> String:
	var error: String = crane.console_access_error()
	if not error.is_empty():return error
	var key := trip()
	if not ridden(key):return "Nothing to lift yet"
	var stays := _stays(key)
	if not stays:
		error = _footprint_error(key)
		if not error.is_empty():return error
	return str(_standing(key,_teleport_frame(key,stays),stays).get("error",""))

func teleport() -> void:
	var key := trip()
	var stays := _stays(key)
	var frame := _teleport_frame(key,stays)
	var at: Vector3 = _standing(key,frame,stays).get("at",frame.origin)
	if controls_ui.is_open:controls_ui.shut()
	halt()
	if stays:take_over()
	else:_bring(key)
	game.player_controller.arrive(at,operate_cap.global_position+platform.global_basis*ARRIVAL_AIM)
	clunk.play()
	_pose()
	if is_instance_valid(game.get("hud")):game.hud.refresh()

## Where a trip's rider arrives on the deck, out from the hook and along it. A
## route's own `standing` is for a receiver the controls would hide from there.
func arrival_spot(key: String) -> Vector2:
	var own: Array = spec.routes[key].get("standing",[])
	return STANDING_SPOTS[0] if own.is_empty() else Vector2(own[0],own[1])

## The deck, as the player will find it: its middle, +X out from the hook.
func _teleport_frame(key: String, stays: bool) -> Transform3D:
	var data: Dictionary = spec.routes[key]
	var frame := _deck_transform(crane._beam_pose() if stays else _boarding_beam(data),data)
	return frame.translated_local(_deck_local(data))

## The empty hook goes straight to a trip's boarding spot with that trip's
## spreader and platform side.
func _bring(key: String) -> void:
	if key != crane.task:crane._select_route(key)
	crane.station = "park";crane.raised = true;crane.motion = "";crane.progress = 0;crane.moving = false;crane.travel_from = null;crane.blocked_reason = ""
	held_motion = "";velocity = Vector3.ZERO;blocked_reason = "";weight = 0
	hook = _boarding_beam(spec.routes[key]).origin;phase = "fly"
	_configure_route()
	crane._refresh()

## The rider has the crane as it hangs: a lift or landing left part way goes on
## with held Space or C, and a raised hook flies from where it is.
func take_over() -> void:
	if flying():return
	if crane.motion in ["up","down"]:
		held_motion = crane.motion;crane.moving = false
		return
	if not crane.raised:return
	hook = crane._beam_pose().origin
	if crane._crane_owned():
		load_frame = crane.load_pose()
		var through := _lift_through()
		weight = clampf((crane.path-1)/maxf(1,through-1),0,1)
		phase = "lift" if through > 1 and weight < 1 else "fly"
		crane.station = "source"
	else:phase = "fly"
	crane.motion = "";crane.progress = 0;crane.moving = false;crane.travel_from = null;crane.blocked_reason = ""
	velocity = Vector3.ZERO;held_motion = ""
	crane._refresh()

## A trip's platform, hook block and empty spreader, in the platform's frame.
func _footprint(key: String) -> Array[Dictionary]:
	if _footprints.has(key):return _footprints[key]
	var data: Dictionary = spec.routes[key]
	var shapes: Array[Dictionary] = []
	for shape in body.get_children():
		if shape is CollisionShape3D:shapes.append({"shape":shape.shape,"transform":Transform3D(Basis.IDENTITY,_shape_at(shape,_deck_local(data)))})
	var spreader: AABB = crane.spreader_bounds(crane.layout.crane_contract(key))
	var bar := BoxShape3D.new();bar.size = spreader.size
	var frame := _deck_transform(Transform3D.IDENTITY,data)
	shapes.append({"shape":bar,"transform":frame.affine_inverse()*Transform3D(Basis.IDENTITY,spreader.get_center())})
	_footprints[key] = shapes
	return shapes

## What stands where the platform would appear.
func _footprint_error(key: String) -> String:
	var data: Dictionary = spec.routes[key]
	var frame := _deck_transform(_boarding_beam(data),data)
	var ignored := _teleport_ignored()
	for entry in _footprint(key):
		var hit := Sweep.overlap(get_world_3d().direct_space_state,entry.shape,frame*entry.transform,PhysicsLayers.ALL,ignored,.001)
		if not hit.is_empty():
			var leg := _leg_on_the_way(hit.get("collider"))
			return leg if not leg.is_empty() else _in_the_way(hit)
	return ""

## A leg, or its empty cart, between the leg table and the gantry blocks the
## trips whose hook comes down on its rails: it only has to finish its way.
func _leg_on_the_way(collider: Object) -> String:
	var rail = game.equipment.get_equipment("leg_rail")
	if rail == null or not collider is Node or rail.on_table() or rail.travel_z >= float(rail.spec.bay_z)-rail.EPS:return ""
	var leg: String = rail.active_assembly
	var braces = game.equipment.get_equipment("joint_restraints")
	var its_own: bool = rail.layout.cradle.is_ancestor_of(collider) or braces != null and braces.fixtures.any(func(fixture):return fixture.node.is_ancestor_of(collider))
	if not its_own and not (collider.has_meta("assembly_id") and game.model.top_level(str(collider.get_meta("assembly_id"))) == leg):return ""
	if rail.engaged and game.model.assemblies[leg].parent.is_empty():return Refusal.to("leg_rail","kit:cart","Drive the leg cart forward")
	return Refusal.to("leg_rail","kit:cart","Drive the leg cart back")

## Where the player stands on the deck: {"at"}, or {"error"} when it is full.
func _standing(key: String, frame: Transform3D, stays: bool) -> Dictionary:
	var person := CapsuleShape3D.new();person.radius = .26;person.height = 1.68
	var ignored := _teleport_ignored()
	var first := {}
	for height in STANDING_HEIGHTS:
		for spot in [arrival_spot(key)]+STANDING_SPOTS:
			var at: Vector3 = frame*Vector3(spot.x,height,spot.y)
			var hit := Sweep.overlap(get_world_3d().direct_space_state,person,Transform3D(Basis.IDENTITY,at+Vector3.UP*.87),PhysicsLayers.ALL,ignored,.001)
			if hit.is_empty():return {"at":at}
			if first.is_empty():first = hit
	return {"error":_in_the_way(first)}

## The platform itself, the player and what they carry.
func _teleport_ignored() -> Array[RID]:
	var ignored: Array[RID] = [body.get_rid(),game.player.get_rid()]
	var carried = crane.carried_body()
	if carried != null:Sweep.collect_rids(carried,ignored)
	return ignored

func _in_the_way(hit: Dictionary) -> String:
	var named: String = Names.obstacle(game.model,hit.get("collider"))
	return Refusal.IN_THE_WAY if named.is_empty() else Refusal.move(Names.brief(named))

func halt() -> void:
	velocity = Vector3.ZERO;_refused = {};_over_judged = {}
	if not held_motion.is_empty():crane.moving = false
	var guide = crane._guide()
	if guide != null and guide.has_method("ride_drives") and guide.ride_drives():guide.ride_drive(0)

## A parked empty crane whose next load is ridden carries that load's rig, so
## the platform never hangs beside another route's spreader.
func _match_rig() -> void:
	if not phase.is_empty() or not crane._empty() or crane.station != "park" or not crane.motion.is_empty():return
	var next: String = crane.next_trip()
	if ridden(next) and crane.task != next:
		crane._select_route(next);_configure_route();crane._refresh()

## One physics tick before the crane's own motion.
func physics(delta: float) -> void:
	_match_rig()
	if not visible and route().is_empty():return
	_look_again(delta)
	if controls_ui.is_open:controls_ui.physics(delta)
	elif phase == "fly" and not velocity.is_zero_approx():drive(Vector3.ZERO,delta)
	elif not held_motion.is_empty():crane.moving = false
	# A refusal on the platform's panel lights the control it names, as a prompt's does.
	var guide: Variant = game.get("manual_control_guidance")
	if controls_ui.is_open and not blocked_reason.is_empty() and is_instance_valid(guide):
		# The teleporter on the floor is no use to who is already up here.
		Refusal.show(blocked_reason,{} if blocked_way.get("way") == ["ride:teleport"] else blocked_way)
		guide.heed(blocked_reason)
	_pose()

## Held input from the platform controls: x/z in the world, y up/down, each -1..1.
func drive(input: Vector3, delta: float) -> void:
	blocked_reason = ""
	var dt := clampf(delta,0,.05)
	match phase:
		"dock","approach":
			_glide(input.y < 0,dt);return
		"lift":
			if input.y <= 0 and not input.is_zero_approx():blocked_reason = "Finish lifting"
			_lift(input.y > 0,dt);return
		"":
			_route_hold(input,dt);return
	var max_speed: float = spec.get("speed",2.0)
	var target := Vector3(input.x,0,input.z)*max_speed+Vector3.UP*input.y*float(spec.get("lift_speed",1.0))
	var rate_h: float = spec.get("braking",3.0) if is_zero_approx(input.x) and is_zero_approx(input.z) else spec.get("acceleration",1.6)
	var rate_v: float = spec.get("braking",3.0) if is_zero_approx(input.y) else spec.get("acceleration",1.6)*1.5
	velocity.x = move_toward(velocity.x,target.x,rate_h*dt);velocity.z = move_toward(velocity.z,target.z,rate_h*dt)
	velocity.y = move_toward(velocity.y,target.y,rate_v*dt)
	if input.y < 0 and (_try_return(dt) or _try_capture(dt)):return
	if velocity.is_zero_approx():_refused = {};return
	var step: Vector3 = velocity*dt
	var from: Transform3D = crane._beam_pose()
	var floor_y := DECK_REST-_deck_offset().y
	var grounded := ""
	if from.origin.y+step.y < floor_y:
		step.y = floor_y-from.origin.y;velocity.y = 0
		# Under some loads the platform is the first to stand on the floor.
		if input.y < 0 and crane._crane_owned():grounded = Refusal.RAISE_CRANE
	var ceiling: float = _ceiling()
	if from.origin.y+step.y > ceiling:step.y = ceiling-from.origin.y;velocity.y = 0
	var landed := _floor_error(step)
	if not landed.is_empty():
		grounded = landed
		step.y = minf(0,FLOOR_GAP-_load_low());velocity.y = 0
		if step.y > -.0001:step.y = 0
	# Judged by the way the keys push: the velocity's first tick points at 45 degrees.
	var way := Vector3(input.x,0,input.z) if input.x != 0 or input.z != 0 else Vector3(step.x,0,step.z)
	var error := _move(step,way.normalized())
	if not error.is_empty():
		blocked_reason = error;velocity = Vector3(0,velocity.y,0)
		# Held Space still rises at what stops the way across.
		if step.y <= 0 or way.is_zero_approx() or not _move(Vector3.UP*step.y,Vector3.ZERO).is_empty():velocity.y = 0
	_hold_reason(input,grounded)

## A stopped hook creeps on up to what stops it, in steps that are clear, and a
## swaying view turns the push a little: the reason stays up while the same push
## has not carried the hook on. The floor's own reason waits for it to go: the two
## took turns while a load on the floor was pushed at something.
const SAME_PUSH := .9
const CARRIED_ON := .1
var _refused := {}
func _hold_reason(input: Vector3, grounded: String) -> void:
	var push := input.normalized();var at: Vector3 = crane._beam_pose().origin
	if not blocked_reason.is_empty():_refused = {"reason":blocked_reason,"sent":blocked_way,"push":push,"at":at}
	elif not _refused.is_empty() and push.dot(_refused.push) >= SAME_PUSH and (at-_refused.at).dot(push) < CARRIED_ON:blocked_reason = Refusal.again(_refused.reason,_refused.sent)
	else:_refused = {};blocked_reason = grounded

## The highest the hook goes.
func _ceiling() -> float:return float(crane.config.spec.get("overhead_y",23))-1.2

## `way`: where the push goes across, for the reason; the step's own by default.
func _move(step: Vector3, way: Vector3 = Vector3(step.x,0,step.z).normalized()) -> String:
	var error := _blocked(step)
	if not error.is_empty():return _over(error,way)
	if crane._crane_owned():load_frame = load_frame.translated(step)
	else:hook = crane._beam_pose().origin+step
	crane._refresh()
	return ""

## Why the hook, with its load and platform, can't fly this step; "" when it can.
func _blocked(step: Vector3) -> String:
	var from: Transform3D = crane._beam_pose()
	var to := from.translated(step)
	var error := _floor_error(step)
	if error.is_empty() and crane._adapter()!=null:error = crane._adapter().flight_error(from,to)
	if error.is_empty():error = _shaft_error(from,step)
	if not error.is_empty():return error
	if crane._crane_owned():
		var next := load_frame.translated(step)
		error = crane._sweep(load_frame,next)
		if error.is_empty():error = _upper_error(crane._load_beam(next),true,next)
	else:error = _upper_error(to,false)
	return _platform_sweep(from,to) if error.is_empty() else error

## The arm rig stands with its feet on the floor, so its sweep drops the floor for
## a step that ends at it: only this holds a load up there away from its receiver.
func _floor_error(step: Vector3) -> String:
	if step.y >= 0 or not crane._crane_owned() or _load_low()+step.y >= FLOOR_GAP-.0002:return ""
	return Refusal.RAISE_CRANE

## The lowest solid of the carried load, with what its rig carries, in the world;
## INF for a load without solids. Measured once per shape of the load and turn.
var _low := {"key":[],"y":INF}
func _load_low() -> float:
	var solids: Array[Dictionary] = crane.load_geometry().shapes.duplicate()
	var adapter = crane._adapter()
	if adapter != null:solids.append_array(adapter.transport_shapes())
	var key := [crane.uid,crane.load_body.get_meta("collision_revision",-1),solids.size(),load_frame.basis]
	if _low.key != key:_low = {"key":key,"y":_lowest(solids,Transform3D(load_frame.basis,Vector3.ZERO))}
	return load_frame.origin.y+_low.y

static func _lowest(solids: Array[Dictionary], frame: Transform3D) -> float:
	var low := INF
	for entry in solids:
		var bounds = Sweep.local_bounds(entry.shape)
		if bounds != null:low = minf(low,(frame*entry.transform*(bounds as AABB)).position.y)
	return low

## Stopped on its way across by something the crane can fly over: say so. Judged
## once per obstacle, one short sweep a tick (OVER_SLICE): with a long load a tall
## rise costs several frames in one go. The plain refusal shows until it is known.
const OVER_SLICE := .25
## They stand to the roof or close the hall in: no height takes the crane over them.
const NEVER_OVER := ["crane column","crane","wall","ceiling","roof","door","floor"]
## A verdict holds this far round the push it was judged at, and this far from its
## place across, down, or (when there was no way over) up.
const SAME_WAY := .94
const SAME_PLACE := .5
## Obstacle name: {"task", "way", "at", "sweeps": those left as [from, step] offsets, "over"}
var _over_judged := {}
func _over(error: String, way: Vector3) -> String:
	var hit: Dictionary = crane.motion_obstruction
	var named := str(hit.get("scenery",""))
	if hit.get("error","") != error or named.is_empty() or way.is_zero_approx():return error
	for lift in _lifts():
		if lift.is_ancestor_of(hit.collider):return _round()
	# Not to be flown over, and behind a lift from here: that way it never comes there.
	var target: Variant = target_beam()
	var lift_between: Node3D = _way_round(target.origin) if target is Transform3D else null
	if lift_between != null and named in BY_THE_GANTRY:return _round()
	if named in NEVER_OVER:return error
	var at: Vector3 = crane._beam_pose().origin
	var known: Dictionary = _over_judged.get(named,{})
	if known.is_empty() or known.task != crane.task or way.dot(known.way) < SAME_WAY or _flat(at,known.at) > SAME_PLACE or known.at.y-at.y > SAME_PLACE or not known.over and at.y-known.at.y > SAME_PLACE:
		var sweeps = _over_sweeps(hit.collider,way)
		# The last verdict stays up until the new one is known.
		known = {"task":crane.task,"way":way,"at":at,"sweeps":sweeps if sweeps is Array else [],"over":known.get("over",false) and sweeps is Array}
		_over_judged[named] = known
	if not known.sweeps.is_empty():
		var next: Array = known.sweeps.pop_front()
		var kept := [load_frame,hook]
		load_frame = load_frame.translated(next[0]);hook += next[0]
		var clear := _blocked(next[1]).is_empty()
		load_frame = kept[0];hook = kept[1]
		crane.motion_obstruction = hit
		if not clear:known.sweeps.clear()
		if known.sweeps.is_empty():known.over = clear
	return "Go over the %s" % Names.brief(named) if known.over else error

## What has to be clear to pass over `obstacle`: the metre on from the height that
## clears it, which most often fails, then the rise to there. False when it is too tall.
func _over_sweeps(obstacle: Node3D, way: Vector3) -> Variant:
	var solids: Array[Dictionary] = []
	Sweep.collect_shapes(obstacle,Transform3D.IDENTITY,solids)
	var top := -INF
	for entry in solids:
		var bounds = Sweep.local_bounds(entry.shape)
		if bounds != null:top = maxf(top,(entry.transform*(bounds as AABB)).end.y)
	var beam: Transform3D = crane._beam_pose()
	var low: float = minf(bounds_at(beam).position.y,beam.origin.y+crane.rig_bar.position.y-crane.rig_size.y/2)
	if crane._crane_owned():low = minf(low,_load_low())
	var rise := top-low+.1
	if rise <= 0 or beam.origin.y+rise > _ceiling():return false
	var sweeps: Array = []
	for leg in [[Vector3.UP*rise,way],[Vector3.ZERO,Vector3.UP*rise]]:
		var parts := ceili(leg[1].length()/OVER_SLICE)
		for i in parts:sweeps.append([leg[0]+leg[1]*i/parts,leg[1]/parts])
	return sweeps

## A lift stands taller than the hook can take a platform or a load.
func _round() -> String:return "Go around the lift"

## What stands in and behind the gantry, beside a lift: it closes the way across there at any height.
const BY_THE_GANTRY := ["gantry","bay tower","rope rig"]
## The lift to go round to a place behind the gantry's line and beside its opening (the stores by the hall's
## west wall): neither its open front nor the bay behind it leads there. Null where the way is through it.
func _way_round(goal: Vector3) -> Node3D:
	var front := CraneRoute.upper_band()
	if goal.z < front.position.z or goal.x > front.position.x and goal.x < front.end.x:return null
	var from: float = crane._beam_pose().origin.x
	for lift in _lifts():
		var between: float = lift.shaft().get_center().x
		if (from-between)*(goal.x-between) < 0.0:return lift
	return null
func _lifts() -> Array:return ["left_lift","right_lift"].map(func(id):return game.equipment.get_equipment(id)).filter(func(lift):return lift != null)

## A shaft is open air between its guides, so no sweep meets it, and its car may
## come through: nothing that hangs from the hook flies in, over the car or under it.
## A hook that is in there already (an old save) can leave.
const SHAFT_REACH := 12.0
func _shaft_error(beam: Transform3D, step: Vector3) -> String:
	for lift in _lifts():
		var shaft: AABB = lift.shaft()
		if _flat(beam.origin,shaft.get_center()) > SHAFT_REACH:continue
		if _hangs_in(shaft,step) and not _hangs_in(shaft,Vector3.ZERO):return _round()
	return ""

## Whether the load, its rig, the platform, its hanger or the rider is in `space`
## once the hook has moved by `step`.
func _hangs_in(space: AABB, step: Vector3) -> bool:
	var beam: Transform3D = crane._beam_pose().translated(step)
	var deck := _deck_transform(beam)
	var hung: Array = platform_shapes_at(beam)
	for part: MeshInstance3D in root.get_node("Hanger").find_children("*","MeshInstance3D",true,false):
		if (deck*root.global_transform.affine_inverse()*part.global_transform*part.mesh.get_aabb()).intersects(space):return true
	var adapter = crane._adapter() if crane._crane_owned() else null
	if crane._crane_owned():
		var frame := load_frame.translated(step)
		var geometry: Sweep.RigidGeometry = crane.load_geometry()
		var solids: Array[Dictionary] = (geometry.shapes if geometry.proxy.is_empty() else geometry.proxy).duplicate()
		if adapter != null:solids.append_array(adapter.transport_shapes())
		for entry in solids:hung.append({"shape":entry.shape,"world":frame*entry.transform})
		if adapter != null:hung.append_array(adapter.rig_solids(frame,0))
		elif crane.config.spec.has("spreader_points"):hung.append_array(crane.rig_solids(frame))
	# An empty hook, and a load without lifting points of its own, has the plain bar.
	if adapter == null and is_instance_valid(crane.rig_bar) and not (crane._crane_owned() and crane.config.spec.has("spreader_points")):
		var bar := BoxShape3D.new();bar.size = crane.rig_size
		hung.append({"shape":bar,"world":beam.translated(crane.rig_bar.position)})
	return hung.any(func(entry):
		var bounds = Sweep.local_bounds(entry.shape)
		return bounds != null and (entry.world*(bounds as AABB)).intersects(space))

## Cables, spreader and platform must not cross a closed or closing upper leaf;
## leaves that have started to open let them through.
func _upper_error(beam: Transform3D, loaded: bool, frame: Transform3D = Transform3D.IDENTITY) -> String:
	var access = game.equipment.get_equipment("workshop_access")
	if access == null or access.front_opened("upper"):return ""
	var bounds: AABB = crane._upper_envelope(frame if loaded else crane.load_pose(),beam,loaded)
	if not bounds.intersects(CraneRoute.upper_band()):return ""
	var target: Variant = target_beam()
	var lift_between: Node3D = _way_round(target.origin) if target is Transform3D else null
	return _round() if lift_between != null else Refusal.gantry("upper","open")

func bounds_at(beam: Transform3D) -> AABB:
	var frame := _deck_transform(beam)
	var deck: Vector3 = frame*platform.position
	var reach := frame.basis.x*.8+frame.basis.z*.8
	var low := deck-Vector3(absf(reach.x),.1,absf(reach.z))
	return AABB(low,Vector3(absf(reach.x)*2,2.0,absf(reach.z)*2)).merge(AABB(beam.origin-Vector3(.35,0,.35),Vector3(.7,_hook_above()+.05,.7)))

## The platform and its rider as world shapes with the beam at `beam`, for a
## machine that moves the hook with its load (the core guide driving it in).
func platform_shapes_at(beam: Transform3D) -> Array:
	var result: Array = []
	if not visible:return result
	var frame := _deck_transform(beam)
	var local: Array[Dictionary] = []
	var inverse := body.global_transform.affine_inverse()
	Sweep.collect_shapes(body,inverse,local)
	var person = rider()
	if person != null:Sweep.collect_shapes(person,inverse,local)
	for entry in local:result.append({"shape":entry.shape,"world":frame*entry.transform})
	return result

func platform_rids() -> Array[RID]:
	var result: Array[RID] = [body.get_rid()]
	var person = rider()
	if person != null:Sweep.collect_rids(person,result)
	return result

## The platform with its rider is part of the crane's moving envelope.
func _platform_sweep(from: Transform3D, to: Transform3D) -> String:return _platform_hit(from,to).get("error","")

func _platform_hit(from: Transform3D, to: Transform3D, past: Array[RID] = []) -> Dictionary:
	if from.origin.is_equal_approx(to.origin):return {}
	var start := _deck_transform(from)
	var shapes: Array[Dictionary] = []
	Sweep.collect_shapes(body,body.global_transform.affine_inverse(),shapes)
	# The empty spreader bar hangs below the hook block; a loaded rig is the crane's sweep.
	if not crane._crane_owned() and phase != "approach" and is_instance_valid(crane.rig_bar):
		var bar = BoxShape3D.new();bar.size = crane.rig_size
		shapes.append({"shape":bar,"transform":start.affine_inverse()*Transform3D(Basis.IDENTITY,from.origin+crane.rig_bar.position)})
		if crane._adapter() != null:
			for own in crane._adapter().hanging():shapes.append({"shape":own.shape,"transform":start.affine_inverse()*Transform3D(Basis.IDENTITY,from.origin)*own.transform})
	var person = rider()
	if person != null:Sweep.collect_shapes(person,body.global_transform.affine_inverse(),shapes)
	var carried = crane.carried_body()
	if carried != null and person != null:Sweep.collect_shapes(carried,body.global_transform.affine_inverse(),shapes)
	var own: Array[RID] = [body.get_rid()]
	var ignored: Array[RID] = crane.without_passengers(own)
	ignored.append_array(past)
	if not crane._crane_owned() and crane._adapter()!=null:ignored.append_array(crane._adapter().empty_contacts(from,to))
	if person != null:ignored.append(person.get_rid())
	if carried != null:Sweep.collect_rids(carried,ignored)
	if crane._crane_owned() or phase in ["lift","approach"]:
		# Mounted children are nested under the load, so its RIDs cover them.
		ignored.append_array(crane.load_geometry().rids)
	var end := _deck_transform(to)
	var samples := Sweep.steps(start,end,2.5,.04)
	return EquipmentRegistry.Motion.sweep(crane,[{"shapes":shapes,"margin":.001,"linear":true}],samples,func(p: float) -> Transform3D:return start.interpolate_with(end,p),ignored)

## Centre over the pickup at the current height, then reverse the first
## vertical leg. The normal descent closes clamps and transfers ownership.
func _try_return(dt: float) -> bool:
	if not crane._crane_owned() or crane.station!="source":return false
	var zone: Dictionary = route().get("pickup_capture",{})
	var source: Transform3D = crane.source_pose
	var offset := load_frame.origin-source.origin
	var rise: float = crane.route[1].origin.y-source.origin.y
	if zone.is_empty() or offset.y<0 or offset.y>minf(rise,zone.height):return false
	offset.y = 0
	if offset.length()>zone.radius:return false
	velocity = Vector3.ZERO
	if not load_frame.basis.is_equal_approx(source.basis):
		blocked_reason = crane._adapter().ask("kit:over","Finish turning") if _turning() != null and crane._adapter().turn_ready() else Refusal.RAISE_CRANE
		return true
	blocked_reason = crane.action_error("down")
	if not blocked_reason.is_empty():return true
	if offset.length()>.0001:
		blocked_reason = _move(-offset.limit_length(GLIDE_SPEED*dt))
		return true
	var fraction := (load_frame.origin.y-source.origin.y)/rise
	phase = ""
	held_motion = "down"
	crane.motion = "down"
	crane.progress = (1.0-fraction)*(.9 if crane.config.spec.has("source_equipment") else 1.0)
	crane.moving = false
	crane.blocked_reason = ""
	_way_asked = false
	crane._refresh()
	return true

## Empty and lowering inside the pickup zone: glide onto the lifting points.
## Loaded and lowering inside the landing zone: glide to the final approach.
func _try_capture(dt := 1.0/60) -> bool:
	var r := route()
	if r.is_empty():return false
	if crane._crane_owned():
		# Held C flies the arm rig over from its lift by itself, too.
		capture_index = landing_index()
		if not _in_capture(capture_index):capture_index = crane.route.size()-3
		if not _in_capture(capture_index):return false
		var error := _landing_error()
		if error.is_empty():error = _way_down_error()
		_bar(error)
		if not error.is_empty():blocked_reason = error;velocity = Vector3.ZERO;return true
		glide_from = load_frame;glide_to = crane.route[capture_index]
		weight = 0;phase = "approach";velocity = Vector3.ZERO
		return true
	if crane.attached_count()>0 or not crane._waiting(crane.task) or not in_pickup_zone():return false
	var error := _pickup_error()
	if error.is_empty():error = _way_down_error()
	_bar(error)
	if not error.is_empty():blocked_reason = error;velocity = Vector3.ZERO;return true
	var adapter: CraneParticipant = crane._adapter()
	if adapter!=null and adapter.dock_height()>0:
		var offset: Vector3 = crane._beam_pose().origin-_pickup_beam().origin
		var across := offset.slide(Vector3.UP)
		if across.length()>.0001:
			velocity = Vector3.ZERO
			blocked_reason = _move(-across.limit_length(GLIDE_SPEED*dt))
			return true
	glide_from = crane._beam_pose();glide_to = crane._station_beam("source",false)
	weight = 0;phase = "dock";velocity = Vector3.ZERO
	return true

## Why the waiting load can't be taken now, checked at the snap and again as
## the magnets engage.
func _pickup_error() -> String:
	var error: String = crane.why_not(crane.task)
	var adapter: CraneParticipant = crane._adapter()
	if error.is_empty() and phase=="fly" and adapter!=null and adapter.dock_height()>0:
		var offset: Vector3 = crane._beam_pose().origin-_pickup_beam().origin
		if offset.slide(Vector3.UP).length()>.0001 and offset.y<adapter.dock_height():return Refusal.RAISE_CRANE
	if error.is_empty() and crane.config.spec.has("source_equipment"):
		error = crane._source_station().source_error(crane.uid)
		if error.is_empty():error = crane._source_station().lift_error(crane.uid)
	if error.is_empty() and not game.model.support_occupant(crane.support).is_empty():error = Refusal.LOAD_DOWN
	return error

func _pickup_beam() -> Transform3D:return crane._station_beam("source",false)

func in_pickup_zone() -> bool:
	var zone: Dictionary = route().get("pickup_capture",{})
	if zone.is_empty():return false
	var at: Vector3 = crane._beam_pose().origin;var goal: Vector3 = _pickup_beam().origin
	var dy := at.y-goal.y
	return Vector2(at.x-goal.x,at.z-goal.z).length() <= float(zone.radius) and dy >= -.05 and dy <= float(zone.height)

func in_landing_zone() -> bool:return _in_capture(landing_index())
func _in_capture(index: int) -> bool:
	var zone: Dictionary = route().get("landing_capture",{})
	if zone.is_empty() or not crane._crane_owned():return false
	var at: Vector3 = load_frame.origin;var goal: Vector3 = crane.route[index].origin
	var dy := at.y-goal.y
	return Vector2(at.x-goal.x,at.z-goal.z).length() <= float(zone.radius) and absf(dy) <= float(zone.height)

## Held C plays the capture glide; releasing it holds the hook where it is.
func _glide(lowering: bool, dt: float) -> void:
	if not lowering:return
	var distance: float = glide_from.origin.distance_to(glide_to.origin)+glide_from.basis.get_rotation_quaternion().angle_to(glide_to.basis.get_rotation_quaternion())
	var next := minf(1,weight+GLIDE_SPEED*dt/maxf(distance,.01))
	var error := ""
	if phase == "approach":
		var a: Transform3D = _approach_load();var b: Transform3D = glide_from.interpolate_with(glide_to,next)
		error = crane._sweep(a,b)
		if error.is_empty():error = _upper_error(crane._load_beam(b),true,b)
		if error.is_empty():error = _platform_sweep(crane._load_beam(a),crane._load_beam(b))
	else:
		error = _platform_sweep(glide_from.interpolate_with(glide_to,weight),glide_from.interpolate_with(glide_to,next))
	if not error.is_empty():blocked_reason = error;return
	weight = next
	if weight < 1:crane._refresh();return
	if phase == "dock":_dock()
	else:_begin_landing()

## The spreader sits on the lifting points, magnets off: the crane is lowered
## at the source and the platform's magnet switch engages them.
func _dock() -> void:
	phase = "";hook = glide_to.origin
	crane.station = "source";crane.raised = false;crane.motion = "";crane.progress = 0;crane.moving = false;crane.travel_from = null
	crane._refresh()
	if is_instance_valid(game.get("hud")):game.hud.refresh()

## The magnet switch engages: every connector clamps to its lifting point.
func _attach() -> void:
	hook = crane._beam_pose().origin
	if crane.task.ends_with("trial_pull"):
		var fork = game.equipment.get_equipment(crane.config.spec.get("hand","")+"socket_fork")
		fork.work(fork.ID,"hook_ball")
	for index in crane.END_IDS.size():crane.endpoints[crane.END_IDS[index]] = {"state":"attached","point":crane.POINT_IDS[index]}
	crane.release_pending = false
	clang.play()
	crane._refresh()
	if is_instance_valid(game.get("hud")):game.hud.refresh()

## Hand the load to the route's own final approach, driven by held C.
func _begin_landing() -> void:
	load_frame = glide_to;phase = ""
	crane.station = "receiver";crane.raised = true;crane.motion = "";crane.progress = 0;crane.moving = false
	var error: String = crane.request("down")
	if not error.is_empty():
		# Stay in free flight at the approach point and say why.
		phase = "fly";crane.station = "source";blocked_reason = error;return
	crane.progress = _down_progress(capture_index);crane._refresh()
	held_motion = "down"

## How far through the crane's own way down (crane_route `path`) a route point is.
func _down_progress(index: int) -> float:
	return (index-(crane.route.size()-3))/2.0*(.9 if crane.config.spec.get("receiver_contact",false) else 1.0)

var _way_asked := false
## The crane's route motions (lift off the source, the final approach, leaving
## an emptied receiver) are driven by held Space/C from the platform.
func _route_hold(input: Vector3, _dt: float) -> void:
	if crane.task.ends_with("trial_pull") and crane.attached_count()>0:
		blocked_reason = game.equipment.get_equipment(crane.config.spec.get("hand","")+"socket_fork").trial.proof_drive(input.y,_dt)
		crane._refresh()
		return
	if held_motion == "down":
		if crane.motion != "down":held_motion = "";return
		# Left hanging part-way, it asks again what has come under it.
		if input.y >= 0:_way_asked = false
		elif not _way_asked:
			crane.blocked_reason = _way_down_error() if crane._crane_owned() else ""
			_way_asked = crane.blocked_reason.is_empty()
			_bar(crane.blocked_reason)
		crane.moving = input.y < 0 and _way_asked
		if crane.moving:crane.blocked_reason = ""
		blocked_reason = crane.hold_reason()
		return
	if held_motion == "up":
		if crane.motion != "up":held_motion = "";return
		crane.moving = input.y > 0
		blocked_reason = crane.hold_reason()
		if crane.path >= LIFT_OFF_PATH and crane._crane_owned() and _lift_through() <= 1:_lift_off()
		return
	# A guided receiver still has travel: held C drives the load in (the core), held Space back.
	if crane.station == "receiver" and not crane.raised and crane.motion.is_empty() and crane.attached_count() > 0:
		var guide = crane._guide()
		if guide != null and guide.has_method("ride_drives") and guide.ride_drives():
			blocked_reason = guide.ride_drive(input.y)
			return
	if not crane.motion.is_empty() or input.y <= 0:return
	# Seated on the lifting points: nothing lifts until the magnets engage.
	if docked():blocked_reason = Refusal.to(crane.equipment_id,"ride:magnets","Engage the magnets");return
	if crane.station == "source" and not crane.raised and crane.attached_count() == crane.required_ends:
		var error: String = crane.request("up")
		if not error.is_empty():blocked_reason = error;return
		held_motion = "up";return
	if crane.station == "receiver" and not crane.raised:
		if crane.attached_count() > 0:
			# Landed loads stay; lifting one back off is not offered from the hook.
			var error := release_error()
			blocked_reason = Refusal.to(crane.equipment_id,"ride:magnets",Refusal.MAGNETS_OFF) if error.is_empty() else error
			return
		if crane._adapter() != null:blocked_reason = crane._adapter().empty_hook_error()
		if not blocked_reason.is_empty():return
		hook = crane._beam_pose().origin;crane.raised = true;phase = "fly";velocity = Vector3.UP*.2
		return
	take_over()

## Held Space plays the rest of the route's lift, sweeping load and platform.
func _lift(raising: bool, dt: float) -> void:
	if not raising:return
	var length := 0.0
	for i in range(1,_lift_through()):
		length += crane.route[i].origin.distance_to(crane.route[i+1].origin)+crane.route[i].basis.get_rotation_quaternion().angle_to(crane.route[i+1].basis.get_rotation_quaternion())*2
	var next := minf(1,weight+GLIDE_SPEED*dt/maxf(length,.01))
	var a := _lift_load();var b := _lift_load(next)
	var error: String = crane._sweep(a,b)
	if error.is_empty():error = _upper_error(crane._load_beam(b),true,b)
	if error.is_empty():error = _platform_sweep(crane._load_beam(a),crane._load_beam(b))
	if not error.is_empty():blocked_reason = error;return
	weight = next
	if weight >= 1:_lift_off()
	else:crane._refresh()

func _lift_off() -> void:
	load_frame = _lift_load(1) if phase == "lift" else crane.load_pose()
	crane.motion = "";crane.progress = 0;crane.moving = false;crane.raised = true;crane.blocked_reason = ""
	held_motion = "";phase = "fly";velocity = Vector3.ZERO
	crane._refresh()

## Stage travel takes the hook back from free flight.
func end_flight() -> void:
	if phase.is_empty():return
	if crane._crane_owned():return
	phase = "";velocity = Vector3.ZERO;held_motion = ""
	if controls_ui.is_open:controls_ui.shut()

func capture() -> Dictionary:
	if phase.is_empty():return {}
	if phase == "lift":return {"load":Codec.pose(load_pose()),"lift":weight}
	if crane._crane_owned() or phase == "approach":return {"load":Codec.pose(load_pose())}
	return {"hook":Codec.vector(crane._beam_pose().origin)}

func apply(data: Dictionary) -> void:
	held_motion = "";velocity = Vector3.ZERO;blocked_reason = ""
	if controls_ui.is_open:controls_ui.shut()
	if data.has("hook"):hook = Codec.to_vector(data.hook);phase = "fly"
	elif data.has("load"):
		load_frame = Codec.to_pose(data.load)
		weight = _saved_lift(data)
		phase = "lift" if weight < 1 else "fly"
	else:phase = ""
	_configure_route()

## The hanging pose is authoritative. Recover stale progress on the current
## route, or keep the pose in free flight if the route no longer fits.
func _saved_lift(data: Dictionary) -> float:
	if not data.has("lift") or crane.station != "source":return 1.0
	var through := _lift_through()
	if through <= 1:return 1.0
	var saved: Variant = data.lift
	if (saved is float or saved is int) and saved >= 0 and saved < 1 and _lift_load(saved).is_equal_approx(load_frame):
		return saved
	for i in range(1,through):
		var a: Transform3D = crane.route[i]
		var b: Transform3D = crane.route[i+1]
		var delta := b.origin-a.origin
		var fraction := 0.0
		if not delta.is_zero_approx():
			fraction = (load_frame.origin-a.origin).dot(delta)/delta.length_squared()
		else:
			var start := a.basis.get_rotation_quaternion()
			var angle := start.angle_to(b.basis.get_rotation_quaternion())
			if angle > 0:fraction = start.angle_to(load_frame.basis.get_rotation_quaternion())/angle
		var at := (i-1+clampf(fraction,0,1))/(through-1)
		if _lift_load(at).is_equal_approx(load_frame):return at
	return 1.0
