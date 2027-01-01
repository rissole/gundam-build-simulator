extends Node3D
## The bell bed GLB is exported raised, pinned, both saddles loaded and
## locked. Apply the local strokes from models/rigs/bell-bed/fit.py to
## those rest frames. The floor rails never follow a departing saddle.
const Kit = preload("res://scripts/rig_kit.gd")
const Shape = preload("res://scripts/rig_kit_shape.gd")
const MODEL := "bell-bed"
const LIFT := .900
const PARK := {"N":-.230,"S":.055}
const FOLD := {"R":[1,-1,1],"L":[1,-1,-1]}
const SIDES := ["R","L"]
const RAILS := {"N":1.28,"S":2.90}
const RAIL_SIGN := {"N":1,"S":-1}
const OPEN := 49.0*PI/180.0
var parts := {}
var rest := {}
var body := AnimatableBody3D.new()
var remote: Node3D
var grip: MeshInstance3D
var off: Material
var green: Material
var bars := []
var slides := []
var stops := {"R":[],"L":[]}
var remote_side := "R"

func build(game: Node, platform: Node3D) -> void:
	var scene := (load(Kit.DIR+MODEL+".glb") as PackedScene).instantiate()
	add_child(scene)
	off = game.material(Color("34434a"),.25)
	green = game.material(Color("7cff9a"),0,true)
	for node: Node3D in scene.find_children("*","Node3D",true,false):
		var key := str(node.name)
		parts[key] = node
		rest[key] = node.transform
		if node is MeshInstance3D and not key.begins_with("Pressure_") and key!="RiseLamp":
			node.mesh = Kit.mesh(MODEL,key)
	body.name = "Cradle"
	body.sync_to_physics = false
	body.set_meta("player_name","bell cradle")
	add_child(body)
	_solids()
	# A sprung duplicate of the common dog shaft's grip beside the rider,
	# facing in from the east rail. The shaft and witness pin move below.
	remote = Node3D.new()
	remote.name = "BellCatches"
	platform.add_child(remote)
	remote.position = Vector3(.44,1.13,-.59)
	var bracket := Shape.new()
	bracket.box(Transform3D(Basis.IDENTITY,Vector3(0,-.027,-.055)),Vector3(.177,.044,.16),"slate")
	bracket.commit(remote,"Seat")
	grip = Kit.add(remote,MODEL,"Catch_R")
	remote.visible = false

func _box(at: Vector3, size: Vector3) -> CollisionShape3D:
	var solid := CollisionShape3D.new()
	solid.position = at
	var shape := BoxShape3D.new()
	shape.size = size
	solid.shape = shape
	body.add_child(solid)
	return solid

func _solids() -> void:
	# Keep the wells and the space over the chamber stools open. The six
	# crossbars extend from each rail, and the heads slide in independently.
	for half in RAILS:
		var z: float = RAILS[half]
		_box(Vector3(2.425,.52,z),Vector3(4.73,.080,.12))
		for x in [.31,4.54]:
			_box(Vector3(x,.24,z),Vector3(.096,.48,.096))
		for side in SIDES:
			var mark: String = side+half
			for key in ["Foot_"+mark,"Beam_"+mark]:
				var piece: MeshInstance3D = parts[key]
				var bounds: AABB = piece.global_transform*piece.get_aabb()
				var solid := _box(bounds.get_center(),bounds.size)
				slides.append([solid,solid.position,half])
			for i in 3:
				var spring: Node3D = parts["Spring_"+side+str(i)]
				var at := spring.global_position
				bars.append([_box(Vector3(at.x,.52,z),Vector3(.112,.080,.26)),half])
				if not parts["Head_"+mark].is_ancestor_of(spring):continue
				var post := _box(Vector3(at.x,(at.y+.59)/2,at.z),Vector3(.086,at.y-.59,.086))
				slides.append([post,post.position,half])
				var shoe := _box(spring.to_global(Vector3(-.044,-.04,0)),Vector3(.17,.080,.085))
				shoe.basis = spring.global_basis
				slides.append([shoe,shoe.position,half])
				var stop := BoxShape3D.new()
				stop.size = Vector3(.09,.14,.25)
				stops[side].append({"shape":stop,"transform":spring.global_transform.translated_local(Vector3(-.105,.03,0))})
	_box(Vector3(.207,.730,2.90),Vector3(.143,.34,.143))
	_box(Vector3(2.102,.630,2.886),Vector3(.602,.1,.095))

