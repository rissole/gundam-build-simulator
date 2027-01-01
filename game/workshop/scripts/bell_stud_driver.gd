extends Node3D
## The second head for the bridge holds a copper sheet until its own
## radial stud is home. The ears travel upright through both slots.
const Shape = preload("res://scripts/rig_kit_shape.gd")
const Target = preload("res://scripts/rig_target.gd")
const Marker = preload("res://scripts/manual_cue_marker.gd")
const Refusal = preload("res://scripts/refusal.gd")
const FEED := "Feed the stud"
const TURN := "Turn the stud"
const RAIL := .500
const SOCKET := .530
const HEAD := .616+.041/3-.019 # Wall profile at h995, less the stud head recess.
const INLET := .805
const HIGH := 1.840
const LOW := .995
const SLIDE := .28
const DROP := .88
const INSERT := 1.12
const RELEASE := 1.50
const LEVER := Vector3(.659,1.884,0)
const HANDLE := Vector3(.094,.044,0)
var table: Node
var game: Node
var bell: String
var petals := {}
var axes := {}
var active := ""
var fed := false
var elapsed := 0.0
var turn := 0.0
var shown_turn := -1.0
var bit: MeshInstance3D
var pressure: MeshInstance3D
var grip: MeshInstance3D
var rod: MeshInstance3D
var carriage: MeshInstance3D

func setup(machine: Node, owner_id: String) -> void:
	table = machine
	game = table.game
	bell = owner_id
	var slots: Dictionary = game.runtime.definition(bell).slots
	for sid in slots:
		if not slots[sid].has("stud"):continue
		var key: String = slots[sid].stud
		petals[key] = sid
		axes[key] = AssemblyRuntime.vec(slots[sid].outward).normalized()
		game.runtime.mounted_poses[bell+"."+key] = _pose.bind(key)
	_make_tool()
	game.model.changed.connect(_changed)
	_changed()

func _make_tool() -> void:
	var bridge := Shape.new()
	for pad in [Vector2(.752,.755),Vector2(.7612,.7692)]:
		var mid: float = (pad.x+pad.y)/2
		bridge.box(Transform3D(Basis.IDENTITY,Vector3(mid,1.764,0)),Vector3(pad.y-pad.x,.008,.020),"rubber")
		bridge.box(Transform3D(Basis.IDENTITY,Vector3(mid,1.777,0)),Vector3(pad.y-pad.x,.018,.020),"yellow")
	bridge.box(Transform3D(Basis.IDENTITY,Vector3(.758,1.793,0)),Vector3(.049,.016,.04),"slate")
	for side in [-1,1]:
		bridge.rod(Vector3(RAIL,HIGH,.024*side),Vector3(INLET,HIGH,.024*side),.008,"steel")
		bridge.box(Transform3D(Basis.IDENTITY,Vector3(.758,1.818,.022*side)),Vector3(.028,.048,.012),"yellow")
		bridge.rod(Vector3(.78,HIGH,.024*side),Vector3(.818,HIGH,.024*side),.012,"yellow")
	bridge.rod(Vector3(RAIL,HIGH,0),Vector3(RAIL,LOW,0),.009,"steel")
	bridge.rod(Vector3(RAIL,HIGH,-.033),Vector3(RAIL,HIGH,.033),.015,"slate")
	bridge.rod(Vector3(LEVER.x,HIGH,0),LEVER,.017,"yellow")
	bridge.commit(self,"Guide")
	var spring := Shape.new()
	spring.rod(Vector3(.735,1.70,0),Vector3(.735,1.793,0),.005,"steel")
	spring.box(Transform3D(Basis.IDENTITY,Vector3(.740,1.70,0)),Vector3(.020,.022,.018),"rubber")
	pressure = spring.commit(self,"Pressure")
	var gear := Shape.new()
	gear.box(Transform3D.IDENTITY,Vector3(.026,.028,.028),"yellow")
	carriage = gear.commit(self,"Gearbox")
	var shaft := Shape.new()
	shaft.rod(Vector3.ZERO,Vector3.RIGHT,.005,"steel")
	rod = shaft.commit(self,"Stroke")
	var socket := Shape.new()
	socket.rod(Vector3.LEFT*.014,Vector3.ZERO,.011,"gunmetal",16)
	socket.box(Transform3D(Basis.IDENTITY,Vector3(-.008,0,.010)),Vector3(.006,.004,.002),"yellow")
	bit = socket.commit(self,"Bit")
	var arm := Shape.new()
	arm.rod(Vector3.ZERO,Vector3.RIGHT*HANDLE.x,.009,"steel")
	arm.rod(Vector3.RIGHT*HANDLE.x,HANDLE+Vector3.UP*.028,.016,"rubber",16)
	grip = arm.commit(self,"QuarterGrip")
	grip.position = LEVER

func _filled(sid: String) -> bool:return not game.model.assemblies[bell].slots[sid].is_empty()

func clear() -> void:
	visible = false
	active = ""
	elapsed = 0.0
	turn = 0.0
	shown_turn = -1.0
	fed = false

func _changed() -> void:
	if fed:return
	if not active.is_empty() and _filled(active):
		fed = true
	else:
		clear()
		for sid in petals:
			if _filled(petals[sid]) and not _filled(sid):
				active = sid
				break
	if not active.is_empty():_show_tool()

