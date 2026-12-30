extends WorkshopEquipment
## The coil winder on the workbenches (design/torso/core/coil.md, "The winding"
## and "The build"): a reel of copper strip on the bench's other stand, one
## press-and-hold on the hand crank in front of the coil, the quarter-turn locks of the
## leads and earth cap, and the waiting rack's two offers on the build in the
## hands: a finished coil or lead to swap a bare one for, once one is built, and
## the place a finished one goes. Saved: the turns on each coil's two layers and
## how far each lock is shut. Everything drawn follows from those and the model.
const Core = preload("res://scripts/core_parts.gd")
const World = preload("res://scripts/workshop_world.gd")
const FinishedCopy = preload("res://scripts/finished_copy.gd")
const RenderGroup = preload("res://scripts/assembly_render_group.gd")
const RigSounds = preload("res://scripts/rig_sounds.gd")
const HoldButton = preload("res://scripts/equipment_button.gd")
const Names = preload("res://scripts/player_names.gd")
const Finish = preload("res://scripts/robot_kit_finish.gd")
const ControlFinish = preload("res://scripts/control_finish.gd")
const Rack = preload("res://scripts/waiting_rack.gd")
const Storage = preload("res://scripts/part_storage.gd")
const MANUAL_COMMANDS = ["wind_inner","wind_outer","lock_lead","lock_cap"]
const LABELS = {"wind_inner":"Wind the inner layer","wind_outer":"Wind the outer layer",
	"lock_lead":"Turn both lock knobs","lock_cap":"Turn the lock knob"}
## The parts the winder reads: the strip clipped on by hand, the same strip
## coming back, and a quarter-turn lock's knob.
const INNER = "pc-307"
const OUTER = "pc-309"
const KNOB = "pc-320"
const LAYERS = ["inner","outer"]
const TURNS = 12
## Turns a second, and three times that once another coil is finished.
const RATE = 1.0
const QUICK_RATE = 3.0
## Seconds from rest to full speed. Letting go stops dead.
const RAMP = .6
## Radians a second the coil eases to front up before it winds.
const LEVEL_SPEED = 2.5
## How long a new strip takes to pull its coil straight.
const PULL_SECONDS = .4
## A lock's drag in radians a pixel, and where it snaps home.
const SENSITIVITY = .006
const SNAP = .7
## How far a shut lock's rod and knob have drawn out along the pin.
const DRAW = .003
## The strip: 45 wide and 8 thick, at each layer's middle radius, climbing 9 a turn.
const STRIP_WIDTH = .045
const STRIP_THICK = .008
const RADIUS = {"inner":.2235,"outer":.2775}
const PITCH = .009
const REEL_SOURCE = "PC-307__reel"
const REEL_FULL = .232
const REEL_HUB = .06
## Definitions with more than one build, and what the rack calls a finished one
## offered for a bare one.
const SPARE = {"core_coil":"Finished coil","core_lead":"Finished lead"}
## How far off a piece on the rack the aim still takes it: under half the gap
## between two places.
const AIM_MARGIN = .012
const SHELF_FRONT = .27

var turns: Dictionary = {}
var locks: Dictionary = {}
## Coil build -> {"inner","sleeve","outer": slot, "after": {slot: layer it waits on}}.
var coils: Dictionary = {}
## Lead or cap build -> [{"name","rod","knob"}].
var locked: Dictionary = {}
## Stand -> {"letter","partner","span", "at": its crank's place on the bench's front edge}.
var stands: Dictionary = {}
## Stand -> its winding crank, there while a reel is out.
var cranks: Dictionary = {}
## The coil turning under the hold, "" when none, and its speed in turns a second.
var holding: String = ""
var speed := 0.0
## How often each one-shot has sounded (tests read this).
var cues := {"tick":0,"clunk":0,"snap":0}
var sounds := {}
## Finishing a layer requires a fresh press for the next one.
var _spent := false
var _turn_meshes: Dictionary = {}
var _slot_meshes: Dictionary = {}
var _reels: Dictionary = {}
## Definition, or definition and the pieces on it -> its look on the rack.
var _looks: Dictionary = {}
## What stands in the carried build's place: a finished one, or its ghost.
var rack_piece: MeshInstance3D
var _ghost: StandardMaterial3D
var _queued := false
## Station -> the turn that its coil's new strip pulls it straight by: {"from","axis","angle","time"}.
var _pulled := {}

func setup(workshop: Node) -> void:
	game = workshop
	equipment_id = "coil_winder"
	for build in game.model.assemblies:
		_read_definition(build,game.runtime.definition(build).get("slots",{}))
	for bench in World.benches():
		var ids: Array = bench.stations.map(func(spec):return spec.id)
		var span: String = bench.get("span",{}).get("id","")
		for index in ids.size():
			stands[ids[index]] = {"letter":bench.stations[index].letter,"partner":ids[1-index] if ids.size() == 2 else "","span":span,
				"at":Vector3(bench.stations[index].x-.09,bench.top,bench.z1-.06)}
			_wrap_station(ids[index])
		if not span.is_empty():_wrap_station(span)
	for sound in ["tick","clunk","snap","hum"]:
		var player := AudioStreamPlayer3D.new()
		player.unit_size = 4
		player.max_distance = 30
		player.stream = RigSounds.stream(sound)
		add_child(player)
		sounds[sound] = player
	rack_piece = MeshInstance3D.new()
	rack_piece.name = "RackPiece"
	rack_piece.visible = false
	add_child(rack_piece)
	game.model.changed.connect(_queue)

