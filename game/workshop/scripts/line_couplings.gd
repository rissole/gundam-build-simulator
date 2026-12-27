extends "res://scripts/equipment.gd"
## What the player joins by hand at the ends of the left leg's pipes, hoses and
## harness (leg-armour.json `couplings`, tools/author_leg_armour.py). A fitted run
## stands with its ends undone, each drawn here a little way back (`back`):
## - "nut": a union nut, wound like the rigs' hand wheels (rig_controls.gd, "wheel"): E held, the
##   mouse circled, one circle one turn, clockwise on and the other way off. Let go, it stays;
## - "push": a hose end pushed onto its valve until it clicks (E, and E to pull it off);
## - "plug": a sensor lead's plug, the same;
## - "ring": the harness connector's collar, a quarter turn (E).
const Codec = preload("res://scripts/pose_codec.gd")
const VisualModels = preload("res://scripts/visual_models.gd")
const EquipmentButton = preload("res://scripts/equipment_button.gd")
const RigSounds = preload("res://scripts/rig_sounds.gd")
const STROKE := .18 # seconds, for a push or a quarter turn
const RING_PX := 26.0 # the hand's circle round a nut, on screen: a nut itself is a dozen pixels wide
const VERBS := {"nut":["Tighten","Loosen"],"push":["Push on","Pull off"],"plug":["Plug in","Unplug"],"ring":["Turn","Turn back"]}
const JOIN := {"nut":"Tighten","push":"Push on","plug":"Plug in","ring":"Turn"}
const PART := {"nut":"Loosen","push":"Pull off","plug":"Unplug","ring":"Turn back"}
var specs: Dictionary = {}
var made: Dictionary = {}
var nodes: Dictionary = {}
var branches: Dictionary = {}
var engine:=preload("res://scripts/engine_service_ends.gd").new()
## 0 undone to 1 home, as drawn. A nut is made only when it is home.
var drawn: Dictionary = {}
var held := ""
var wound := 0.0
var heading := INF
var pending := Vector2.ZERO
var idle := 0.0
var spent := false
## The held nut was home when taken in hand: what the prompt offers until E is let go.
var was_made := false
## Where the hand is round the nut, in radians clockwise from the top; it circles by itself until the
## mouse first moves, to show what to do.
var hand := 0.0
var shown := false
var rate := 0.0

func setup(workshop: Node3D, definitions: Dictionary) -> void:
	game=workshop;equipment_id="line_couplings";specs=definitions
	var data: Dictionary=VisualModels.registry()
	for id in specs:
		var spec: Dictionary=specs[id]
		made[id]=false;drawn[id]=0.0
		var root:=Node3D.new();root.name="Coupling_"+id
		game.runtime.node(spec.owner).add_child(root)
		var visual:=MeshInstance3D.new();visual.name="End"
		var model: Dictionary=engine.model(data,spec) if spec.get("engine_service",false) else VisualModels.model_node(data,spec.model,spec.node)
		visual.mesh=VisualModels.finished_mesh(model.mesh)
		root.add_child(visual)
		var source: Dictionary=game.source[game.model.slot_definition(spec.owner,spec.slot).pose_source]
		nodes[id]={"root":root,"end":visual,"home":source.transform.affine_inverse()*model.transform,"into":source.transform.affine_inverse()}
		if spec.get("engine_service",false):nodes[id].model=model
		var voice:=AudioStreamPlayer3D.new();voice.unit_size=4;voice.max_distance=30;visual.add_child(voice)
		nodes[id].voice=voice
		if spec.kind=="nut":EquipmentButton.set_hold_handler(visual,_hold.bind(id))
	# The trunk stays on its clamps. Seating the knee crossover routes
	# the shin branch into the turret and frees the upper igniter lead.
	if specs.has("shin_collar"):
		var source: Dictionary=game.source["LG-512__001"]
		for piece in ["hank","x","ign_u_wait"]:
			var parked: bool=piece=="hank"
			var model:=VisualModels.model_node(data,"shin-services-parked" if parked else "shin-services",("LG-512__001_parked." if parked else "LG-512__001.")+piece)
			var visual:=MeshInstance3D.new();visual.name="Shin_"+piece
			visual.mesh=VisualModels.finished_mesh(model.mesh,source.transform.affine_inverse()*model.transform)
			game.runtime.node("left_leg").add_child(visual)
			branches[piece]=visual
	game.model.changed.connect(sync)
	sync()

