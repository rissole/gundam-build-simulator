extends Node3D
## Mast-local positions use Godot axes. Keep the exported hierarchy so the
## pin and hasp ride their respective jaws and the handle rides the bell.
const Kit = preload("res://scripts/rig_kit.gd")
const Shape = preload("res://scripts/rig_kit_shape.gd")
const DIR = "arm-mast/"
const TOOL_UP = Basis(Vector3.UP,Vector3.LEFT,Vector3.BACK)
const COUNT = 80 # round((8.06 - .688 + PI * .20) / .10)
var holds := {}
var gloves := {}
var tower: Node3D
var weight: Node3D
var carriage: Node3D
var head: Node3D
var buttons: Node3D
var links: MultiMesh
## The transforms uploaded to the renderer. Headless Godot has no GPU readback.
var chain_buffer := PackedFloat32Array()
var fixed := StaticBody3D.new()

var mobile := StaticBody3D.new()
var members := {}

func _part(id: String, parent: Node3D, at := Vector3.ZERO, turn := Basis.IDENTITY) -> Node3D:
	var path := DIR+id
	var root: Node3D = load(Kit.DIR+path+".glb").instantiate()
	parent.add_child(root)
	root.transform = Transform3D(turn,at)
	for mesh in root.find_children("*","MeshInstance3D",true,false):
		var skip := ["rubber"] if mesh.name=="Carriage" else []
		mesh.mesh = Kit.mesh(path,str(mesh.name),skip,{"lamp":"grip"})
		if mesh.name=="Head":mesh.mesh = _without_pilots(mesh.mesh)
	return root

# The rubber seat shares a surface with the two pilot lines. Only the seat
# lies inside the 357 mm ball socket. Keep its triangles and all metalwork.
static var shell: ArrayMesh
static func _without_pilots(source: ArrayMesh) -> ArrayMesh:
	if shell:return shell
	var arrays := source.surface_get_arrays(0)
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var colours: PackedColorArray = arrays[Mesh.ARRAY_COLOR]
	var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	var kept := PackedInt32Array()
	var pad: Color = Kit.color("rubber")
	for i in range(0,indices.size(),3):
		var j := indices[i]
		if points[j].length()>.36 and absf(colours[j].a-pad.a)<.01:continue
		for k in 3:kept.append(indices[i+k])
	arrays[Mesh.ARRAY_INDEX] = kept
	shell = ArrayMesh.new()
	shell.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	shell.surface_set_material(0,Kit.material())
	return shell

func _hardware(parent: Node3D, model: String, only := "") -> void:
	for piece in Kit.parts(model):
		if only != "" and piece != only:continue
		if piece in ["Lamp","Lens"]:
			Kit.lens(parent,model,piece,Kit.at(model,piece)).material_override = get_parent().kit.mat(Color("303a3f"))
		else:Kit.add(parent,model,piece,Kit.at(model,piece))

func build() -> void:
	tower = _part("mast_tower",self)
	weight = _part("mast_weight",self)
	carriage = _part("mast_carriage",self)
	head = _part("mast_head",self)
	_oil_unions()
	buttons = _part("mast_buttons",self,Vector3.FORWARD*.22).find_child("Mount_Buttons",true,false)
	for id in ["mast_step","mast_hoist","dock_strips","tie_rack"]:_part(id,self)
	var hooks := _part("mast_hooks",self)
	_part("capstan_bar",hooks.find_child("Rest_Bar",true,false),Vector3.ZERO,TOOL_UP)
	_part("tie_bar",hooks.find_child("Rest_Tie",true,false),Vector3.ZERO,TOOL_UP)
	_part("draw_screw",hooks.find_child("Rest_Screw",true,false),Vector3.ZERO,TOOL_UP)

	for side in ["L","R"]:
		_part("ram_collar",hooks.find_child("Rest_Collar_"+side,true,false))
		var hold := _part("elbow_hold_"+side.to_lower(),self)
		_hardware(hold.find_child("Mount_Lamp",true,false),"wall_lamp")
		holds[side] = hold
		var x := -1.7075 if side=="R" else 1.7075
		var f := 2.08 if x>0 else 4.25
		var stand := _part("mast_glove_stand",self,Vector3(x,0,-f),Basis(Vector3.UP,PI))
		var glove := _part("mast_glove_"+side.to_lower(),self,Vector3(x,1.02,.12-f))
		var cable := Shape.new()
		var a := to_local(stand.find_child("Loom_Post",true,false).global_position)
		var b := to_local(glove.find_child("Loom",true,false).global_position)
		cable.tube([a,a+Vector3(0,-.08,.16),b+Vector3(0,-.18,.08),b],.009,"rubber")
		gloves[side] = {"hand":glove.find_child("Glove",true,false),"loom":cable.commit(self,"Loom"),"post":a}
		_box(Vector3(x,.54,-f),Vector3(.19,1.08,.45))
	for h in [1.05,1.80]:_part("end_seat",self,Vector3(-.74,h,1.54),Basis(Vector3.UP,PI))
	for x in [-.9025,-.8475]:_part("bar_holder",self,Vector3(x,.8404,1.73))
	_part("cuff_pin_front",self,Vector3(-.775,1.95,1.58),TOOL_UP)
	_part("cuff_pin_rear",self,Vector3(-.775,2.10,1.47),TOOL_UP)
	var chain := MultiMeshInstance3D.new()
	links = MultiMesh.new()
	links.transform_format = MultiMesh.TRANSFORM_3D
	links.mesh = Kit.mesh(DIR+"leaf_link","Link")
	links.instance_count = COUNT*2
	chain_buffer.resize(links.instance_count*12)
	chain.multimesh = links
	add_child(chain)
	add_child(fixed)
	add_child(mobile)
	_solids()