func _read_definition(build: String, slots: Dictionary) -> void:
	var found := {}
	var knobs: Array = []
	for sid in slots:
		match str(slots[sid].get("accepts","")):
			INNER:found.inner = sid
			OUTER:found.outer = sid
			KNOB:knobs.append({"name":"lock_%d"%int(str(sid).get_slice("__",1)),"knob":sid,"rod":str(slots[sid].requires[0])})
	if not knobs.is_empty():locked[build] = knobs
	if not found.has("inner") or not found.has("outer"):return
	found.sleeve = str(slots[found.outer].requires[0])
	var after := {}
	for sid in slots:
		var needs := _needs(slots,sid)
		if sid != found.outer and needs.has(found.outer):after[sid] = "outer"
		elif sid != found.outer and needs.has(found.inner):after[sid] = "inner"
	found.after = after
	coils[build] = found

## Every slot `sid` waits on, however far back.
static func _needs(slots: Dictionary, sid: String) -> Dictionary:
	var result := {}
	var open: Array = [sid]
	while not open.is_empty():
		for required in slots[open.pop_back()].get("requires",[]):
			if result.has(required):continue
			result[required] = true
			open.append(required)
	return result

# ------------------------------------------------------------------ where
## The stand `build` hangs on, "" when it isn't on a workbench stand.
func _stand_of(build: String) -> String:
	var location: String = game.model.assemblies[build].location
	var station: String = location.trim_prefix("station:")
	return station if location.begins_with("station:") and stands.has(station) else ""

func _filled(build: String, sid: String) -> bool:
	return not str(game.model.assemblies[build].slots[sid]).is_empty()

func turns_of(build: String, layer: String) -> float:
	return float(turns.get(build,{}).get(layer,0.0))

func lock_of(build: String, name: String) -> float:
	return float(locks.get(build,{}).get(name,0.0))

## The layer waiting for turns on `build`'s coil, "" when none.
func due(build: String) -> String:
	var coil: Dictionary = coils[build]
	if not _filled(build,coil.inner):return ""
	if turns_of(build,"inner") < TURNS:return "inner"
	if not _filled(build,coil.sleeve):return ""
	return "outer" if turns_of(build,"outer") < TURNS else ""

## The coil on `station` that its crank winds now, "" when none.
func _claimed(station: String) -> String:
	for build in coils:
		if _stand_of(build) == station and not due(build).is_empty():return build
	return ""

## The stand `build`'s reel hangs on, "" when its strip isn't out.
func reel_stand(build: String) -> String:
	if not coils.has(build) or not _filled(build,coils[build].inner) or turns_of(build,"outer") >= TURNS:return ""
	var station := _stand_of(build)
	return "" if station.is_empty() else str(stands[station].partner)

## The build other than `build` hanging on `station`, or "".
func _work_on(station: String, build: String) -> String:
	for id in game.model.assemblies:
		if id != build and str(game.model.assemblies[id].location) == "station:"+station:return id
	return ""

## A coil winds from a reel on its bench's other stand, and no long work may span the bench.
func in_the_way(build: String, station: String) -> String:
	if not coils.has(build) or not stands.has(station) or str(stands[station].partner).is_empty() or turns_of(build,"outer") >= TURNS:return ""
	var other := _work_on(stands[station].partner,build)
	return _work_on(stands[station].span,build) if other.is_empty() else other

func _occupied(station: String, build: String) -> String:
	var held := _work_on(station,build)
	if held.is_empty():return ""
	return "Clear stand %s"%stands[station].letter

## A stand or long hold also refuses work while a reel hangs on it, and a coil
## with its strip out needs its bench's other stand free.
func _wrap_station(station: String) -> void:
	var node: Node3D = game.stations.get(station)
	if node == null:return
	var before: Callable = node.get_meta("station_error") if node.has_meta("station_error") else Callable()
	node.set_meta("station_error",_station_error.bind(station,before))

func _station_error(build: String, station: String, before: Callable) -> String:
	var taken: Array = [station] if stands.has(station) else stands.keys().filter(func(id):return stands[id].span == station)
	for coil in coils:
		if coil != build and reel_stand(coil) in taken:
			return ask("wind:"+_stand_of(coil),"Finish the coil")
	if coils.has(build) and stands.has(station) and not str(stands[station].partner).is_empty() and _filled(build,coils[build].inner) and turns_of(build,"outer") < TURNS:
		var error := _occupied(stands[station].partner,build)
		if not error.is_empty():return error
	return str(before.call(build)) if before.is_valid() else ""

# ------------------------------------------------------------------ rules
## Whether `build` is complete: every part on and every lock shut.
func finished(build: String) -> bool:
	if not game.model.milestone(build,"ready"):return false
	return locked.get(build,[]).all(func(lock):return lock_of(build,lock.name) >= 1.0)

