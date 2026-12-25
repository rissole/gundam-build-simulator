extends "res://scripts/equipment.gd"
## What the player joins by hand at the ends of the left leg's pipes, hoses and
## harness (leg-armour.json `couplings`, tools/author_leg_armour.py). A fitted run
## stands with its ends undone, each drawn here a little way back along its axis:
## - "nut": a union nut, wound home with E held and the mouse circled, and off again;
## - "push": a hose end pushed onto its valve until it clicks (E, and E to pull it off);
## - "plug": a sensor lead's plug, the same;
## - "ring": the harness connector's collar, a quarter turn (E).
const Codec = preload("res://scripts/pose_codec.gd")
const VisualModels = preload("res://scripts/visual_models.gd")
const EquipmentButton = preload("res://scripts/equipment_button.gd")
const STROKE := .18 # seconds, for a push or a quarter turn
const NUT_TURNS := 1.5 # of the mouse, all the way on
const VERBS := {"nut":["Tighten","Loosen"],"push":["Push on","Pull off"],"plug":["Plug in","Unplug"],"ring":["Turn","Turn back"]}
var specs: Dictionary = {}
var made: Dictionary = {}
var nodes: Dictionary = {}
## 0 undone to 1 home. A nut's is where the hand has wound it; the rest are drawing only.
var drawn: Dictionary = {}
var held := ""
var wound := 0.0
var heading := INF
var pending := Vector2.ZERO
var idle := 0.0
var spent := false

func setup(workshop: Node3D, definitions: Dictionary) -> void:
	game=workshop;equipment_id="line_couplings";specs=definitions
	var data: Dictionary=VisualModels.registry()
	for id in specs:
		var spec: Dictionary=specs[id]
		made[id]=false;drawn[id]=0.0
		var root:=Node3D.new();root.name="Coupling_"+id
		game.runtime.node(spec.owner).add_child(root)
		var visual:=MeshInstance3D.new();visual.name="End"
		var model: Dictionary=VisualModels.model_node(data,spec.model,spec.node)
		visual.mesh=VisualModels.finished_mesh(model.mesh)
		root.add_child(visual)
		var source: Dictionary=game.source[game.model.slot_definition(spec.owner,spec.slot).pose_source]
		nodes[id]={"root":root,"end":visual,"home":source.transform.affine_inverse()*model.transform,"into":source.transform.affine_inverse()}
		if spec.kind=="nut":EquipmentButton.set_hold_handler(visual,_hold.bind(id))
	game.model.changed.connect(sync)
	sync()

func fitted(id: String, model: AssemblyModel = null) -> bool:
	var m: AssemblyModel=game.model if model==null else model
	return not str(m.assemblies[specs[id].owner].slots[specs[id].slot]).is_empty()

func sync() -> void:
	for id in specs:
		if not fitted(id) and (made[id] or drawn[id]>0):made[id]=false;drawn[id]=0.0
		nodes[id].root.visible=fitted(id)
		nodes[id].root.transform=game.runtime.local_slot_pose(specs[id].owner,specs[id].slot)
		_draw_end(id)

func _draw_end(id: String) -> void:
	var spec: Dictionary=specs[id];var axis:=AssemblyRuntime.vec(spec.axis);var left: float=1.0-drawn[id]
	var middle: Vector3=nodes[id].into*AssemblyRuntime.vec(spec.middle)
	var turn:=Basis(axis,left*float(spec.get("turn",0.0))*TAU)
	nodes[id].end.transform=Transform3D(Basis.IDENTITY,middle+axis*float(spec.back)*left)*Transform3D(turn,Vector3.ZERO)*Transform3D(Basis.IDENTITY,-middle)*nodes[id].home

func physics(delta: float) -> void:
	for id in specs:
		if id==held:continue
		var goal: float=1.0 if made[id] else 0.0
		if drawn[id]==goal:continue
		drawn[id]=move_toward(drawn[id],goal,delta/STROKE)
		_draw_end(id)

func point(id: String) -> Vector3:
	return nodes[id].root.global_transform*(nodes[id].into*AssemblyRuntime.vec(specs[id].aim))

func controls() -> Array[Dictionary]:
	var result: Array[Dictionary]=[]
	for id in specs:
		var spec: Dictionary=specs[id]
		if not fitted(id) or not str(game.model.assemblies[spec.owner].parent).is_empty():continue
		var extra:={"point":point(id),"on_work":true,"allowed":([spec.owner]+game.runtime.descendants(spec.owner)).map(func(at):return game.runtime.node(at)).filter(func(node):return node!=null)}
		if spec.kind=="nut":extra.merge({"input":"spin","drag_target":self,"verb":VERBS.nut[int(made[id])]})
		result.append(control_entry(nodes[id].end,id,str(spec.label)+": "+str(VERBS[spec.kind][int(made[id])]),.03,extra))
	return result

