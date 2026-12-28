extends CraneParticipant
## A spring-loaded catch in each screw ring and a level landing on its dowel. Turned near enough
## to level on its stand (work_stands.gd) the ring catches there, and holds still for the crane.
const Target = preload("res://scripts/rig_target.gd")
const FinishedCopy = preload("res://scripts/finished_copy.gd")
const Shoes = preload("res://scripts/ring_shoes.gd")
const FIRST := "booster_ring_1"
const SECOND := "booster_ring_2"
const LABELS = {"pull":"Pull the catch knob and let go","level":"Turn the screw ring level"}
const OUT := Vector3(.70710678,0,-.70710678)
const TRAVEL := .0135
const PULL := "Pull the catch knob"
const LEVEL := "Turn the ring level"
const UNFINISHED := "Finish the screw ring"
## How near level (radians) the ring catches.
const CATCH := .3
var rings := {}
var wedge_owner := {}
var ghost: Target
var guided := ""
var goal := ""
var shoes: RefCounted

func setup(workshop: Node) -> void:
	game = workshop
	equipment_id = "ring_catch"
	ghost = Target.new(game.runtime)
	ghost.name = "CatchTarget"
	add_child(ghost)
	shoes = Shoes.new(game)
	_watch_crane.call_deferred()
	for id in game.model.assemblies:
		var d: Dictionary = game.runtime.definition(id)
		if not d.has("ring_catch"):continue
		var groups: Dictionary = d.ring_catch.groups
		var wedge: String = groups["BP-156"][0]
		wedge_owner[wedge] = id
		rings[id] = {"groups":groups,"stand":d.only_station,"task":d.ring_catch.task,"wedge":wedge,
			"made":{},"stroke":0.0,"drag":false,"support":_shoes(d.only_station)}
		for key in ["BP-152","BP-153","BP-155"]:
			game.runtime.mounted_poses[id+"."+groups[key][0]] = _pose.bind(id,key)

## The work stand carries three radial arms with seated shoes. Their holes
## leave the inner lip clear for the fingers of the overhead lifting frame.
func _shoes(stand: String) -> Node3D:
	var frame := Node3D.new()
	game.stations[stand].add_child(frame)
	frame.rotation.x = PI/2
	frame.visible = false
	var steel: Material = game.material(Color("445061"))
	var brass: Material = game.material(Color("ddb64c"))
	var centre := Vector3(-.018,-.185,0)
	game.box(frame,centre*.5,Vector3(.045,.185,.045),steel)
	game.box(frame,centre,Vector3(.09,.046,.09),steel)
	for angle in [45,165,285]:
		var axis := Basis(Vector3.UP,deg_to_rad(angle))
		var arm: MeshInstance3D = game.box(frame,centre+axis.x*.244,Vector3(.468,.028,.032),steel)
		arm.basis = axis
		var shoe: MeshInstance3D = game.box(frame,centre+axis.x*.477+Vector3.UP*.019,Vector3(.012,.038,.012),brass)
		shoe.basis = axis
	return frame

func _station(id: String) -> bool:
	return game.model.assemblies[id].location=="station:"+rings[id].stand

func _filled(id: String, key: String) -> bool:
	return rings[id].groups[key].all(func(sid):return not game.model.assemblies[id].slots[sid].is_empty())

func _mesh(id: String, key: String) -> MeshInstance3D:
	var sid: String = rings[id].groups[key][0]
	for child in game.runtime.node(id).get_children():
		if child is MeshInstance3D and child.get_meta("slot_id","")==sid:return child
	return null

func _pose(id: String, key: String, value: float = -1.0) -> Transform3D:
	var seat: Transform3D = game.runtime.local_slot_pose(id,rings[id].groups[key][0],false)
	var travel: float = TRAVEL*(rings[id].stroke if value<0.0 else value)
	if key!="BP-153":return seat.translated(OUT*travel)
	# Compress the spring along the stem, holding its cap end at r=.501.
	var end := Vector3(-.018,-.107,0)+OUT*.501
	var basis := Basis(OUT,Vector3.UP,OUT.cross(Vector3.UP))
	var squeeze := basis*Basis.from_scale(Vector3(1.0-travel/.023,1,1))*basis.transposed()
	return Transform3D(squeeze*seat.basis,end+squeeze*(seat.origin-end))