func placement_error(owner: String, sid: String) -> String:
	if not coils.has(owner):return ""
	var coil: Dictionary = coils[owner]
	if sid == coil.inner:
		var station := _stand_of(owner)
		if station.is_empty() or str(stands[station].partner).is_empty():return "Use a bench stand"
		var error := _occupied(stands[station].partner,owner)
		if not error.is_empty():return error
		return "" if _work_on(stands[station].span,owner).is_empty() else "Bench is taken"
	var waits: String = "outer" if sid == coil.outer else str(coil.after.get(sid,""))
	if waits.is_empty():return ""
	if (waits == "inner" or sid == coil.outer) and turns_of(owner,"inner") < TURNS:return _wind(owner,"inner")
	if sid == coil.outer:return _wind(owner,"outer")
	return "" if turns_of(owner,waits) >= TURNS else _wind(owner,waits)

## The layer that has to be on first: its stand's crank winds it.
func _wind(build: String, layer: String) -> String:return ask("wind:"+_stand_of(build),"Wind the %s layer"%layer)

## A coil stays on its stand while a layer is part wound.
func busy_reason(subject: String) -> String:
	var build := subject.trim_prefix("build:")
	if build == subject or not coils.has(build):return ""
	for layer in LAYERS:
		var wound := turns_of(build,layer)
		if wound > 0.0 and wound < TURNS:return _wind(build,layer)
	return ""

func supplied(owner: String, sid: String) -> void:
	if coils.has(owner):
		for layer in LAYERS:
			if sid == coils[owner][layer]:_set_turns(owner,layer,TURNS)
	for lock in locked.get(owner,[]):
		if sid == lock.knob:_set_lock(owner,lock.name,1.0)

func _set_turns(build: String, layer: String, value: float) -> void:
	if not turns.has(build):turns[build] = {}
	turns[build][layer] = float(value)

func _set_lock(build: String, name: String, value: float) -> void:
	if not locks.has(build):locks[build] = {}
	locks[build][name] = float(value)

# ------------------------------------------------------------------ controls
func _work_stands() -> Node:return game.equipment.get_equipment("work_stands")

func controls() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	for build in coils:
		var station := _stand_of(build)
		if station.is_empty() or due(build).is_empty() or not cranks.has(station):continue
		result.append(control_entry(cranks[station],"wind:"+station,"Winding crank",ControlFinish.CRANK_RIM,{"point":cranks[station].global_position,"verb":"Wind"}))
	for build in locked:
		# Finished, its knobs rest: aimed at anywhere, it lifts.
		if not str(game.model.assemblies[build].location).begins_with("station:") or finished(build):continue
		for lock in locked[build]:
			if not _filled(build,lock.knob):continue
			var knob := _slot_mesh(build,lock.knob)
			if knob == null:continue
			result.append(control_entry(knob,"lock:%s/%s"%[build,lock.name],"Lock knob",.05,
				{"input":"drag","point":knob.global_transform*knob.mesh.get_aabb().get_center(),"allowed":[game.assembly_node(build)],"on_build":build}))
	var shown := _on_rack()
	if shown.is_empty():return result
	var hit: Variant = _aimed_at(shown)
	if hit == null:return result
	var build: String = shown.build
	var part := shown.has("mesh")
	var extra := {"point":hit,"on_aim":true,"allowed":[game.components.held_body if part else game.bodies[build]],"allow_body_hit":true}
	var kind := _shelf_kind(build)
	if not kind.is_empty():
		# It goes before the stock beside it.
		extra.on_stock = kind
		extra.allowed.append(game.bins[kind])
	if shown.swap:
		extra.verb = "Swap"
		result.append(control_entry(rack_piece,"swap:"+build,SPARE[game.model.assemblies[build].definition],.05,extra))
	else:
		extra.input = "place"
		result.append(control_entry(rack_piece,"put:"+build,game.components.title(kind) if part else game.build_label(build),.05,extra))
	return result

func action_error(action: String) -> String:
	var rest := action.get_slice(":",1)
	match action.get_slice(":",0):
		"wind":
			var build := _claimed(rest)
			if build.is_empty():return "Inner winding first"
			if due(build) == "outer" and not _filled(build,coils[build].outer) and game.model.hands_occupied():return Refusal.HANDS_FULL
			return ""
		"lock":
			var build := rest.get_slice("/",0)
			for lock in locked.get(build,[]):
				if lock.name == rest.get_slice("/",1) and _filled(build,lock.knob):return ""
			return "Lock knob first"
		"swap":
			return _short(rest) if rest == offered() else "Get the %s"%Names.brief(Names.assembly(game.model,rest))
		"put":
			return "" if rest == carried() else "Get the %s"%Names.brief(Names.assembly(game.model,rest))
	return "Unknown winder control."

func request(action: String) -> String:
	# A click on the winding crank does nothing: the prompt already says Hold E.
	var error := action_error(action)
	if not error.is_empty():return error
	match action.get_slice(":",0):
		"swap":error = FinishedCopy.new(game).complete(action.get_slice(":",1))
		"put":error = game.components.put_home(action.get_slice(":",1))
		_:return ""
	game.hud.refresh()
	return error

