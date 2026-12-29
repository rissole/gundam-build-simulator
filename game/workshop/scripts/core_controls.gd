extends WorkshopEquipment
## Each hand operation belongs to one build and the part under the hand.
const Core = preload("res://scripts/core_parts.gd")
const Kit = preload("res://scripts/rig_controls.gd")
const DOOR = "core_door"
const SHELL = "power_core"
const LABELS = {"spin":"Tighten","turn":"Turn","slide":"Slide","tap":"Tap","press":"Press","trace":"Seat the seal",
	"pinch":"Pinch","squeeze":"Squeeze","bend":"Bend the tab","hang":"Push the door","throw":"Haul the lever","raise":"Lift the lever"}
var lever = Kit.WORK.haul.new()
var door = Kit.WORK.shove.new()
var made := {}
var partial := {}
var articulated := {}
var active := ""
var hanging := .12
var pending := false

func setup(workshop: Node) -> void:
	game = workshop
	equipment_id = "core_controls"
	if not game.model.assemblies.has(DOOR):return
	game.runtime.mounted_poses["power_core.door"] = _door_pose
	for id in game.model.assemblies:
		if id != DOOR and not id.begins_with("core_latch_"):continue
		for sid in game.runtime.definition(id).slots:
			if id == DOOR and sid not in ["shaft","lever"] and sid not in Core.data().motions.lever.sources:continue
			if id != DOOR and sid not in ["PC-522__001","PC-523__001","PC-D12X25__015","tail"]:continue
			game.runtime.mounted_poses[id+"."+sid] = _lever_pose.bind(id,sid)
			articulated.get_or_add(id,[]).append(sid)
	game.model.changed.connect(_queue)
	_queue()

func _queue() -> void:
	if pending or not is_inside_tree():return
	pending = true
	_draw.call_deferred()

func _door_pose() -> Transform3D:
	var pivot := Vector3(-.42,0,1.12)
	var rotation := Basis(Vector3.DOWN,deg_to_rad(door.angle))
	var swing := Transform3D(rotation,pivot-rotation*pivot+Vector3.BACK*hanging)
	return game.runtime.source_to_local(SHELL)*swing*Core.seat("PC-501__001")

func _lever_pose(id: String, sid: String) -> Transform3D:
	var seat: Transform3D = game.runtime.local_slot_pose(id,sid,false)
	var up: float = 112.5-lever.angle
	if id == DOOR:
		var frame: Transform3D = game.runtime.source_to_local(id)
		return frame*Transform3D(Basis(Vector3.BACK,deg_to_rad(up)),Vector3.ZERO)*frame.affine_inverse()*seat
	var travel := .05*clampf((up-12.5)/100,0,1)
	if sid == "PC-523__001":
		seat.basis = Basis.from_scale(Vector3(1+travel/.056,1,1))*seat.basis
		return seat.translated(Vector3.LEFT*travel*.5)
	return seat.translated(Vector3.LEFT*travel)

func _part(id: String, sid: String) -> Node3D:
	var uid: String = game.model.assemblies[id].slots.get(sid,"")
	if uid.is_empty():return null
	if game.model.assemblies.has(uid):return game.runtime.node(uid)
	for child in game.runtime.node(id).get_children():
		if child is MeshInstance3D and child.get_meta("slot_id","")==sid and not child.is_queued_for_deletion():return child
	return null

func _draw() -> void:
	pending = false
	if not is_instance_valid(game) or not game.is_inside_tree() or not game.runtime.node(DOOR):return
	if game.model.assemblies[DOOR].parent == SHELL:game.runtime.node(DOOR).transform = _door_pose()
	for id in articulated:
		for sid in articulated[id]:
			var piece := _part(id,sid)
			if piece != null:piece.transform = _lever_pose(id,sid)
	for key in partial:_show_hand(key,partial[key])

func _show_hand(key: String, fraction: float) -> void:
	var id := key.get_slice(":",0)
	var sid := key.get_slice(".",1)
	var piece := _part(id,sid)
	if piece == null:return
	var seat: Transform3D = game.runtime.local_slot_pose(id,sid)
	var left := 1.0-fraction
	match key.get_slice(":",1).get_slice(".",0):
		"spin","turn","trace":piece.transform = seat.rotated_local(Vector3.UP,-TAU*left)
		"pinch":
			for pin in ["PC-508__001","PC-508__002","PC-510__001","PC-510__002"]:
				var node := _part(id,pin)
				if node:node.transform = game.runtime.local_slot_pose(id,pin).translated(Vector3.BACK*(1 if pin.ends_with("1") else -1)*.008*sin(PI*fraction))
		"hang":
			hanging = .12*left
			# The last few millimetres of the ramps pinch both studs of
			# each barrel until the four pins spring into their bushes.
			for hinge in ["core_hinge_1","core_hinge_2"]:
				_show_hand(hinge+":pinch.PC-510__001",clampf((fraction-.82)/.18,0,1))
		_:piece.transform = seat.translated(Vector3.UP*.022*left)

