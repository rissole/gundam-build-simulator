extends WorkshopEquipment
## A hand test of the turbine and a bayonet elbow, both on the upright
## shaft axis. Turned over on its stand (work_stands.gd), the pump catches hot end up.
const RigTarget = preload("res://scripts/rig_target.gd")
const FinishedCopy = preload("res://scripts/finished_copy.gd")
const WayArrows = preload("res://scripts/way_arrows.gd")
const LABELS = {"spin":"Spin the inducer","lock":"Turn the inlet elbow","invert":"Turn the pump turbine up","last":"Spin the turbine"}
const FIRST = "booster_pump_1"
const SECOND = "booster_pump_2"
## In the engine, before its windows close, the turbine is spun once more through the one that shows it: its
## rim, from the axis and down from its middle, under the exhaust ring to one crouching before it.
const ENGINES = ["booster_engine_1","booster_engine_2"]
const WINDOW := Vector3(-.5,0,.866)
const RIM := .112
const DROP := .0115
const UNTRIED = "Spin the inducer"
const UNLOCKED = "Turn the inlet elbow"
const UPRIGHT = "Turn the pump over"
const TRAVEL = {"spin":TAU,"lock":PI/2,"last":TAU}
const APART = .005
## How near upside down (radians) the pump catches.
const CATCH = .3
var pumps := {}
var ghost: RigTarget
var arrows: WayArrows
var guided := ""
var goal := ""
var ring_time := {}
var sweep := []
var sweep_timer := 0.0

func setup(workshop: Node) -> void:
	game = workshop
	equipment_id = "pump_drive"
	ghost = RigTarget.new(game.runtime)
	ghost.name = "PumpTarget"
	add_child(ghost)
	arrows = WayArrows.new()
	add_child(arrows)
	arrows.setup(game.runtime)
	for id in game.model.assemblies:
		var d: Dictionary = game.runtime.definition(id)
		if not d.has("pump"):continue
		var spec: Dictionary = d.pump
		var group: Dictionary = spec.groups
		var state := {"spec":spec,"stand":d.only_station,"made":{},"spin":0.0,"lock":0.0,"last":0.0,
			"drag":"","lamp":null,"flash":0.0,"dirty":false,"rise":0.0,"spring":0.0,"sensor":0.0}
		pumps[id] = state
		# Where it goes in the end, if any engine has a place for it yet.
		state.place = []
		for owner in game.model.assemblies:
			for sid in game.model.assemblies[owner].slots:
				if game.model.slot_definition(owner,sid).get("assembly","") == id:state.place = [owner,sid]
		state.moving = spec.rotor+group["BP-126"]+group["BP-113"]+group["BP-132"]+group["BP-116"]
		for sid in state.moving:
			game.runtime.mounted_poses[id+"."+sid] = _pose.bind(id,sid)

func _filled(id: String, key: String) -> bool:
	return pumps[id].spec.groups[key].all(func(sid):return not str(game.model.assemblies[id].slots[sid]).is_empty())

func _station(id: String) -> bool:
	return game.model.assemblies[id].location == "station:"+pumps[id].stand

func _mesh(id: String, sid: String) -> MeshInstance3D:
	for child in game.runtime.node(id).get_children():
		if child is MeshInstance3D and child.get_meta("slot_id","") == sid:return child
	return null

func _piece(id: String, key: String) -> MeshInstance3D:
	return _mesh(id,pumps[id].spec.groups[key][0])

func _pose(id: String, sid: String) -> Transform3D:
	var state: Dictionary = pumps[id]
	var seat: Transform3D = game.runtime.local_slot_pose(id,sid,false)
	var group: Dictionary = state.spec.groups
	if sid == group["BP-113"][0]:
		# The sensor catches with a quarter turn on its radial axis.
		return seat.rotated_local(Vector3(-sqrt(3.0)/2,0,-.5),-state.sensor*PI/2)
	if sid in [group["BP-132"][0],group["BP-116"][0]]:
		# A 6 mm wave spring stands 2 mm proud before the cover bears
		# down on it. Keep its lower face against the carbon ring.
		var extra := 1.0 if not _filled(id,"BP-116") else float(state.spring)
		if sid == group["BP-132"][0]:
			return seat.scaled_local(Vector3(1,1+extra/3,1)).translated(Vector3.UP*.001*extra)
		return seat.translated(Vector3.UP*.002*extra)
	if sid == group["BP-126"][0]:
		return seat.rotated(Vector3.UP,(state.lock-1.0)*PI/2)
	# The shaft hangs 5 mm below the running position until drawn up.
	var drop := 0.0 if _filled(id,"BP-122") else APART if _filled(id,"BP-108") else 0.0
	return seat.rotated(Vector3.UP,(state.spin+state.last)*TAU).translated(Vector3.DOWN*(drop+state.rise))