# ------------------------------------------------------------------ winding
func _another_finished(build: String) -> bool:
	return coils.keys().any(func(other):return other != build and finished(other))

## Which way about its own front the coil goes to draw the strip in from the partner's side.
func _direction(station: String) -> float:
	return signf(game.stations[stands[station].partner].global_position.x-game.stations[station].global_position.x)

## One physics tick of the held crank; `held` false once, on release.
func _hold(held: bool, delta: float, station: String) -> void:
	if not held:
		_halt()
		_spent = false
		return
	var build := _claimed(station)
	if _spent or build.is_empty() or (not holding.is_empty() and build != holding) or str(stands[station].partner).is_empty():
		_halt()
		return
	var layer := due(build)
	if layer == "outer" and not _filled(build,coils[build].outer):
		var error := _take_outer(build)
		if not error.is_empty():
			game.hud.toast(error)
			_halt()
			_spent = true
			return
	holding = build
	if _pulled.has(station):return
	var work := _work_stands()
	var pose: Basis = work.stands[station].pose
	# First level, front up.
	var tipped := _tip(pose)
	if absf(tipped) > .0001:
		work.set_pose(station,Basis(Vector3.RIGHT,move_toward(tipped,0.0,LEVEL_SPEED*delta)-tipped)*pose)
		return
	var rate: float = QUICK_RATE if _another_finished(build) else RATE
	speed = move_toward(speed,rate,rate/RAMP*delta)
	var before := turns_of(build,layer)
	var after := minf(TURNS,before+speed*delta)
	if after > TURNS-.0001:after = TURNS
	var angle := (after-before)*TAU
	work.set_pose(station,Basis(Vector3.UP,-_direction(station)*angle)*pose)
	cranks[station].rotate_object_local(Vector3.UP,-_direction(station)*angle)
	_set_turns(build,layer,after)
	if _reels.has(build):
		var record: Dictionary = _reels[build]
		record.spin -= _direction(station)*angle*float(RADIUS[layer])/_reel_radius(build)
	if floori(after+.0001) > floori(before+.0001):_sound("tick",build)
	if after >= TURNS:
		_sound("clunk",build)
		_halt()
		_spent = true
	else:
		var hum: AudioStreamPlayer3D = sounds.hum
		hum.global_position = game.stations[station].global_position
		hum.volume_db = lerpf(-24.0,-10.0,speed/rate)
		hum.pitch_scale = lerpf(.5,.8,speed/rate)
		if not hum.playing:hum.play()

## How far the coil on a hold is rolled from front up, about the bench's length.
static func _tip(pose: Basis) -> float:
	var front := pose*Vector3.DOWN
	return atan2(front.z,front.y)

## With its strip out the coil only rolls along the bench and spins on itself, so the strip
## stays between it and the reel; with a layer due the crank has the spinning.
func work_freedom(station: String) -> Variant:
	return Vector3.RIGHT if not _claimed(station).is_empty() else Vector3.ZERO

func _tethered(station: String) -> bool:
	return coils.keys().any(func(build):return _stand_of(build) == station and not reel_stand(build).is_empty())

func seat_work(station: String, pose: Basis) -> Basis:
	if not stands.has(station) or _pulled.has(station) or not _tethered(station):return pose
	return Basis(_straight(pose))*pose

## The turn that lays the coil's own axis across the bench again.
static func _straight(pose: Basis) -> Quaternion:
	var front := pose*Vector3.DOWN
	var flat := front.slide(Vector3.RIGHT)
	return Quaternion(front,flat.normalized()) if flat.length() > .001 else Quaternion(Vector3.BACK,signf(front.x)*PI/2)

func work_goal(_station: String) -> Variant:return null

## Every way the coil can still go round with its strip out, in steps, for work_stands.gd.
func work_ways(station: String) -> Array:
	if not stands.has(station) or not _tethered(station):return []
	var pose: Basis = _work_stands().stands[station].pose
	var result: Array = []
	for roll in 16:
		for spin in 16:
			if roll+spin > 0:result.append(Basis(Vector3.RIGHT,roll*TAU/16)*pose*Basis(Vector3.UP,spin*TAU/16)*pose.inverse())
	return result

## A strip that goes on a coil lying askew pulls it straight, until the player takes it in hand.
func _pull_straight(delta: float) -> void:
	var before := _pulled
	_pulled = {}
	for build in coils:
		var station := _stand_of(build)
		if reel_stand(build).is_empty() or _work_stands().turning() == station:continue
		var pull: Dictionary = before.get(station,{})
		if pull.is_empty():
			var pose: Basis = _work_stands().stands[station].pose
			var turn := _straight(pose)
			if turn.get_angle() < .001:continue
			pull = {"from":pose,"axis":turn.get_axis().normalized(),"angle":turn.get_angle(),"time":0.0}
		pull.time = minf(pull.time+delta,PULL_SECONDS)
		_pulled[station] = pull
		_work_stands().set_pose(station,Basis(pull.axis,pull.angle*smoothstep(0.0,1.0,pull.time/PULL_SECONDS))*pull.from)
		if pull.time >= PULL_SECONDS:_pulled.erase(station)

