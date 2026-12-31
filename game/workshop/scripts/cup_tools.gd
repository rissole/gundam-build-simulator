extends CraneParticipant
## The right cup begins on the rim's own rack and leaves the trestles
## as one assembly. The rim is also the frame for the eight screws.
const Layout = preload("res://scripts/hangar_layout.gd")
const Copy = preload("res://scripts/finished_copy.gd")
var ID := "chest_cup"
var BED := "support:cup_trestles"
var RACK := "support:cup_rack"
var screws := []
var stroke := 0.0
var HALVES := ["socket_half_1","socket_half_2"]
var timbers: StaticBody3D

var side := ""

func setup(workshop: Node, prefix := "") -> void:
	side = prefix
	ID = side+ID
	BED = "support:"+side+"cup_trestles"
	RACK = "support:"+side+"cup_rack"
	HALVES = [side+"socket_half_1",side+"socket_half_2"]
	game = workshop
	equipment_id = side+"cup_tools"
	if not game.model.assemblies.has(ID):return
	timbers = StaticBody3D.new()
	add_child(timbers)
	timbers.collision_layer = 0
	timbers.visible = false
	hardware.append(timbers.get_rid())
	for side in [-1,1]:
		var at := Vector3(-5.5+.422*side,1.04,19.685)
		var size := Vector3(.096,.08,1.23)
		var beam := MeshInstance3D.new()
		var builder = preload("res://scripts/rig_builder.gd")
		beam.mesh = builder.painted(builder.plain_box(size),"wood")
		timbers.add_child(beam)
		beam.position = at
		var solid := CollisionShape3D.new()
		solid.shape = BoxShape3D.new()
		solid.shape.size = size
		timbers.add_child(solid)
		solid.position = at
	screws = game.runtime.definition(ID).manual[3].slots
	game.model.changed.connect(_sync)
	_sync.call_deferred()

func _where() -> String:return game.model.assemblies.get(ID,{}).get("location","")

func _sync() -> void:
	_halves()
	if hardware.size()==1:
		var gear: Node3D = game.runtime.node("chest_gear")
		if is_instance_valid(gear):hardware.append(gear.get_rid())
	if _where() not in [RACK,BED]:return
	var body: AnimatableBody3D = game.runtime.node(ID)
	if not is_instance_valid(body):return
	var flight: Dictionary = Layout.layout().crane.tasks[side+"socket_rim"]
	var at: Transform3D = Layout.authored_pose(flight.receiver_pose if _where()==BED else flight.source_pose)
	if body.visible and body.collision_layer==PhysicsLayers.LOOSE_PARTS and body.global_transform.is_equal_approx(at):return
	body.visible = true
	body.collision_layer = PhysicsLayers.LOOSE_PARTS
	body.global_transform = at
	body.force_update_transform()
	PhysicsServer3D.body_set_state(body.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM,at)

func _halves() -> void:
	for id in HALVES:
		if not game.model.assemblies.has(id):continue
		var half: AnimatableBody3D = game.runtime.node(id)
		var place: String = game.model.assemblies[id].location
		if not is_instance_valid(half) or place not in ["support:"+id+"_rack","support:"+id+"_bed"]:continue
		var route: Dictionary = Layout.layout().crane.tasks[id]
		var pose := Layout.authored_pose(route.source_pose if place.ends_with("_rack") else route.receiver_pose)
		if half.global_transform.is_equal_approx(pose):continue
		half.global_transform = pose
		half.force_update_transform()
		PhysicsServer3D.body_set_state(half.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM,pose)

func physics(_delta: float) -> void:
	if timbers==null:return
	# Once both halves are on the rack the same trestles take the hatch.
	var fork := game.equipment.get_equipment(side+"socket_fork") as Node
	var ready: bool = fork._done("glide") and not fork._done("lock_near")
	if ready==timbers.visible:return
	timbers.visible = ready
	timbers.collision_layer = PhysicsLayers.WORLD if ready else 0

func start_error(uid: String) -> String:
	if not side.is_empty() and not game.equipment.get_equipment("socket_fork")._done("collar"):return "Finish the first shoulder"
	if uid=="socket_ball" and game.equipment.get_equipment(side+"socket_fork")._done("glide"):return "Finish the ring"
	return ""

