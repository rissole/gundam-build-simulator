extends "res://scripts/head_drive.gd"
## The camera in its foot's local frame. Distances in metres.
var ID := "head_eye"
const LABELS = {"lift":"Lift the lock pin","turn":"Turn the table","wind":"Spin the worm","close":"Close the iris","focus":"Spin the focus wheel","run":"Test the eye","shelve":"Carry the eye to aisle 6"}
const PART = {"lift":"HD-603","turn":"HD-608","wind":"HD-614","close":"HD-625","focus":"HD-643","run":"HD-653"}
const NAME = {"lift":"Lock pin","turn":"Turning table","wind":"Worm","close":"Slot ring","focus":"Focus wheel","run":"Camera"}
const AXIS = Vector3(0,.15,0)
var turning := {}
var lenses := {}
var plate := {}
var separated := false
var bridge_pin := 0.0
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
var swivel := {}
var cable: MeshInstance3D
var worm: MeshInstance3D
var settled := 0.0

func _init() -> void:
	build_id = ID
	labels = LABELS

func setup(workshop: Node) -> void:
	if ID=="head_second":
		equipment_id = "second_drive"
	else:
		equipment_id = "eye_drive"
	setup_drive(workshop)
	if triggers.is_empty():return
	var data := Core.data(Core.EYE)
	var second := ID=="head_second"
	for sid in data.motions["camera_2" if second else "camera_1"].sources:turning[sid] = true
	var camera: Array = data.order.filter(func(p):return p.sub=="camera")
	# Both units use the same optical groups, even across stack boundaries.
	var unit := "_camera_2_" if second else "_camera_1_"
	for sid in camera[9].slots:plate[sid.replace("_camera_1_",unit)] = true
	for page in camera.slice(4,9):
		for sid in page.slots:lenses[sid.replace("_camera_1_",unit)] = true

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
		"HD-603":
			var lift := maxf(amount,spring) if cmd=="lift" else spring
			if game.model.assemblies[ID].parent=="head_frame":lift = bridge_pin
			frame.origin.y += .012*lift
		"HD-614":frame = _rotate(frame,frame.origin,Vector3.BACK,yaw*110)
		"HD-625":frame = _rotate(frame,AXIS,Vector3.BACK,deg_to_rad(24)*iris)
		"HD-624":
			var i: int = seats[number].find(sid)
			var pin := AXIS+Vector3.RIGHT.rotated(Vector3.BACK,i*PI/4)*.044
			frame = _rotate(frame,pin,Vector3.BACK,2*asin(.0225/.088)*iris)
		"HD-641","HD-643":frame = _rotate(frame,frame.origin,Vector3.BACK,TAU*5*focus)
	if lenses.has(sid) or number in ["HD-638","HD-640"]:frame.origin.z -= .01*focus
	# The stand tips the complete foot. Only the turntable swivels.
	if turning.has(sid) or number=="HD-602":frame = frame.rotated(Vector3.UP,yaw)
	if lit:frame = frame.rotated(Vector3.RIGHT,pitch*smoothstep(.52,.9,amount))
	return frame

func show_motion() -> void:
	super()
	var lead := _mesh(seats["HD-602"][0])
	if lead==null:return
	var home := super.pose(seats["HD-602"][0])
	if lead.material_override==null:
		var wire := ShaderMaterial.new()
		wire.shader = preload("res://scripts/eye_lead.gdshader")
		wire.set_shader_parameter("axis",home.affine_inverse()*Vector3.ZERO)
		lead.material_override = wire
	var turn := lead.basis*home.basis.inverse()
	lead.material_override.set_shader_parameter("yaw",atan2(turn.z.x,turn.x.x))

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

func direction(cmd: String) -> Vector3:
	return Vector3.UP if cmd=="lift" else Vector3.ZERO

func turns_needed(cmd: String) -> float:
	return {"turn":.5,"wind":3.66667,"close":.18,"focus":5.0}[cmd]

func can_carry() -> bool:return made.has("run")
func is_running() -> bool:return running

func physics(delta: float) -> void:
	if game.paused or triggers.is_empty():return
	if not _on_stand():
		if game.model.assemblies[ID].parent=="head_frame":
			var hoist: Node = game.equipment.get_equipment("head_hoist")
			if hoist and hoist.made.has("couple_neck"):
				_follow(delta)
				return
			gaze = 0
		if lit:
			_dark()
			show_motion()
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
	handle_grip(delta)

func released(cmd: String) -> void:
	if cmd == "lift":
		spring = amount
		if amount < 1:amount = 0
	if amount>=1 and cmd in ["wind","close","focus"]:
		returning = cmd
		return_amount = 1
	super(cmd)

func work(_id: String, command: String) -> void:
	made[command] = true
	amount = 1 if made.has("run") else 0
	if command=="shelve":_dark()
	show_motion()
	arrows.clear()
	game.model.changed.emit()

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
	amount = 1.0 if made.has("run") else data.amount
	running = pending()=="run" and amount>0
	if _on_stand() and (running or made.has("run")):_ignite()
	else:_dark()
	grip = ""
	winding.let_go()
	show_motion()

func _dark() -> void:
	lit = false
	swivel.clear()
	settled = 0
	last_motion = Vector3.INF
	if not is_instance_valid(light):return
	light.hide()
	for number in ["HD-629","HD-631","HD-621"]:
		var node := _mesh(seats[number][0])
		if node != null:node.material_override = null
	for sid in seats["HD-624"]:
		var leaf := _mesh(sid)
		if leaf!=null:leaf.material_override = null

func _track(delta: float, mounted := false) -> void:
	var body: Node3D = game.runtime.node(ID)
	var target: Vector3 = body.to_local(game.camera.global_position)-AXIS
	var yaw := atan2(-target.x,-target.z)
	var rise := atan2(target.y,Vector2(target.x,target.z).length())
	gaze = move_toward(gaze,clampf(yaw,-PI/6,PI/6),delta*1.8)
	pitch = 0.0 if mounted else move_toward(pitch,clampf(rise,-PI/6,PI/6),delta*1.8)

# Once the foot is pinned to the bridge only the turntable can follow
# the player. Cache the neutral poses instead of rebuilding the entire
# head's compound collision for every frame of the sweep.
func _follow(delta: float) -> void:
	if not lit or not is_instance_valid(light):
		pitch = 0
		_ignite()
		if not lit:return
		swivel.clear()
		cable = _mesh(seats["HD-602"][0])
		worm = _mesh(seats["HD-614"][0])
		for node in game.runtime.node(ID).get_children():
			var sid: String = node.get_meta("slot_id","")
			if node is MeshInstance3D and (turning.has(sid) or node==cable):
				swivel[node] = game.runtime.local_slot_pose(ID,sid,false)
	_track(delta,true)
	if last_motion.x==gaze:
		if settled>0:
			settled = maxf(0,settled-delta)
			if settled==0:game.refresh_assembly_collision(ID)
		return
	var yaw := Transform3D(Basis(Vector3.UP,gaze),Vector3.ZERO)
	for node in swivel:node.transform = yaw*swivel[node]
	var home: Transform3D = swivel[worm]
	worm.transform = yaw*_rotate(home,home.origin,Vector3.BACK,gaze*110)
	cable.material_override.set_shader_parameter("yaw",gaze)
	last_motion.x = gaze
	settled = .12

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
