extends CraneParticipant
## A spring-loaded catch in each screw ring and indexed landing on its dowel.
const Target = preload("res://scripts/rig_target.gd")
const FinishedCopy = preload("res://scripts/finished_copy.gd")
const FIRST := "booster_ring_1"
const SECOND := "booster_ring_2"
const LABELS = {"pull":"Pull the catch knob and let go","level":"Turn and tilt the stand level"}
const OUT := Vector3(.70710678,0,-.70710678)
const TRAVEL := .0135
const PULL := "Pull the catch knob and let go."
const LEVEL := "Turn and tilt the stand level."
const RELEASE := "Release the wedge ring magnets."
var rings := {}
var wedge_owner := {}
var ghost: Target
var guided := ""
var goal := ""

func setup(workshop: Node) -> void:
	game = workshop
	equipment_id = "ring_catch"
	ghost = Target.new(game.runtime)
	ghost.name = "CatchTarget"
	add_child(ghost)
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

func _stand(id: String) -> Dictionary:
	return game.equipment.get_equipment("work_stands").stands[rings[id].stand]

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
		return "Leave the chamber rings on the workbench."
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
	if action.begins_with("swap:"):return _copy().shortage(id) if _offer(id) else "Finish the first wedge ring."
	return "" if rings.has(id) and _can_pull(id) else "Fit the pull knob first."

func request(action: String) -> String:
	var error := action_error(action)
	if error.is_empty() and action.begins_with("swap:"):
		_copy().complete(SECOND)
		rings[SECOND].made.pull = true
		_index(SECOND)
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
		if state.made.has("pull") and not state.made.has("level"):_index(id)
	_follow()

func _level(id: String) -> bool:
	var pod := _stand(id)
	return pod.turn==0.0 and pod.tilt==0.0

func _dial(id: String) -> String:
	if game.get("desktop_input")==null:return ""
	var action: String = game.desktop_input.dragged().get("action","")
	return action.get_slice(":",0) if action.get_slice(":",1)==rings[id].stand else ""

func _index(id: String) -> void:
	if _filled(id,"BP-156") or not rings[id].made.has("pull"):return
	if _level(id) and _dial(id).is_empty():rings[id].made.level = true
	else:rings[id].made.erase("level")

func index_stand(station: String, pod: Dictionary) -> void:
	for id in rings:
		if rings[id].stand!=station or not _station(id) or not rings[id].made.has("pull") or _filled(id,"BP-156"):continue
		if absf(pod.turn)<.05:pod.turn = 0.0
		if absf(pod.tilt)<.05:pod.tilt = 0.0
		_index(id)
		if guided==id and goal=="level":Target.show_ready(ghost.material,_level(id))

func _crane_error(id: String) -> String:
	var crane := _crane()
	if crane==null or crane.task!=rings[id].task:return ""
	if crane.attached_count()>0:
		return RELEASE if _filled(id,"BP-156") else "Seat the wedge ring with the crane."
	if crane.station=="receiver" and not crane.raised:return "Lift the crane clear of the wedge ring."
	return ""

func stand_error(station: String) -> String:
	for id in rings:
		if rings[id].stand!=station or not _station(id):continue
		var error := _crane_error(id)
		if not error.is_empty():return error
		if _filled(id,"BP-156") and not game.model.milestone(id,"ready"):return "Bolt the wedge ring to the screw ring."
	return ""

func placement_error(id: String, sid: String) -> String:
	if not rings.has(id):return ""
	if sid in rings[id].groups["H-12035@track"]:return _crane_error(id)
	return ""

func start_error(uid: String) -> String:
	var id: String = wedge_owner[uid]
	if _filled(id,"BP-156"):return ""
	if not _station(id) or not game.model.milestone(id,"pilot"):return "Fit the catch and dowel to the screw ring."
	if not rings[id].made.has("pull"):return PULL
	if not rings[id].made.has("level"):return LEVEL
	return ""

func receiving_error(uid: String = "", _destination: String = "") -> String:
	return start_error(uid)

func seat_holds(_uid: String = "") -> bool:return true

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
		var stands: Node = game.equipment.get_equipment("work_stands")
		var station: String = rings[id].stand
		if _stand(id).turn!=0.0 or _dial(id)=="turn":result.append(stands.turn_control(station))
		if _stand(id).tilt!=0.0 or _dial(id)=="tilt":result.append(stands.tilt_control(station))
	else:
		for entry in controls():
			if entry.action=="pull:"+id:result.append(entry)
	return result

func refusal_controls(reason: String) -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	if reason not in [PULL,LEVEL]:return result
	for id in rings:
		if start_error(rings[id].wedge)==reason:result.append_array(_entries(id,"pull" if reason==PULL else "level"))
	return result

func manual_control_entries(objective: Dictionary) -> Array[Dictionary]:
	var id := str(game.manual_progress.tracked().get("owner",""))
	if rings.has(id):return _entries(id,objective.command)
	return []

func _follow() -> void:
	if guided.is_empty() or not ghost.visible:return
	var pose: Transform3D = game.runtime.node(guided).global_transform
	if goal=="level":pose.basis = Basis.IDENTITY
	ghost.global_transform = pose

func refresh_ghost() -> void:
	guided = ""
	var guide = game.get("manual_control_guidance")
	if not guide is Object or guide.get("machine")!=self:ghost.clear();return
	var id := str(game.manual_progress.tracked().get("owner",""))
	if not rings.has(id) or not _station(id):ghost.clear();return
	guided = id
	goal = guide.objective.command
	if goal=="level":
		ghost.show_target(id,game.runtime.node(id).global_transform)
		Target.show_ready(ghost.material,_level(id))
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

func capture() -> Dictionary:
	var saved := {}
	for id in rings:
		var row := {"made":rings[id].made.duplicate(),"stroke":rings[id].stroke}
		if _station(id):
			row.turn = _stand(id).turn
			row.tilt = _stand(id).tilt
		saved[id] = row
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
		for key in ["tilt","turn"]:
			if not saved.get(key) is float or not is_finite(saved[key]) or absf(saved[key])>PI+.0001:return bad
		for key in saved.made:
			if not LABELS.has(key) or saved.made[key]!=true:return bad
		if (saved.stroke>0.0 or saved.made.has("pull")) and a.slots[rings[id].groups["BP-155"][0]].is_empty():return bad
		if saved.made.has("level") and not saved.made.has("pull"):return bad
		var seated: bool = not a.slots[rings[id].wedge].is_empty()
		if seated and not saved.made.has("level"):return bad
		if (not seated and saved.made.has("level") or seated and not model.milestone(id,"ready")) and (saved.turn!=0.0 or saved.tilt!=0.0):return bad
	return []

func apply(data: Dictionary) -> void:
	for id in rings:
		var state: Dictionary = rings[id]
		state.stroke = data[id].stroke
		state.drag = false
		state.made = data[id].made.duplicate()
		state.support.visible = _station(id)
		if not state.support.visible:continue
		var pod := _stand(id)
		pod.turn = data[id].turn
		pod.tilt = data[id].tilt
		game.equipment.get_equipment("work_stands")._pose(state.stand)
		_show(id)
