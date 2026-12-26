extends "res://scripts/equipment.gd"
## The calf engine's throttle, turned by the yellow hand knob on its crank (the design's own moves:
## design/legs/engine/engine.py `pose`). Round goes in, up and down comes out: the crank turns, the
## connecting rod swings, and the throttle rod slides with all that hangs on it. Five twelfths of a
## turn from shut to open, between two stops. Once the plug's nut holds the spring down, the spring
## shuts it again whenever the knob is let go.
## Every definition with a "crank" has one; tools/author_engine_build.py writes it. Saved: how far
## each engine is open, and which of the manual's moves its player has made.
const RigSounds = preload("res://scripts/rig_sounds.gd")
const RigTarget = preload("res://scripts/rig_target.gd")
const Names = preload("res://scripts/player_names.gd")
## Command -> {"to": the end it turns to (1 open), "after": the move before it, "throat": whether
## the throat and its chamber have to be in}.
const MOVES := {"open":{"to":1.0,"after":"","throat":false},"shut":{"to":0.0,"after":"open","throat":false},
	"throttle":{"to":1.0,"after":"","throat":true},"let_go":{"to":0.0,"after":"throttle","throat":true}}
const LABELS := {"index":"Turn and tilt the bell upright for the crane","open":"Turn the hand knob open","shut":"Turn the hand knob shut","throttle":"Turn the hand knob open","let_go":"Let go of the hand knob"}
const UNTRIED := "Open the throat with the hand knob and let go first."
## Radians a pixel, as the stand dials; how near an end it goes the rest of the way by itself;
## how fast the spring throws it shut.
const SENSITIVITY := .006
const NEAR := .05
const SPRING := 14.0
var engines: Dictionary = {}
var ghost: RigTarget
var sounds := {}

func setup(workshop: Node) -> void:
	game = workshop
	equipment_id = "engine_crank"
	for build in game.model.assemblies:read_definition(build)
	ghost = RigTarget.new(game.runtime);ghost.name = "ThrottleTarget";add_child(ghost)
	for sound in ["clunk","clack"]:
		var player := AudioStreamPlayer3D.new()
		player.unit_size = 4;player.max_distance = 30;player.stream = RigSounds.stream(sound)
		add_child(player);sounds[sound] = player
	game.model.changed.connect(_model_changed)

func read_definition(build: String) -> void:
	var spec: Dictionary = game.runtime.definition(build).get("crank",{})
	if spec.is_empty():return
	# angle: radians from shut. drawn: the angle its pieces show. solid: whether its colliders stand there too.
	engines[build] = {"spec":spec,"angle":0.0,"made":{},"drawn":0.0,"solid":true}
	for group in ["crank","rod","slide"]:
		for sid in spec[group]:game.runtime.mounted_poses[build+"."+sid] = slot_pose.bind(build,sid,group)

# ------------------------------------------------------------------ how it moves
## Where the crank's turn, the connecting rod's swing and the slide's stroke take a piece of `group`.
func motion(build: String, group: String, angle: float) -> Transform3D:
	var spec: Dictionary = engines[build].spec
	var shaft := AssemblyRuntime.vec(spec.shaft);var pin := AssemblyRuntime.vec(spec.pin)
	var axis := AssemblyRuntime.vec(spec.axis)
	if group == "crank":return _about(shaft,axis,angle)
	# The crank's own pin, a throw off the shaft, and the rod's length between the two pins.
	var out: Vector3 = (shaft-pin).normalized();var side := axis.cross(out)
	var throw: float = spec.throw;var long := (shaft-pin).length()-throw
	var crank_pin: Vector3 = shaft+(-out).rotated(axis,angle)*throw
	var across: float = (crank_pin-shaft).dot(side);var along: float = (crank_pin-shaft).dot(out)
	var small: Vector3 = shaft+out*(along-sqrt(long*long-across*across))
	var stroke := Transform3D(Basis.IDENTITY,small-pin)
	if group == "slide":return stroke
	return stroke*_about(pin,axis,out.signed_angle_to(crank_pin-small,axis))

static func _about(point: Vector3, axis: Vector3, angle: float) -> Transform3D:
	var turn := Basis(axis,angle)
	return Transform3D(turn,point-turn*point)

func slot_pose(build: String, sid: String, group: String) -> Transform3D:
	return motion(build,group,engines[build].angle)*game.runtime.local_slot_pose(build,sid,false)

func _filled(build: String, sid: String) -> bool:
	return not str(game.model.assemblies[build].slots.get(sid,"")).is_empty()

