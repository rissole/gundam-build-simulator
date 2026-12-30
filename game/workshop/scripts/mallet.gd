extends Node3D
## A mallet that lies ready at a work place and strikes by itself at each tap: it comes over the piece,
## hits, bounces off, waits for another tap and goes back. For chamber_build.gd and engine_frame.gd.
const RigKit = preload("res://scripts/rig_kit.gd")
## Its grip, which it swings about.
const GRIP := Vector3(0,.055,.21025)
## Seconds.
const FETCH := .10
const STRIKE := .22
const BOUNCE := .36
const WAIT := 1.1
const BACK := 1.5
const LIFT := .95
var game: Node
var home: Transform3D
var head: MeshInstance3D
## What is struck -> [the point hit, the way out of it].
var spot: Callable
## Called with what is struck as the mallet lands on it.
var landed: Callable
## The strike under way, {"on","t","from"}, and what is still to be struck after it, one entry for each tap.
var swing := {}
var taps := []

func setup(workshop: Node, at: Transform3D, where: Callable, hit: Callable) -> void:
	game = workshop;home = at;spot = where;landed = hit
	head = RigKit.add(self,"mallet","Mallet",home)

func tap(what: Variant) -> void:taps.append(what)

## The strikes at `what` that are still to land.
func due(what: Variant) -> int:return taps.count(what)+int(not swing.is_empty() and swing.on == what and swing.t < STRIKE)

## Over what it strikes, its handle towards the player and its head `lift` radians up.
func _over(lift: float) -> Transform3D:
	var place: Array = spot.call(swing.on)
	var back: Vector3 = (game.camera.global_position-place[0]).slide(place[1]).normalized()
	var frame := Transform3D(Basis((place[1] as Vector3).cross(back),place[1],back),place[0])
	return frame*Transform3D(Basis(Vector3.RIGHT,lift),GRIP)*Transform3D(Basis.IDENTITY,-GRIP)

func step(delta: float) -> void:
	if not taps.is_empty() and (swing.is_empty() or swing.t >= BOUNCE):
		swing = {"on":taps.pop_front(),"t":0.0,"from":head.global_transform}
	if swing.is_empty():return
	if swing.t < STRIKE and swing.t+delta >= STRIKE:landed.call(swing.on)
	swing.t += delta
	var t: float = swing.t
	if t < FETCH:head.global_transform = swing.from.interpolate_with(_over(LIFT),t/FETCH)
	elif t < STRIKE:head.global_transform = _over(LIFT*(1.0-pow((t-FETCH)/(STRIKE-FETCH),2.0)))
	elif t < WAIT:head.global_transform = _over(LIFT*.6*smoothstep(STRIKE,BOUNCE,t))
	elif t < BACK:head.global_transform = _over(LIFT*.6).interpolate_with(global_transform*home,smoothstep(WAIT,BACK,t))
	else:
		head.transform = home
		swing = {}