# The two lines in turner() enter the rising fork just behind the
# last clip. Their feed and sockets belong to the non-tipping carriage.
func _oil_unions() -> void:
	var fittings := Shape.new()
	fittings.box(Transform3D(Basis.IDENTITY,Vector3(-.626,.188,.897)),Vector3(.104,.082,.058),"deep_slate")
	for x in [-.603,-.649]:
		# Replace the long rubber tails, which pierced the back of the block.
		fittings.tube([Vector3(x,.19,.119),Vector3(x,.169,.25),Vector3(x,.192,.78),
			Vector3(x,.205,.873)],.012,"rubber",8)
		fittings.rod(Vector3(x,.202,.855),Vector3(x,.206,.881),.021,"steel",6)
	fittings.commit(carriage,"OilUnions")
	# The pilot hoses and both pairs of sockets tip as one with Head.
	# Run below the web into the two steel collars, clear of the ring.
	var pilot := Shape.new()
	pilot.box(Transform3D(Basis.IDENTITY,Vector3(.414,.637,-.30)),Vector3(.12,.076,.148),"deep_slate")
	for side in [-1,1]:
		var z: float = -.30-side*.045
		var x: float = .16+side*.026
		pilot.rod(Vector3(.308,.634,z),Vector3(.373,.634,z),.021,"steel",6)
		pilot.rod(Vector3(x,.134,.421),Vector3(x,.134,.477),.019,"steel",6)
		pilot.tube([Vector3(.334,.634,z),Vector3(.275,.634,z),
			Vector3(x,.524,-.178),Vector3(x,.504,.12),Vector3(x,.401,.344),
			Vector3(x,.286,.456),Vector3(x,.134,.395),Vector3(x,.134,.45)],.012,"rubber",8)
	pilot.commit(head,"PilotUnions")

func _box(at: Vector3, size: Vector3, frame := "", turn := Basis.IDENTITY) -> void:
	var col := CollisionShape3D.new()
	col.shape = BoxShape3D.new()
	col.shape.size = size
	if frame.is_empty():fixed.add_child(col)
	else:
		mobile.add_child(col)
		if not members.has(frame):members[frame] = []
		members[frame].append({"shape":col.shape,"transform":Transform3D(turn,at),"node":col})
	col.transform = Transform3D(turn,at)

