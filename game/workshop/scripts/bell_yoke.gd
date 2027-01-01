extends Node3D
## Pose the exported chuck about its trunnions. The bridge and sector hub
## hang level. Each gimbal carries all the axes below it.
const Model = preload("res://assets/rig-kit/bell-turnover.glb")
const Kit = preload("res://scripts/rig_kit.gd")
const Shape = preload("res://scripts/rig_kit_shape.gd")
const Hold = preload("res://scripts/equipment_button.gd")
const BAR = Vector3(-.10,1.18,.625)
const PINS = [16.0,46.0,76.0]
var parts := {}
var rest := {}
var lamps: Array[Material] = []
var panel: Node3D
var bar: Node3D
var selector: Node3D
var wheel: Node3D
var grip_points := {}
var controls := {}

func setup(game: Node, platform: Node3D, held: Callable) -> void:
	var model := Model.instantiate()
	add_child(model)
	for part: Node3D in model.find_children("*","Node3D",true,false):
		parts[str(part.name)] = part
		rest[str(part.name)] = part.transform
	lamps.assign([game.material(Color("f04830"),0,true),game.material(Color("7fd47a"),0,true)])
	panel = Node3D.new()
	platform.add_child(panel)
	var rail := Shape.new()
	rail.rod(BAR+Vector3.BACK*.09,BAR+Vector3.FORWARD*.10,.014,"metal")
	rail.rod(BAR+Vector3.BACK*.075,BAR+Vector3(.0,-.15,.075),.025,"foundation")
	bar = Kit.add(panel,"t_bar","TBar",Transform3D(Basis(Vector3.UP,PI)*Basis.from_scale(Vector3(.68,.7,.7)),BAR))
	rail.rod(Vector3(-.47,1.05,-.7),Vector3(-.47,1.36,-.7),.023,"foundation")
	rail.rod(Vector3(-.47,1.36,-.7),Vector3(-.47,1.36,-.595),.025,"metal")
	rail.commit(panel,"Mounts")
	var face := _holder(Vector3(-.47,1.36,-.60),.60)
	Kit.add(face,"hand_wheel","HandWheel")
	wheel = _pivot(face)
	Kit.add(wheel,"hand_wheel",["Wheel","Shaft"],Transform3D(Basis(Vector3.BACK,PI/2),Vector3(0,0,.135)))
	var gate := _holder(Vector3(-.06,1.13,-.70),.44)
	Kit.add(gate,"selector_3way","Selector3Way")
	selector = _pivot(gate)
	selector.position = Kit.at("selector_3way","Pivot").origin
	Kit.add(selector,"selector_3way","Lever")
	Kit.add(selector,"selector_3way","Knob",Kit.at("selector_3way","Knob"))
	controls = {"grip":bar,"roll":parts.Pins,"slew":selector,"rake":wheel}
	grip_points = {"grip":Vector3.ZERO,"slew":Vector3.UP*.54,"rake":Vector3(0,.185,.21)}
	for action in controls:Hold.set_hold_handler(controls[action],held.bind(action))
	show_frame(false)

func _pivot(parent: Node3D) -> Node3D:
	var node := Node3D.new()
	parent.add_child(node)
	return node

func _holder(at: Vector3, factor: float) -> Node3D:
	var node := _pivot(panel)
	node.transform = Transform3D(Basis.from_scale(Vector3.ONE*factor),at)
	return node

func show_frame(out: bool) -> void:
	visible = out
	panel.visible = out

func _slide(prefix: String, i: int, travel: Vector3) -> void:
	var key := prefix+"_"+str(i)
	parts[key].transform = (rest[key] as Transform3D).translated_local(travel)

func pose(axis: Vector3, angles: Vector3, grip: float, notch: float, rake: float) -> void:
	global_position = axis
	parts.Slew.rotation.y = angles.x
	parts.Pinion.rotation.y = -3*angles.x
	parts.Rake.rotation.z = -angles.y
	parts.Roll.rotation.x = angles.z
	parts.Sector.rotation.z = (angles.z-PI)*.5
	bar.position = BAR+Vector3.FORWARD*.085*grip
	selector.rotation.z = -notch*deg_to_rad(25.0)
	wheel.rotation.z = -TAU*rake
	# Slide through the four openings, then expand the two blades
	# against the shoulders. Pull the lock pins first on release.
	var entered := clampf(grip/.65,0,1)
	var spread := clampf((grip-.65)/.2,0,1)
	var lock := clampf((grip-.85)/.15,0,1)
	for i in 4:
		_slide("Guide",i,Vector3.LEFT*.0275*entered)
		_slide("Slide",i,Vector3.LEFT*.055*entered)
		_slide("PadFar",i,Vector3.UP*.004*spread)
		_slide("PadNear",i,Vector3.DOWN*.004*spread)
		_slide("Lock",i,Vector3.FORWARD*.016*lock)
		parts["Lens_"+str(i)].material_override = lamps[int(grip==1.0)]

func point(action: String, index := 0) -> Vector3:
	if action=="roll":
		var at := deg_to_rad(PINS[index])
		return parts.Pins.to_global(Vector3(.30*cos(at),.30*sin(at),.09))
	return controls[action].to_global(grip_points[action])

## Coarse external envelope for the crane sweeps. Split the collar so
## the empty frame lifts *around* the bell. Keep its open centre clear.
static func _solid(into: Array, pose: Transform3D, at: Vector3, size: Vector3) -> void:
	var box := BoxShape3D.new()
	box.size = size
	into.append({"shape":box,"world":pose.translated_local(at),"rig_kind":"contact"})

static func solids(frame: Transform3D, orientation: Basis, yaw: float) -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	var fork := frame*Transform3D(Basis(Vector3.UP,yaw))
	var head := frame*Transform3D(orientation)
	_solid(result,frame,Vector3(0,1.501,0),Vector3(1.5,.198,.81))
	_solid(result,frame,Vector3(-.4,1.53,1.00),Vector3(.7,.16,1.31))
	_solid(result,frame,Vector3(-.55,1.96,1.71),Vector3(.65,.83,.20))
	_solid(result,fork,Vector3(0,1.46,0),Vector3(.70,.12,2.84))
	for sign_ in [-1,1]:
		_solid(result,fork,Vector3(0,.68,1.375*sign_),Vector3(.22,1.56,.095))
		_solid(result,head,Vector3(1.045*sign_,-.35,0),Vector3(.12,.92,.216))
	# The rake hoop is upstream of Roll. Its plane stays longitudinal.
	var ring := frame*Transform3D(Basis(orientation.x,fork.basis.z.cross(orientation.x).normalized(),fork.basis.z))
	for i in 24:
		var rot := Basis(Vector3.UP,i*TAU/24)
		_solid(result,ring*Transform3D(rot),Vector3(1.27,0,0),Vector3(.14,.20,.36))
		_solid(result,head*Transform3D(rot),Vector3(.91,-.82,0),Vector3(.064,.06,.25))
	return result