func _show_motion(id: String) -> void:
	var state: Dictionary = pumps[id]
	for sid in state.moving:
		var piece := _mesh(id,sid)
		if piece != null:piece.transform = _pose(id,sid)
	state.dirty = true

## Begun it stays on its stand until it is finished and the engine it goes in waits for it.
func busy_reason(subject: String) -> String:
	var id := subject.trim_prefix("build:")
	if pumps.has(id) and _station(id) and not game.model.assemblies[id].history.is_empty() and not (game.model.milestone(id,"ready") and _awaited(id)):
		return "Finish the pump"
	return ""

func _awaited(id: String) -> bool:
	var place: Array = pumps[id].place
	if place.is_empty():return false
	var slots: Dictionary = game.model.assemblies[place[0]].slots
	return str(slots[place[1]]).is_empty() and game.model.slot_definition(place[0],place[1]).get("requires",[]).all(func(sid):return not str(slots[sid]).is_empty())

func _can_operate(id: String, work: String) -> bool:
	if not pumps.has(id):return false
	if work == "last":return not pumps[id].made.has("last") and _engine(id) in ENGINES and game.model.milestone(_engine(id),"armoured")
	if not _station(id):return false
	match work:
		"swap":return id==SECOND and game.model.bare_piece(id) and game.model.milestone(FIRST,"ready")
		"spin":return not pumps[id].made.has("spin") and _filled(id,"BP-122") and _filled(id,"BP-113") and not _filled(id,"OR-218")
		"lock":return not pumps[id].made.has("lock") and _filled(id,"BP-126") and not _filled(id,"H-06016@elbow")
		"invert":return _filled(id,"H-06016@elbow") and not _filled(id,"BP-127")
	return false

func _engine(id: String) -> String:return str(game.model.assemblies[id].parent)
## The pump `owner` is, or has in it.
func _pump(owner: String) -> String:
	for id in pumps:
		if id == owner or _engine(id) == owner:return id
	return ""

func placement_error(id: String, sid: String) -> String:
	if id in ENGINES and sid.begins_with("BP-239") and _can_operate(_pump(id),"last"):return ask("last:"+_pump(id),LABELS.last)
	if not pumps.has(id):return ""
	var state: Dictionary = pumps[id]
	var group: Dictionary = state.spec.groups
	if sid in group["OR-218"] or sid in group["D-08020@volute"]:
		if not state.made.has("spin") and _can_operate(id,"spin"):return ask("spin:"+id,UNTRIED)
	if sid in group["H-06016@elbow"] and not state.made.has("lock") and _can_operate(id,"lock"):return ask("lock:"+id,UNLOCKED)
	if sid in group["BP-127"] and _can_operate(id,"invert") and not state.made.has("invert"):return ask("invert:"+id,UPRIGHT)
	return ""

func way_controls(way: Array) -> Array[Dictionary]:
	return _entries(str(way[0]).get_slice(":",1),str(way[0]).get_slice(":",0))

