extends Node3D
## What the finished shoulder beam flies in: a lifting bar on the crane's magnets and a strap at each
## end, round under the beam, so it hangs level while it rolls upright. chest_stands.gd is the crane's
## rig adapter for that trip and asks here. The bar comes and goes with the crane. Heights count from
## the beam's middle.
const RigKit = preload("res://scripts/rig_kit.gd")
const Line = preload("res://scripts/service_crane.gd")
const Straps = preload("res://scripts/load_straps.gd")
const MODEL := "lifting_bar"
## The bar's top, and the crane's own spreader over it.
const BAR := 1.90
const SPREADER := .6
## A magnet's middle over the bar's top.
const MAGNET := .045
## Where the straps leave their chains, off the bar's middle, and what they go round: y0, y1, z0, z1 of the beam there.
const STRAP_AT := Vector3(.5,-1.15,0)
const ROUND := [-.215,.225,-.2,.21]
## With nothing in them they hang doubled, this long. Seconds to go round.
const FOLDED := .3
const WRAP_SECONDS := .7

var stands: Node
var bar: Node3D
var straps: Straps
## 0 folded, 1 round the beam.
var wrapped := 0.0

func setup(participant: Node) -> void:
	stands = participant;top_level = true;name = "BeamSling"
	bar = Node3D.new();bar.name = "LiftingBar";add_child(bar)
	RigKit.add(bar,MODEL,["Bar","Chain_L","Chain_R"],RigKit.at(MODEL,"Bar"))
	straps = Straps.new();straps.setup(stands.game,2);add_child(straps)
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
		for i in range(1,way.size()):result.append(Line.line_solid(way[i-1],way[i],Straps.THICK*2))
	return result

## The strap's way from its end down one side, under the beam and up again.
func _round(end: Vector3, frame: Transform3D) -> PackedVector3Array:
	var corners := [[ROUND[0],ROUND[2]],[ROUND[1],ROUND[2]],[ROUND[1],ROUND[3]],[ROUND[0],ROUND[3]]].map(func(at):return frame*Vector3(0,at[0],at[1]))
	return Straps.round_section(end,corners,func(at):return Vector2(at.z,at.y),func(at):return Vector3(end.x,at.y,at.x))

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
		straps.lay(side,way,Vector3.RIGHT,Straps.length(way)*(wrapped if wrapped > 0 else 1.0))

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