func manual_commands() -> Array:return LABELS.keys()
func command_label(action: String, _task: String = "") -> String:return LABELS.get(action,"")
func manual_effect(_objective: Dictionary) -> Dictionary:return {"unproven":true}
func manual_state() -> Dictionary:return {"done":",".join(made.keys())}
func manual_proves(condition: Dictionary) -> bool:
	if condition.turned=="stand":
		var build: Dictionary = game.model.assemblies[condition.owner]
		return str(build.location).begins_with("station:") or not build.history.is_empty()
	return made.has(str(condition.owner)+":"+str(condition.turned))

func _current() -> String:
	if not is_instance_valid(game.manual_progress):return ""
	var row: Dictionary = game.manual_progress.tracked()
	if row.is_empty():return ""
	var i: int = game.manual_progress.evaluation(row.owner,row.page).get("current",-1)
	var objectives: Array = row.definition.get("objectives",[])
	if i<0 or i>=objectives.size() or objectives[i].get("machine","")!=equipment_id:return ""
	return row.owner+":"+objectives[i].completed_by.turned

func _grip(key: String) -> Node3D:
	var id := key.get_slice(":",0)
	var sid := key.get_slice(".",1)
	if sid=="tail":return _part(game.model.assemblies[id].slots.tail,"PC-525__001")
	if sid == "lever":return _part("core_lever","PC-553__003")
	if sid == "door":return _part("core_grab_block","PC-505__001")
	var part := _part(id,sid)
	if part and not part is MeshInstance3D:
		for child in part.get_children():
			if child is MeshInstance3D and child.visible:return child
	return part

func controls() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	var key := _current()
	if key.is_empty() or made.has(key):return result
	var id := key.get_slice(":",0)
	var hand := key.get_slice(":",1).get_slice(".",0)
	var piece := _grip(key) as MeshInstance3D
	if not piece or not piece.mesh:return result
	var point := piece.global_transform*piece.mesh.get_aabb().get_center()
	var label := "Door lever" if hand in ["throw","raise"] else "Heavy door" if hand=="hang" else game.model.slot_definition(id,key.get_slice(".",1)).get("label","Part") as String
	var extra := {"point":point,"input":"spin","manual_command":hand,"on_build":id,"on_work":true,"verb":LABELS[hand],"allow_body_hit":not id.begins_with("core_latch_"),
		"allowed":game.runtime.descendants(id).map(func(owner):return game.runtime.node(owner))}
	piece.set_meta("hold_handler",_hold.bind(key))
	result.append(control_entry(piece,key,label,.075,extra))
	return result

func action_error(action: String) -> String:return "" if action==_current() else "Check the manual"

func _hold(held: bool, _delta: float, key: String) -> void:
	active = key if held and not made.has(key) else ""

func drag(key: String, motion: Vector2, reset := false) -> void:
	if reset or key!=active or made.has(key):return
	var hand := key.get_slice(":",1).get_slice(".",0)
	if hand in ["throw","raise"]:
		var radians := deg_to_rad(float(lever.angle))
		lever.pull(motion.dot(Vector2(cos(radians),sin(radians))))
		game.player_controller.look(motion/3)
		return
	var by := motion.x if hand in ["spin","turn","trace","pinch","squeeze"] else motion.y
	if hand=="hang":by = -motion.y
	var fraction := clampf(partial.get(key,0.0)+by/(180 if hand in ["spin","trace"] else 85),0,1)
	partial[key] = fraction
	_show_hand(key,fraction)
	if hand=="hang":_draw()
	if fraction>=1:finish(key)

func physics(delta: float) -> void:
	if game.paused:return
	var before: float = lever.angle
	lever.tick(delta,not active.is_empty())
	if before!=lever.angle:
		_draw()
		if lever.home and not made.has("core_door:throw.lever"):finish("core_door:throw.lever")
		elif not lever.home and made.has("core_door:throw.lever"):finish("core_door:raise.lever")

func finish(key: String) -> void:
	partial.erase(key)
	made[key] = true
	if key=="power_core:hang.door":hanging = 0
	if active==key:active = ""
	if game.get("manual_progress")!=null:game.manual_progress.mark_dirty()
	_queue()

func capture() -> Dictionary:
	return {"made":made.duplicate(),"partial":partial.duplicate(),"down":lever.home,"angle":door.angle}

func validate(data: Variant, _candidate: AssemblyModel = null, _world: Dictionary = {}) -> Array[String]:
	var errors: Array[String] = []
	if not data is Dictionary or not data.get("made") is Dictionary or not data.get("partial") is Dictionary or not data.get("down") is bool or not data.get("angle") is float and not data.get("angle") is int or data.angle<0 or data.angle>100:
		errors.append("Invalid door position")
		return errors
	for key in data.made.keys()+data.partial.keys():
		var owner := str(key).get_slice(":",0)
		if not game.model.assemblies.has(owner) or not game.model.assemblies[owner].slots.has(str(key).get_slice(".",1)) or not LABELS.has(str(key).get_slice(":",1).get_slice(".",0)):
			errors.append("Invalid hand movement")
	for value in data.partial.values():
		if typeof(value) not in [TYPE_INT,TYPE_FLOAT] or value<0 or value>1:errors.append("Invalid hand position")
	return errors

func apply(data: Dictionary) -> void:
	made = data.made.duplicate()
	partial = data.partial.duplicate()
	lever.restore(data.down)
	door.angle = data.angle
	door.speed = 0
	hanging = 0 if made.has("power_core:hang.door") else .12
	active = ""
	_queue()
