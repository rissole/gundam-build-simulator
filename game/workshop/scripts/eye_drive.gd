extends WorkshopEquipment
## The camera in its foot's local frame. Distances in metres.
const ID = "head_eye"
const Target = preload("res://scripts/rig_target.gd")
const Core = preload("res://scripts/core_parts.gd")
const LABELS = {"lift":"Lift the lock pin","turn":"Turn the table","wind":"Spin the worm","close":"Close the iris","focus":"Spin the focus wheel","run":"Test the eye"}
const PART = {"lift":"HD-603","turn":"HD-608","wind":"HD-614","close":"HD-625","focus":"HD-643","run":"HD-658"}
const NAME = {"lift":"Lock pin","turn":"Turning table","wind":"Worm","close":"Slot ring","focus":"Focus wheel","run":"Camera"}
const AXIS = Vector3(0,.15,0)
var made := {}
var triggers := {}
var turning := {}
var lenses := {}
var plate := {}
var separated := false
var seats := {}
var amount := 0.0
var grip := ""
var winding: RefCounted
var arrows: Node3D
var head: MeshInstance3D
var spring := 0.0

func setup(workshop: Node) -> void:
	game = workshop
	equipment_id = "eye_drive"
	if not game.model.assemblies.has(ID):return
	game.model.changed.connect(_unpack)
	triggers = game.runtime.definition(ID).triggers
	var data := Core.data(Core.EYE)
	for sid in data.motions.camera_1.sources:turning[sid] = true
	for sid in data.order[9].slots:plate[sid] = true
	for page in data.order.slice(4,9):
		for sid in page.slots:lenses[sid] = true
	for sid in data.sources:
		seats.get_or_add(data.sources[sid].family,[]).append(sid)
		game.runtime.mounted_poses[ID+"."+sid] = pose.bind(sid)
	winding = preload("res://scripts/nut_wind.gd").new(game)
	arrows = Target.new(game.runtime)
	add_child(arrows)
	arrows.material.render_priority = 11
	arrows.material.set_shader_parameter("dim_alpha",.95)
	head = preload("res://scripts/chamber_build.gd").arrowhead()
	add_child(head)

func _unpack() -> void:
	if game.model.assemblies[ID].location == "loose" and game.model.bare_piece(ID):return
	if _mesh(game.runtime.definition(ID).root_slot)==null:
		game.components.draw_root(ID)
		game.refresh_assembly_collision(ID)
	if game.model.changed.is_connected(_unpack):game.model.changed.disconnect(_unpack)

func pending() -> String:
	for key in triggers:
		if not made.has(key):
			return key if not str(game.model.assemblies[ID].slots[triggers[key]]).is_empty() else ""
	return ""

func _on_stand() -> bool:
	return not triggers.is_empty() and game.model.assemblies[ID].location == "station:prep3"

func _mesh(sid: String) -> MeshInstance3D:
	for child in game.runtime.node(ID).get_children():
		if child is MeshInstance3D and child.get_meta("slot_id","") == sid:return child
	return null

func _rotate(frame: Transform3D, point: Vector3, axis: Vector3, angle: float) -> Transform3D:
	return frame.translated(-point).rotated(axis,angle).translated(point)

## Keep the rear plate beside the lens until all four rods can take it.
func _apart() -> bool:
	return game.model.assemblies[ID].slots[seats["HD-639"].back()] == ""

func pose(sid: String) -> Transform3D:
	var frame: Transform3D = game.runtime.local_slot_pose(ID,sid,false)
	var number := sid.get_slice("__",0)
	if plate.has(sid) and _apart():frame.origin.x += .22
	var cmd := pending()
	var yaw := 0.0
	var iris := 0.0
	var focus := 0.0
	match cmd:
		"turn":yaw = deg_to_rad(30)*sin(amount*TAU)
		"wind":yaw = deg_to_rad(12)*amount
		"close":iris = amount
		"focus":focus = amount
	match number:
		"HD-603":frame.origin.y += .012*(maxf(amount,spring) if cmd=="lift" else spring)
		"HD-614":frame = _rotate(frame,frame.origin,Vector3.BACK,yaw*110)
		"HD-625":frame = _rotate(frame,AXIS,Vector3.BACK,deg_to_rad(24)*iris)
		"HD-624":
			var i: int = seats[number].find(sid)
			var pin := AXIS+Vector3.RIGHT.rotated(Vector3.BACK,i*PI/4)*.044
			frame = _rotate(frame,pin,Vector3.BACK,2*asin(.0225/.088)*iris)
		"HD-641","HD-643":frame = _rotate(frame,frame.origin,Vector3.BACK,TAU*5*focus)
	if lenses.has(sid) or number in ["HD-638","HD-640"]:frame.origin.z -= .01*focus
	if turning.has(sid):frame = frame.rotated(Vector3.UP,yaw)
	return frame

func show_motion() -> void:
	for node in game.runtime.node(ID).get_children():
		var sid: String = node.get_meta("slot_id","")
		if node is MeshInstance3D and not sid.is_empty():node.transform = pose(sid)

func controls() -> Array[Dictionary]:
	if not _on_stand():return []
	var cmd := pending()
	if cmd.is_empty():return []
	var node := _mesh(seats[PART[cmd]][0])
	if node == null:return []
	var point := node.global_position
	if cmd=="close":point += game.runtime.node(ID).global_basis*Vector3(.05,0,-.003)
	var extra := {"allowed":[game.assembly_node(ID)],"on_build":ID,"on_work":true,"point":point,"manual_command":cmd}
	if cmd!="run":extra.input = "drag"
	else:extra.verb = "Test"
	return [control_entry(node,cmd+":"+ID,NAME[cmd],.055,extra)]

