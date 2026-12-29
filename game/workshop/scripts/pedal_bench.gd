extends WorkshopEquipment
## The two tests on the pedal tray.
const AIR = "pedal_dampers"
const BASE = "pedal_plate"
const FEET = "pedal_pair"
const LABELS = {"push":"Push the rod","turn":"Turn the air screw","slow":"Push the rod again","left":"Push the left pedal","right":"Push the right pedal"}
var made := {}

func setup(workshop: Node) -> void:
	game = workshop
	equipment_id = "pedal_bench"
	_init_bench()

func manual_commands() -> Array:return LABELS.keys()
func command_label(action: String, _task: String = "") -> String:return LABELS.get(action,"")
func manual_effect(_objective: Dictionary) -> Dictionary:return {"unproven":true}
func manual_state() -> Dictionary:return {"done":",".join(made.keys())}
func manual_proves(condition: Dictionary) -> bool:return made.has(condition.get("turned",""))
func work(_owner: String, command: String) -> void:made[command] = true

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
	return ""

func _pose(owner: String, sid: String, goal := "") -> Transform3D:
	var pose: Transform3D = game.runtime.local_slot_pose(owner,sid,false)
	if owner == AIR:
		var side: int = rows.piston.find(sid)
		if side in [0,2,4]:
			var stroke := 1.0 if goal in ["push","slow"] else travel if grip in ["push","slow"] else 0.0
			pose.origin.z += STROKE*stroke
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
	if command == "turn":return [AIR,rows.cylinder[2],Vector3.UP*.008]
	return [AIR,rows.piston[0],Vector3.FORWARD*.05]

func controls() -> Array[Dictionary]:
	var entries: Array[Dictionary] = []
	var command := _next()
	if command.is_empty():return entries
	var part := _part(command)
	var node := _mesh(part[0],part[1])
	if node == null:return entries
	entries.append(control_entry(node,command,HAND[command],.04,{"input":"drag","on_build":part[0],"on_work":true,
		"allowed":[game.assembly_node(part[0])],"point":node.global_transform*part[2]}))
	return entries

func action_error(action: String) -> String:
	return "" if action == _next() else "Already there"

func manual_control_entries(objective: Dictionary) -> Array[Dictionary]:
	return controls().filter(func(entry):return entry.action == objective.command)

func manual_target(_objective: Dictionary) -> Variant:return ghost.bounds()

func refresh_ghost() -> void:
	var guide = game.get("manual_control_guidance")
	if guide == null or guide.machine != self or guide.objective.command != _next():
		ghost.clear()
		return
	var command: String = guide.objective.command
	var part := _part(command)
	var node := _mesh(part[0],part[1])
	if node == null:
		ghost.clear()
		return
	ghost.show_parts([{"node":node,"pose":game.runtime.node(part[0]).global_transform*_pose(part[0],part[1],command)}],command)
	Target.show_ready(ghost.material,travel >= 1.0)

func drag(action: String, motion: Vector2, reset := false) -> void:
	if reset or action != _next():return
	grip = action
	var along := motion.x
	if action != "turn":
		var axis: Vector3 = game.runtime.node(AIR).global_basis.z
		var camera: Basis = game.camera.global_basis
		var way := Vector2(axis.dot(camera.x),-axis.dot(camera.y))
		along = motion.dot(way.normalized()) if way.length() > .2 else motion.y
	demand = clampf(demand+along/125.0,0,1)

func physics(delta: float) -> void:
	if game.paused or rows.is_empty():return
	_air(delta)
	if not grip.is_empty():
		var held: Dictionary = game.desktop_input.dragged()
		if held.get("controller") != self or held.get("action") != grip:
			if travel >= 1.0:made[grip] = true
			grip = ""
			travel = 0.0
			demand = 0.0
		else:
			if grip in ["push","slow"] and travel == 0.0 and demand > 0:age = 0.0
			travel = move_toward(travel,demand,delta*(.85 if grip == "slow" else 6.0))
		_show(AIR)
	if ghost.visible:refresh_ghost()

func placement_error(owner: String, sid: String) -> String:
	if owner == AIR and sid in rows.spring and not made.has("slow"):return ask(_next(),"Test the damper")
	return ""

func way_controls(way: Array) -> Array[Dictionary]:
	return controls().filter(func(entry):return entry.action in way)

func supplied(owner: String, sid: String) -> void:
	if owner == AIR and sid in rows.spring:
		for command in TRIAL:made[command] = true

func capture() -> Dictionary:return {"made":made.keys()}

func validate(data: Variant, candidate: AssemblyModel = null, _world: Dictionary = {}) -> Array[String]:
	var bad: Array[String] = ["Invalid pedal test."]
	if not data is Dictionary or not data.get("made") is Array:return bad
	var model: AssemblyModel = game.model if candidate == null else candidate
	if data.made != LABELS.keys().slice(0,data.made.size()):return bad
	if not data.made.is_empty():
		if not model.assemblies.has(AIR):return bad
		for sid in rows.cylinder:
			if model.assemblies[AIR].slots[sid].is_empty():return bad
	return []

func apply(data: Dictionary) -> void:
	made.clear()
	for cmd in data.made:made[cmd] = true
	grip = ""
	travel = 0.0
	demand = 0.0
	if not rows.is_empty():_show(AIR)
	_stow()

## Only when launching a later stage. The built tray stays on C in play.
func pass_over(stages: RefCounted, owner: String) -> String:
	var error: String = stages._on_stand(owner)
	if owner == BASE:
		for command in LABELS:work(owner,command)
	if error.is_empty():error = stages.fill_whole(owner)
	if not error.is_empty():return error
	if not game.model.milestone(owner,"ready"):return "Finish the build"
	error = game.model.station_to_support(owner,game.runtime.definition(owner).only_station,owner+"_passed")
	_stow()
	return error

func _stow() -> void:
	for owner in ["pilot_seat",BASE]:
		if game.model.kept_out(owner) != "passed_over":continue
		var body: Node3D = game.runtime.node(owner)
		body.visible = false
		body.collision_layer = 0
		body.freeze = true
		if body.get_parent() != game:body.reparent(game)
		body.position = Vector3(0,-40 if owner == BASE else -45,0)
		body.basis = Basis.IDENTITY