func receiving_error(_uid: String = "", _destination: String = "") -> String:
	if _uid=="socket_ball" and _destination=="ball_cradle":return ""
	if _uid in HALVES:
		if not game.equipment.get_equipment(side+"socket_fork")._done("glide"):return "Push the ball handle"
		if _uid==HALVES[1] and not game.model.milestone(HALVES[0],"lined"):return "Fit the first liner"
		return ""
	if _uid=="socket_ball":
		if not start_error(_uid).is_empty():return start_error(_uid)
		return "" if game.equipment.get_equipment(side+"socket_fork")._done("bleed") else "Turn the bleed screw"
	if game.model.assemblies.chest_neck.parent!="chest_base":return "Fit the neck"
	return "" if game.model.milestone(side+"chest_turn","ready") else "Lock the shoulder joint"

func seat_holds(_uid: String = "") -> bool:return _uid in HALVES

func source_error(_uid: String = "") -> String:
	return "" if game.equipment.get_equipment(side+"socket_fork")._done("cup_up") else "Turn the saddle"

func retention_error(_uid: String = "") -> String:
	var crane: Node = game.equipment.get_equipment("service_crane")
	if crane.fastener_slots.size()-crane.hardware_count()==1:
		return preload("res://scripts/hoist_hold.gd").WORDS[1]
	return ""

func release_error(_uid: String = "") -> String:
	if game.model.assemblies[ID].parent!=side+"chest_turn" or game.model.milestone(side+"chest_turn","cup_set"):return ""
	var remaining := retention_error()
	return "Fasten the cup" if remaining.is_empty() else remaining

func _started(model: AssemblyModel) -> bool:
	return not screws.is_empty() and not str(model.assemblies[ID].slots[screws[0]]).is_empty()

func controls() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	if _where()!=BED or not _started(game.model) or game.model.milestone(ID,"ready"):return result
	var body: Node3D = game.runtime.node(ID)
	for mesh in body.get_children():
		if not mesh is MeshInstance3D or mesh.get_meta("slot_id","")!=screws[0]:continue
		result.append(control_entry(mesh,"tighten","Rim screws",.07,{"input":"drag","drag_verb":"Tighten",
			"on_work":true,"on_build":ID,"outline":true,"allowed":[body],
			"point":mesh.global_position+Vector3.DOWN*.075}))
		break
	return result

func action_error(action: String) -> String:
	if action!="tighten" or _where()!=BED or not _started(game.model):return "Fit a rim screw"
	return Copy.new(game,screws.slice(1)).shortage(ID)

func drag(action: String, motion: Vector2, reset := false) -> void:
	if reset or game.model.milestone(ID,"ready") or not action_error(action).is_empty():return
	# Each turn of the wrench seats another screw. Keep the original
	# screw as the grip so the hand stays on it across a save.
	var next := minf(1.0,stroke+motion.length()/280)
	var count := floori(next*(screws.size()-1))
	if count>floori(stroke*(screws.size()-1)):
		var error := Copy.new(game,screws.slice(1,count+1)).complete(ID)
		if not error.is_empty():return
	stroke = 0.0 if next>=1.0 else next

func work(owner: String, command: String) -> void:
	if owner!=ID or command!="tighten" or not _started(game.model):return
	stroke = 0
	if not game.model.milestone(ID,"ready"):Copy.new(game,screws.slice(1)).complete(ID)

const MANUAL_COMMANDS = ["tighten"]
func manual_commands() -> Array:return MANUAL_COMMANDS
func command_label(_action: String, _task: String = "") -> String:return "Tighten the rim screws"
func manual_effect(_objective: Dictionary) -> Dictionary:return {"unproven":true}
func manual_state() -> Dictionary:return {"landed":_where()==BED,"closed":game.model.milestone(ID,"ready")}
func manual_proves(condition: Dictionary) -> bool:
	return condition.get("turned","")=="tighten" and game.model.milestone(ID,"ready")

func manual_control_entries(_objective: Dictionary) -> Array[Dictionary]:return controls()
func capture() -> Dictionary:return {"stroke":stroke}
func validate(data: Variant, candidate: AssemblyModel = null, _world: Dictionary = {}) -> Array[String]:
	var bad: Array[String] = ["Invalid rim screw travel."]
	if not data is Dictionary or data.size()!=1 or not typeof(data.get("stroke")) in [TYPE_INT,TYPE_FLOAT]:return bad
	if not is_finite(data.stroke) or data.stroke<0 or data.stroke>=1:return bad
	var model: AssemblyModel = candidate if candidate!=null else game.model
	if data.stroke>0 and (not _started(model) or model.milestone(ID,"ready") or model.assemblies[ID].location!=BED):return bad
	return []

func apply(data: Dictionary) -> void:
	stroke = 0.0 if game.model.milestone(ID,"ready") else data.stroke
	_sync()
