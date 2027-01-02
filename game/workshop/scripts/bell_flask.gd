extends Node3D
## The flask and vent are a single service tool. Take it from the platform
## rail, hold the neck to pour, then watch both heads come clear of the ports.
const Shape = preload("res://scripts/rig_kit_shape.gd")
const HoldButton = preload("res://scripts/equipment_button.gd")
const Target = preload("res://scripts/rig_target.gd")
const Marker = preload("res://scripts/manual_cue_marker.gd")
const Refusal = preload("res://scripts/refusal.gd")
const INLET := "BP-269__001"
const VENT := "BP-269__002"
const VALVE := "BP-270__001"
var inlet := INLET
var vent_id := VENT
var valve := VALVE
const FINISH := "Finish filling the bell"
const FLOW := 4.0
const TIP := -PI/3
const NECK := Vector3(0,.049,0)
const PIVOT := Vector3(0,.107,0)
const RETURN := Vector3(.082,.075,0)
var table: Node
var bell: String
# Setup precedes registration. Resolve the deck only when the tool is in use.
var platform: Node:
	get:return table.game.equipment.get_equipment("mobile_platform")
var holder: MeshInstance3D
var head: Node3D
var neck: MeshInstance3D
var vent: MeshInstance3D
var hose: MeshInstance3D
var liquid: MeshInstance3D
var bubbles: MeshInstance3D
var pilot: MeshInstance3D
var seconds := 0.0
var captive := false
var filled: bool:
	get:return seconds==FLOW and not captive
var travel := 0.0
var tip := 0.0
var clear_time := 0.0
var held := false

func setup(machine: Node, id: String) -> void:
	table = machine
	bell = id
	if id=="booster_bell_2":
		inlet = "BP-269__003"
		vent_id = "BP-269__004"
		valve = "BP-270__002"
	_make_tool()
	HoldButton.set_hold_handler(neck,_hold)
	visible = false

func _make_tool() -> void:
	var bracket := Shape.new()
	bracket.box(Transform3D(Basis.IDENTITY,Vector3(0,-.013,-.065)),Vector3(.11,.026,.21),"slate")
	for side in [-1,1]:
		bracket.box(Transform3D(Basis.IDENTITY,Vector3(0,-.061,.041*side)),Vector3(.07,.07,.012),"steel")
		bracket.box(Transform3D(Basis.IDENTITY,Vector3(.033*side,.020,0)),Vector3(.012,.04,.045),"yellow")
	holder = bracket.commit(self,"RailClip")
	head = Node3D.new()
	add_child(head)
	var coupling := Shape.new()
	coupling.rod(Vector3.ZERO,PIVOT,.014,"steel",16)
	coupling.rod(Vector3.ZERO,Vector3.UP*.023,.024,"gunmetal",16)
	coupling.rod(PIVOT-Vector3.RIGHT*.03,PIVOT+Vector3.RIGHT*.03,.02,"yellow",16)
	coupling.rod(Vector3.UP*.075,RETURN,.011,"bronze")
	coupling.rod(RETURN,RETURN+Vector3.UP*.024,.021,"gunmetal")
	coupling.rod(RETURN+Vector3.UP*.153,RETURN+Vector3.UP*.171,.021,"gunmetal")
	coupling.commit(head,"FillHead")
	var bottle := Shape.new()
	bottle.rod(Vector3.ZERO,Vector3.UP*.105,.020,"gunmetal",16)
	for y in [.022,.078]:bottle.rod(Vector3.UP*y,Vector3.UP*(y+.009),.024,"yellow",16)
	bottle.rod(Vector3.UP*.095,Vector3.UP*.244,.048,"slate",24)
	bottle.rod(Vector3.UP*.11,Vector3.UP*.125,.049,"steel",24)
	bottle.rod(Vector3.UP*.23,Vector3.UP*.244,.050,"steel",24)
	neck = bottle.commit(head,"Flask")
	neck.position = PIVOT
	var outlet := Shape.new()
	outlet.rod(Vector3.ZERO,Vector3.UP*.075,.013,"steel")
	outlet.rod(Vector3.ZERO,Vector3.UP*.023,.024,"gunmetal")
	outlet.rod(Vector3.UP*.075,RETURN,.010,"steel")
	vent = outlet.commit(head,"VentHead")
	var tube := Shape.new()
	tube.rod(RETURN,RETURN+Vector3.FORWARD,.009,"rubber")
	hose = tube.commit(head,"ReturnHose")
	# A glass column with a rising meniscus and air slugs. The pilot above
	# the window lights only once the unbroken return has been proved.
	var glass := Shape.new()
	glass.rod(RETURN+Vector3.UP*.024,RETURN+Vector3.UP*.153,.018,"steel",16)
	var lens := glass.commit(head,"SightGlass")
	var material := StandardMaterial3D.new()
	material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	material.albedo_color = Color(.68,.91,.96,.25)
	lens.material_override = material
	var water := Shape.new()
	water.rod(Vector3.ZERO,Vector3.UP*.129,.014,"steel",16)
	liquid = water.commit(head,"Coolant")
	liquid.material_override = table.game.material(Color("229da5"))
	liquid.position = RETURN+Vector3.UP*.024
	var air := Shape.new()
	for y in [0,.024,.057]:air.rod(Vector3.UP*y,Vector3.UP*(y+.008),.015,"steel",12)
	bubbles = air.commit(head,"Air")
	bubbles.material_override = table.game.material(Color("d0e8ed"))
	pilot = table.game.box(head,RETURN+Vector3.UP*.182,Vector3(.032,.022,.032),table.game.material(Target.READY_COLOR,0,true))

