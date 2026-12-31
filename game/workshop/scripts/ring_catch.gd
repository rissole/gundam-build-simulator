extends CraneParticipant
## A spring-loaded catch in each screw ring and a level landing on its dowel. Turned near enough
## to level on its stand (work_stands.gd) the ring catches there, and holds still for the crane:
## once for its wedge ring, and once more, finished, to be fetched for its chamber.
const Target = preload("res://scripts/rig_target.gd")
const FinishedCopy = preload("res://scripts/finished_copy.gd")
const Shoes = preload("res://scripts/ring_shoes.gd")
const Stand = preload("res://scripts/ring_stand.gd")
const FIRST := "booster_ring_1"
const SECOND := "booster_ring_2"
const LABELS = {"pull":"Pull the catch knob and let go","level":"Turn the screw ring level","lift":"Turn the ring level"}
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
			"made":{},"stroke":0.0,"drag":false,"support":Stand.new()}
		rings[id].support.setup(game.stations[d.only_station])
		for key in ["BP-152","BP-153","BP-155"]:
			game.runtime.mounted_poses[id+"."+groups[key][0]] = _pose.bind(id,key)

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

# The engine work keeps both pairs parked. Once the crown is retained,
# the next workbench build may clear a completed pair by hand.
func _released(model: AssemblyModel, id: String) -> bool:
	return model.milestone(id,"ready") and model.milestone("chest_base","head_crown_retained")

func busy_reason(subject: String) -> String:
	var id := subject.trim_prefix("build:")
	if rings.has(id) and _station(id) and not game.model.assemblies[id].history.is_empty():
		if _released(game.model,id):return _crane_error(id)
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
	if action.begins_with("lift:"):return "" if _can_lift(id) else UNFINISHED
	if not _can_pull(id):return ask("next:"+id,"Fit the pull knob")
	return Refusal.HANDS_FULL if game.model.hands_occupied() else ""

## A screw ring that isn't ready for its wedge ring, with what comes next on it lit: the pull, else
## the place of its next piece, or the ring where it lies before it hangs on its stand.
func _unfinished(id: String) -> String:
	return ask("pull:"+id,PULL) if _can_pull(id) else ask("next:"+id,UNFINISHED)

func request(action: String) -> String:
	var error := action_error(action)
	if error.is_empty() and action.begins_with("swap:"):
		error = _copy().complete(SECOND)
		if error.is_empty():rings[SECOND].made.pull = true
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
		state.support.fetched = state.made.has("lift")
		state.support.hold(_station(id))
		if not state.support.visible:continue
		if state.drag and not _held(id):
			state.drag = false
			if state.stroke==1.0:state.made.pull = true
		if not state.drag and state.stroke>0.0:
			state.stroke = maxf(0.0,state.stroke-9*delta)
			_show(id)
		# Hung level and never turned, it catches as the dowel goes in.
		for step in ["level","lift"]:
			if (_can_level(id) if step=="level" else _can_lift(id)) and not state.made.has(step) and _pose_of(id).is_equal_approx(Basis.IDENTITY):state.made[step] = true
	_follow()

func _pose_of(id: String) -> Basis:return game.equipment.get_equipment("work_stands").stands[rings[id].stand].pose

## The wedge ring may come down once the catch is proved, the dowel in and the ring level.
func _can_level(id: String) -> bool:
	return _station(id) and rings[id].made.has("pull") and game.model.milestone(id,"pilot") and not _filled(id,"BP-156")

## The finished rings may be fetched: their chamber stands on the low bed the other way up.
func _can_lift(id: String) -> bool:
	return _station(id) and game.model.milestone(id,"ready") and _frames().manual_proves({"owner":_frames().pairs.find_key(id),"turned":"chamber"})

func _frames() -> Node:return game.equipment.get_equipment("chamber_frames")

## Whether the finished rings are caught level for the crane, or gone with it.
func lifting(id: String) -> bool:return rings[id].made.has("lift") or not _station(id)

## Why the crane can't take the finished rings off their stand yet.
func source_error(id: String = "") -> String:
	if not rings.has(id):return ""
	if not game.model.milestone(id,"ready"):return "Finish the chamber rings"
	return "" if lifting(id) else ask("lift:"+id,LEVEL)
func lift_error(_id: String = "") -> String:return _frames().frame_error()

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
	if rings[id].made.has("lift"):return null
	return null if _can_level(id) and rings[id].made.has("level") else Vector3.ZERO

func seat_work(station: String, pose: Basis) -> Basis:
	var id := _on(station)
	if id.is_empty():return pose
	if _resting(id):return Basis(Vector3.UP,pose.get_euler(EULER_ORDER_YXZ).y)
	var step := "level" if _can_level(id) else "lift"
	if step=="lift" and not _can_lift(id):return pose
	if not rings[id].made.has(step):
		if Basis.IDENTITY.get_rotation_quaternion().angle_to(pose.get_rotation_quaternion())>CATCH:return pose
		rings[id].made[step] = true
		if guided==id and goal==step:Target.show_ready(ghost.material,true)
	return Basis.IDENTITY

func work_goal(station: String) -> Variant:
	var id := _on(station)
	return Basis.IDENTITY if not id.is_empty() and guided==id and _levelling(id) and not rings[id].made.has(goal) else null

## The page has this ring turned level now.
func _levelling(id: String) -> bool:return goal=="level" and _can_level(id) or goal=="lift" and _can_lift(id)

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
	if work in ["level","lift"]:
		result.append(control_entry(game.assembly_node(id),work+":"+id,"",0.0,{"point":game.stations[rings[id].stand].global_position}))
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
	# A chamber's own page has its rings fetched.
	id = _frames().pairs.get(id,id) if _frames()!=null else id
	return id if rings.has(id) else ""

func _follow() -> void:
	if guided.is_empty():return
	if goal!="pull" and _levelling(guided)!=ghost.requested():
		refresh_ghost()
		return
	if not ghost.requested():return
	var pose: Transform3D = game.runtime.node(guided).global_transform
	if goal!="pull":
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
	if goal!="pull" and not _levelling(id):ghost.clear();return
	if goal!="pull":
		ghost.show_target(id,game.runtime.node(id).global_transform)
		Target.show_ready(ghost.material,rings[id].made.has(goal))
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
		if saved.made.has("lift") and not model.milestone(id,"ready"):return bad
		if a.location in ["held","loose"] and _released(model,id):
			if saved.stroke!=0.0:return bad
		elif a.location!="station:"+rings[id].stand:
			# Finished, it goes to its chamber by crane.
			if a.location in ["support:crane_rigging","parent"] and model.milestone(id,"ready") and saved.stroke==0.0:continue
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
		state.support.fetched = state.made.has("lift")
		state.support.hold(_station(id))
		if not state.support.visible:continue
		if state.made.has("lift") or state.made.has("level") and not game.model.milestone(id,"ready"):_settle(id)
		_show(id)