func _halt() -> void:
	speed = 0.0
	holding = ""
	if sounds.has("hum") and sounds.hum.playing:sounds.hum.stop()

## The outer layer is the same strip: the first hold takes it from stock.
func _take_outer(build: String) -> String:
	if game.model.hands_occupied():return Refusal.HANDS_FULL
	var uid: String = game.model.find_item(OUTER,"bin")
	if uid.is_empty():return Refusal.NONE_LEFT
	var error: String = game.model.carry_item(uid)
	if not error.is_empty():return error
	var result: Dictionary = game.model.install(build,coils[build].outer,uid)
	if not result.ok:
		game.model.release_item("bin")
		return str(result.error)
	_set_turns(build,"outer",0.0)
	game.components.sync(build)
	return ""

func _sound(name: String, build: String) -> void:
	cues[name] += 1
	var player: AudioStreamPlayer3D = sounds[name]
	player.global_position = game.assembly_node(build).global_position
	player.play()

# ------------------------------------------------------------------ locks
func drag(action: String, motion: Vector2, reset := false) -> void:
	if reset or not action_error(action).is_empty():return
	var build := action.get_slice(":",1).get_slice("/",0)
	var name := action.get_slice("/",1)
	var before := lock_of(build,name)
	var value := clampf(before+motion.x*SENSITIVITY/(PI/2),0.0,1.0)
	# Turning home past 70% it snaps the rest of the way.
	if motion.x > 0.0 and value >= SNAP:value = 1.0
	if value >= 1.0 and before < 1.0:_sound("snap",build)
	_set_lock(build,name,value)
	_refresh()

# ------------------------------------------------------------------ finished ones
## The bare coil or lead in the hands that a finished one is offered for, "" when
## none: nothing fitted to it yet, and another of its kind is built.
func offered() -> String:
	var build: String = game.held_build()
	if not Rack.has(build):return ""
	var assembly: Dictionary = game.model.assemblies[build]
	if not SPARE.has(assembly.definition) or not assembly.history.is_empty():return ""
	var built: bool = game.config.builds.any(func(record):return record.id != build and record.definition == assembly.definition and finished(record.id))
	return build if built else ""

## What is in the hands and goes back to its place by a click, "" when none: a coil,
## lead or earth cap (one a finished copy is offered for takes the Swap), or whatever
## the manual has moved out of the step's way, a build where it first lay and a part on its shelf.
func carried() -> String:
	var build: String = game.held_build()
	if build.is_empty():return game.model.held_item() if _moved(game.model.held_item()) else ""
	if game.components.finished_rest(build)!=null or (_moved(build) and not Rack.has(build)):return build
	return build if Rack.has(build) and (coils.has(build) or locked.has(build)) and offered().is_empty() else ""

## What the carried build's own place takes or offers, {} when nothing:
## {"build", "swap", "box", "at"}, the box in the build's own frame.
func _on_rack() -> Dictionary:
	var build := offered()
	var swap := not build.is_empty()
	if not swap:build = carried()
	if build.is_empty():return {}
	if game.model.items.has(build):
		var place: Dictionary = game.components.shelf_place(build)
		return {} if place.is_empty() else {"build":build,"swap":false,"box":place.mesh.get_aabb(),"at":place.at,"mesh":place.mesh}
	# A bare piece's place is measured for the finished one it doesn't yet fill.
	var box: AABB = _look(build).get_aabb() if swap else SolidHandling.bounds(game.bodies[build])
	var at: Variant = Rack.stand(build,box) if Rack.has(build) else game.components.set_down_pose(build)
	return {} if at == null else {"build":build,"swap":swap,"box":box,"at":at}

## Where the crosshair meets what `_on_rack` returned, or null: its neighbours
## keep their own aim.
func _aimed_at(shown: Dictionary) -> Variant:
	var eye: Vector3 = game.camera.global_position
	var hit: Variant = (shown.at*shown.box).grow(AIM_MARGIN).intersects_ray(eye,-game.camera.global_basis.z)
	var kind := _shelf_kind(shown.build)
	if hit == null or kind.is_empty():return hit
	# A place inside its shelf's solid is met at the shelf's front, as the stock there is.
	var shelf: Node3D = game.bins[kind]
	if shelf.has_meta("bay"):return Storage.aim_point(shelf)
	var from := shelf.to_local(eye)
	var into := shelf.to_local(hit)
	return hit if into.z >= SHELF_FRONT or from.z <= SHELF_FRONT else shelf.to_global(from.lerp(into,(from.z-SHELF_FRONT)/(from.z-into.z)))

## The kind whose shelf `what` (a build, or a part's item) goes back to, or "".
func _shelf_kind(what: String) -> String:
	return str(game.model.items[what].kind) if game.model.items.has(what) else game.components.shelf_kind(what)

func _moved(build: String) -> bool:
	var guidance = game.get("manual_placement_guidance")
	return is_instance_valid(guidance) and guidance.moves(build)