## Whether the plug's nut holds the spring down, so that it pushes the engine shut.
func sprung(build: String) -> bool:return engines[build].spec.has("nut") and _filled(build,engines[build].spec.nut)
func _connected(build: String) -> bool:
	var spec: Dictionary = engines[build].spec
	var fitted := func(sid):return _filled(build,sid)
	return spec.knob.all(fitted) and spec.linkage.all(fitted)

## The spring works as soon as its nut is on. Only the secured chamber can prove the throat.
func _secured(build: String) -> bool:
	return sprung(build) and engines[build].spec.throat.all(func(sid):return _filled(build,sid))

func turns(build: String) -> bool:return _connected(build) and not covered(build)
func covered(build: String) -> bool:return engines[build].spec.has("cover") and _filled(build,engines[build].spec.cover)

func opened(build: String) -> float:return engines[build].angle/deg_to_rad(engines[build].spec.open)

func _turn_to(build: String, angle: float) -> void:
	var engine: Dictionary = engines[build]
	var open := deg_to_rad(engine.spec.open)
	var before: float = engine.angle
	engine.angle = clampf(angle,0.0,open)
	if engine.angle > open-NEAR and engine.angle > before:engine.angle = open
	if engine.angle < NEAR and engine.angle < before:engine.angle = 0.0
	if engine.angle == before:return
	var made: Dictionary = engine.made
	for name in MOVES:
		var move: Dictionary = MOVES[name]
		if engine.angle == move.to*open and (move.after.is_empty() or made.has(move.after)) and (not move.throat or _secured(build)):made[name] = true
	if engine.angle in [0.0,open]:_sound("clunk" if engine.angle > 0.0 or not sprung(build) else "clack",build)

func _sound(name: String, build: String) -> void:
	sounds[name].global_position = game.assembly_node(build).global_position
	sounds[name].play()

func _held(build: String) -> bool:
	var drag: Dictionary = game.desktop_input.dragged() if game.get("desktop_input") != null else {}
	return drag.get("controller") == self and str(drag.get("action","")) == "crank:"+build

func physics(delta: float) -> void:
	for build in engines:
		var engine: Dictionary = engines[build]
		if engine.angle > 0.0 and sprung(build) and not game.paused and not _held(build):_turn_to(build,move_toward(engine.angle,0.0,SPRING*delta))
		_draw(build)

## The pieces where the crank has them; their colliders once it rests.
func _draw(build: String) -> void:
	var engine: Dictionary = engines[build]
	if engine.angle != engine.drawn:
		engine.drawn = engine.angle;engine.solid = false
		for sid in _moving(build):
			var piece := _piece(build,sid)
			if piece != null:piece.transform = game.runtime.local_slot_pose(build,sid)
	elif not engine.solid and not _held(build):
		engine.solid = true
		game.refresh_assembly_collision(build)

func _moving(build: String) -> Array:
	var spec: Dictionary = engines[build].spec
	return (spec.crank+spec.rod+spec.slide).filter(func(sid):return _filled(build,sid))

## What moves for a slot: its drawn piece, or the whole sub-assembly set in there (the plug).
func _piece(build: String, sid: String) -> Node3D:
	if game.model.slot_definition(build,sid).has("assembly"):
		var child: String = game.model.assemblies[build].slots[sid]
		return game.runtime.node(child) if not child.is_empty() else null
	return _mesh(build,sid)

func _mesh(build: String, sid: String) -> MeshInstance3D:
	for child in game.runtime.node(build).get_children():
		if child is MeshInstance3D and child.get_meta("slot_id","") == sid:return child
	return null

## Undo only invalidates the moves that relied on the piece that came off.
func _model_changed() -> void:
	for build in engines:
		var engine: Dictionary = engines[build]
		if engine.made.has("index") and not game.model.milestone(build,"ready"):engine.made.erase("index")
		if not _connected(build):
			engine.angle = 0.0
			engine.made.clear()
		elif engine.made.has("throttle") and not _secured(build):
			engine.made.erase("throttle")
			engine.made.erase("let_go")

func supplied(owner: String, slot: String) -> void:
	if not engines.has(owner):return
	var spec: Dictionary = engines[owner].spec
	if slot == spec.knob.back():engines[owner].made.merge({"open":true,"shut":true},true)
	if slot in spec.throat and _secured(owner):engines[owner].made.merge({"throttle":true,"let_go":true},true)

## The cover shuts the knob in, so the throat has been opened and let go before.
func placement_error(owner: String, slot: String) -> String:
	if not engines.has(owner) or slot != engines[owner].spec.get("cover","") or engines[owner].made.has("let_go"):return ""
	# Let the model name the missing hardware before asking for the test.
	return UNTRIED if _secured(owner) else ""