func _show(id: String) -> void:
	for key in ["BP-152","BP-153","BP-155"]:
		var mesh := _mesh(id,key)
		if mesh!=null:mesh.transform = _pose(id,key)

func busy_reason(subject: String) -> String:
	var id := subject.trim_prefix("build:")
	if rings.has(id) and _station(id) and not game.model.assemblies[id].history.is_empty():
		return "Finish the chamber"
	return ""

func _can_pull(id: String) -> bool:
	return _station(id) and _filled(id,"BP-155") and not rings[id].made.has("pull")

func _offer(id: String) -> bool:
	return id==SECOND and _station(id) and game.model.bare_piece(id) and game.model.milestone(FIRST,"ready")

func _copy() -> RefCounted:
	return FinishedCopy.new(game,game.runtime.definition(SECOND).manual[0].slots)

func controls() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	for id in rings:
		if not _station(id):continue
		var swap := _offer(id)
		if not swap and not _can_pull(id):continue
		var part := _mesh(id,"BP-151" if swap else "BP-155")
		if part==null:continue
		var extra := {"allowed":[game.assembly_node(id)],"on_build":id,"on_work":true}
		if swap:
			extra.verb = "Swap"
			extra.point = game.runtime.node(id).global_transform*Vector3(-.018,.02,.48)
		else:
			extra.input = "drag"
			extra.point = part.global_transform*part.mesh.get_aabb().get_center()
		result.append(control_entry(part,("swap:" if swap else "pull:")+id,"Tested catch" if swap else "Pull knob",.04,extra))
	return result

func action_error(action: String) -> String:
	var id := action.get_slice(":",1)
	if not rings.has(id):return super(action)
	if action.begins_with("next:"):return ""
	if action.begins_with("swap:"):return _copy().shortage(id) if _offer(id) else ask("next:"+FIRST,"Finish the first ring")
	if action.begins_with("level:"):return "" if _can_level(id) else _unfinished(id)
	return "" if _can_pull(id) else ask("next:"+id,"Fit the pull knob")

## A screw ring that isn't ready for its wedge ring, with what comes next on it lit: the pull, else
## the place of its next piece, or the ring where it lies before it hangs on its stand.
func _unfinished(id: String) -> String:
	return ask("pull:"+id,PULL) if _can_pull(id) else ask("next:"+id,UNFINISHED)

func request(action: String) -> String:
	var error := action_error(action)
	if error.is_empty() and action.begins_with("swap:"):
		_copy().complete(SECOND)
		rings[SECOND].made.pull = true
	return error

func drag(action: String, motion: Vector2, reset := false) -> void:
	var id := action.get_slice(":",1)
	if reset or not action.begins_with("pull:") or not action_error(action).is_empty():return
	var axis: Vector3 = game.runtime.node(id).global_basis*OUT
	var view: Basis = game.camera.global_basis
	var toward := Vector2(axis.dot(view.x),-axis.dot(view.y))
	var pixels := motion.dot(toward.normalized()) if toward.length()>.25 else motion.y
	pull(id,rings[id].stroke+pixels/48.0)

func pull(id: String, value: float) -> void:
	if not _can_pull(id):return
	rings[id].stroke = clampf(value,0.0,1.0)
	rings[id].drag = true
	_show(id)
	if guided==id:Target.show_ready(ghost.material,rings[id].stroke==1.0)

func _held(id: String) -> bool:
	var grip: Dictionary = game.desktop_input.dragged() if game.get("desktop_input")!=null else {}
	return grip.get("controller")==self and grip.get("action")=="pull:"+id

func physics(delta: float) -> void:
	for id in rings:
		var state: Dictionary = rings[id]
		state.support.visible = _station(id)
		if not state.support.visible:continue
		if state.drag and not _held(id):
			state.drag = false
			if state.stroke==1.0:state.made.pull = true
		if not state.drag and state.stroke>0.0:
			state.stroke = maxf(0.0,state.stroke-9*delta)
			_show(id)
		# Hung level and never turned, it catches as the dowel goes in.
		if _can_level(id) and not state.made.has("level") and _pose_of(id).is_equal_approx(Basis.IDENTITY):state.made.level = true
	_follow()

func _pose_of(id: String) -> Basis:return game.equipment.get_equipment("work_stands").stands[rings[id].stand].pose

## The wedge ring may come down once the catch is proved, the dowel in and the ring level.
func _can_level(id: String) -> bool:
	return _station(id) and rings[id].made.has("pull") and game.model.milestone(id,"pilot") and not _filled(id,"BP-156")