## A finished one's place calls it from afar, and one the manual has moved out of the
## way. One still to build belongs on a bench, so its ghost waits for the aim; so does
## the ghost off the rack, where the manual's own glow calls.
func _calls(shown: Dictionary) -> bool:
	if Rack.has(shown.build) and (shown.swap or finished(shown.build) or _moved(shown.build)):return true
	var hit: Variant = _aimed_at(shown)
	return hit != null and game.camera.global_position.distance_to(hit) <= game.REACH

func _draw_rack() -> void:
	var shown := _on_rack()
	rack_piece.visible = not shown.is_empty() and _calls(shown)
	if not rack_piece.visible:return
	if _ghost == null:
		_ghost = game.ghost_material.duplicate()
		_ghost.albedo_color = game.SNAP_READY_COLOR
		_ghost.no_depth_test = false
	rack_piece.mesh = shown.mesh if shown.has("mesh") else _look(shown.build,shown.swap)
	rack_piece.global_transform = shown.at
	rack_piece.material_override = null if shown.swap else _ghost
	rack_piece.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if shown.swap else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

func _short(build: String) -> String:return FinishedCopy.new(game).shortage(build)

## `build` as one mesh in its own frame: what is on it, or with `whole` every
## piece in its seat.
func _look(build: String, whole := true) -> Mesh:
	var definition: String = game.model.assemblies[build].definition
	var slots: Dictionary = game.model.definitions.assemblies[definition].slots
	var fitted: Array = slots.keys().filter(func(sid):return whole or _filled(build,sid))
	var key := definition if fitted.size() == slots.size() else definition+"/"+",".join(fitted)
	if _looks.has(key):return _looks[key]
	var meshes: Array[ImporterMesh] = []
	var poses: Array[Transform3D] = []
	for sid in fitted:
		meshes.append(RenderGroup.without_lods(game.source[slots[sid].pose_source].mesh))
		poses.append(game.runtime.local_slot_pose(build,sid))
	var merged := RenderGroup.merge_by_material(meshes,poses)
	_looks[key] = RenderGroup.finished(merged,RenderGroup.detail(merged))
	return _looks[key]

# ------------------------------------------------------------------ manual
func manual_commands() -> Array:return MANUAL_COMMANDS
func command_label(action: String, _task: String = "") -> String:return LABELS.get(action,"")
## Never matched: a winder objective is done only by its `completed_by`.
func manual_effect(objective: Dictionary) -> Dictionary:
	return {"unproven":true} if MANUAL_COMMANDS.has(str(objective.get("command",""))) else {}

## What is wound and shut, so the manual recomputes when it changes.
func manual_state() -> Dictionary:
	var done: PackedStringArray = []
	for build in coils:
		for layer in LAYERS:
			if turns_of(build,layer) >= TURNS:done.append(build+"/"+layer)
	for build in locks:
		for name in locks[build]:
			if locks[build][name] >= 1.0:done.append(build+"/"+name)
	done.sort()
	return {"done":",".join(done)}

func manual_proves(condition: Dictionary) -> bool:
	var build := str(condition.get("owner",""))
	if condition.has("winding"):
		var layer := str(condition.winding)
		return coils.has(build) and _filled(build,coils[build][layer]) and turns_of(build,layer) >= TURNS
	return locked.has(build) and locked[build].all(func(lock):return _filled(build,lock.knob) and lock_of(build,lock.name) >= 1.0)

## The controls for the tracked page's own build.
func manual_control_actions(objective: Dictionary) -> Array:
	var build := str(game.manual_progress.tracked().get("owner",""))
	if str(objective.get("command","")).begins_with("wind_"):
		if not coils.has(build) or _stand_of(build).is_empty():return []
		return ["wind:"+_stand_of(build)]
	return locked.get(build,[]).filter(func(lock):return lock_of(build,lock.name) < 1.0).map(func(lock):return "lock:%s/%s"%[build,lock.name])

# ------------------------------------------------------------------ saves
func capture() -> Dictionary:return {"turns":turns.duplicate(true),"locks":locks.duplicate(true)}

func validate(data: Variant, candidate: AssemblyModel = null, _world: Dictionary = {}) -> Array[String]:
	var bad: Array[String] = ["Invalid coil winder snapshot."]
	if not data is Dictionary or not data.get("turns") is Dictionary or not data.get("locks") is Dictionary:return bad
	for build in data.turns:
		if not coils.has(build) or not data.turns[build] is Dictionary:return bad
		for layer in data.turns[build]:
			var value: Variant = data.turns[build][layer]
			if not layer in LAYERS or not value is float or value < 0.0 or value > TURNS:return bad
			if value > 0.0 and candidate != null and str(candidate.assemblies[build].slots[coils[build][layer]]).is_empty():return bad
	for build in data.locks:
		if not locked.has(build) or not data.locks[build] is Dictionary:return bad
		for name in data.locks[build]:
			var value: Variant = data.locks[build][name]
			var found: Array = locked[build].filter(func(lock):return lock.name == name)
			if found.is_empty() or not value is float or value < 0.0 or value > 1.0:return bad
			if value > 0.0 and candidate != null and str(candidate.assemblies[build].slots[found[0].knob]).is_empty():return bad
	return []

