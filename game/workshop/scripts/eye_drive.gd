extends WorkshopEquipment
## The camera in its foot's local frame. Distances in metres.
const ID = "head_eye"
const Target = preload("res://scripts/rig_target.gd")
const Core = preload("res://scripts/core_parts.gd")
const LABELS = {"lift":"Lift the lock pin","turn":"Turn the table","wind":"Spin the worm","close":"Close the iris","focus":"Spin the focus wheel","run":"Test the eye","shelve":"Carry the eye to aisle 6"}
const PART = {"lift":"HD-603","turn":"HD-608","wind":"HD-614","close":"HD-625","focus":"HD-643","run":"HD-653"}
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
var returning := ""
var return_amount := 0.0
var hot: StandardMaterial3D
var running := false
var light: MeshInstance3D
var gaze := 0.0
const DURATION := 3.4
var pitch := 0.0
var lit := false
var last_motion := Vector3.INF
const Names = preload("res://scripts/player_names.gd")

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
	return not triggers.is_empty() and str(game.model.assemblies[ID].location).begins_with("station:")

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
	var number: String = Core.data(Core.EYE).sources[sid].family
	if plate.has(sid) and _apart():frame.origin.x += .22
	var cmd := pending()
	var yaw := 0.0
	var iris := 0.0
	var focus := 0.0
	if return_amount>0:
		match returning:
			"wind":yaw = deg_to_rad(12)*return_amount
			"close":iris = return_amount
			"focus":focus = return_amount
	match cmd:
		"turn":yaw = deg_to_rad(30)*sin(amount*TAU)
		"wind":yaw = deg_to_rad(12)*amount
		"close":iris = amount
		"focus":focus = amount
	if lit:
		iris = smoothstep(.09,.29,amount)-smoothstep(.34,.54,amount)
		focus = smoothstep(.32,.56,amount)-smoothstep(.66,.93,amount)
		yaw = lerpf(-.36*smoothstep(.02,.48,amount),gaze,smoothstep(.52,.9,amount))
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
	# The stand tips the complete foot. Only the turntable swivels.
	if turning.has(sid):frame = frame.rotated(Vector3.UP,yaw)
	if lit:frame = frame.rotated(Vector3.RIGHT,pitch*smoothstep(.52,.9,amount))
	return frame

func show_motion() -> void:
	for node in game.runtime.node(ID).get_children():
		var sid: String = node.get_meta("slot_id","")
		if node is MeshInstance3D and not sid.is_empty():node.transform = pose(sid)
	game.refresh_assembly_collision(ID)

func controls() -> Array[Dictionary]:
	if not _on_stand():return []
	var cmd := pending()
	if cmd.is_empty() or cmd=="shelve" or running:return []
	var node := _mesh(seats[PART[cmd]][0])
	if node == null:return []
	var point := node.global_position
	if cmd=="close":point += game.runtime.node(ID).global_basis*Vector3(.05,0,-.003)
	var extra := {"allowed":[game.assembly_node(ID)],"on_build":ID,"on_work":true,"point":point,"manual_command":cmd}
	match cmd:
		"run":
			# The test is of the whole camera. Aim at the exposed end from either side.
			var body: Node3D = game.runtime.node(ID)
			var rear := body.to_local(game.camera.global_position).z>0
			if rear:node = _mesh(seats["HD-658"][0])
			extra.point = body.global_transform*(AXIS+Vector3.BACK*(.112 if rear else -.122))
			extra.allow_body_hit = true
			extra.verb = "Test"
		_:extra.input = "drag"
	return [control_entry(node,cmd+":"+ID,NAME[cmd],.055,extra)]

func action_error(action: String) -> String:
	if running:return Refusal.MOVING
	if not _on_stand() or not PART.has(pending()) or action != pending()+":"+ID:return "Fit the camera parts"
	if game.model.hands_occupied():return Refusal.HANDS_FULL
	return ""

func request(action: String) -> String:
	var error := action_error(action)
	if not error.is_empty():return error
	match pending():
		"run":
			running = true
			amount = 0.0
			_ignite()

	return ""

func _lift_axis() -> Vector2:
	var up: Vector3 = game.runtime.node(ID).global_basis.y
	var view: Basis = game.camera.global_basis
	var axis := Vector2(up.dot(view.x),-up.dot(view.y))
	return axis.normalized() if axis.length()>.2 else Vector2.DOWN

