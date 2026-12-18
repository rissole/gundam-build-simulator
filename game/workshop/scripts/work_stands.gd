extends WorkshopEquipment
## The bench frame stays fixed. Each station is the parent of its suspended
## build, so a change of basis carries the whole assembly between physics ticks.
const INK = Color("eef5f4")
const SENSITIVITY = .006
var stands := {}
var entries: Array[Dictionary] = []
var steel: Material
var dark: Material
var blue: Material
var mark: Material

func setup(workshop: Node) -> void:
	game = workshop
	equipment_id = "work_stands"
	click_operates = false
	steel = game.material(Color("819399"),.5)
	dark = game.material(Color("233940"))
	blue = game.material(Color("4abfff"),0,true)
	mark = game.material(INK)
	var hall: Dictionary = preload("res://scripts/hangar_layout.gd").layout().workshop.parts_hall
	for bench in hall.benches:
		for spec in bench.stations:_stand(spec,bench.top)

func _disc(at: Vector3, radius: float, height: float, mat: Material) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	var disc := CylinderMesh.new()
	disc.top_radius = radius
	disc.bottom_radius = radius
	disc.height = height
	disc.radial_segments = 24
	disc.rings = 1
	node.mesh = disc
	node.material_override = mat
	node.position = at
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(node)
	return node

func _indicator(node: Node3D, at: Vector3, size: Vector3) -> void:
	var tick: MeshInstance3D = game.box(node,at,size,mark)
	tick.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

func _stand(spec: Dictionary, top: float) -> void:
	var puck := _disc(Vector3(spec.x,top+.025,spec.z),.20,.05,dark)
	var ring := TorusMesh.new()
	ring.inner_radius = .16
	ring.outer_radius = .172
	ring.rings = 32
	ring.ring_segments = 8
	var emitter := MeshInstance3D.new()
	emitter.mesh = ring
	emitter.material_override = blue
	emitter.position.y = .02
	emitter.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	puck.add_child(emitter)
	_indicator(puck,Vector3(0,.026,.11),Vector3(.016,.003,.06))
	var base := StaticBody3D.new()
	base.collision_layer = PhysicsLayers.WORLD
	base.position = puck.position
	add_child(base)
	var shape := CylinderShape3D.new()
	shape.radius = .2
	shape.height = .05
	var col := CollisionShape3D.new()
	col.shape = shape
	base.add_child(col)

	var pod: Dictionary = spec.pod
	var z: float = (pod.z0+pod.z1)/2
	var height: float = pod.top-top
	game.box(self,Vector3(spec.x,top+height/2,z),Vector3(pod.x1-pod.x0,height,pod.z1-pod.z0),dark,true)
	var dial := _disc(Vector3(pod.turn,pod.top+.012,z),.046,.024,steel)
	_indicator(dial,Vector3(0,.013,.025),Vector3(.008,.003,.035))
	var wheel := _disc(Vector3(pod.tilt,pod.top+.024,z),.046,.034,steel)
	wheel.rotation.z = PI/2
	_indicator(wheel,Vector3(.032,0,0),Vector3(.03,.037,.008))
	# A second tick remains visible as the first passes under the rim.
	_indicator(wheel,Vector3(-.032,0,0),Vector3(.03,.037,.008))
	for axis in ["turn","tilt"]:
		var control := dial if axis=="turn" else wheel
		var action: String = axis+":"+spec.id
		control.name = spec.id+"_"+axis
		game.sign_text(self,axis.to_upper(),Vector3(pod[axis],top+.064,pod.z1+.002),20,INK,.0018)
		entries.append(control_entry(control,action,"Stand %s %s"%[spec.letter,axis],.078,
			{"input":"drag","point":control.global_position}))
	game.sign_text(self,spec.letter,Vector3(spec.x,top+.064,pod.z1+.002),26,INK,.002)
	stands[spec.id] = {"turn":0.0,"tilt":0.0,"dial":dial,"wheel":wheel,"puck":puck}

func controls() -> Array[Dictionary]:
	return entries

func action_error(action: String) -> String:
	return "" if stands.has(action.get_slice(":",1)) and action.get_slice(":",0) in ["turn","tilt"] else "Unknown stand control."

func drag(action: String, motion: Vector2, reset := false) -> void:
	var id := action.get_slice(":",1)
	var axis := action.get_slice(":",0)
	var stand: Dictionary = stands[id]
	var pixels := motion.x if axis=="turn" else motion.y
	stand[axis] = 0.0 if reset else wrapf(stand[axis]+pixels*SENSITIVITY,-PI,PI)
	var turn := Basis(Vector3.UP,stand.turn)
	var tilt := Basis(Vector3.RIGHT,stand.tilt)
	# The fixed bench axle tilts the entire rotating table.
	game.stations[id].basis = tilt*turn*game.PREP_BASIS
	stand.puck.basis = turn
	stand.dial.basis = turn
	stand.wheel.basis = tilt*Basis(Vector3.BACK,PI/2)