## Local +X runs outwards. Feed above the tongue and drop clear of the
## sheet. The final stroke starts 80 mm back from the installed head.
func _tip(t: float) -> Vector3:
	var radius := lerpf(INLET,SOCKET,clampf(t/SLIDE,0,1))
	var height := lerpf(HIGH,LOW,clampf((t-SLIDE)/(DROP-SLIDE),0,1))
	if t>=DROP:radius = lerpf(HEAD-.08,HEAD,clampf((t-DROP)/(INSERT-DROP),0,1))
	return Vector3(radius,height,0)

func _pose(sid: String) -> Transform3D:
	var seat: Transform3D = game.runtime.local_slot_pose(bell,sid,false)
	if _filled(sid) and (sid!=active or turn==1):return seat
	var tip := _tip(elapsed if sid==active else 0.0)
	var out: Vector3 = axes[sid]
	# Rotate around the head centre, not the off-axis mesh origin.
	var head := out*HEAD+Vector3.UP*seat.origin.y
	var rotate := Basis(out,PI/2*(1.0-(turn if sid==active else 0.0)))
	return Transform3D(rotate*seat.basis,head+rotate*(seat.origin-head)+out*(tip.x-HEAD)+Vector3.DOWN*(tip.y-LOW))

func _angle(fraction: float) -> float:return lerpf(-PI/4,PI/4,fraction)

func _show_tool() -> void:
	var out: Vector3 = axes[active]
	rotation.y = atan2(out.z,out.x)
	visible = table.fit.active.is_empty()
	var withdraw := clampf((elapsed-INSERT)/(RELEASE-INSERT),0,1)
	pressure.position.x = -.025*clampf(withdraw*4,0,1)
	position.y = -get_parent().global_position.y+.13*clampf((withdraw-.65)/.35,0,1)
	bit.position = _tip(elapsed)
	bit.position.x = lerpf(bit.position.x,SOCKET,clampf(withdraw/.65,0,1))
	bit.rotation.x = (1.0-turn)*PI/2
	carriage.position = Vector3(RAIL,bit.position.y,0)
	rod.position = carriage.position
	rod.scale.x = bit.position.x-RAIL
	grip.rotation.y = _angle(turn)

func physics(delta: float) -> void:
	if active.is_empty():return
	if not fed:
		if not visible and table.fit.active.is_empty():_show_tool()
		return
	var guide: Node = game.get("manual_control_guidance")
	if guide!=null and guide.machine==table and guide.objective.get("command") in ["lock_outer","lock_inner"]:
		show_target(table.ghost)
	if elapsed==INSERT and turn==shown_turn and turn<1:return
	elapsed = minf(RELEASE if turn==1 else INSERT,elapsed+delta)
	_show_tool()
	table.fit.move_piece(active,_pose(active))
	shown_turn = turn
	if elapsed<RELEASE:return
	clear()
	game.refresh_assembly_collision(bell)
	game.components.invalidate_candidate_geometry()

func controls() -> Array[Dictionary]:
	var entries: Array[Dictionary] = []
	if not visible:return entries
	entries.append(table.control_entry(grip,"lock","Stud driver",.06,{"point":grip.to_global(HANDLE),
		"input":"drag","drag_verb":"Turn","on_build":bell,"on_work":true,"allowed":[game.assembly_node(bell)]}))
	return entries

func error(lock: bool) -> String:
	if not fed:return FEED
	if elapsed!=INSERT or turn==1:return Refusal.MOVING
	if not lock:return table.ask("lock",TURN)
	return ""

func drag(motion: Vector2) -> void:
	var direction: Vector2 = table.stroke_direction(grip.to_global(HANDLE),-global_basis.z*.1)
	turn = table.linear_stroke(turn,motion,direction,115)
	if turn>.98:turn = 1.0

func show_target(ghost: Target) -> void:
	if not visible or not fed or turn==1:
		ghost.clear()
		return
	ghost.show_node(grip,"lock",global_transform*Transform3D(Basis(Vector3.UP,_angle(1)),LEVER))
	var aimed: Dictionary = game.target
	var ready: bool = aimed.get("node")==grip and game.targeting.control_accessible(aimed) and table.action_error("lock").is_empty()
	Target.show_ready(ghost.material,ready)
	if not ready:ghost.material.set_shader_parameter("glow_color",Marker.AMBER)

func capture() -> Dictionary:
	return {"slot":active,"elapsed":elapsed,"turn":turn} if fed else {}

func valid(data: Variant, model: AssemblyModel) -> bool:
	if not data is Dictionary:return false
	var assembly: Dictionary = model.assemblies[bell]
	var held := 0
	for sid in petals:
		if not assembly.slots[petals[sid]].is_empty() and assembly.slots[sid].is_empty():held+=1
	if data.is_empty():return held<=1
	var key: Variant = data.get("slot")
	if held>0 or not petals.has(key) or assembly.slots[key].is_empty() or assembly.history.is_empty() or assembly.history.back().slot!=key:return false
	for field in ["elapsed","turn"]:
		if not (data.get(field) is int or data.get(field) is float):return false
	return data.elapsed>=0 and data.elapsed<RELEASE and data.turn>=0 and data.turn<=1 and \
		(data.elapsed>=INSERT or data.turn==0) and (data.elapsed<=INSERT or data.turn==1)

func apply(data: Dictionary) -> void:
	clear()
	if data.is_empty():_changed()
	else:
		active = data.slot
		elapsed = data.elapsed
		turn = data.turn
		fed = true
		_show_tool()