func drag(action: String, motion: Vector2, reset := false) -> void:
	if reset or not action_error(action).is_empty():return
	var cmd := pending()
	if grip.is_empty():
		grip = cmd
		winding.take(cmd)
	if cmd == "lift":
		amount = clampf(amount+motion.dot(_lift_axis())/85,0,1)
	else:winding.move(motion)
	show_motion()

func physics(delta: float) -> void:
	if game.paused or triggers.is_empty():return
	if not _on_stand():
		if lit:
			_dark()
			show_motion()
		if pending()=="shelve" and stored():work(ID,"shelve")
		return
	if separated != _apart():
		separated = _apart()
		show_motion()
	if running or made.has("run"):
		_track(delta)
	if running:
		amount = minf(1,amount+delta/DURATION)
		_ignite()
		if amount>=1:
			running = false
			work(ID,"run")
		return
	if made.has("run") and (not lit or last_motion!=Vector3(gaze,pitch,amount)):_ignite()
	if return_amount>0:
		return_amount = maxf(0,return_amount-delta*2)
		show_motion()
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
		if amount >= 1:
			if cmd in ["wind","close","focus"]:
				returning = cmd
				return_amount = 1
			work(ID,cmd)
		return
	if grip != "lift":
		var turns: float = winding.turns(delta,_mesh(seats[PART[grip]][0]).global_position)
		amount = clampf(amount+turns/{"turn":.5,"wind":3.66667,"close":.18,"focus":5.0}[grip],0,1)
		show_motion()
	refresh_ghost()

func work(_id: String, command: String) -> void:
	made[command] = true
	amount = 1 if command=="run" else 0
	if command=="shelve":_dark()
	show_motion()
	arrows.clear()
	game.model.changed.emit()

func placement_error(owner: String, _sid: String) -> String:
	if owner != ID or pending().is_empty():return ""
	return ask(pending()+":"+ID,LABELS[pending()])

func busy_reason(subject: String) -> String:
	if subject!="build:"+ID or not _on_stand() or made.has("run") or game.model.bare_piece(ID):return ""
	if running:return Refusal.MOVING
	if game.model.hands_occupied():return Refusal.HANDS_FULL
	if not pending().is_empty():return ask(pending()+":"+ID,LABELS[pending()])
	for sid in game.runtime.definition(ID).slots:
		if game.model.assemblies[ID].slots[sid].is_empty():
			var kind: String = game.model.slot_definition(ID,sid).accepts
			return "Fit the "+Names.brief(Names.part(game.model,kind))
	return ""

func manual_commands() -> Array:return LABELS.keys()
func command_label(action: String, _task: String = "") -> String:return LABELS.get(action,"")
func manual_effect(_objective: Dictionary) -> Dictionary:return {"unproven":true}
func manual_state() -> Dictionary:return {"done":",".join(made.keys())}
func manual_proves(condition: Dictionary) -> bool:return condition.get("owner")==ID and made.has(condition.get("turned",""))
func manual_control_entries(objective: Dictionary) -> Array[Dictionary]:
	return controls() if objective.command == pending() and not game.model.hands_occupied() else []

func refresh_ghost() -> void:
	if arrows == null:return
	var guide = game.get("manual_control_guidance")
	var entries := controls()
	if pending() in ["run","shelve"] or entries.is_empty() or guide == null or guide.get("machine") != self or game.model.hands_occupied():
		arrows.clear()
		return
	var cmd := pending()
	var axis := _lift_axis()
	var at: Vector3 = entries[0].point
	var view: Basis = game.camera.global_basis
	var parts := []
	for i in 3:
		var a := -.7+.7*i
		var way := Vector3(axis.x,-axis.y,0) if cmd=="lift" else Vector3.RIGHT.rotated(Vector3.FORWARD,a)
		var offset := way*(.022+.017*i) if cmd=="lift" else Vector3.UP.rotated(Vector3.FORWARD,a)*.042
		var basis := Basis(way,Vector3.BACK,way.cross(Vector3.BACK)).scaled(Vector3.ONE*.22)
		parts.append({"node":head,"pose":Transform3D(view*basis,at+view*(offset+Vector3.BACK*.035))})
	arrows.show_parts(parts,cmd)
	Target.show_ready(arrows.material,amount>=1)
	arrows.material.set_shader_parameter("bright_alpha",1.0)

