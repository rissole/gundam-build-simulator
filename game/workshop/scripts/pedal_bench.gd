extends WorkshopEquipment
const Motion = preload("res://scripts/hand_motion.gd")
## The two tests on the pedal tray.
const AIR = "pedal_dampers"
const BASE = "pedal_plate"
const FEET = "pedal_pair"
const LABELS = {"push":"Push the rod","turn":"Turn the air screw","slow":"Push the rod again","left":"Push the left pedal","right":"Push the right pedal","rack":"Carry the tray to the cockpit rack"}
var made := {}

func setup(workshop: Node) -> void:
	game = workshop
	equipment_id = "pedal_bench"
	_init_bench()
	if game.model.assemblies.has(BASE):
		# First unused double bay on the east face of aisle four.
		resting_place("pedal_rack",BASE,Transform3D(Basis(Vector3.UP,PI/2),Vector3(-.25,.3705,-10.65)),Vector3(1.6,.8,.6),_rack_error)
		game.model.changed.connect(_stored)

func _rack_error(id: String) -> String:
	return "" if game.model.milestone(id,"ready") and made.has("right") else "Finish the pedals"

func _stored() -> void:
	if game.model.assemblies[BASE].location=="station:pedal_rack":made.rack = true
	# Carrying the tested tray on to the cockpit keeps the rack visit complete.

func manual_load(objective: Dictionary) -> Dictionary:
	return {"build":BASE,"station":"pedal_rack"} if objective.command=="rack" else {}

func manual_commands() -> Array:return LABELS.keys()
func command_label(action: String, _task: String = "") -> String:return LABELS.get(action,"")
func manual_effect(_objective: Dictionary) -> Dictionary:return {"unproven":true}
func manual_state() -> Dictionary:return {"done":",".join(made.keys())}
func manual_proves(condition: Dictionary) -> bool:return made.has(condition.get("turned",""))
func work(_owner: String, command: String) -> void:
	made[command] = true
	if command == "turn" and not rows.is_empty():_show(AIR)

const Target = preload("res://scripts/rig_target.gd")
const HAND = {"push":"Piston rod","turn":"Air screw","slow":"Piston rod","left":"Left pedal","right":"Right pedal"}
const TRIAL = ["push","turn","slow"]
const STROKE = .00988
var ghost: Target
var grip := ""
var travel := 0.0
var demand := 0.0
var rows := {}
var plume: Node3D
var age := 1.0
const STOMP = ["left","right"]
# Right then left in the design's repeated slots.
var down := [0.0,0.0]

func _leg(command: String) -> int:return 0 if command == "right" else 1

func _rest(i: int) -> float:
	var slots: Dictionary = game.model.assemblies[BASE].slots
	if slots[rows.shaft[0]].is_empty():return 0.0
	return 1.0 if slots[rows.dampers[i]].is_empty() or slots[rows.dampers[i+2]].is_empty() else 0.0

func _stroke(amount: float) -> float:
	var angle := deg_to_rad(amount*12)
	return .005*(1-cos(angle))+.047*sin(angle)

func _rock(pose: Transform3D, pivot: Vector3, amount: float) -> Transform3D:
	var turn := Basis(Vector3.RIGHT,deg_to_rad(-12*amount))
	return Transform3D(turn*pose.basis,pivot+turn*(pose.origin-pivot))

func _settle(delta: float) -> void:
	if not _on_stand(BASE):return
	var moving := false
	for i in 2:
		var before: float = down[i]
		if grip in STOMP and _leg(grip)==i:down[i] = travel
		else:
			var rest := _rest(i)
			var speed := 4.0 if rest > 0 else 1.0 if made.has(STOMP[1-i]) else 2.5
			down[i] = move_toward(before,rest,delta*speed)
		moving = moving or before != down[i]
	if moving:
		for owner in [BASE,FEET,AIR]:_show(owner)


## A few pale motes spread out from the vent, fading as they rise.
func _make_plume() -> void:
	plume = Node3D.new()
	add_child(plume)
	var dust := SphereMesh.new()
	dust.radius = .002
	dust.height = .004
	dust.radial_segments = 6
	dust.rings = 3
	var tint := StandardMaterial3D.new()
	tint.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	tint.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	tint.albedo_color = Color(.88,.92,1,.68)
	dust.material = tint
	for i in 14:
		var mote := MeshInstance3D.new()
		mote.mesh = dust
		plume.add_child(mote)
	plume.visible = false

func _air(delta: float) -> void:
	if age >= 1.0:return
	age = minf(1.0,age+delta*(1.3 if grip=="slow" else 2.7))
	plume.visible = age < 1.0
	var vent := _mesh(AIR,rows.cylinder[2])
	if vent == null:
		plume.visible = false
		return
	plume.global_transform = vent.global_transform
	for i in plume.get_child_count():
		var mote: MeshInstance3D = plume.get_child(i)
		var radius := (.008+.018*age)*(1+i%4)*.25
		mote.position = Vector3(cos(i*2.4)*radius,.008+age*(.04+.005*i),sin(i*2.4)*radius)
		mote.transparency = age

