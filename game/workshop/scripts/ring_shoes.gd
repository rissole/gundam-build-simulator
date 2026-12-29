extends RefCounted
## What the crane lifts a wedge ring by; ring_catch.gd is the crane's rig adapter and asks here. The
## ring is aluminium: three magnetic shoes carry steel stems down through its bore. At pickup each
## foot reaches out from radius .327 to .452 under the inner lip, then rises .004 to bear.
const STEM := Vector3(.046,.285,.018)
const FOOT := Vector3(.148,.012,.018)
## From a magnet's middle, .570 above the lip.
const STEM_AT := Vector3(0,-.1875,0)
const FOOT_AT := Vector3(.051,-.336,0)
const RISE := .045
const BEAR := .004
## Two of the shoes also let a pin down into an unused upper thread (at 90 and 270 degrees),
## measured from the magnet's middle. The threads lean with the ring's top.
const PIN_FACE := [Vector3(.05118873,-.2156363,-.12757975),Vector3(.37081922,-.2425777,.21221358)]
const PIN_UP := Vector3(.153841,.9880956,0)
const PIN_OUT := .024

var game: Node
## End -> its stem, foot and pin, under the magnet's node.
var shoes := {}
var feet := {}
var pins := {}

func _init(workshop: Node) -> void:game = workshop

func _crane() -> Node:return game.equipment.get_equipment("service_crane")

func _turned(index: int) -> Basis:return Basis(Vector3.UP,deg_to_rad(float(_crane().config.spec.feet[index])))

func end_transform(frame: Transform3D, index: int) -> Transform3D:
	return Transform3D(_turned(index),frame*_crane().points[index]+Vector3.UP*RISE)

## The crane's own rig with the stems, the feet out and the pins in.
func solids(frame: Transform3D) -> Array[Dictionary]:
	var crane := _crane()
	var result: Array[Dictionary] = crane.rig_solids(frame)
	for index in crane.points.size():
		var magnet := end_transform(frame,index)
		for part in [[STEM,STEM_AT],[FOOT,FOOT_AT]]:
			var box := BoxShape3D.new();box.size = part[0]
			result.append({"shape":box,"world":magnet.translated_local(part[1]),"rig_kind":"contact"})
		for line in _pin(magnet.origin,index,true):result.append(crane.line_solid(line[0],line[1],line[2]))
	return result

## The pin's arm, sleeve and tip as [from, to, width].
func _pin(origin: Vector3, index: int, into: bool) -> Array:
	if index >= PIN_FACE.size():return []
	var face: Vector3 = origin+PIN_FACE[index]
	var top := face+PIN_UP*.15
	var out := PIN_UP*(0.0 if into else PIN_OUT)
	return [[origin,top,.018],[top,face+PIN_UP*.03,.016],[face+PIN_UP*.04+out,face-PIN_UP*.011+out,.006]]

## After the crane has posed its magnets: down on a ring they stand in it, taken or not.
func pose() -> void:
	var crane := _crane()
	for index in crane.required_ends:
		var id: String = crane.END_IDS[index]
		var end: Dictionary = crane.endpoints[id]
		var taken: bool = end.state == "attached"
		var at: int = crane.POINT_IDS.find(end.point) if taken else index
		var node: Node3D = crane.end_nodes[id]
		var magnet := Transform3D(_turned(at),node.global_position)
		if taken:magnet = end_transform(crane.load_pose(),at)
		elif not crane.raised and crane.motion.is_empty() and crane.station in ["source","receiver"]:
			magnet = end_transform(crane.load_pose(),at).translated(Vector3.DOWN*BEAR)
		node.global_transform = magnet
		var anchor: Vector3 = crane.beam.global_position+AssemblyRuntime.vec(crane.config.spec.spreader_points[at])
		crane._line(crane.cables[id],anchor,magnet.origin+Vector3.UP*RISE,1)
		_draw(id,at,taken)

func _draw(id: String, index: int, taken: bool) -> void:
	var crane := _crane()
	if not shoes.has(id):
		var steel: Material = game.material(Color("7b8286"),.8)
		var shoe := Node3D.new();shoe.name = "RingShoe"
		crane.end_nodes[id].add_child(shoe)
		shoes[id] = shoe
		game.box(shoe,STEM_AT,STEM,steel)
		feet[id] = game.box(shoe,FOOT_AT,FOOT,game.material(Color("caa761"),.6))
		pins[id] = range(3).map(func(_line):return game.box(shoe,Vector3.ZERO,Vector3.ONE,steel))
	shoes[id].visible = true
	# With the magnets off the telescoping foot fits inside the stem's width.
	feet[id].scale.x = 1.0 if taken else STEM.x/FOOT.x
	feet[id].position = FOOT_AT if taken else Vector3(0,FOOT_AT.y,0)
	var lines := _pin(crane.end_nodes[id].global_position,index,taken)
	for i in pins[id].size():
		pins[id][i].visible = i < lines.size()
		if i < lines.size():crane._line(pins[id][i],lines[i][0],lines[i][1],lines[i][2])

## The magnets carry them for a wedge ring only.
func put_away() -> void:
	for shoe in shoes.values():shoe.visible = false
