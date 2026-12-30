extends Node3D
## What the finished shoulder beam flies in: a lifting bar on the crane's magnets and a strap at each
## end, round under the beam, so it hangs level while it rolls upright. chest_stands.gd is the crane's
## rig adapter for that trip and asks here. The bar comes and goes with the crane. Heights count from
## the beam's middle.
const RigKit = preload("res://scripts/rig_kit.gd")
const Line = preload("res://scripts/service_crane.gd")
const MODEL := "lifting_bar"
## The bar's top, and the crane's own spreader over it.
const BAR := 1.90
const SPREADER := .6
## A magnet's middle over the bar's top.
const MAGNET := .045
## Where the straps leave their chains, off the bar's middle, and what they go round: y0, y1, z0, z1 of the beam there.
const STRAP_AT := Vector3(.5,-1.15,0)
const ROUND := [-.215,.225,-.2,.21]
const WIDE := .05
const THICK := .006
## With nothing in them they hang doubled, this long. Seconds to go round.
const FOLDED := .3
const WRAP_SECONDS := .7
const SEGMENTS := 8

var stands: Node
var bar: Node3D
var straps: MultiMeshInstance3D
## 0 folded, 1 round the beam.
var wrapped := 0.0

func setup(participant: Node) -> void:
	stands = participant;top_level = true;name = "BeamSling"
	bar = Node3D.new();bar.name = "LiftingBar";add_child(bar)
	RigKit.add(bar,MODEL,["Bar","Chain_L","Chain_R"],RigKit.at(MODEL,"Bar"))
	straps = MultiMeshInstance3D.new();straps.name = "Straps"
	straps.multimesh = MultiMesh.new();straps.multimesh.transform_format = MultiMesh.TRANSFORM_3D
	straps.multimesh.mesh = BoxMesh.new();straps.multimesh.instance_count = 2*SEGMENTS
	straps.material_override = stands.game.material(Color("c9952c"),.92)
	add_child(straps)
	visible = false
	_watch_crane.call_deferred()

func _watch_crane() -> void:
	stands._crane().changed.connect(func():if stands._crane()._adapter() != stands:visible = false)

# Over a load at `frame` -----------------------------------------------------
func _bar_at(frame: Transform3D) -> Vector3:return frame.origin+Vector3.UP*BAR
func beam_for_load(frame: Transform3D) -> Transform3D:return Transform3D(Basis.IDENTITY,_bar_at(frame)+Vector3.UP*SPREADER)
func end_transform(frame: Transform3D, index: int) -> Transform3D:return _magnet(_bar_at(frame),index)

func _magnet(top: Vector3, index: int) -> Transform3D:
	return Transform3D(Basis.IDENTITY,top+Vector3(stands._crane().points[index].x,MAGNET,0))

static func _strap_end(top: Vector3, side: int) -> Vector3:return top+STRAP_AT*Vector3(side,1,1)

## The crane's own rig with the bar, its chains and the straps.
func solids(frame: Transform3D) -> Array[Dictionary]:
	var top := _bar_at(frame)
	var result: Array[Dictionary] = stands._crane().rig_solids(frame)
	var box := BoxShape3D.new();box.size = Vector3(1.2,.18,.14)
	result.append({"shape":box,"world":Transform3D(Basis.IDENTITY,top+Vector3.DOWN*.09),"rig_kind":"bar"})
	for side in [-1,1]:
		var end := _strap_end(top,side)
		result.append(Line.line_solid(end+Vector3.UP,end,.07))
		var way := _round(end,frame)
		for i in range(1,way.size()):result.append(Line.line_solid(way[i-1],way[i],THICK*2))
	return result

## The strap's way from its end down one side, under the beam and up again.
func _round(end: Vector3, frame: Transform3D) -> PackedVector3Array:
	var flat := PackedVector2Array([Vector2(end.z,end.y)])
	for at in [[ROUND[0],ROUND[2]],[ROUND[1],ROUND[2]],[ROUND[1],ROUND[3]],[ROUND[0],ROUND[3]]]:
		var corner := frame*Vector3(0,at[0],at[1])
		flat.append(Vector2(corner.z,corner.y))
	# Convex and closed: turned so that it begins where the strap hangs.
	var hull := Geometry2D.convex_hull(flat);hull.remove_at(hull.size()-1)
	var first := 0
	for i in hull.size():
		if hull[i].y > hull[first].y:first = i
	var result := PackedVector3Array()
	for i in hull.size()+1:
		var at := hull[(first+i)%hull.size()]
		result.append(Vector3(end.x,at.y,at.x))
	return result

# Drawing --------------------------------------------------------------------
func _taken() -> bool:
	var crane: Node = stands._crane()
	return crane.attached_count() == crane.required_ends

## After the crane has posed its magnets: the bar hangs on them, taken or not.
func pose() -> void:
	var crane: Node = stands._crane()
	visible = true
	var spreader: Vector3 = crane.beam.global_position
	var top := spreader+Vector3.DOWN*SPREADER
	bar.global_position = top
	for index in crane.required_ends:
		var id: String = crane.END_IDS[index]
		var magnet := _magnet(top,index)
		crane.end_nodes[id].global_transform = magnet
		crane._line(crane.cables[id],Vector3(magnet.origin.x,spreader.y,magnet.origin.z),magnet.origin+Vector3.UP*MAGNET,1)
	_draw(top)

func _draw(top: Vector3) -> void:
	var frame: Transform3D = stands._crane().current_load_pose()
	for side in 2:
		var end := _strap_end(top,side*2-1)
		var way := _round(end,frame) if wrapped > 0 else PackedVector3Array([end,end+Vector3.DOWN*FOLDED])
		_lay(way,_length(way)*(wrapped if wrapped > 0 else 1.0),side)

static func _length(way: PackedVector3Array) -> float:
	var sum := 0.0
	for i in range(1,way.size()):sum += way[i-1].distance_to(way[i])
	return sum

## The first `length` metres of the way as flat pieces, the rest unseen.
func _lay(way: PackedVector3Array, length: float, side: int) -> void:
	for i in SEGMENTS:
		var piece := Transform3D(Basis.from_scale(Vector3.ZERO),way[0])
		if i+1 < way.size() and length > .001:
			var along := way[i+1]-way[i];var long := minf(length,along.length())
			if long > .001:
				var up := along.normalized()
				piece = Transform3D(Basis(Vector3.RIGHT*WIDE,up*(long+THICK),Vector3.RIGHT.cross(up)*THICK),way[i]+up*long/2)
			length -= long
		straps.multimesh.set_instance_transform(side*SEGMENTS+i,piece)

## The straps go round when the crane takes the beam, and fall away when it lets go.
func step(delta: float) -> void:
	if not visible:return
	var goal := 1.0 if _taken() else 0.0
	if wrapped == goal:return
	wrapped = move_toward(wrapped,goal,delta/WRAP_SECONDS)
	_draw(bar.global_position)

func settle() -> void:
	wrapped = 1.0 if visible and _taken() else 0.0
	if visible:_draw(bar.global_position)