func refusal_controls(reason: String) -> Array[Dictionary]:
	if reason != UNTRIED:return []
	return controls().filter(func(entry):return not engines[entry.on_build].made.has("let_go"))

# ------------------------------------------------------------------ the knob
func controls() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	for build in engines:
		if not str(game.model.assemblies[build].location).begins_with("station:") or not turns(build):continue
		var knob := _mesh(build,engines[build].spec.knob[0])
		if knob == null:continue
		result.append(control_entry(knob,"crank:"+build,"Hand knob",.05,
			{"input":"drag","point":_grip(build,knob),"allowed":[game.assembly_node(build)],"on_build":build,"on_work":true,"undoes":build}))
	return result

## The knob's rim on the player's side.
func _grip(build: String, knob: MeshInstance3D) -> Vector3:
	var box := knob.mesh.get_aabb();var centre: Vector3 = knob.global_transform*box.get_center()
	var axis: Vector3 = (game.assembly_node(build).global_basis*AssemblyRuntime.vec(engines[build].spec.axis)).normalized()
	var toward: Vector3 = game.camera.global_position-centre
	toward -= axis*toward.dot(axis)
	return centre+toward.normalized()*box.size[box.size.max_axis_index()]*.45 if toward.length() > .01 else centre

func action_error(action: String) -> String:
	var build := action.trim_prefix("crank:")
	if not engines.has(build):return "Unknown engine control."
	if covered(build):return "Take the head cover off first."
	return "" if turns(build) else "Screw the hand knob on first."

func request(action: String) -> String:return action_error(action)

## The knob goes the way its near side is pulled; seen end on, like a dial.
func drag(action: String, motion_: Vector2, reset := false) -> void:
	if reset or not action_error(action).is_empty():return
	var build := action.trim_prefix("crank:")
	var knob := _mesh(build,engines[build].spec.knob[0])
	if knob == null:return
	var axis: Vector3 = (game.assembly_node(build).global_basis*AssemblyRuntime.vec(engines[build].spec.axis)).normalized()
	var view: Basis = game.camera.global_basis
	var pull := motion_.x*axis.dot(-view.z)
	var near: Vector3 = _grip(build,knob)-knob.global_transform*knob.mesh.get_aabb().get_center()
	var way := axis.cross(near.normalized())
	pull += motion_.x*way.dot(view.x)-motion_.y*way.dot(view.y)
	_turn_to(build,engines[build].angle+pull*SENSITIVITY)

# ------------------------------------------------------------------ the manual
func manual_commands() -> Array:return LABELS.keys()
func command_label(action: String, _task: String = "") -> String:return LABELS.get(action,"")
## Never matched: a move is done only by its `completed_by`.
func manual_effect(objective: Dictionary) -> Dictionary:
	return {"unproven":true} if LABELS.has(str(objective.get("command",""))) else {}

func manual_state() -> Dictionary:
	var done: PackedStringArray = []
	for build in engines:
		for name in engines[build].made:done.append(build+"/"+name)
	done.sort()
	return {"done":",".join(done)}

func manual_proves(condition: Dictionary) -> bool:
	return engines.has(str(condition.get("owner",""))) and engines[str(condition.owner)].made.has(str(condition.get("turned","")))

func manual_control_actions(_objective: Dictionary) -> Array:
	var build := str(game.manual_progress.tracked().get("owner",""))
	return ["crank:"+build] if engines.has(build) else []

## The knob, and the stand's TURN dial or TILT wheel while the crank's end or the knob's side
## faces away from the player.
func manual_control_entries(objective: Dictionary) -> Array[Dictionary]:
	if objective.get("command","") == "index":
		var build: String = game.manual_progress.tracked().get("owner","")
		if not engines.has(build):return []
		var stands: Node = game.equipment.get_equipment("work_stands")
		var station: String = game.runtime.definition(build).only_station
		var dial: Dictionary = stands.turn_control(station) if absf(stands.spans[station].turn) < PI-.12 else stands.tilt_control(station)
		return [dial]
	var result := super(objective)
	for entry in result.duplicate():
		var build: String = entry.on_build
		var frame: Transform3D = game.assembly_node(build).global_transform
		var spec: Dictionary = engines[build].spec
		var head: Vector3 = frame.basis*(AssemblyRuntime.vec(spec.shaft)-AssemblyRuntime.vec(spec.pin)).normalized()
		var side: Vector3 = frame.basis*AssemblyRuntime.vec(spec.axis)
		var toward: Vector3 = (game.camera.global_position-frame.origin).normalized()
		var stands: Node = game.equipment.get_equipment("work_stands")
		var station: String = str(game.model.assemblies[build].location).trim_prefix("station:")
		var dial: Dictionary = stands.turn_control(station) if head.dot(toward) < -.1 else stands.tilt_control(station) if side.dot(toward) < -.2 else {}
		if not dial.is_empty():result.append(dial)
	return result