## The wedge ring rests on the dowel, its screws still to come.
func _resting(id: String) -> bool:
	return _station(id) and _filled(id,"BP-156") and not game.model.milestone(id,"ready")

func _on(station: String) -> String:
	for id in rings:
		if rings[id].stand==station and _station(id):return id
	return ""

## What the crane has to do before the wedge ring is left to the player, or "".
func _crane_error(id: String) -> String:
	var crane := _crane()
	if crane==null or crane.task!=rings[id].task:return ""
	if crane.attached_count()>0:return Refusal.crane(Refusal.MAGNETS_OFF)
	return Refusal.crane(Refusal.RAISE_CRANE) if crane.station=="receiver" and not crane.raised else ""

## Caught level it holds still for the crane. With the wedge ring only resting on the dowel it
## spins, never tips.
func work_freedom(station: String) -> Variant:
	var id := _on(station)
	if id.is_empty():return Vector3.ZERO
	if _resting(id):return Vector3.UP if _crane_error(id).is_empty() else null
	return null if _can_level(id) and rings[id].made.has("level") else Vector3.ZERO

func seat_work(station: String, pose: Basis) -> Basis:
	var id := _on(station)
	if id.is_empty():return pose
	if _resting(id):return Basis(Vector3.UP,pose.get_euler(EULER_ORDER_YXZ).y)
	if not _can_level(id):return pose
	if not rings[id].made.has("level"):
		if Basis.IDENTITY.get_rotation_quaternion().angle_to(pose.get_rotation_quaternion())>CATCH:return pose
		rings[id].made.level = true
		if guided==id and goal=="level":Target.show_ready(ghost.material,true)
	return Basis.IDENTITY

func work_goal(station: String) -> Variant:
	var id := _on(station)
	return Basis.IDENTITY if not id.is_empty() and guided==id and goal=="level" and _can_level(id) and not rings[id].made.has("level") else null

func placement_error(id: String, sid: String) -> String:
	return _crane_error(id) if rings.has(id) and sid in rings[id].groups["H-12035@track"] and _filled(id,"BP-156") else ""

func start_error(uid: String) -> String:
	var id: String = wedge_owner[uid]
	if _filled(id,"BP-156"):return ""
	if not _can_level(id):return _unfinished(id)
	if not rings[id].made.has("level"):return ask("level:"+id,LEVEL)
	return ""

func receiving_error(uid: String = "", _destination: String = "") -> String:
	return start_error(uid)

func seat_holds(_uid: String = "") -> bool:return true

# The crane's rig adapter for the wedge rings (guided_receiver.gd, ring_shoes.gd).
func _watch_crane() -> void:
	_crane().changed.connect(func():if _crane()._adapter()!=self:shoes.put_away())
func end_transform(frame: Transform3D, index: int) -> Transform3D:return shoes.end_transform(frame,index)
func rig_solids(frame: Transform3D, _amount: float = 0.0) -> Array[Dictionary]:return shoes.solids(frame)
func refresh_rig() -> void:shoes.pose()

func manual_commands() -> Array:return LABELS.keys()
func command_label(action: String, _task: String = "") -> String:return LABELS.get(action,"")
func manual_effect(_objective: Dictionary) -> Dictionary:return {"unproven":true}

func manual_state() -> Dictionary:
	var done: Array = []
	for id in rings:
		for step in rings[id].made:done.append(id+"/"+step)
	return {"done":",".join(done)}

func manual_proves(condition: Dictionary) -> bool:
	var id := str(condition.get("owner",""))
	return rings.has(id) and rings[id].made.has(str(condition.get("turned","")))

func _entries(id: String, work: String) -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	if work=="level":
		result.append(control_entry(game.assembly_node(id),"level:"+id,"",0.0,{"point":game.stations[rings[id].stand].global_position}))
	elif work=="next":
		result.append(control_entry(game.assembly_node(id),"next:"+id,"",0.0,{"point":_next_place(id)}))
	else:
		for entry in controls():
			if entry.action==work+":"+id:result.append(entry)
	return result

func _next_place(id: String) -> Vector3:
	if _station(id):
		for sid in game.runtime.definition(id).manual[0].slots:
			if game.model.assemblies[id].slots[sid].is_empty():return game.slot_pose(id,sid).origin
	return game.assembly_node(id).global_position