func _init_bench() -> void:
	game.model.changed.connect(_pair_changed)
	_make_plume()
	ghost = Target.new(game.runtime)
	add_child(ghost)
	for id in [AIR,FEET,BASE]:
		if not game.model.assemblies.has(id):continue
		var spec: Dictionary = game.runtime.definition(id)
		rows.merge(spec.pedal_rows)
		for sid in spec.slots:
			if spec.slots[sid].has("accepts"):
				game.runtime.mounted_poses[id+"."+sid] = _pose.bind(id,sid)

func _mesh(owner: String, sid: String) -> MeshInstance3D:
	for node in game.runtime.node(owner).get_children():
		if node is MeshInstance3D and node.get_meta("slot_id","") == sid:return node
	return null

func _filled(owner: String, page: String) -> bool:
	return rows[page].all(func(s):return not game.model.assemblies[owner].slots[s].is_empty())

func _on_stand(owner: String) -> bool:
	return game.model.assemblies[owner].location == "station:"+game.runtime.definition(owner).only_station

func _next() -> String:
	if rows.is_empty():return ""
	if _on_stand(AIR) and _filled(AIR,"cylinder"):
		for command in TRIAL:
			if not made.has(command):return command
	if _on_stand(BASE) and _filled(BASE,"dampers"):
		for command in STOMP:
			if not made.has(command):return command
	return ""

## Both choices start on the same bare hub. Fitting its outer sector
## makes that the left pedal. The two identical pedals exchange places
## as they leave F, so both sectors end up between the brackets.
var exchanged := false
var dampers_in := false

func _pair_changed() -> void:
	if rows.is_empty():return
	var joined: bool = game.model.assemblies[AIR].parent == BASE
	if dampers_in != joined:
		dampers_in = joined
		_show(AIR)
	var now := _on_stand(FEET) and _left_first()
	if now == exchanged:return
	exchanged = now
	_show(FEET)

func _left_first() -> bool:
	for entry in game.model.assemblies[FEET].history:
		if entry.slot in rows.sectors:return entry.slot == rows.sectors[1]
	return false

func _pose(owner: String, sid: String, goal := "") -> Transform3D:
	var pose: Transform3D = game.runtime.local_slot_pose(owner,sid,false)
	# Repeated seats alternate right and left in the source table.
	var i := 0 if pose.origin.x > 0 else 1
	if owner != BASE:i = 0 if pose.origin.x > -.16 else 1
	var amount: float = 1.0 if goal in STOMP else down[i]
	if owner == FEET and sid in rows.sectors and _on_stand(FEET):
		if sid == rows.sectors[1] and (game.model.assemblies[FEET].slots[rows.sectors[0]].is_empty() or _left_first()):
			pose.origin.x += .32
		if sid == rows.sectors[0] and _left_first():pose.origin.x -= .32
	if owner == FEET and game.model.assemblies[FEET].parent == BASE:
		return _rock(pose,Vector3(0,-.0951,0),amount)
	if owner == BASE:
		if sid in rows.treads:return _rock(pose,Vector3(0,.0545,-.0895),amount)
		if sid in rows.dampers.slice(0,2):pose.origin.z += _stroke(amount)
	if owner == AIR:
		var stroke := 0.0
		if game.model.assemblies[AIR].parent == BASE:stroke = _stroke(amount)
		elif i == 0:
			stroke = STROKE*(1.0 if goal in ["push","slow"] else travel if grip in ["push","slow"] else 0.0)
		if sid in rows.piston or sid in rows.spring.slice(2):
			pose.origin.z += stroke
		elif sid in rows.spring.slice(0,2):
			# Cylinder shoulder fixed, fork end follows the piston.
			pose.basis = Basis.from_scale(Vector3(1,1,1-stroke/.11))*pose.basis
			pose.origin.z += stroke*.5
		if sid == rows.cylinder[2]:
			var turn := 1.0 if goal == "turn" or made.has("turn") else travel if grip == "turn" else 0.0
			pose.basis = Basis(Vector3.UP,turn*TAU)*pose.basis
			pose.origin.y += .006*(1.0-turn)
	return pose

func _show(owner: String) -> void:
	for node in game.runtime.node(owner).get_children():
		if node is MeshInstance3D and node.has_meta("slot_id"):
			node.transform = _pose(owner,node.get_meta("slot_id"))

func _part(command: String) -> Array:
	if command in STOMP:return [FEET,rows.bushes[_leg(command)],Vector3(0,.09,0)]
	if command == "turn":return [AIR,rows.cylinder[2],Vector3.UP*.008]
	return [AIR,rows.piston[0],Vector3.FORWARD*.05]

func controls() -> Array[Dictionary]:
	var entries: Array[Dictionary] = []
	var command := _next()
	if command.is_empty():return entries
	var part := _part(command)
	var node := _mesh(part[0],part[1])
	if node == null:return entries
	var owner: String = BASE if command in STOMP else AIR
	entries.append(control_entry(node,command,HAND[command],.04,{"input":"drag","drag_verb":"Turn" if command=="turn" else "Push","on_build":owner,"on_work":true,
		"allowed":[game.assembly_node(owner),game.assembly_node(part[0])],"point":node.global_transform*part[2]}))
	return entries