func controls() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	for id in pumps:
		if _can_operate(id,"last"):result.append(_last(id))
		if not _station(id):continue
		for work in ["swap","spin","lock"]:
			if not _can_operate(id,work):continue
			var key: String = {"swap":"BP-101","spin":"BP-120","lock":"BP-126"}[work]
			var piece := _piece(id,key)
			if piece == null:continue
			var extra := {"allowed":[game.assembly_node(id)],"on_build":id,"on_work":true}
			var point: Vector3 = piece.global_transform*piece.mesh.get_aabb().get_center()
			if work == "swap":
				extra.verb = "Swap"
			else:
				extra.input = "drag"
				var frame: Transform3D = game.runtime.node(id).global_transform
				if work=="lock":
					point = frame*(Basis(Vector3.UP,(pumps[id].lock-1.0)*PI/2)*Vector3(0,.3365,-.18))
				else:
					var near: Vector3 = game.camera.global_position-point
					point += near.slide(frame.basis.y).normalized()*.036
			extra.point = point
			var title: String = {"swap":"Finished pump","spin":"Inducer","lock":"Inlet elbow"}[work]
			result.append(control_entry(piece,work+":"+id,title,.05,extra))
	return result

## The turbine's rim in the window, `turn` degrees round from its middle.
func _rim(id: String, turn := 0.0) -> Vector3:
	var disc := _piece(id,"BP-101")
	var down: Vector3 = game.runtime.node(id).global_basis.y.normalized()
	var way: Vector3 = (game.runtime.node(_engine(id)).global_basis*WINDOW).slide(down).normalized()
	return disc.global_transform*disc.mesh.get_aabb().get_center()+down*DROP+way.rotated(down,deg_to_rad(turn))*RIM

func _last(id: String) -> Dictionary:
	return control_entry(_piece(id,"BP-101"),"last:"+id,"Turbine",.05,{"allowed":[game.assembly_node(_engine(id))],"on_build":_engine(id),"on_work":true,"input":"drag","drag_verb":"Spin",
		"sight_depth":.13, # The exhaust ring's collision is solid where the ring is open.
		"from_below":true,
		"point":_rim(id)})

func action_error(action: String) -> String:
	var id := action.get_slice(":",1)
	var work := action.get_slice(":",0)
	if not _can_operate(id,work):
		if work=="swap":return "Finish the first pump"
		if work=="lock":return "Inlet elbow first"
		if work=="last":return Refusal.FITTED
		return "Speed sensor first"
	if work=="last" and game.model.hands_occupied():return Refusal.HANDS_FULL
	return FinishedCopy.new(game).shortage(id) if work=="swap" else ""

func request(action: String) -> String:
	var error := action_error(action)
	if error.is_empty() and action.begins_with("swap:"):
		error = FinishedCopy.new(game).complete(SECOND)
	return error

func drag(action: String, motion: Vector2, reset := false) -> void:
	if reset or not action_error(action).is_empty():return
	var id := action.get_slice(":",1)
	var work := action.get_slice(":",0)
	if not TRAVEL.has(work):return
	var frame: Transform3D = game.runtime.node(id).global_transform
	var view: Basis = game.camera.global_basis
	var near: Vector3 = (game.camera.global_position-frame.origin).slide(frame.basis.y)
	if work=="lock":near = frame.basis*Basis(Vector3.UP,(pumps[id].lock-1.0)*PI/2)*Vector3.FORWARD
	var tangent := frame.basis.y.cross(near.normalized())
	var pull := motion.x*tangent.dot(view.x)-motion.y*tangent.dot(view.y)
	if absf(tangent.dot(view.z))>.9 or near.length()<.005:pull = motion.x
	var delta := absf(pull)*.02 if work in ["spin","last"] else pull*.008
	turn(id,work,pumps[id][work]+delta/TRAVEL[work])

func turn(id: String, work: String, value: float) -> void:
	if not _can_operate(id,work):return
	var state: Dictionary = pumps[id]
	var before: float = state[work]
	state[work] = 0.0 if value<.005 else 1.0 if value>.98 else value
	if state[work] < 1.0:state.made.erase(work)
	if work=="spin" and floori(before*8) != floori(state.spin*8):_blink(id)
	state.drag = work
	if not _held(id,work):_release(id)
	_show_motion(id)
	if guided==id and goal==work:RigTarget.show_ready(ghost.material,state[work]==1.0)

func _held(id: String, work: String) -> bool:
	var drag_state: Dictionary = game.desktop_input.dragged() if game.get("desktop_input")!=null else {}
	return drag_state.get("controller")==self and drag_state.get("action")==work+":"+id

func _release(id: String) -> void:
	var state: Dictionary = pumps[id]
	var work: String = state.drag
	state.drag = ""
	if state[work] == 1.0:state.made[work] = true