func fitted(id: String, model: AssemblyModel = null) -> bool:
	var m: AssemblyModel=game.model if model==null else model
	var spec: Dictionary=specs[id]
	return not str(m.assemblies[spec.owner].slots[spec.slot]).is_empty() and (not spec.has("milestone") or m.milestone(spec.owner,spec.milestone))

func sync() -> void:
	for piece in branches:
		branches[piece].transform=game.runtime.local_slot_pose("left_leg","harness")
		branches[piece].visible=not game.model.assemblies.left_leg.slots.harness.is_empty() and (piece=="hank")!=fitted("shin_collar")
		if piece=="ign_u_wait" and fitted("upper_igniter"):branches[piece].visible=false
	for id in specs:
		if not fitted(id) and (made[id] or drawn[id]>0):made[id]=false;drawn[id]=0.0
		nodes[id].root.visible=fitted(id)
		nodes[id].root.transform=game.runtime.local_slot_pose(specs[id].owner,specs[id].slot)
		_draw_end(id)

func _draw_end(id: String) -> void:
	if specs[id].get("engine_service",false):
		var node: Dictionary=nodes[id]
		node.root.visible=fitted(id) and (not specs[id].has("after") or made[specs[id].after])
		if not node.root.visible:return
		node.end.mesh=engine.stroke(id,specs[id],node.model,drawn[id])
		node.end.transform=node.home
		return
	var spec: Dictionary=specs[id];var axis:=AssemblyRuntime.vec(spec.axis);var left: float=1.0-drawn[id]
	var middle: Vector3=nodes[id].into*AssemblyRuntime.vec(spec.middle)
	var turn:=Basis(axis,left*float(spec.get("turn",0.0))*TAU)
	nodes[id].end.transform=Transform3D(Basis.IDENTITY,middle+AssemblyRuntime.vec(spec.back)*left)*Transform3D(turn,Vector3.ZERO)*Transform3D(Basis.IDENTITY,-middle)*nodes[id].home

func physics(delta: float) -> void:
	for id in specs:
		if specs[id].kind=="nut":continue # it stays where the hand left it
		var goal: float=1.0 if made[id] else 0.0
		if drawn[id]==goal:continue
		drawn[id]=move_toward(drawn[id],goal,delta/STROKE)
		_draw_end(id)

func point(id: String) -> Vector3:
	var aim:=AssemblyRuntime.vec(specs[id].aim)
	if made[id] and specs[id].has("seated_aim"):aim=AssemblyRuntime.vec(specs[id].seated_aim)
	if id=="lower_block":aim-=engine.PARKED*float(drawn[id])
	return nodes[id].root.global_transform*(nodes[id].into*aim)

func _covered(id: String, model: AssemblyModel) -> bool:
	var spec: Dictionary=specs[id]
	if not spec.has("covered_by"):return false
	var covers: Array=spec.covered_by if spec.covered_by is Array else [spec.covered_by]
	return covers.any(func(sid):return not model.assemblies[spec.owner].slots[sid].is_empty())

func controls() -> Array[Dictionary]:
	var result: Array[Dictionary]=[]
	for id in specs:
		var spec: Dictionary=specs[id];var on: bool=was_made if id==held else made[id]
		if spec.has("after") and not made[spec.after]:continue
		if id=="lower_block" and made.lower_igniter:continue
		if not fitted(id) or _covered(id,game.model) or not str(game.model.assemblies[spec.owner].parent).is_empty():continue
		var extra:={"point":point(id),"on_work":true,"verb":VERBS[spec.kind][int(on)],"allowed":([spec.owner]+game.runtime.descendants(spec.owner)).map(func(at):return game.runtime.node(at)).filter(func(node):return node!=null)}
		if spec.kind=="nut":extra.merge({"input":"spin","drag_target":self})
		result.append(control_entry(nodes[id].end,id,str(spec.label),.03,extra))
	return result

