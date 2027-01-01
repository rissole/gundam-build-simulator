extends Node3D
## A right-angle driver clips onto the exposed tongue of the loose panel.
## Feed the screw at the rim, travel along the bridge and down the open
## centre, extend the socket, then wind outwards into the panel's foot.
const Shape = preload("res://scripts/rig_kit_shape.gd")
const RELOAD := "Feed the panel screw"
const FEED := .805
const SHAFT := .306
const BORE := .334
const HEIGHT := 1.84
const FOOT := .5205
const THREAD := .016
const HEAD := .008
const PRESS := .25
const DROP := .85
const SLIDE := 1.0
const DRIVE := 1.45
const END := 1.75
var game: Node
var owner_id := ""
var screws := {}
var active := ""
var feeding := false
var elapsed := 0.0
var socket: MeshInstance3D
var extension: MeshInstance3D
var carriage: MeshInstance3D
var lamp: MeshInstance3D

func setup(workshop: Node, id: String) -> void:
	game = workshop
	owner_id = id
	var slots: Dictionary = game.runtime.definition(id).slots
	for panel in slots:
		if not slots[panel].has("driver"):continue
		var screw: String = slots[panel].driver
		screws[screw] = panel
		game.runtime.mounted_poses[id+"."+screw] = _pose.bind(screw)
	_make_tool()
	game.model.changed.connect(_changed)
	_changed()

func _make_tool() -> void:
	var bridge := Shape.new()
	for r in [.751, .7652]:
		bridge.box(Transform3D(Basis.IDENTITY,Vector3(r,1.764,0)),Vector3(.008,.008,.020),"rubber")
		bridge.box(Transform3D(Basis.IDENTITY,Vector3(r,1.775,0)),Vector3(.008,.014,.020),"steel")
	bridge.box(Transform3D(Basis.IDENTITY,Vector3(.7581,1.79,0)),Vector3(.041,.018,.042),"slate")
	# Parallel guide bars frame the feed channel. The centre is open for the screw.
	for side in [-1,1]:
		bridge.rod(Vector3(SHAFT,HEIGHT,.024*side),Vector3(FEED,HEIGHT,.024*side),.008,"steel")
		bridge.box(Transform3D(Basis.IDENTITY,Vector3(.758,1.82,.022*side)),Vector3(.028,.056,.012),"yellow")
		bridge.rod(Vector3(.764,HEIGHT,.024*side),Vector3(.818,HEIGHT,.024*side),.013,"yellow")
	bridge.rod(Vector3(SHAFT,HEIGHT,0),Vector3(SHAFT,FOOT,0),.010,"steel",14)
	bridge.rod(Vector3(SHAFT,HEIGHT,-.033),Vector3(SHAFT,HEIGHT,.033),.016,"slate")
	bridge.commit(self,"Guide")
	var carriage_shape := Shape.new()
	carriage_shape.box(Transform3D.IDENTITY,Vector3(.028,.028,.028),"yellow")
	carriage = carriage_shape.commit(self,"Gearbox")
	var tube := Shape.new()
	tube.rod(Vector3.ZERO,Vector3.RIGHT,.006,"steel")
	extension = tube.commit(self,"Stroke")
	var bit := Shape.new()
	bit.rod(Vector3(-.012,0,0),Vector3.ZERO,.010,"gunmetal",12)
	bit.rod(Vector3(-.009,0,0),Vector3(-.006,0,0),.0105,"yellow",12)
	socket = bit.commit(self,"Socket")
	var follower := Shape.new()
	follower.rod(Vector3.ZERO,Vector3(0,0,.029),.015,"yellow")
	lamp = follower.commit(self,"Follower")

func _filled(sid: String) -> bool:return not game.model.assemblies[owner_id].slots[sid].is_empty()

func _seat(sid: String) -> Transform3D:return game.runtime.local_slot_pose(owner_id,sid,false)