func _blink(id: String) -> void:
	var state: Dictionary = pumps[id]
	var sensor := _piece(id,"BP-113")
	if sensor==null:return
	if not is_instance_valid(state.lamp):
		var light := MeshInstance3D.new()
		var lens := SphereMesh.new()
		lens.radius = .006
		lens.height = .012
		lens.radial_segments = 12
		lens.rings = 5
		light.mesh = lens
		light.material_override = game.material(Color("8cf29b"))
		sensor.add_child(light)
		light.global_position = game.runtime.node(id).global_transform*Vector3(-.07,.1015,-.04)
		state.lamp = light
	state.flash = .1
	state.lamp.visible = true

## The pump whose hot end goes up now on `station`, or "".
func _turned_over_on(station: String) -> String:
	for id in pumps:
		if pumps[id].stand == station and _can_operate(id,"invert"):return id
	return ""

## Caught hot end up it only spins there, until the nozzle is on: then it is turned again
## to reach the outlet screws.
func work_freedom(station: String) -> Variant:
	var id := _turned_over_on(station)
	return Vector3.UP if not id.is_empty() and pumps[id].made.has("invert") else Vector3.ZERO

func seat_work(station: String, pose: Basis) -> Basis:
	var id := _turned_over_on(station)
	if id.is_empty():return pose
	var state: Dictionary = pumps[id]
	if not state.made.has("invert"):
		if (pose*Vector3.DOWN).angle_to(Vector3.UP) > CATCH:return pose
		state.made.invert = true
		if guided==id and goal=="invert":RigTarget.show_ready(ghost.material,true)
	return _over(pose)

## `pose` with the shaft exactly upside down, by the shortest way.
static func _over(pose: Basis) -> Basis:
	var top := pose*Vector3.DOWN
	var axis := top.cross(Vector3.UP)
	if axis.length() < .00001:return pose if top.y > 0.0 else Basis(Vector3.RIGHT,PI)*pose
	return Basis(axis.normalized(),top.angle_to(Vector3.UP))*pose

func work_goal(station: String) -> Variant:
	var id := _turned_over_on(station)
	return _over(_pose_of(id)) if not id.is_empty() and guided==id and goal=="invert" and not pumps[id].made.has("invert") else null

func _pose_of(id: String) -> Basis:return game.equipment.get_equipment("work_stands").stands[pumps[id].stand].pose

func _invert(id: String) -> void:
	pumps[id].made.invert = true
	game.equipment.get_equipment("work_stands").set_pose(pumps[id].stand,_over(_pose_of(id)))

## The second disc can take a whole pocket in one sweep. Every blade
## leaves its pocket for a distinct free slot through the normal model API.
func fitted(id: String, sid: String) -> void:
	if not pumps.has(id):return
	var state: Dictionary = pumps[id]
	var group: Dictionary = state.spec.groups
	if sid in group["BP-102"] and id==SECOND:
		sweep.clear()
		var blades: Array = group["BP-102"]
		var first := blades.find(sid)
		for i in range(1,blades.size()):
			var next: String = blades[(first+i)%blades.size()]
			if game.model.assemblies[id].slots[next].is_empty():sweep.append(next)
		sweep_timer = 0.0
	if sid in group["R-62"]:
		ring_time[id] = .27
		_ring(id)
	if sid in group["BP-113"]:state.sensor = 1.0
	if sid in group["BP-116"]:state.spring = 1.0
	if sid in group["BP-122"]:state.rise = APART
	if sid in group["BP-108"] or state.rise>0.0 or state.sensor>0.0 or state.spring>0.0:_show_motion(id)
	if game.model.milestone(id,"ready"):_invert(id)

func _sweep(delta: float) -> void:
	if sweep.is_empty():return
	sweep_timer -= delta
	if sweep_timer>0:return
	var uid: String = game.model.find_item("bp-102","pocket")
	if uid.is_empty() or game.selected_kind!="bp-102":
		sweep.clear()
		return
	var sid: String = sweep.pop_front()
	if game.model.assemblies[SECOND].slots[sid].is_empty():
		var result: Dictionary = game.model.install(SECOND,sid,uid)
		if not result.ok:sweep.clear();return
		game.components.sync(SECOND)
	sweep_timer = .055