func action_error(action: String) -> String:
	if not specs.has(action):return "Unknown coupling."
	if action=="upper_igniter" and engine.guiding():return "Wait for the upper feed hoses to seat."
	if specs[action].get("engine_service",false) and not fitted(action):
		return "Fit the upper engine feed hoses first." if action=="upper_igniter" else "Bolt down the lower engine first."
	if action=="lower_block" and made.lower_igniter:return "Unplug the lower igniter first."
	if action=="lower_igniter" and not made.lower_block:return "Push the lower coupling block home first."
	if _covered(action,game.model):return "Leave the %s connected."%str(specs[action].label).to_lower()
	if game.paused:return "Resume before working the pipes."
	var gate:=_pose_error(action)
	return gate if not gate.is_empty() else game.hands.error(equipment_id)

## What the leg rig must do before this end can be worked.
func _pose_error(id: String) -> String:
	var spec: Dictionary=specs[id];var rail=game.equipment.get_equipment("leg_rail")
	if rail==null or rail.active_assembly!=spec.owner or not rail.at_station():return "Return the leg rig to its build station first."
	if rail.moving:return "Wait for the leg rig to stop."
	# The hose ends and leads show from the floor, the leg as it lies when built; the rest where their run goes on.
	return rail.lower_next() if spec.get("front_up",false) else game.equipment.slot_state_error(spec.owner,spec.slot)

## Of these ends, the first that can be worked as the leg lies, by name; if none can, what comes first.
func _name_next(ids: Array, verbs: Dictionary) -> String:
	for id in ids:
		if _pose_error(id).is_empty():return "%s the %s first."%[verbs[specs[id].kind],str(specs[id].label).to_lower()]
	return _pose_error(ids[0])

func request(action: String) -> String:
	var error:=action_error(action)
	if not error.is_empty():return error
	made[action]=not made[action]
	if action=="lower_block":_draw_end("lower_igniter")
	if specs[action].kind=="nut":drawn[action]=1.0 if made[action] else 0.0;_draw_end(action)
	_play(action,"clunk" if made[action] else "clack")
	return ""

func _play(id: String, sound: String, volume: float = 0.0) -> void:
	var voice: AudioStreamPlayer3D=nodes[id].voice
	voice.stream=RigSounds.stream(sound);voice.volume_db=volume;voice.play()

# --- a union nut, by the hand wheels' gesture (rig_controls.gd `drag` and `_wheel_tick`).
func _hold(on: bool, delta: float, id: String) -> void:
	if not on:
		if held==id:held="";spent=false;_show_hand(id)
		return
	if held.is_empty():
		if not action_error(id).is_empty():return
		held=id;wound=0.0;heading=INF;pending=Vector2.ZERO;idle=0.0;rate=0.0;hand=0.0;shown=false;spent=false;was_made=made[id]
	if held!=id or spent:return
	if game.camera.global_position.distance_to(point(id))>float(game.REACH)+.2:spent=true;_show_hand(id);return
	# A sixth of a second without circling starts a fresh gesture.
	idle+=delta
	if idle>.16:heading=INF;pending=Vector2.ZERO
	var turn:=wound;wound=0.0
	# Until the mouse moves, the hand goes round the way the nut has to go, a turn in a second and a half.
	hand+=turn if shown else (-1.0 if was_made else 1.0)*delta*TAU/1.5
	_show_hand(id)
	# Faster than a turn a second gears up, to 4x at 2.5 turns a second.
	rate=lerpf(rate,absf(turn)/maxf(delta,.001)/TAU,clampf(delta*8,0,1))
	if turn==0.0:return
	var turns: float=float(specs[id].turn);var before: float=drawn[id]
	drawn[id]=clampf(before+turn*(1.0+3.0*clampf((rate-1.0)/1.5,0,1))/TAU/turns,0.0,1.0)
	_draw_end(id)
	made[id]=drawn[id]==1.0
	if drawn[id]!=before and drawn[id] in [0.0,1.0]:spent=true;_show_hand(id);_play(id,"clunk")
	elif floori(before*turns*8)!=floori(drawn[id]*turns*8):_play(id,"tick",-2)

