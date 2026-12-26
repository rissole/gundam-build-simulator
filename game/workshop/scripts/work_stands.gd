extends WorkshopEquipment
## The bench frame stays fixed. Each station is the parent of its suspended
## build, so a change of basis carries the whole assembly between physics ticks.
const INK = Color("eef5f4")
const SENSITIVITY = .006
const Names = preload("res://scripts/player_names.gd")
var stands := {}
## A bench's long hold -> {"stands", "turn", "tilt"}. Either of its two
## stands' pods turns the long work while it hangs there
## (workshop_world._make_span).
var spans := {}
var span_of := {}
var entries: Array[Dictionary] = []
const Finish = preload("res://scripts/control_finish.gd")
var dark: Material
const Lamp = preload("res://scripts/bench_lamp.gd")
## Each bench's work lamp -> the stations it lights.
var lamps := {}
var _look := 0.0

func setup(workshop: Node) -> void:
	game = workshop
	equipment_id = "work_stands"
	click_operates = false
	dark = game.material(Color("233940"))
	for bench in preload("res://scripts/workshop_world.gd").benches():
		for spec in bench.stations:_stand(spec,bench.top)
		if bench.has("span"):
			spans[bench.span.id] = {"stands":bench.stations.map(func(spec):return spec.id),"turn":0.0,"tilt":0.0}
			for spec in bench.stations:span_of[spec.id] = bench.span.id
		_lamp(bench)

## A lamp for every bench that meets another end to end, where they meet.
func _lamp(bench: Dictionary) -> void:
	for other in preload("res://scripts/workshop_world.gd").benches():
		var side := 1 if other.x0 == bench.x1 else -1 if other.x1 == bench.x0 else 0
		if side == 0 or other.z0 != bench.z0:continue
		var lamp := Lamp.new();add_child(lamp);lamp.setup(bench,side)
		lamps[lamp] = bench.stations.map(func(spec):return spec.id)+[bench.span.id]

## Work comes and goes by hand, crane, load and stage start: look for it five times a second.
func physics(delta: float) -> void:
	_look -= delta
	if _look > 0:return
	_look = .2
	var held := {}
	for build in game.model.assemblies.values():
		if str(build.location).begins_with("station:"):held[build.location.trim_prefix("station:")] = true
	for lamp in lamps:
		lamp.shine(lamps[lamp].filter(func(id):return held.has(id)).map(func(id):return game.stations[id].global_position))

func _part(parent: Node3D, kind: String, at: Vector3) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.mesh = Finish.mesh(kind)
	node.position = at
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(node)
	return node

func _stand(spec: Dictionary, top: float) -> void:
	var pad: MeshInstance3D = game.box(self,Vector3(spec.x,top+.025,spec.z),Vector3(.50,.05,.32),dark,true)
	_part(pad,"table",Vector3.UP*.026)
	var pod: Dictionary = spec.pod
	var z: float = (pod.z0+pod.z1)/2
	var height: float = pod.top-top
	var size := Vector3(pod.x1-pod.x0,height,pod.z1-pod.z0)
	var housing: MeshInstance3D = game.box(self,Vector3(spec.x,top+height/2,z),size,dark,true)
	housing.mesh = Finish.mesh("pod",size)
	housing.material_override = null
	var dial := _part(self,"turn",Vector3(pod.turn,pod.top+.012,z))
	var wheel := _part(self,"tilt",Vector3(pod.tilt,pod.top+.024,z))
	wheel.rotation.z = PI/2
	for axis in ["turn","tilt"]:
		var control := dial if axis=="turn" else wheel
		var action: String = axis+":"+spec.id
		control.name = spec.id+"_"+axis
		entries.append(control_entry(control,action,"Stand %s %s"%[spec.letter,axis],.078,
			{"input":"drag","point":control.global_position}))
	game.sign_text(self,spec.letter,Vector3(spec.x,top+height/2,pod.z1+.002),20,INK,.0014)
	stands[spec.id] = {"turn":0.0,"tilt":0.0,"dial":dial,"wheel":wheel,"pad":pad}

## A dial the coil winder claims is its hold, not a drag (coil_winder.gd). Z at
## a stand with work or a coil's reel on it undoes that, not the manual's step.
func controls() -> Array[Dictionary]:
	var on := {}
	for build in game.model.assemblies:
		var location: String = game.model.assemblies[build].location
		if location.begins_with("station:"):on[location.trim_prefix("station:")] = build
	var winder: Node = game.equipment.get_equipment("coil_winder")
	if winder != null:
		for coil in winder.coils:
			var reel: String = winder.reel_stand(coil)
			if not reel.is_empty():on[reel] = coil
	for entry in entries:
		var id: String = entry.action.get_slice(":",1)
		entry.undoes = on.get(id,on.get(span_of.get(id,""),""))
	return entries if winder == null else entries.filter(func(entry):return not winder.claims(entry.action))

func action_error(action: String) -> String:
	if not stands.has(action.get_slice(":",1)) or action.get_slice(":",0) not in ["turn","tilt"]:return "Unknown stand control."
	var long := rolling(driven(action.get_slice(":",1)))
	return "" if long.is_empty() or action.begins_with("tilt:") else "Tilt the %s instead."%Names.inline(Names.assembly(game.model,long))