func action_error(action: String) -> String:
	if not specs.has(action):return "Unknown coupling."
	if game.paused:return "Resume before working the pipes."
	var spec: Dictionary=specs[action]
	var rail=game.equipment.get_equipment("leg_rail")
	if rail==null or rail.active_assembly!=spec.owner or not rail.at_station() or rail.moving:return "Return the leg rig to its build station first."
	var gate: String=game.equipment.slot_state_error(spec.owner,spec.slot)
	if not gate.is_empty():return gate
	return game.hands.error(equipment_id)

func request(action: String) -> String:
	var error:=action_error(action)
	if not error.is_empty():return error
	made[action]=not made[action]
	if specs[action].kind=="nut":drawn[action]=1.0 if made[action] else 0.0;_draw_end(action)
	return ""

# --- a union nut: E held, and one circle of the mouse is one turn, as on a hand wheel.
func _hold(on: bool, delta: float, id: String) -> void:
	if not on:
		if held==id:held="";spent=false
		return
	if held.is_empty():
		if not action_error(id).is_empty():return
		held=id;wound=0.0;heading=INF;pending=Vector2.ZERO;spent=false
	if held!=id or spent:return
	if game.camera.global_position.distance_to(point(id))>float(game.REACH)+.2:spent=true;return
	idle+=delta
	if idle>.16:heading=INF;pending=Vector2.ZERO
	if wound==0.0:return
	var on_way: bool=not made[id]
	# Either way round winds it: the nut knows which way it has to go.
	drawn[id]=clampf(drawn[id]+(1.0 if on_way else -1.0)*absf(wound)/TAU/NUT_TURNS,0.0,1.0);wound=0.0
	_draw_end(id)
	if drawn[id]==(1.0 if on_way else 0.0):made[id]=on_way;spent=true

func drag(_action: String, motion: Vector2, _reset: bool = false) -> void:
	if held.is_empty() or spent:return
	idle=0.0;pending+=motion
	if pending.length()<2.0:return
	var now:=pending.angle();pending=Vector2.ZERO
	if heading!=INF:
		var turned:=wrapf(now-heading,-PI,PI)
		if absf(turned)<deg_to_rad(120.0):wound+=turned
	heading=now

func open_error(owner: String) -> String:
	for id in specs:
		if specs[id].owner==owner and not made[id]:return "%s the %s first."%[{"nut":"Tighten","push":"Push on","plug":"Plug in","ring":"Turn"}[specs[id].kind],str(specs[id].label).to_lower()]
	return ""

func undo(owner: String) -> Dictionary:
	var history: Array=game.model.assemblies[owner].history
	if history.is_empty():return {"handled":false,"error":""}
	for id in specs:
		if specs[id].owner==owner and made[id] and history.back().slot==specs[id].slot:
			return {"handled":true,"error":"%s the %s first."%[{"nut":"Loosen","push":"Pull off","plug":"Unplug","ring":"Turn back"}[specs[id].kind],str(specs[id].label).to_lower()]}
	return {"handled":false,"error":""}

func _of(command: String) -> Array:return specs.keys().filter(func(id):return specs[id].group==command)
func _count(command: String) -> int:return _of(command).filter(func(id):return made[id]).size()
func manual_commands() -> Array:
	var out: Array=[]
	for id in specs:
		if not out.has(specs[id].group):out.append(specs[id].group)
	return out
func command_label(action: String, _task: String = "") -> String:
	var ids:=_of(action)
	return "" if ids.is_empty() else str(specs[ids[0]].row)
func manual_subject(objective: Dictionary) -> String:
	var ids:=_of(str(objective.get("command","")))
	return "" if ids.is_empty() else str(specs[ids[0]].label).to_lower()
func manual_state() -> Dictionary:
	var out:={}
	for command in manual_commands():out[command]=_count(command)
	return out
func manual_effect(objective: Dictionary) -> Dictionary:
	var command:=str(objective.get("command",""))
	return {command:_of(command).size()} if not _of(command).is_empty() else {}
func manual_count(objective: Dictionary) -> Vector2i:
	var command:=str(objective.get("command",""));var ids:=_of(command)
	return Vector2i(-1,-1) if ids.is_empty() else Vector2i(_count(command),ids.size())
func manual_control_actions(objective: Dictionary) -> Array:return _of(str(objective.get("command",""))).filter(func(id):return not made[id])
func action_effect(action: String) -> Dictionary:
	return {specs[action].group:_count(specs[action].group)+(-1 if made[action] else 1)} if specs.has(action) else {}

func capture() -> Dictionary:return {"version":1,"made":made.duplicate()}

func validate(data: Variant, candidate: AssemblyModel = null, _world: Dictionary = {}) -> Array[String]:
	if not Codec.same_keys(data,["version","made"]) or data.version!=1 or not Codec.same_keys(data.made,specs.keys()):return ["Invalid pipe coupling snapshot."]
	for id in specs:
		if not data.made[id] is bool:return ["Invalid pipe coupling state."]
		if data.made[id] and not fitted(id,game.model if candidate==null else candidate):return ["A made coupling has no pipe."]
	return []

func apply(data: Dictionary) -> void:
	made=data.made.duplicate()
	for id in specs:drawn[id]=1.0 if made[id] else 0.0
	sync()