func apply(data: Dictionary) -> void:
	_halt()
	_pulled.clear()
	turns = data.get("turns",{}).duplicate(true)
	locks = data.get("locks",{}).duplicate(true)
	_queue()

# ------------------------------------------------------------------ drawing
func physics(delta: float) -> void:
	_pull_straight(delta)
	_refresh()

## Model changes are drawn once their meshes exist, before the frame is.
func _queue() -> void:
	if _queued:return
	_queued = true
	_refresh_queued.call_deferred()

func _refresh_queued() -> void:
	_queued = false
	_refresh()

func _refresh() -> void:
	for build in coils:_draw_coil(build)
	for build in locked:_draw_locks(build)
	_draw_rack()
	_draw_cranks()

## The mesh the build draws in `sid`, or null.
func _slot_mesh(build: String, sid: String) -> MeshInstance3D:
	var body: Node3D = game.assembly_node(build)
	var key := build+"/"+sid
	var found: Variant = _slot_meshes.get(key)
	if is_instance_valid(found) and found.get_parent() == body and not found.is_queued_for_deletion():return found
	if body == null or not _filled(build,sid):return null
	for child in body.get_children():
		if child is MeshInstance3D and child.get_meta("slot_id","") == sid and not child.is_queued_for_deletion():
			_slot_meshes[key] = child
			return child
	return null

## A winding shows its turns one by one; at twelve it is its own mesh again, so
## the finished coil merges as one.
func _draw_coil(build: String) -> void:
	var body: Node3D = game.assembly_node(build)
	if body == null:return
	var regroup := false
	for layer in LAYERS:
		var sid: String = coils[build][layer]
		if not _filled(build,sid):
			if turns.has(build):turns[build].erase(layer)
		var mesh := _slot_mesh(build,sid)
		var count := floori(turns_of(build,layer)+.0001)
		var partial: bool = mesh != null and count < TURNS
		if mesh != null and mesh.get_meta("wound_hidden",false) != partial:
			mesh.set_meta("wound_hidden",partial)
			mesh.visible = not partial
			regroup = true
		_draw_turns(build,layer,mesh,count if partial else 0)
	if regroup:
		body.set_meta("visual_revision",int(body.get_meta("visual_revision",0))+1)
		if body.has_meta("assembly_render_group"):body.get_meta("assembly_render_group").refresh()
	_draw_reel(build)

func _draw_turns(build: String, layer: String, mesh: MeshInstance3D, count: int) -> void:
	var key := build+"/"+layer
	var made: Variant = _turn_meshes.get(key)
	var holder: Node3D = made if is_instance_valid(made) else null
	if count == 0:
		if holder != null:
			holder.get_parent().remove_child(holder)
			holder.queue_free()
			_turn_meshes.erase(key)
		return
	var body: Node3D = game.assembly_node(build)
	if holder == null:
		holder = Node3D.new()
		holder.name = "Turns_"+layer
		body.add_child(holder)
		_turn_meshes[key] = holder
	holder.transform = mesh.transform
	if holder.get_child_count() >= count:
		for index in holder.get_child_count():holder.get_child(index).visible = index < count
		return
	var pieces: Array = Core.pieces(game.model.slot_definition(build,coils[build][layer]).pose_source)
	while holder.get_child_count() < count:
		var turn := MeshInstance3D.new()
		turn.name = "turn_%02d"%(holder.get_child_count()+1)
		turn.mesh = pieces[holder.get_child_count()].mesh
		holder.add_child(turn)
	for index in holder.get_child_count():holder.get_child(index).visible = index < count

func _strip_layer(build: String) -> String:
	return "outer" if _filled(build,coils[build].outer) else "inner"

## Copper left on the reel, by the strip's length: each layer is twelve turns.
func _reel_radius(build: String) -> float:
	var used: float = RADIUS.inner*turns_of(build,"inner")+RADIUS.outer*turns_of(build,"outer")
	var left: float = 1.0-used/(TURNS*(RADIUS.inner+RADIUS.outer))
	return sqrt(REEL_HUB*REEL_HUB+left*(REEL_FULL*REEL_FULL-REEL_HUB*REEL_HUB))

func _make_reel() -> Dictionary:
	var discs: Array = game.leg_content.core_sources[REEL_SOURCE].reel
	var root := Node3D.new()
	root.name = "Reel"
	add_child(root)
	# The reel's discs are built along Z; on the stand its axis is upright.
	var upright := Basis(Vector3.RIGHT,-PI/2)
	var frame := MeshInstance3D.new()
	frame.mesh = Core.reel_mesh(discs.filter(func(disc):return disc.material != "K.Copper"))
	frame.basis = upright
	root.add_child(frame)
	var copper := MeshInstance3D.new()
	copper.mesh = Core.reel_mesh(discs.filter(func(disc):return disc.material == "K.Copper"))
	copper.basis = upright
	root.add_child(copper)
	# One bar across the top flange, so the reel is seen to turn.
	var mark := MeshInstance3D.new()
	var bar := BoxMesh.new()
	bar.size = Vector3(.15,.004,.024)
	mark.mesh = bar
	mark.material_override = Finish.material("K.Steel")
	mark.position = Vector3(.135,.052,0)
	root.add_child(mark)
	var strip := MeshInstance3D.new()
	strip.name = "Strip"
	var flat := BoxMesh.new()
	flat.size = Vector3(1,STRIP_THICK,STRIP_WIDTH)
	strip.mesh = flat
	strip.material_override = Finish.material("K.Copper")
	add_child(strip)
	return {"root":root,"copper":copper,"strip":strip,"spin":0.0}