func _ring(id: String) -> void:
	var sid: String = pumps[id].spec.groups["R-62"][0]
	var ring := _mesh(id,sid)
	if ring==null:return
	var time: float = ring_time[id]
	ring.mesh = game.source[sid+"__insertion" if time>0.0 else sid].mesh
	ring.transform = game.runtime.local_slot_pose(id,sid).translated(Vector3.UP*(.05*time/.27))

func physics(delta: float) -> void:
	if game.paused:return
	_sweep(delta)
	for id in ring_time.keys():
		ring_time[id] = maxf(ring_time[id]-delta,0.0)
		_ring(id)
		if ring_time[id]==0.0:ring_time.erase(id)
	for id in pumps:
		var state: Dictionary = pumps[id]
		if not state.drag.is_empty() and not _held(id,state.drag):_release(id)
		if state.rise>0.0 or state.spring>0.0 or state.sensor>0.0:
			state.rise = maxf(0.0,state.rise-delta*.022)
			state.spring = maxf(0.0,state.spring-delta*4)
			state.sensor = maxf(0.0,state.sensor-delta*4)
			_show_motion(id)
		elif state.dirty and state.drag.is_empty():
			state.dirty = false
			game.refresh_assembly_collision(id)
		if state.flash>0.0:
			state.flash = maxf(state.flash-delta,0.0)
			if state.flash == 0.0 and is_instance_valid(state.lamp):state.lamp.visible = false
	_follow()

func supplied(id: String, sid: String) -> void:
	if id in ENGINES and sid.begins_with("BP-239"):
		pumps[_pump(id)].made.last = true
		pumps[_pump(id)].last = 1.0
	if not pumps.has(id):return
	var state: Dictionary = pumps[id]
	var group: Dictionary = state.spec.groups
	if sid in group["OR-218"] or sid in group["D-08020@volute"]:
		state.made.spin = true
		state.spin = 1.0
	if sid in group["H-06016@elbow"]:
		state.made.lock = true
		state.lock = 1.0
	if sid in group["BP-127"] or sid in group["H-08025@clamp"]:_invert(id)

func manual_commands() -> Array:return LABELS.keys()
func command_label(action: String, _task: String = "") -> String:return LABELS.get(action,"")
func manual_effect(_objective: Dictionary) -> Dictionary:return {"unproven":true}

func manual_state() -> Dictionary:
	var done: Array = []
	for id in pumps:
		for step in pumps[id].made:done.append(id+"/"+step)
	return {"done":",".join(done)}

func manual_proves(condition: Dictionary) -> bool:
	var id := _pump(str(condition.get("owner","")))
	return pumps.has(id) and pumps[id].made.has(str(condition.get("turned","")))

func _entries(id: String, work: String) -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	if work=="invert":
		result.append(control_entry(game.assembly_node(id),"invert:"+id,"",0.0,{"point":game.stations[pumps[id].stand].global_position}))
	else:
		for entry in controls():
			if entry.action==work+":"+id:result.append(entry)
	return result

func manual_control_entries(objective: Dictionary) -> Array[Dictionary]:
	var id := _pump(str(game.manual_progress.tracked().get("owner","")))
	if pumps.has(id) and not (objective.command == "last" and game.model.hands_occupied()):return _entries(id,objective.command)
	return []

## The way round, in the window, until a hand is on the turbine.
func _show_way() -> void:
	if guided.is_empty() or goal != "last" or not _can_operate(guided,"last") or not pumps[guided].drag.is_empty() or game.model.hands_occupied():arrows.clear();return
	arrows.along([-22.0,0.0,22.0].map(func(turn):return _rim(guided,turn)),game.camera.global_position,.5)

func _follow() -> void:
	_show_way()
	if guided.is_empty() or not ghost.visible:return
	var pose: Transform3D = game.runtime.node(guided).global_transform
	if goal=="invert":
		var stand: Node3D = game.stations[pumps[guided].stand]
		pose = Transform3D(stand.get_parent_node_3d().global_basis*_over(_pose_of(guided))*game.PREP_BASIS,stand.global_position)*game.station_hold(guided)
	ghost.global_transform = pose