func _radial(seat: Transform3D) -> Vector3:return seat.origin.slide(Vector3.UP).normalized()

## In the guide frame +X is radially outward. Use the actual assembly seat
## through the last turn so the screw and the shared hardware stay identical.
func _point(radius: float, t: float) -> Vector3:
	var r := lerpf(FEED,BORE,clampf(t/PRESS,0,1))
	var h := lerpf(HEIGHT,FOOT,clampf((t-PRESS)/(DROP-PRESS),0,1))
	r += (radius-THREAD-BORE)*clampf((t-DROP)/(SLIDE-DROP),0,1)
	r += THREAD*clampf((t-SLIDE)/(DRIVE-SLIDE),0,1)
	return Vector3(r,h,0)

func _pose(sid: String) -> Transform3D:
	var seat := _seat(sid)
	if _filled(sid) and (sid!=active or not feeding or elapsed>=DRIVE):return seat
	var t := elapsed if sid==active and feeding else 0.0
	var out := _radial(seat)
	var radius := seat.origin.slide(Vector3.UP).length()
	var point := _point(radius,t)
	var winding := clampf((t-SLIDE)/(DRIVE-SLIDE),0,1)
	var rotation := Basis(out,-(1.0-winding)*TAU*12.0)
	return Transform3D(rotation*seat.basis,seat.origin+out*(point.x-radius)+Vector3.DOWN*(point.y-FOOT))

func _changed() -> void:
	if feeding:return
	if not active.is_empty() and _filled(active):
		feeding = true
		elapsed = 0.0
	else:
		active = ""
		for sid in screws:
			if _filled(screws[sid]) and not _filled(sid):
				active = sid
				break
	visible = not active.is_empty()
	if visible:_show_tool()

func _show_tool() -> void:
	var seat := _seat(active)
	var radial := _radial(seat)
	var radius := seat.origin.slide(Vector3.UP).length()
	var at := _point(radius,elapsed)
	rotation.y = atan2(radial.z,radial.x)
	position.y = -get_parent().global_position.y
	var retract := clampf((elapsed-DRIVE)/(END-DRIVE),0,1)
	var stroke := lerpf(maxf(BORE,at.x)-HEAD,BORE-HEAD,retract)
	carriage.position = Vector3(SHAFT,at.y,0)
	extension.position = carriage.position
	extension.scale.x = stroke-SHAFT
	socket.position = Vector3(stroke,at.y,0)
	socket.rotation.x = TAU*12*clampf((elapsed-SLIDE)/(DRIVE-SLIDE),0,1)
	lamp.position = Vector3(at.x,HEIGHT,.014)
	# Release the jaws once the socket clears the screw.
	position.y += maxf(0.0,retract-.65)*.26

func physics(delta: float) -> void:
	if not feeding:return
	elapsed = minf(END,elapsed+delta)
	_show_tool()
	for mesh in game.runtime.node(owner_id).get_children():
		if mesh is MeshInstance3D and mesh.get_meta("slot_id","")==active:
			mesh.transform = _pose(active)
			break
	if elapsed>=END:
		clear()
		game.refresh_assembly_collision(owner_id)
		game.components.invalidate_candidate_geometry()

func clear() -> void:
	visible = false
	active = ""
	feeding = false
	elapsed = 0.0

func capture() -> Dictionary:
	return {"screw":active,"elapsed":elapsed} if feeding else {}

func valid(data: Variant, model: AssemblyModel) -> bool:
	if not data is Dictionary:return false
	if data.is_empty():return true
	var sid: Variant = data.get("screw")
	if not screws.has(sid) or model.assemblies[owner_id].slots[sid].is_empty():return false
	return (data.get("elapsed") is float or data.get("elapsed") is int) and data.elapsed >= 0 and data.elapsed < END

func apply(data: Dictionary) -> void:
	clear()
	if not data.is_empty():
		active = data.screw
		elapsed = data.elapsed
		feeding = true
		visible = true
		_show_tool()
	else:_changed()