func _shift(key: String, delta: Vector3) -> void:
	parts[key].transform = rest[key].translated_local(delta)

func _turn(key: String, axis: Vector3, angle: float) -> void:
	parts[key].transform = rest[key].rotated_local(axis,angle)

func deploy(height: float, span: float, pins: float) -> void:
	var down := Vector3.DOWN*LIFT*(1.0-height)
	var collapse := 1.0-span
	_shift("Lift",down)
	_shift("Crossbar",Vector3.LEFT*.3*collapse)
	_shift("BarPins",Vector3.FORWARD*.028*(1.0-pins))
	for half in RAILS:
		var way: Vector3 = Vector3.FORWARD*RAIL_SIGN[half]*collapse
		_shift("Keys_"+half,Vector3.DOWN*.019*(1.0-pins))
		for j in range(1,4):_shift("Bar_"+half+str(j),way*(.62*j/3))
		for side in SIDES:
			var mark: String = side+half
			for key in ["Foot_"+mark,"Head_"+mark]:_shift(key,Vector3.BACK*PARK[half]*collapse)
			for j in range(1,4):_shift("Tie_"+mark+str(j),way*(.5*j/3))
	for row in bars:
		var solid: CollisionShape3D = row[0]
		solid.position.z = RAILS[row[1]]+RAIL_SIGN[row[1]]*(.06+.31*span)
		solid.shape.size.z = .26+.62*span
	for row in slides:row[0].position = row[1]+Vector3.BACK*PARK[row[2]]*collapse
	body.position = down
	body.collision_layer = PhysicsLayers.WORLD if height>0 else 0
	body.force_update_transform()
	parts.RiseLamp.material_override = green if height==1.0 else off

func press(down: bool, armed := false) -> void:
	# At rest the kit's cap is flush with the floor. Let it spring up
	# one button stroke once the bed is available, leaving the rails down.
	var release := clampf(-body.position.y-LIFT+.0105,0,.0105) if armed else 0.0
	_shift("RiseCap",Vector3.UP*(release-(.0105 if down else 0.0)))

func pose(side: String, loaded: bool, progress: float, angle: float, rolling: bool) -> void:
	var fold := 1.0-clampf(progress*2,0,1)
	# The pin clears its lug before the grip can turn.
	var opening := clampf((1.0-progress)*2,0,1)
	var retract := clampf((opening-.15)/.85,0,1)
	_turn("Catch_"+side,Vector3.RIGHT,OPEN*retract)
	_shift("Index_"+side,Vector3.RIGHT*.014*clampf(opening/.15,0,1))
	if side==remote_side:grip.rotation.x = OPEN*retract
	for i in 3:
		var mark := side+str(i)
		_shift("Spring_"+mark,Vector3.UP*(0.0 if loaded else .002))
		parts["Pressure_"+mark].material_override = green if loaded else off
		_shift("Brake_"+mark,Vector3.RIGHT*(.003 if rolling else 0.0))
		_turn("Dog_"+mark,Vector3.RIGHT,PI*.5*FOLD[side][i]*fold)
		parts["Dog_"+mark].position.x -= .010*retract
		_shift("Slide_"+mark,Vector3.LEFT*.016*retract)
		var gap := .001 if angle>0.0 and angle<TAU else 0.0
		_shift("Nose_"+mark,Vector3(-.016*retract,gap,0))
		_turn("Tread_"+mark,Vector3.RIGHT,-20*angle)
		_turn("Tyre_"+mark,Vector3.UP,(.7385/.0075)*angle)