## The reel on the other stand and the strip from it to the coil. The coil rolls
## about the line between them, so the reel tips with it and the strip stays straight.
func _draw_reel(build: String) -> void:
	var partner := reel_stand(build)
	if partner.is_empty():
		if _reels.has(build):
			_reels[build].root.queue_free()
			_reels[build].strip.queue_free()
			_reels.erase(build)
		return
	if not _reels.has(build):_reels[build] = _make_reel()
	var record: Dictionary = _reels[build]
	var centre: Vector3 = game.stations[partner].global_position
	# How far the coil is tipped from front up; everything below is drawn level, then tipped.
	var tip := Basis(Vector3.RIGHT,_tip(_work_stands().stands[_stand_of(build)].pose))
	var tipped := Transform3D(tip,centre-tip*centre)
	record.root.transform = Transform3D(tip*Basis(Vector3.UP,record.spin),centre)
	var radius := _reel_radius(build)
	var scale_to := radius/REEL_FULL
	record.copper.basis = Basis(Vector3.RIGHT,-PI/2)*Basis.from_scale(Vector3(scale_to,scale_to,1.0))
	var layer := _strip_layer(build)
	var level: Transform3D = tipped.affine_inverse()*game.assembly_node(build).global_transform
	var seat: Transform3D = game.runtime.local_slot_pose(build,coils[build][layer])
	# Inner turns run towards the front, outer turns come back.
	var climb: float = PITCH*minf(turns_of(build,layer),TURNS-1)*(-1.0 if layer == "inner" else 1.0)
	var middle: Vector3 = level*(seat*Vector3(0,0,climb))
	# The tangent the two circles share, on the player's side of the bench.
	var across := Vector3(centre.x-middle.x,0,centre.z-middle.z)
	var reach := across.length()
	var along := across/reach
	var side := Vector3(-along.z,0,along.x)
	if side.z < 0.0:side = -side
	var cosine: float = clampf((RADIUS[layer]-radius)/reach,-1.0,1.0)
	var outward: Vector3 = along*cosine+side*sqrt(1.0-cosine*cosine)
	var local: Vector3 = seat.basis.inverse()*(level.basis.inverse()*outward)
	local.z = 0.0
	var from: Vector3 = level*(seat*(local.normalized()*RADIUS[layer]+Vector3(0,0,climb)))
	var to: Vector3 = centre+outward*radius
	to.y = clampf(from.y,centre.y-.045,centre.y+.045)
	var run := to-from
	var strip: MeshInstance3D = record.strip
	var x := run.normalized()
	var z := x.cross(Vector3.UP).normalized()
	strip.global_transform = tipped*Transform3D(Basis(x*run.length(),z.cross(x),z),(from+to)/2)

## Rod and knob turn and draw as one: as modelled is shut, across and 3 mm in is open.
func _draw_locks(build: String) -> void:
	for lock in locked[build]:
		if not _filled(build,lock.knob) and locks.has(build):locks[build].erase(lock.name)
		if not _filled(build,lock.rod):continue
		var open := 1.0-lock_of(build,lock.name)
		var hub: Vector3 = game.runtime.local_slot_pose(build,lock.knob).origin
		var axis: Vector3 = (hub-game.runtime.local_slot_pose(build,lock.rod).origin).normalized()
		var turned := Basis(axis,open*PI/2)
		for sid in [lock.rod,lock.knob]:
			var mesh := _slot_mesh(build,sid)
			if mesh == null:continue
			var seat: Transform3D = game.runtime.local_slot_pose(build,sid)
			var pose := Transform3D(turned*seat.basis,hub+turned*(seat.origin-hub)-axis*DRAW*open)
			if not mesh.transform.is_equal_approx(pose):mesh.transform = pose

## The winding crank stands on the bench's front edge, before the coil, while its reel is out.
func _draw_cranks() -> void:
	var wanted := {}
	for build in coils:
		if not reel_stand(build).is_empty():wanted[_stand_of(build)] = true
	for station in wanted:
		if not cranks.has(station):cranks[station] = _make_crank(station)
	for station in cranks:cranks[station].get_parent().visible = wanted.has(station)

func _make_crank(station: String) -> Node3D:
	var base := MeshInstance3D.new()
	base.name = "WindingCrank_"+station
	base.mesh = ControlFinish.mesh("crank_base")
	add_child(base)
	base.global_position = stands[station].at
	var wheel := MeshInstance3D.new()
	wheel.name = "Wheel"
	wheel.mesh = ControlFinish.mesh("crank")
	wheel.transform = ControlFinish.CRANK
	base.add_child(wheel)
	HoldButton.set_hold_handler(wheel,_hold.bind(station))
	return wheel