func _clip() -> Transform3D:
	var x: float = -platform.spec.deck_size[0]/2+.035
	return platform.deck.global_transform*Transform3D(Basis(Vector3.UP,PI/2),Vector3(x,1.111,.30))

## Project the two actual seats up to the top face. +Z points out of the
## bore. The hose unfolds across the open centre to the opposite port.
func _port(sid: String) -> Vector3:
	var p: Vector3 = table.game.slot_pose(bell,sid).origin
	p.y = 1.74
	return p

func _seat() -> Transform3D:
	var p := _port(inlet)
	var out := (p-_port(vent_id)).normalized()
	return Transform3D(Basis(Vector3.UP.cross(out),Vector3.UP,out),p)

func _posed() -> void:
	holder.global_transform = _clip()
	var seat := _seat()
	var at := holder.global_transform.interpolate_with(seat,smoothstep(.12,.83,travel))
	at.origin.y += .22*(smoothstep(0,.20,travel)-smoothstep(.80,1,travel))
	head.global_transform = at
	neck.rotation.x = TIP*tip
	var length := lerpf(.13,seat.origin.distance_to(_port(vent_id)),smoothstep(.20,.80,travel))
	vent.position = Vector3.FORWARD*length
	hose.scale.z = length
	liquid.scale.y = maxf(.01,seconds/FLOW)
	bubbles.position = liquid.position+Vector3.UP*(.055*fposmod(seconds*1.6,1.0))
	bubbles.visible = seconds<FLOW
	pilot.visible = seconds==FLOW

func _sealed(model: AssemblyModel) -> bool:
	# The generated milestone includes both manifolds, the two seals and
	# every bank and wedge. The mallet must separately prove all strokes.
	return not model.assemblies[bell].slots.get(valve,"").is_empty() and model.milestone(bell,"wedged")

func _open_ports(slots: Dictionary) -> bool:
	return slots.get(inlet,"").is_empty() and slots.get(vent_id,"").is_empty()

func action_error() -> String:
	var slots: Dictionary = table.game.model.assemblies[bell].slots
	if filled or not _open_ports(slots):return Refusal.FITTED
	if slots.get(valve,"").is_empty():return "Relief valve first"
	var frame: Node = table.game.equipment.get_equipment("engine_frame")
	if not _sealed(table.game.model) or not frame.manual_proves({"owner":bell,"turned":"wedges"}):return "Finish the wedges"
	if table.moving or platform.moving or seconds==FLOW:return Refusal.MOVING
	if platform.global_position.distance_to(table.global_position)>3.0:return Refusal.move("mobile platform")
	if table.index!=1:return table.ask("home","Turn the bell")
	if _clip().origin.distance_to(_port(inlet))>1.0:return Refusal.machine("mobile platform","Move the mobile platform closer")
	if platform.rider()==null:return Refusal.machine("mobile platform","Get on the platform")
	return ""

func controls() -> Array[Dictionary]:
	var entries: Array[Dictionary] = []
	if not visible or filled:return entries
	entries.append(table.control_entry(neck,"fill","Filling flask",.075,
		{"verb":"Tip","point":neck.to_global(NECK),"stands":true,"on_build":bell}))
	return entries

func show_target(ghost: Target) -> void:
	if not visible or filled:
		ghost.clear()
		return
	ghost.show_node(neck,"fill",_seat()*Transform3D(Basis(Vector3.RIGHT,TIP),PIVOT))
	var aimed: Dictionary = table.game.target
	var ready: bool = aimed.get("node")==neck and table.game.targeting.control_accessible(aimed) and table.action_error("fill").is_empty()
	Target.show_ready(ghost.material,ready)
	if not ready:ghost.material.set_shader_parameter("glow_color",Marker.AMBER)

func _hold(on: bool, _delta: float) -> void:
	held = on and not filled

func physics(delta: float) -> void:
	var slots: Dictionary = table.game.model.assemblies[bell].slots
	visible = not slots.get(table.lower_id,"").is_empty() and _open_ports(slots)
	if not visible:return
	if held and seconds<FLOW:
		var error: String = table.action_error("fill")
		if not error.is_empty():
			table.game.desktop_input.release_control()
			table.game.hud.tell(error)
		else:captive = true
	if captive:
		if seconds==FLOW:
			clear_time += delta
			tip = move_toward(tip,0,delta/.25)
			if clear_time>=.4:
				travel = move_toward(travel,0,delta/.45)
				if travel==0:
					captive = false
					held = false
		else:
			travel = move_toward(travel,1,delta/.45)
			tip = move_toward(tip,1 if held and travel==1 else 0,delta/.28)
			if held and tip==1:seconds = minf(FLOW,seconds+delta)
	_posed()
	var guide: Node = table.game.get("manual_control_guidance")
	if guide!=null and guide.machine==table and guide.objective.get("command")=="fill":show_target(table.ghost)

## At rest both heads stay on the bell even if the player stopped before
## the first drop. A proved loop saves with the tool back in its rail clip.
func capture() -> Dictionary:
	return {} if not captive and not filled else {"seconds":seconds}

func valid(data: Variant, model: AssemblyModel) -> bool:
	if not data is Dictionary:return false
	var open := _open_ports(model.assemblies[bell].slots)
	if data.is_empty():return open
	var t: Variant = data.get("seconds")
	return data.size()==1 and (t is int or t is float) and t>=0 and t<=FLOW and (t==FLOW or open) and _sealed(model)

func apply(data: Dictionary) -> void:
	seconds = data.get("seconds",0.0)
	captive = not data.is_empty() and seconds<FLOW
	travel = 1.0 if captive else 0.0
	held = false
	tip = 0.0
	clear_time = 0.0

func supply() -> void:
	apply({"seconds":FLOW})