## The bell stands up in the one position in which the upper engine can lift
## straight out, ports toward the knee. A small detent catches each dial.
func index_bell(station: String, stand: Dictionary, restore := false) -> void:
	for build in engines:
		if game.model.assemblies[build].location != "station:"+station or not game.model.milestone(build,"ready"):continue
		var made: Dictionary = engines[build].made
		if restore or made.has("index") or absf(stand.turn)>PI-.12:stand.turn = -PI
		if restore or made.has("index") or absf(stand.tilt-PI/2)<.12:stand.tilt = PI/2
		if is_equal_approx(stand.turn,-PI) and is_equal_approx(stand.tilt,PI/2):
			made["index"] = true
			game.model.changed.emit()

func refresh_ghost() -> void:
	if not is_instance_valid(ghost):return
	var guide = game.get("manual_control_guidance")
	if guide is Object and guide.get("machine") == self and guide.objective.get("command","") == "index":
		var engine: String = game.manual_progress.tracked().get("owner","")
		var span: Node3D = game.stations[game.runtime.definition(engine).only_station]
		var pose := Transform3D(Basis(Vector3.UP,PI),span.global_position + Vector3.DOWN*game.station_hold(engine).origin.y)
		ghost.show_target(engine,pose)
		RigTarget.show_ready(ghost.material,engines[engine].made.has("index"))
		return
	var move: Dictionary = MOVES.get(str(guide.objective.get("command","")),{}) if guide is Object and guide.get("machine") == self else {}
	var build := str(game.manual_progress.tracked().get("owner","")) if not move.is_empty() else ""
	if not engines.has(build) or not turns(build):ghost.clear();return
	var goal: float = move.to*deg_to_rad(engines[build].spec.open)
	var parts: Array = [];var frame: Transform3D = game.runtime.node(build).global_transform
	for group in ["crank","rod","slide"]:
		for sid in engines[build].spec[group]:
			var piece := _piece(build,sid)
			if piece != null:parts.append({"node":piece,"pose":frame*motion(build,group,goal)*game.runtime.local_slot_pose(build,sid,false)})
	ghost.show_parts(parts,"%s %s"%[build,guide.objective.command])
	RigTarget.show_ready(ghost.material,is_equal_approx(engines[build].angle,goal))

# ------------------------------------------------------------------ saves
func capture() -> Dictionary:
	var saved := {}
	for build in engines:
		var made: Array = engines[build].made.keys().map(func(key):return str(key));made.sort()
		saved[build] = {"angle":float(engines[build].angle),"made":made}
	return {"engines":saved}

func validate(data: Variant, candidate: AssemblyModel = null, _world: Dictionary = {}) -> Array[String]:
	var bad: Array[String] = ["Invalid engine throttle state."]
	if not data is Dictionary or not data.get("engines") is Dictionary or data.engines.size() != engines.size():return bad
	for build in engines:
		var saved: Variant = data.engines.get(build)
		if not saved is Dictionary or not saved.get("angle") is float or not saved.get("made") is Array:return bad
		if saved.angle < 0.0 or saved.angle > deg_to_rad(engines[build].spec.open)+.0001 or not saved.made.all(func(name):return LABELS.has(name)):return bad
		var model: AssemblyModel = game.model if candidate == null else candidate
		if "index" in saved.made and not model.milestone(build,"ready"):return bad
		if (saved.angle > 0.0 or not saved.made.is_empty()) and str(model.assemblies[build].slots.get(engines[build].spec.crank[0],"")).is_empty():return bad
	return []

func apply(data: Dictionary) -> void:
	for build in engines:
		engines[build].angle = float(data.engines[build].angle)
		engines[build].made = {}
		for name in data.engines[build].made:engines[build].made[str(name)] = true
		engines[build].drawn = -1.0
		if engines[build].made.has("index") and game.model.assemblies[build].location.begins_with("station:"):
			var stands: Node = game.equipment.get_equipment("work_stands")
			var station: String = game.runtime.definition(build).only_station
			index_bell(station,stands.spans[station],true)
			stands._pose(station)
