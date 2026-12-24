extends "res://scripts/equipment.gd"
## The small latch on each of the left shin's harness clamps
## (leg-wiring.json `latches`, tools/author_leg_wiring.py). Bolted down, a clamp
## is shut by hand: aim at its latch and press E, and the same way open again.
## Each fitted clamp shows its body alone; the latch is drawn here, so it swings.
const Codec = preload("res://scripts/pose_codec.gd")
const VisualModels = preload("res://scripts/visual_models.gd")
const MANUAL_COMMANDS := ["shut"]
const SWING := .16 # seconds, for the whole swing
var specs: Dictionary = {}
var shut: Dictionary = {}
var nodes: Dictionary = {}
## 0 open to 1 shut: drawing only, the state is `shut`.
var drawn: Dictionary = {}

func setup(workshop: Node3D, definitions: Dictionary) -> void:
	game=workshop;equipment_id="shin_latches";specs=definitions
	var data: Dictionary=VisualModels.registry()
	for id in specs:
		var spec: Dictionary=specs[id]
		shut[id]=false;drawn[id]=0.0
		var root:=Node3D.new();root.name="Latch_"+id
		game.runtime.node(spec.owner).add_child(root)
		var visual:=MeshInstance3D.new();visual.name="Lever"
		var model: Dictionary=VisualModels.model_node(data,spec.model,spec.node)
		visual.mesh=VisualModels.finished_mesh(model.mesh)
		root.add_child(visual)
		var source: Dictionary=game.source[game.model.slot_definition(spec.owner,spec.slot).pose_source]
		nodes[id]={"root":root,"lever":visual,"home":source.transform.affine_inverse()*model.transform}
	game.model.changed.connect(sync)
	sync()

func fitted(id: String, model: AssemblyModel = null) -> bool:
	var m: AssemblyModel=game.model if model==null else model
	return not str(m.assemblies[specs[id].owner].slots[specs[id].slot]).is_empty()

func bolted(id: String, model: AssemblyModel = null) -> bool:
	var m: AssemblyModel=game.model if model==null else model
	return not str(m.assemblies[specs[id].owner].slots[specs[id].bolt]).is_empty()

func sync() -> void:
	for id in specs:
		nodes[id].root.visible=fitted(id)
		nodes[id].root.transform=game.runtime.local_slot_pose(specs[id].owner,specs[id].slot)
		_draw_latch(id)

func _draw_latch(id: String) -> void:
	var pivot:=AssemblyRuntime.vec(specs[id].pivot)
	var turn:=Basis(AssemblyRuntime.vec(specs[id].axis).normalized(),deg_to_rad(float(specs[id].open_deg))*(1-ease(drawn[id],2.0)))
	nodes[id].lever.transform=Transform3D(Basis.IDENTITY,pivot)*Transform3D(turn,Vector3.ZERO)*Transform3D(Basis.IDENTITY,-pivot)*nodes[id].home

func physics(delta: float) -> void:
	for id in specs:
		var goal: float=1.0 if shut[id] else 0.0
		if drawn[id]==goal:continue
		drawn[id]=move_toward(drawn[id],goal,delta/SWING)
		_draw_latch(id)

func latch_point(id: String) -> Vector3:
	return nodes[id].lever.global_transform*nodes[id].lever.mesh.get_aabb().get_center()

func _leg_bodies(owner: String) -> Array:
	return ([owner]+game.runtime.descendants(owner)).map(func(id):return game.runtime.node(id)).filter(func(node):return node!=null)

func controls() -> Array[Dictionary]:
	var result: Array[Dictionary]=[]
	for id in specs:
		if not fitted(id) or not str(game.model.assemblies[specs[id].owner].parent).is_empty():continue
		result.append(control_entry(nodes[id].lever,id,"Harness clamp latch: "+("Open" if shut[id] else "Close"),.045,
			{"point":latch_point(id),"on_work":true,"allowed":_leg_bodies(specs[id].owner)}))
	return result

func action_error(action: String) -> String:
	if not specs.has(action):return "Unknown latch."
	if game.paused:return "Resume before working the latch."
	var rail=game.equipment.get_equipment("leg_rail")
	if rail==null or rail.active_assembly!=specs[action].owner:return "Return the leg rig to its build station first."
	# Like the braces, a latch works on the lying leg in its leg clamps or held by its ends.
	if not rail.supports_construction(specs[action].owner):
		return rail.lower_next() if rail.at_station() and not rail.moving and not rail.lower_next().is_empty() else "Return the leg rig to its build station first."
	if not bolted(action):return "Bolt the harness clamp down first."
	return game.hands.error(equipment_id)

func request(action: String) -> String:
	var error:=action_error(action)
	if not error.is_empty():return error
	shut[action]=not shut[action];return ""

func open_error(owner: String) -> String:
	for id in specs:
		if specs[id].owner==owner and not shut[id]:return "Close every harness clamp latch on the shin first."
	return ""

func undo(owner: String) -> Dictionary:
	var history: Array=game.model.assemblies[owner].history
	if history.is_empty():return {"handled":false,"error":""}
	for id in specs:
		if specs[id].owner==owner and shut[id] and history.back().slot in specs[id].protected_slots:return {"handled":true,"error":"Open the harness clamp's latch first."}
	return {"handled":false,"error":""}

func _shut_count() -> int:return shut.values().count(true)
func manual_commands() -> Array:return MANUAL_COMMANDS
func command_label(_action: String, _task: String = "") -> String:return "Snap the latches shut"
func manual_subject(_objective: Dictionary) -> String:return "harness clamp"
func manual_state() -> Dictionary:return {"shut":_shut_count()}
func manual_effect(objective: Dictionary) -> Dictionary:return {"shut":specs.size()} if objective.get("command","")=="shut" else {}
func manual_count(objective: Dictionary) -> Vector2i:return Vector2i(_shut_count(),specs.size()) if objective.get("command","")=="shut" else Vector2i(-1,-1)
func manual_control_actions(_objective: Dictionary) -> Array:return specs.keys().filter(func(id):return not shut[id])
func action_effect(action: String) -> Dictionary:
	return {"shut":_shut_count()+(-1 if shut[action] else 1)} if specs.has(action) else {}

func capture() -> Dictionary:return {"version":1,"shut":shut.duplicate()}

func validate(data: Variant, candidate: AssemblyModel = null, _world: Dictionary = {}) -> Array[String]:
	if not Codec.same_keys(data,["version","shut"]) or data.version!=1 or not Codec.same_keys(data.shut,specs.keys()):return ["Invalid harness latch snapshot."]
	var model: AssemblyModel=game.model if candidate==null else candidate
	for id in specs:
		if not data.shut[id] is bool:return ["Invalid harness latch state."]
		if data.shut[id] and not bolted(id,model):return ["A shut harness latch has no bolted clamp."]
		if not data.shut[id] and not str(model.assemblies[specs[id].owner].parent).is_empty():return ["A docked leg has an open harness latch."]
	return []

func apply(data: Dictionary) -> void:
	shut=data.shut.duplicate()
	for id in specs:drawn[id]=1.0 if shut[id] else 0.0
	sync()
