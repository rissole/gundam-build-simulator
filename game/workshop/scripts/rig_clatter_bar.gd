extends RefCounted
## Kit type "clatter" (rig_controls.gd; rig redesign controls.md, Clatter bar):
## a grip on a bar, pulled once along a row of sprung latches (kit clatter_bar).
## Hold E on the grip and pull the mouse the way the bar runs. The grip slides
## freely to a latch, strains against it, then the latch goes over with a snap
## and the grip jumps on to the next: four snaps in one pull. Stop part-way and
## the latches already over stay over; let go, the grip rests at the next one.
## The bar lets go of the hand after the last. When the machine opens its latches
## again they spring up and the grip runs back.
## Handle frame: the root is on the face the brackets stand on, midway along the
## bar; +x the way it is pulled, +y up, +z toward the operator.
## Machine interface:
##   kit_error(id, 1) -> String    interlock refusal
##   kit_value(id) -> float        latches over, 0 to COUNT, from the first
##   kit_set(id, true) -> String   the next latch went over; a refusal holds it
##   kit_lamp(id)
const RigKit = preload("res://scripts/rig_kit.gd")
const MODEL = "clatter_bar"
const COUNT := 4
const PITCH := .30
## The grip's travel along the bar, from its start to the far stop.
const TRAVEL := 1.24
## Before a latch's pivot, where the grip's finger meets its arm; and past the
## pivot, where the arm is over its centre.
const MEET := .024
const OVER := .034
## Metres of bar for each pixel pulled, metres a second at most, the share of
## that against a latch, and how far the freed grip jumps.
const PER_PIXEL := .0024
const PACE := 1.5
const STRAIN := .16
const JUMP := .05
## A latch's swing over (per second squared, of its whole throw) and its bounce.
const SPRING := 160.0
const BOUNCE := .3
const RUN_BACK := 1.2

var kit: Node3D
var id: String
var record: Dictionary
var latches: MultiMesh
var start: Vector3
## The grip's travel, where the pull wants it, and each latch's throw (0 open).
var x := 0.0
var goal := 0.0
var over := PackedFloat32Array()
var speed := PackedFloat32Array()
var sliding := false

func _init(owner: Node3D, spec: Dictionary, control: Dictionary) -> void:
	kit = owner;record = control;id = str(spec.id)
	over.resize(COUNT);speed.resize(COUNT)
	var base := RigKit.add(record.root,MODEL,"ClatterBar")
	kit._lens(spec,record,base,MODEL,"Lamp",RigKit.at(MODEL,"Lamp"))
	latches = MultiMesh.new();latches.transform_format = MultiMesh.TRANSFORM_3D
	latches.mesh = RigKit.mesh(MODEL,"Latch");latches.instance_count = COUNT
	var row := MultiMeshInstance3D.new();row.name = "Latches";row.multimesh = latches
	row.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF;base.add_child(row)
	start = RigKit.at(MODEL,"Grip").origin
	record.grip.position = start
	kit._mark_hand(record,RigKit.add(record.grip,MODEL,"Grip"),MODEL,"Grip")
	kit._base(record,record.root,Vector3.ZERO,Vector2(1.43,.15))
	pose(0.0)

func entry() -> Dictionary:return {"input":"spin","drag_target":kit}
func verb() -> String:return "Pull"
func grip_point() -> Vector3:return (record.hand as Node3D).global_position

func thrown() -> int:return clampi(roundi(kit.machine.kit_value(id)),0,COUNT)
## The grip's travel at latch `k`'s pivot, and where it rests with `n` over.
func latch_at(k: int) -> float:return RigKit.at(MODEL,"Latch").origin.x+PITCH*k-start.x
func rest(n: int) -> float:return 0.0 if n == 0 else TRAVEL if n >= COUNT else latch_at(n)-MEET

## It is never slid back over a latch that is down.
func _least() -> float:return 0.0 if thrown() == 0 else latch_at(thrown()-1)+OVER

func begin() -> void:
	goal = x;kit._play(id,"tick")

func release() -> void:
	goal = x;sliding = false
	_show_grip(Vector2(-1,-1))