func drag(_action: String, motion: Vector2, _reset: bool = false) -> void:
	if held.is_empty() or spent:return
	idle=0.0;pending+=motion
	if pending.length()<2.0:return
	var now:=pending.angle();pending=Vector2.ZERO;shown=true
	if heading!=INF:
		var turned:=wrapf(now-heading,-PI,PI)
		if absf(turned)<deg_to_rad(120.0):wound+=turned
	heading=now

## The grip ring, circling the nut as the hand turns it.
func _show_hand(id: String) -> void:
	if game.get("hud")==null or not game.hud.has_method("show_grip"):return
	var spec: Dictionary=specs[id]
	var at: Vector3=nodes[id].root.global_transform*(nodes[id].into*AssemblyRuntime.vec(spec.middle)+AssemblyRuntime.vec(spec.back)*(1.0-drawn[id]))
	var off: bool=held!=id or spent or game.camera.is_position_behind(at)
	game.hud.show_grip(Vector2(-1,-1) if off else game.camera.unproject_position(at)+Vector2.UP.rotated(hand)*RING_PX)

## Names the end still to join, for a part that waits for them all.
func gate_refusal(reason: String) -> String:
	var open: Array=specs.keys().filter(func(id):return fitted(id) and not made[id])
	# The two rear-up covers wait only for the connections worked up
	# there. Keep the rig's own refusal until the leg is in position.
	if reason=="Roll the leg rear up first.":
		var rail=game.equipment.get_equipment("leg_rail")
		if not rail.gate_refusal(reason).is_empty():return reason
		open=open.filter(func(id):return not specs[id].get("front_up",false))
		if open.is_empty():return reason
		var spec: Dictionary=specs[open[0]]
		return "%s the %s first."%[JOIN[spec.kind],str(spec.label).to_lower()]
	return reason if open.is_empty() else _name_next(open,JOIN)

func open_error(owner: String) -> String:
	for id in specs:
		if specs[id].owner==owner and not made[id]:return "%s the %s first."%[JOIN[specs[id].kind],str(specs[id].label).to_lower()]
	return ""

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
func manual_by_hand(_objective: Dictionary) -> bool:return true
func manual_control_actions(objective: Dictionary) -> Array:return _of(str(objective.get("command",""))).filter(func(id):return not made[id])
func action_effect(action: String) -> Dictionary:
	return {specs[action].group:_count(specs[action].group)+(-1 if made[action] else 1)} if specs.has(action) else {}

func capture() -> Dictionary:return {"version":1,"made":made.duplicate()}

func validate(data: Variant, candidate: AssemblyModel = null, _world: Dictionary = {}) -> Array[String]:
	if not Codec.same_keys(data,["version","made"]) or data.version!=1 or not Codec.same_keys(data.made,specs.keys()):return ["Invalid pipe coupling snapshot."]
	for id in specs:
		if not data.made[id] is bool:return ["Invalid pipe coupling state."]
		if specs[id].has("after") and data.made[id] and not data.made[specs[id].after]:return ["Seat the lower coupling block before connecting the igniter."]
		if not data.made[id] and _covered(id,game.model if candidate==null else candidate):return ["A covered coupling is loose."]
		if data.made[id] and not fitted(id,game.model if candidate==null else candidate):return ["A made coupling has no pipe."]
	return []

func apply(data: Dictionary) -> void:
	made=data.made.duplicate()
	for id in specs:drawn[id]=1.0 if made[id] else 0.0
	sync()