func capture() -> Dictionary:
	var record := {"made":made.duplicate(),"amount":amount,"gaze":gaze,"pitch":pitch}
	if running:record.amount = maxf(amount,.0001)
	return record

func validate(data: Variant, candidate: AssemblyModel = null, _world: Dictionary = {}) -> Array[String]:
	var bad: Array[String] = ["Invalid camera drive"]
	if not data is Dictionary or not data.get("made") is Dictionary or typeof(data.get("amount")) not in [TYPE_FLOAT,TYPE_INT] or not (data.amount>=0 and data.amount<=1):return bad
	for key in ["gaze","pitch"]:
		var value = data.get(key,0.0)
		if typeof(value) not in [TYPE_FLOAT,TYPE_INT] or not absf(value)<=PI/6+.000001:return bad
	if data.made.size()>triggers.size():return bad
	for cmd in triggers.keys().slice(0,data.made.size()):
		if data.made.get(cmd,data.made.get("store",false) if cmd=="shelve" else false)!=true or (candidate!=null and candidate.assemblies[ID].slots[triggers[cmd]]==""):return bad
	return []

func apply(data: Dictionary) -> void:
	_unpack()
	made = data.made.duplicate()
	if made.erase("store"):made.shelve = true
	gaze = data.get("gaze",0.0)
	pitch = data.get("pitch",0.0)
	amount = data.amount
	running = pending()=="run" and amount>0
	if _on_stand() and (running or made.has("run")):_ignite()
	else:_dark()
	grip = ""
	show_motion()

func _dark() -> void:
	lit = false
	last_motion = Vector3.INF
	if not is_instance_valid(light):return
	light.hide()
	for number in ["HD-629","HD-631","HD-621"]:
		var node := _mesh(seats[number][0])
		if node != null:node.material_override = null
	for sid in seats["HD-624"]:
		var leaf := _mesh(sid)
		if leaf!=null:leaf.material_override = null

func stored() -> bool:
	if not made.has("run") or game.model.assemblies[ID].location!="loose":return false
	var deck: Node3D = game.components.finished_rest(ID)
	if deck==null:return false
	var at: Vector3 = deck.to_local(game.bodies[ID].global_position)
	return absf(at.x)<.55 and absf(at.z)<.17 and absf(at.y-.03)<.02

func _track(delta: float) -> void:
	var body: Node3D = game.runtime.node(ID)
	var target: Vector3 = body.to_local(game.camera.global_position)-AXIS
	var yaw := atan2(-target.x,-target.z)
	var rise := atan2(target.y,Vector2(target.x,target.z).length())
	gaze = move_toward(gaze,clampf(yaw,-PI/6,PI/6),delta*1.8)
	pitch = move_toward(pitch,clampf(rise,-PI/6,PI/6),delta*1.8)

func _ignite() -> void:
	lit = true
	if not is_instance_valid(light):
		var guide := _mesh(seats["HD-653"][0])
		if guide == null:
			lit = false
			return
		light = MeshInstance3D.new()
		var quad := QuadMesh.new()
		quad.size = Vector2.ONE*.29
		light.mesh = quad
		light.set_meta("visual_only",true)
		var glow := ShaderMaterial.new()
		glow.shader = preload("res://scripts/eye_light.gdshader")
		glow.render_priority = 5
		light.material_override = glow
		light.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		guide.add_child(light)
		light.position.z = -.015
		hot = StandardMaterial3D.new()
		hot.emission_enabled = true
		hot.emission = Color("ffb437")
		hot.albedo_color = Color("ffdb88")
	# Local coatings leave the iris visible through both panes.
	if not light.visible or _mesh(seats["HD-621"][0]).material_override==null:
		for number in ["HD-629","HD-631"]:
			var glass := _mesh(seats[number][0])
			if glass != null:glass.material_override = preload("res://scripts/robot_kit_finish.gd").material("K.Glass")
		# Only the lens behind the blades emits. Keep the lamp carrier dark.
		_mesh(seats["HD-621"][0]).material_override = hot
		var steel := ShaderMaterial.new()
		steel.shader = preload("res://scripts/eye_leaf.gdshader")
		for sid in seats["HD-624"]:_mesh(sid).material_override = steel
	hot.emission_energy_multiplier = 1.35*smoothstep(.04,.24,amount)
	last_motion = Vector3(gaze,pitch,amount)
	light.show()
	light.material_override.set_shader_parameter("power",smoothstep(0,.14,amount))
	show_motion()