func action_error(action: String) -> String:
	if not _on_stand() or action != pending()+":"+ID:return "Fit the camera parts"
	if game.model.hands_occupied():return Refusal.HANDS_FULL
	return ""

func drag(action: String, motion: Vector2, reset := false) -> void:
	if reset or not action_error(action).is_empty():return
	var cmd := pending()
	if grip.is_empty():
		grip = cmd
		winding.take(cmd)
	if cmd == "lift":
		var up: Vector3 = game.runtime.node(ID).global_basis.y
		var view: Basis = game.camera.global_basis
		amount = clampf(amount+motion.dot(Vector2(up.dot(view.x),-up.dot(view.y)).normalized())/85,0,1)
	else:winding.move(motion)
	show_motion()

func physics(delta: float) -> void:
	if game.paused or not _on_stand():return
	if separated != _apart():
		separated = _apart()
		show_motion()
		game.refresh_assembly_collision(ID)
	if spring > 0:
		spring = maxf(0,spring-delta*6)
		show_motion()
	if grip.is_empty():return
	var held: Dictionary = game.desktop_input.dragged()
	if held.get("controller") != self:
		var cmd := grip
		grip = ""
		winding.let_go()
		if cmd == "lift":
			spring = amount
			if amount < 1:amount = 0
		if amount >= 1:work(ID,cmd)
		return
	if grip != "lift":
		var turns: float = winding.turns(delta,_mesh(seats[PART[grip]][0]).global_position)
		amount = clampf(amount+turns/{"turn":.5,"wind":3.66667,"close":.18,"focus":5.0}[grip],0,1)
		show_motion()
	refresh_ghost()

func work(_id: String, command: String) -> void:
	made[command] = true
	amount = 0
	show_motion()
	arrows.clear()
	game.model.changed.emit()

func placement_error(owner: String, _sid: String) -> String:
	if owner != ID or pending().is_empty():return ""
	return ask(pending()+":"+ID,LABELS[pending()])

func busy_reason(subject: String) -> String:
	if subject=="build:"+ID and _on_stand() and not made.has("run") and not game.model.bare_piece(ID):return "Finish the eye"
	return ""

func manual_commands() -> Array:return LABELS.keys()
func command_label(action: String, _task: String = "") -> String:return LABELS.get(action,"")
func manual_effect(_objective: Dictionary) -> Dictionary:return {"unproven":true}
func manual_state() -> Dictionary:return {"done":",".join(made.keys())}
func manual_proves(condition: Dictionary) -> bool:return condition.get("owner")==ID and made.has(condition.get("turned",""))
func manual_control_entries(objective: Dictionary) -> Array[Dictionary]:
	return controls() if objective.command == pending() else []

func refresh_ghost() -> void:
	if arrows == null:return
	var guide = game.get("manual_control_guidance")
	var entries := controls()
	if entries.is_empty() or guide == null or guide.get("machine") != self or game.model.hands_occupied():
		arrows.clear()
		return
	var cmd := pending()
	var at: Vector3 = entries[0].point
	var view: Basis = game.camera.global_basis
	var parts := []
	for i in 3:
		var a := -.7+.7*i
		var way := Vector3.UP if cmd=="lift" else Vector3.RIGHT.rotated(Vector3.FORWARD,a)
		var offset := Vector3.UP*(.022+.017*i) if cmd=="lift" else Vector3.UP.rotated(Vector3.FORWARD,a)*.042
		var basis := Basis(way,Vector3.BACK,way.cross(Vector3.BACK)).scaled(Vector3.ONE*.22)
		parts.append({"node":head,"pose":Transform3D(view*basis,at+view*(offset+Vector3.BACK*.035))})
	arrows.show_parts(parts,cmd)
	Target.show_ready(arrows.material,amount>=1)
	arrows.material.set_shader_parameter("bright_alpha",1.0)

func capture() -> Dictionary:return {"made":made.duplicate(),"amount":amount}

func validate(data: Variant, candidate: AssemblyModel = null, _world: Dictionary = {}) -> Array[String]:
	var bad: Array[String] = ["Invalid camera drive"]
	if not data is Dictionary or not data.get("made") is Dictionary or typeof(data.get("amount")) not in [TYPE_FLOAT,TYPE_INT] or not (data.amount>=0 and data.amount<=1):return bad
	if data.made.size()>triggers.size():return bad
	for cmd in triggers.keys().slice(0,data.made.size()):
		if data.made.get(cmd)!=true or (candidate!=null and candidate.assemblies[ID].slots[triggers[cmd]]==""):return bad
	return []

func apply(data: Dictionary) -> void:
	_unpack()
	made = data.made.duplicate()
	amount = data.amount
	grip = ""
	show_motion()

func store() -> String:
	var error: String = game.model.move_assembly(ID,"loose")
	if not error.is_empty():return error
	var body: Node3D = game.bodies[ID]
	if body.get_parent()!=game:body.reparent(game)
	body.stand_still(Transform3D(Basis(Vector3.UP,-PI/2),Vector3(-11.8,1.14,-5.05)))
	game.refresh_assembly_collision(ID)
	return ""