func action_error(action: String) -> String:
	if game.hands.occupied():return Refusal.HANDS_FULL
	return "" if action == _next() else "Already there"

func manual_control_entries(objective: Dictionary) -> Array[Dictionary]:
	return controls().filter(func(entry):return entry.action == objective.command and action_error(entry.action).is_empty())

func manual_target(_objective: Dictionary) -> Variant:return ghost.bounds()

func refresh_ghost() -> void:
	var guide = game.get("manual_control_guidance")
	if guide == null or guide.machine != self or not action_error(guide.objective.command).is_empty():
		clear_arrows()
		ghost.clear()
		return
	var command: String = guide.objective.command
	var part := _part(command)
	var node := _mesh(part[0],part[1])
	if node == null:
		clear_arrows()
		ghost.clear()
		return
	ghost.show_parts([{"node":node,"pose":game.runtime.node(part[0]).global_transform*_pose(part[0],part[1],command)}],command)
	Target.show_ready(ghost.material,travel >= 1.0)
	show_arrows(node.global_transform*part[2],_direction(command),false,travel>=1.0)

func _direction(action: String) -> Vector2:
	var row: Dictionary = Motion.ROWS[Motion.PEDALS[action]]
	if row.axis!=Vector2.ZERO:return row.axis
	var axis: Vector3 = game.runtime.node(AIR).global_basis.z
	var camera: Basis = game.camera.global_basis
	var way := Vector2(axis.dot(camera.x),-axis.dot(camera.y))
	return way.normalized() if way.length()>.2 else Vector2.DOWN

func drag(action: String, motion: Vector2, reset := false) -> void:
	if reset or not action_error(action).is_empty():return
	grip = action
	demand = Motion.slide(Motion.ROWS[Motion.PEDALS[action]],demand,motion,_direction(action))

func physics(delta: float) -> void:
	if game.paused or rows.is_empty():return
	_air(delta)
	if not grip.is_empty():
		var held: Dictionary = game.desktop_input.dragged()
		if held.get("controller") != self or held.get("action") != grip:
			if travel >= 1.0:made[grip] = true
			travel = Motion.released("pedal_bench",Motion.ROWS[Motion.PEDALS[grip]],travel,travel>=1.0)
			grip = ""
			demand = 0.0
		else:
			if grip in ["push","slow"] and travel == 0.0 and demand > 0:age = 0.0
			travel = Motion.advance(Motion.ROWS[Motion.PEDALS[grip]],travel,demand,delta)
		_show(AIR)
	_settle(delta)
	if ghost.visible:refresh_ghost()

func placement_error(owner: String, sid: String) -> String:
	if owner == BASE and sid in rows.sensors and not made.has("right"):return ask(_next(),"Test both pedals")
	if owner == AIR and sid in rows.spring and not made.has("slow"):return ask(_next(),"Test the damper")
	return ""

func way_controls(way: Array) -> Array[Dictionary]:
	return controls().filter(func(entry):return entry.action in way)

func supplied(owner: String, sid: String) -> void:
	if owner == BASE and sid in rows.sensors:
		for command in STOMP:made[command] = true
	if owner == AIR and sid in rows.spring:
		for command in TRIAL:made[command] = true

func capture() -> Dictionary:return Motion.snapshot("pedal_bench",made)

func validate(data: Variant, candidate: AssemblyModel = null, _world: Dictionary = {}) -> Array[String]:
	var bad: Array[String] = ["Invalid pedal test."]
	if not data is Dictionary or not data.get("made") is Array:return bad
	var model: AssemblyModel = game.model if candidate == null else candidate
	if data.made != LABELS.keys().slice(0,data.made.size()):return bad
	if not data.made.is_empty():
		if not model.assemblies.has(AIR):return bad
		for sid in rows.cylinder:
			if model.assemblies[AIR].slots[sid].is_empty():return bad
	if model.assemblies.has(AIR) and not data.made.has("slow"):
		for sid in rows.spring:
			if not model.assemblies[AIR].slots[sid].is_empty():return bad
	if model.assemblies.has(BASE) and not data.made.has("right"):
		for sid in rows.sensors:
			if not model.assemblies[BASE].slots[sid].is_empty():return bad
	if data.made.has("left"):
		for sid in rows.dampers:
			if model.assemblies[BASE].slots[sid].is_empty():return bad
	return []

func apply(data: Dictionary) -> void:
	made.clear()
	for cmd in data.made:made[cmd] = true
	grip = ""
	travel = 0.0
	demand = 0.0
	age = 1.0
	plume.visible = false
	if not rows.is_empty():
		for i in 2:down[i] = _rest(i)
		for owner in [BASE,AIR,FEET]:_show(owner)

func supply(stages: RefCounted) -> String:
	var error: String = stages._on_stand(BASE)
	if not error.is_empty():return error
	error = stages.fill_whole(BASE)
	if not error.is_empty():return error
	if not game.model.milestone(BASE,"ready"):return "Finish the pedals"
	for command in LABELS:
		if command!="rack":work(BASE,command)
	return game.automation.suspend_at_station(BASE,"pedal_rack")