func way_controls(way: Array) -> Array[Dictionary]:
	return _entries(str(way[0]).get_slice(":",1),str(way[0]).get_slice(":",0))

func manual_control_entries(objective: Dictionary) -> Array[Dictionary]:
	var id := _tracked()
	return _entries(id,objective.command) if not id.is_empty() and action_error(objective.command+":"+id).is_empty() else ([] as Array[Dictionary])

## The wedge ring's page can be opened with the catch still to pull: that is lit instead.
func _manual_refusal(objective: Dictionary) -> String:
	var id := _tracked()
	return action_error(objective.command+":"+id) if not id.is_empty() else ""

func _tracked() -> String:
	var id := str(game.manual_progress.tracked().get("owner",""))
	return id if rings.has(id) else ""

func _follow() -> void:
	if guided.is_empty():return
	if goal=="level" and _can_level(guided)!=ghost.visible:refresh_ghost()
	if guided.is_empty() or not ghost.visible:return
	var pose: Transform3D = game.runtime.node(guided).global_transform
	if goal=="level":
		var stand: Node3D = game.stations[rings[guided].stand]
		pose = Transform3D(stand.get_parent_node_3d().global_basis*game.PREP_BASIS,stand.global_position)*game.station_hold(guided)
	ghost.global_transform = pose

func refresh_ghost() -> void:
	guided = ""
	var guide = game.get("manual_control_guidance")
	if not guide is Object or guide.get("machine")!=self:ghost.clear();return
	var id := _tracked()
	if id.is_empty() or not _station(id):ghost.clear();return
	guided = id
	goal = guide.objective.command
	if goal=="level" and not _can_level(id):ghost.clear();return
	if goal=="level":
		ghost.show_target(id,game.runtime.node(id).global_transform)
		Target.show_ready(ghost.material,rings[id].made.has("level"))
	else:
		var parts := []
		for key in ["BP-152","BP-155"]:
			var piece := _mesh(id,key)
			if piece!=null:parts.append({"node":piece,"pose":_pose(id,key,1.0)})
		ghost.show_parts(parts,id+"/pull")
		Target.show_ready(ghost.material,rings[id].stroke==1.0)
	_follow()

func supplied(id: String, sid: String) -> void:
	if rings.has(id) and sid==rings[id].wedge:
		rings[id].made = {"pull":true,"level":true}
		if _station(id):_settle(id)

## The ring as it may sit now, from however its stand was turned.
func _settle(id: String) -> void:game.equipment.get_equipment("work_stands").set_pose(rings[id].stand,_pose_of(id))

func capture() -> Dictionary:
	var saved := {}
	for id in rings:saved[id] = {"made":rings[id].made.duplicate(),"stroke":rings[id].stroke}
	return saved

func validate(data: Variant, candidate: AssemblyModel = null, _world: Dictionary = {}) -> Array[String]:
	var bad: Array[String] = ["Invalid chamber ring position."]
	if not data is Dictionary or data.size()!=rings.size():return bad
	var model: AssemblyModel = game.model if candidate==null else candidate
	for id in rings:
		var saved: Variant = data.get(id)
		if not saved is Dictionary or not saved.get("made") is Dictionary:return bad
		if not saved.get("stroke") is float or not is_finite(saved.stroke) or saved.stroke<0.0 or saved.stroke>1.0:return bad
		var a: Dictionary = model.assemblies[id]
		if a.location!="station:"+rings[id].stand:
			if not saved.made.is_empty() or saved.stroke!=0.0 or not a.history.is_empty():return bad
			continue
		for key in saved.made:
			if not LABELS.has(key) or saved.made[key]!=true:return bad
		if (saved.stroke>0.0 or saved.made.has("pull")) and a.slots[rings[id].groups["BP-155"][0]].is_empty():return bad
		if saved.made.has("level") and not (saved.made.has("pull") and model.milestone(id,"pilot")):return bad
		if not a.slots[rings[id].wedge].is_empty() and not saved.made.has("level"):return bad
	return []

func apply(data: Dictionary) -> void:
	for id in rings:
		var state: Dictionary = rings[id]
		state.stroke = data[id].stroke
		state.drag = false
		state.made = data[id].made.duplicate()
		state.support.visible = _station(id)
		if not state.support.visible:continue
		if state.made.has("level"):_settle(id)
		_show(id)