## The build on station `id` that only rolls there, or "": one too long to swing
## round on its bench (station_hold `turns` false, the knee cylinder).
func rolling(id: String) -> String:
	if not spans.has(id):return ""
	for build in game.model.assemblies:
		if str(game.model.assemblies[build].location) == "station:"+id:return "" if game.station_turns(build) else build
	return ""

## Before `build` hangs on a long hold it can't turn on, every free one swings
## back in line with its bench and level (another build may have left it turned).
func square(build: String) -> void:
	if game.station_turns(build):return
	for id in spans:
		if spans[id].turn == 0.0 and spans[id].tilt == 0.0 or game.model.assemblies.keys().any(func(other):return other != build and str(game.model.assemblies[other].location).trim_prefix("station:") in [id]+spans[id].stands):continue
		spans[id].turn = 0.0
		spans[id].tilt = 0.0
		_pose(id)

## The station a stand's pods turn: its bench's long hold while long work hangs
## there, else the stand itself.
func driven(id: String) -> String:
	var span: String = span_of.get(id,"")
	if span.is_empty():return id
	for build in game.model.assemblies:
		if str(game.model.assemblies[build].location) == "station:"+span:return span
	return id

func drag(action: String, motion: Vector2, reset := false) -> void:
	var id := driven(action.get_slice(":",1))
	var axis := action.get_slice(":",0)
	var winder: Node = game.equipment.get_equipment("coil_winder")
	if winder != null and axis != "tilt" and winder.holds(id):return
	var stand: Dictionary = spans[id] if spans.has(id) else stands[id]
	if axis in ["turn","both"] and (reset or rolling(id).is_empty()):
		stand.turn = 0.0 if reset else wrapf(stand.turn+motion.x*SENSITIVITY,-PI,PI)
	if axis in ["tilt","both"]:
		stand.tilt = 0.0 if reset else wrapf(stand.tilt+motion.y*SENSITIVITY,-PI,PI)
	_pose(id)

## Poses the table, dial and wheel.
func _pose(id: String) -> void:
	var stand: Dictionary = spans[id] if spans.has(id) else stands[id]
	var turn := Basis(Vector3.UP,stand.turn)
	var tilt := Basis(Vector3.RIGHT,stand.tilt)
	# The fixed bench axle tilts the entire rotating table.
	game.stations[id].basis = tilt*turn*game.PREP_BASIS
	for pod in (spans[id].stands if spans.has(id) else [id]):
		stands[pod].dial.basis = turn
		stands[pod].wheel.basis = tilt*Basis(Vector3.BACK,PI/2)

## The control entry that brings stand `id`'s work round, or {}: its TURN dial,
## or its TILT wheel under work that only rolls.
func turn_control(id: String) -> Dictionary:
	var action: String = "turn:" if rolling(id).is_empty() else "tilt:"
	if spans.has(id):id = spans[id].stands[0]
	for entry in entries:
		if entry.action == action+id:return entry
	return {}

## Stand `id`'s TILT wheel, or {}.
func tilt_control(id: String) -> Dictionary:
	if spans.has(id):id = spans[id].stands[0]
	for entry in entries:
		if entry.action == "tilt:"+id:return entry
	return {}

## The stand whose work last asked to be tilted (targeting.gd turn_request() and
## tilt_would_expose()): its wheel glows with that refusal while the work hangs there.
var tilt_asked := ""
func refusal_controls(reason: String) -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	if reason == "Tilt the stand" and not tilt_asked.is_empty() and game.model.assemblies.values().any(func(a):return str(a.location) == "station:"+tilt_asked):result.append(tilt_control(tilt_asked))
	return result

## The world axis, through the station, that a positive TURN spins stand `id`'s
## work about (right-handed), or a positive TILT where work only rolls. The tilt
## and the bench's own pose tip it.
func turn_axis(id: String) -> Vector3:
	var station: Node3D = game.stations[id]
	var bench: Basis = station.get_parent().global_basis if station.get_parent() is Node3D else Basis.IDENTITY
	if not rolling(id).is_empty():return (bench*Vector3.RIGHT).normalized()
	var tilt: float = spans[id].tilt if spans.has(id) else stands[id].tilt
	return (bench*(Basis(Vector3.RIGHT,tilt)*Vector3.UP)).normalized()

## Which way TURN brings `points` on stand `id`'s work round to face `eye`: the
## sine of the angle about the turn axis from their mean outward direction to
## the eye. Positive means the dial's positive way; near zero they face the eye
## or face straight away, where either way is as short.
func turn_bias(id: String, points: Array, eye: Vector3) -> float:
	var axis := turn_axis(id)
	var pivot: Vector3 = game.stations[id].global_position
	var outward := Vector3.ZERO
	for point in points:
		var offset: Vector3 = point-pivot
		offset -= axis*offset.dot(axis)
		if offset.length() > .001:outward += offset.normalized()
	var toward: Vector3 = eye-pivot
	toward -= axis*toward.dot(axis)
	if outward.length() < .001 or toward.length() < .001:return 0.0
	return outward.normalized().cross(toward.normalized()).dot(axis)