## Mouse motion while E holds the grip, along the bar as it runs on screen.
func drag(motion: Vector2) -> void:
	var camera: Camera3D = kit.game.camera;var at: Vector3 = grip_point()
	var ahead: Vector3 = at+record.root.global_basis.x*.1
	if camera.is_position_behind(at) or camera.is_position_behind(ahead):return
	var way := (camera.unproject_position(ahead)-camera.unproject_position(at)).normalized()
	# A pull can't be saved up beyond the latch it strains against.
	goal = clampf(goal+motion.dot(way)*PER_PIXEL,maxf(x-.1,_least()),x+.30)

func tick(delta: float) -> void:
	var n := thrown()
	if n >= COUNT:_done();return
	var meet := latch_at(n)-MEET
	var refusal: String = kit.machine.kit_error(id,1)
	if not refusal.is_empty():
		if goal > x+.03:kit._refuse(id,1,refusal)
		goal = minf(goal,x);return
	var before := x
	x = clampf(move_toward(x,goal,PACE*(STRAIN if x >= meet and goal > x else 1.0)*delta),_least(),TRAVEL)
	if before < meet and x > meet:x = meet;kit._play(id,"tick",-6)
	if x-before > .002 and not sliding:sliding = true;kit._play(id,"scrape",-16)
	elif is_equal_approx(x,before):sliding = false
	if x < meet+MEET+OVER:return
	refusal = kit.machine.kit_set(id,true)
	if not refusal.is_empty():
		kit._refuse(id,1,refusal);x = meet;goal = x
		return
	over[n] = maxf(over[n],.45);speed[n] = 3.0
	kit._play(id,"snap",-3,1.0+.07*n)
	x = minf(x+JUMP,TRAVEL);goal = maxf(goal,x);sliding = false
	if thrown() >= COUNT:_done()

## The last latch is over: the view is the player's again, E still down.
func _done() -> void:
	kit.grab.spent = true
	_show_grip(Vector2(-1,-1))
	kit.game.desktop_input.end_spin(0)

func pose(delta: float) -> void:
	var n := thrown();var held: bool = kit.held_id() == id and not kit.grab.get("spent",false)
	if delta <= 0:
		x = rest(n);goal = x
		for k in COUNT:over[k] = 1.0 if k < n else 0.0;speed[k] = 0.0
	else:
		if not held:x = move_toward(x,rest(n),RUN_BACK*delta)
		for k in COUNT:
			if k == n and held:over[k] = clampf((x-latch_at(k)+MEET)/(MEET+OVER),0,1)*.45;speed[k] = 0.0
			else:_spring(k,1.0 if k < n else 0.0,delta)
	record.grip.position = start+Vector3(x,0,0)
	var pivot: Vector3 = RigKit.at(MODEL,"Latch").origin
	for k in COUNT:latches.set_instance_transform(k,Transform3D(Basis(Vector3.BACK,-PI/2*over[k]),pivot+Vector3(PITCH*k,0,0)))
	if held:
		var camera: Camera3D = kit.game.camera
		_show_grip(Vector2(-1,-1) if camera.is_position_behind(grip_point()) else camera.unproject_position(grip_point()))

## Over, or up again when the machine opens it, against its stop with a bounce.
func _spring(k: int, home: float, delta: float) -> void:
	var left: float = absf(home-over[k])
	if left == 0 and speed[k] == 0:return
	speed[k] += SPRING*delta;left -= speed[k]*delta
	if left <= 0:
		left = 0.0;speed[k] *= -BOUNCE
		if speed[k] > -SPRING*delta*1.5:speed[k] = 0.0
	over[k] = home-(left if home > .5 else -left)

## Review: the grip and its handle along the bar, in the root's frame.
func swept() -> Array:
	return range(5).map(func(k):return [["Grip",Vector3(.08,.11,.20),Transform3D(Basis.IDENTITY,start+Vector3(TRAVEL*k/4.0,-.015,.06))]])

func _show_grip(at: Vector2) -> void:
	var hud = kit.game.get("hud")
	if hud != null and hud.has_method("show_grip"):hud.show_grip(at)