func refresh_ghost() -> void:
	guided = ""
	var guide = game.get("manual_control_guidance")
	if not guide is Object or guide.get("machine")!=self:ghost.clear();return
	var id := _pump(str(game.manual_progress.tracked().get("owner","")))
	var work: String = guide.objective.command
	if not _can_operate(id,work):ghost.clear();return
	guided = id
	goal = work
	var state: Dictionary = pumps[id]
	if work=="invert":
		ghost.show_target(id,game.runtime.node(id).global_transform)
		RigTarget.show_ready(ghost.material,state.made.has("invert"))
	else:
		var parts := []
		var group: Dictionary = state.spec.groups
		for sid in {"lock":group["BP-126"],"last":group["BP-101"]}.get(work,group["BP-117"]+group["BP-120"]):
			var piece := _mesh(id,sid)
			if piece!=null:parts.append({"node":piece,"pose":game.runtime.local_slot_pose(id,sid,false)})
		ghost.show_parts(parts,id+"/"+work)
		RigTarget.show_ready(ghost.material,state[work]==1.0)
	_follow()

func capture() -> Dictionary:
	var saved := {}
	for id in pumps:
		var state: Dictionary = pumps[id]
		saved[id] = {"spin":state.spin,"lock":state.lock,"last":state.last,"made":state.made.duplicate()}
	return saved

func validate(data: Variant, candidate: AssemblyModel = null, _world: Dictionary = {}) -> Array[String]:
	var bad: Array[String] = ["Invalid pump position."]
	if not data is Dictionary or data.size()!=pumps.size():return bad
	var model: AssemblyModel = game.model if candidate==null else candidate
	for id in pumps:
		var group: Dictionary = pumps[id].spec.groups
		var slots: Dictionary = model.assemblies[id].slots
		var state: Variant = data.get(id)
		if not state is Dictionary or not state.get("made") is Dictionary:return bad
		var inside: bool = not str(model.assemblies[id].parent).is_empty()
		# Unfinished it stays on its stand; whole, it goes in the engine.
		var supported: bool = inside or model.assemblies[id].location=="station:"+pumps[id].stand or model.milestone(id,"ready")
		if not supported and (not state.made.is_empty() or not model.assemblies[id].history.is_empty()):return bad
		for step in state.made:
			if not LABELS.has(step) or state.made[step]!=true:return bad
		for key in ["spin","lock","last"]:
			if not state.get(key) is float or not is_finite(state[key]) or state[key]<0.0 or state[key]>1.0:return bad
			if state.made.has(key) and state[key]!=1.0:return bad
		if state.last>0.0 and not (inside and model.milestone(model.assemblies[id].parent,"armoured")):return bad
		if inside and not state.made.has("last") and model.assemblies[model.assemblies[id].parent].slots.keys().any(func(sid):return sid.begins_with("BP-239") and not str(model.assemblies[model.assemblies[id].parent].slots[sid]).is_empty()):return bad
		if state.spin>0.0 and (slots[group["BP-122"][0]].is_empty() or slots[group["BP-113"][0]].is_empty()):return bad
		if state.lock>0.0 and slots[group["BP-126"][0]].is_empty():return bad
		if not state.made.has("spin") and (not slots[group["OR-218"][0]].is_empty() or group["D-08020@volute"].any(func(sid):return not slots[sid].is_empty())):return bad
		if not state.made.has("lock") and not slots[group["H-06016@elbow"][0]].is_empty():return bad
		if not state.made.has("invert") and not slots[group["BP-127"][0]].is_empty():return bad
		if state.made.has("invert") and slots[group["H-06016@elbow"][0]].is_empty():return bad
	return []

func apply(data: Dictionary) -> void:
	sweep.clear()
	ring_time.clear()
	for id in pumps:
		var state: Dictionary = pumps[id]
		state.drag = ""
		state.rise = 0.0
		state.spring = 0.0
		state.sensor = 0.0
		for key in ["spin","lock","last","made"]:state[key] = data[id][key]
		if _station(id) and state.made.has("invert") and _can_operate(id,"invert"):_invert(id)
		_show_motion(id)