func _solids() -> void:
	_box(Vector3(.145,.01,.30),Vector3(3.61,.02,3))
	_box(Vector3(0,4.25,1.59),Vector3(1.4,8.5,.42))
	_box(Vector3(0,1.4,2.06),Vector3(1.4,2.8,.58))
	_box(Vector3(0,8.57,1.52),Vector3(1.6,.2,.64))
	for s in [-1,1]:
		_box(Vector3(s*.26,.12,.49),Vector3(.11,.21,.29)) # Dock hook
		_box(Vector3(s*.44,.009,-1.65),Vector3(.20,.018,.90))
		_box(Vector3(s*.8,1.3,1.01),Vector3(.35,.59,1.4))
		_box(Vector3(s*.87,1.3,1.49),Vector3(.32,2.0,.65))
		_box(Vector3(s*.62,0,.62),Vector3(.17,.54,1.25),"carriage")
		# A box across the curved edge would catch the operator as it swings.
		var jaw: MeshInstance3D = head.find_child("Jaw_L" if s<0 else "Jaw_R",true,false)
		var col := CollisionShape3D.new()
		col.shape = jaw.mesh.create_convex_shape(true,true)
		mobile.add_child(col)
		members["left" if s<0 else "right"] = [{"shape":col.shape,"transform":Transform3D.IDENTITY,"node":col}]
	_box(Vector3(0,-.06,1.2),Vector3(1.36,1.3,.23),"carriage")
	_box(Vector3(0,.19,0),Vector3(.96,.54,.96),"head")
	_box(Vector3(.60,.39,-.30),Vector3(.19,.55,.18),"head")
	_box(Vector3.ZERO,Vector3(.67,1.51,.30),"weight")
	_box(Vector3(1.12,1.41,1.62),Vector3(.21,2.1,.28))
	_box(Vector3(1.25,.49,.70),Vector3(.35,.94,.38))
	_box(Vector3(1.33,2.53,1.65),Vector3(.99,.41,.41))
	for z in [1.512,1.798]:_box(Vector3(1.696,1.68,z),Vector3(.032,1.66,.036))
	_box(Vector3(-1.25,.265,1.21),Vector3(.82,.49,1.18))
	_box(Vector3(-1.63,1.05,1.21),Vector3(.06,1.10,1.16))
	# Top face from the plate at z -.08 to the deck at z .62.
	var slope := Basis(Vector3.RIGHT,-atan2(.49,.70))
	_box(Vector3(-1.25,.265,.27)-slope.y*.04,Vector3(.76,.08,Vector2(.49,.70).length()),"",slope)

static func frames(height: float, phase: float) -> Dictionary:
	var tip := PI*.5*(1.0-smoothstep(1.90,2.95,height))
	var bell := Transform3D(Basis(Vector3.RIGHT,tip),Vector3.UP*height)
	var spread := deg_to_rad(80)*(1-clampf(phase/.65,0,1))
	return {"carriage":Transform3D(Basis.IDENTITY,bell.origin),"head":bell,
		"left":bell*Transform3D(Basis(Vector3.UP,spread),Vector3(-.16,0,.50)),
		"right":bell*Transform3D(Basis(Vector3.UP,-spread),Vector3(.16,0,.50)),
		"weight":Transform3D(Basis.IDENTITY,Vector3(0,8.60-height,1.59))}

func pose(height: float, phase: float, caught: bool) -> void:
	var at := frames(height,phase)
	carriage.transform = at.carriage
	weight.transform = at.weight
	head.transform = at.head
	for key in members:
		for item in members[key]:item.node.transform = at[key]*item.transform
	for side in ["L","R"]:
		tower.find_child("Sheave_"+side,true,false).rotation.x = (height-.99)/.20
		carriage.find_child("Dog_"+side,true,false).rotation.x = 0 if caught else deg_to_rad(12)
		var jaw := head.find_child("Jaw_"+side,true,false)
		jaw.transform = head.transform.affine_inverse()*at["left" if side=="L" else "right"]
	carriage.find_child("Tip_Pin",true,false).position.z = .13 if height>=2.95 else .18
	head.find_child("Hasp",true,false).rotation.y = deg_to_rad(-200)*(1-smoothstep(.65,.87,phase))
	head.find_child("Lock_Pin",true,false).position.y = -.244-.13*(1-smoothstep(.87,1,phase))
	_leaf_chain(height)

func _leaf_chain(height: float) -> void:
	var up := height-.688
	for i in COUNT:
		var d := .05+.10*i-up
		var angle := clampf(d/.20,0,PI)
		var c := cos(angle)
		var s := sin(angle)
		var y := 8.66+.20*s+minf(d,0)-maxf(d-.20*PI,0)
		# Two 3x4 row-major transforms at each pitch, both turning about -X.
		for lane in 2:
			var k := (i*2+lane)*12
			chain_buffer[k] = 1
			chain_buffer[k+3] = -.12+lane*.24
			chain_buffer[k+5] = c
			chain_buffer[k+6] = s
			chain_buffer[k+7] = y
			chain_buffer[k+9] = -s
			chain_buffer[k+10] = c
			chain_buffer[k+11] = 1.52+.20*c
	links.buffer = chain_buffer
