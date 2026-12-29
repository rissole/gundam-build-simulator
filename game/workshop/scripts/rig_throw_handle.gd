extends RefCounted
## Kit type "throw" (rig_controls.gd): a two-handed over-centre handle hung
## from the end of the member it works (kit throw_handle). Hold E on the bar
## and pull the mouse: down pulls it down, up pushes it up, whichever way the
## member stands. Its spring stiffens until the crank passes under it (CENTRE);
## then the spring takes the handle home against its stop with a kick, and the
## machine is told. Let go before that and it springs back. The view holds
## still for the pull and is free from the snap, E still down, so you can watch
## what it works. Machine interface: kit_error, kit_value, kit_set and kit_lamp,
## as a toggle's. A machine that runs on after the throw never moves the handle:
## that shows what was asked (kit_value).
## Handle frame: the root is the pivot; the bar stands along +y open and along
## +x closed, and +z is the pivot's axis.
const RigKit = preload("res://scripts/rig_kit.gd")
const MODEL = "throw_handle"
const THROW = 90.0
## The share of the throw at which the crank is past the spring.
const CENTRE = .55
## Degrees of the throw for each pixel pulled.
const PER_PIXEL = .2
## Throws a second at the start of the pull, and how much slower at CENTRE.
const PACE = 1.6
const STIFF = 2.6
## A locked handle's play.
const PLAY = .04
## The spring's drive once over centre (throws per second squared), and what
## the handle keeps of its speed off the stop.
const SPRING = 150.0
const BOUNCE = .34
## The model's axes in the handle frame: its bar hangs along -Y, open.
const BODY = Basis(Vector3(0,0,1),Vector3(0,-1,0),Vector3(1,0,0))

var kit: Node3D
var id: String
var record: Dictionary
var length: float
var spring: Node3D
var rod: Node3D
## In hand: the way it goes (true closes), the pull in degrees and the travel
## made, 0 to 1 of the throw.
var closing := false
var pull := 0.0
var travel := 0.0
## The spring's return: speed in throws per second, and the sound its stop makes.
var speed := 0.0
var landing := ""

func _init(owner: Node3D, spec: Dictionary, control: Dictionary) -> void:
	kit = owner;record = control;id = str(spec.id)
	var pivot: Vector3 = RigKit.at(MODEL,"Handle").origin
	var base := RigKit.add(record.root,MODEL,"ThrowHandle",Transform3D(BODY,-(BODY*pivot)))
	kit._lens(spec,record,base,MODEL,"Lamp",Transform3D.IDENTITY)
	spring = RigKit.add(base,MODEL,"Spring",RigKit.at(MODEL,"Spring"))
	rod = RigKit.add(base,MODEL,"Rod",RigKit.at(MODEL,"Rod"))
	length = (RigKit.at(MODEL,"Hand").origin-pivot).length()
	record.grip.position = Vector3(0,length,0)
	kit._mark_hand(record,RigKit.add(record.grip,MODEL,"Handle",Transform3D(BODY,Vector3(0,-length,0))),MODEL,"Handle")
	# The bracket's plate, bolted to the member's end.
	kit._base(record,record.root,-(BODY*pivot),Vector2(.16,.16))

func entry() -> Dictionary:return {"input":"spin","drag_target":kit}
func verb() -> String:return "Open" if kit._closed(id) else "Close"
func grip_point() -> Vector3:return record.grip.global_position

func begin() -> void:
	closing = not kit._closed(id)
	var p: float = kit.live[id].p
	travel = clampf(p if closing else 1.0-p,0.0,CENTRE*.5);pull = travel*THROW;speed = 0.0;landing = ""
	kit._play(id,"clunk",-14)

func release() -> void:
	if travel > PLAY and not kit.grab.get("spent",false):landing = "clunk"
	_show_grip(Vector2(-1,-1))

## Mouse motion while E holds the bar.
func drag(motion: Vector2) -> void:
	pull = clampf(pull+motion.y*PER_PIXEL*_way_down(),0.0,THROW)

## 1 where this throw pulls the bar down, -1 where it pushes it up.
func _way_down() -> int:
	if kit.specs[id].get("pull_down",false):return 1 if closing else -1
	var frame: Basis = record.root.global_basis
	return 1 if (frame.x.y < frame.y.y) == closing else -1

func tick(delta: float) -> void:
	var way := 1 if closing else -1
	var refusal: String = kit.machine.kit_error(id,way)
	var goal := pull/THROW
	if not refusal.is_empty():
		if goal > PLAY*2:kit._refuse(id,way,refusal)
		goal = minf(goal,PLAY);pull = minf(pull,PLAY*2*THROW)
	travel = move_toward(travel,goal,PACE/lerpf(1.0,STIFF,clampf(travel/CENTRE,0,1))*delta)
	if travel < CENTRE:return
	kit.grab.spent = true
	_show_grip(Vector2(-1,-1))
	kit.game.desktop_input.end_spin(_way_down())
	refusal = kit.machine.kit_set(id,closing)
	if refusal.is_empty():speed = PACE;landing = "kick";kit._play(id,"snap",-4)
	else:kit._refuse(id,way,refusal)

## Every physics tick: in hand, at the travel made; otherwise the spring takes
## it to the stop it belongs at, and it bounces there. `delta` 0 sets it down.
func pose(delta: float) -> void:
	var lv: Dictionary = kit.live[id]
	if kit.held_id() == id and not kit.grab.get("spent",false):
		lv.p = travel if closing else 1.0-travel
		var camera: Camera3D = kit.game.camera
		_show_grip(Vector2(-1,-1) if camera.is_position_behind(grip_point()) else camera.unproject_position(grip_point()))
	else:_settle(lv,1.0 if kit._closed(id) else 0.0,delta)
	if is_equal_approx(float(lv.get("posed",-1.0)),float(lv.p)):return
	lv.posed = lv.p
	record.arm.basis = Basis(Vector3.BACK,-deg_to_rad(THROW*lv.p))
	_pose_spring(lv.p)

## `left` is the travel still to go to the stop.
func _settle(lv: Dictionary, home: float, delta: float) -> void:
	var left: float = absf(home-lv.p)
	if left == 0 and speed == 0:return
	if delta <= 0:lv.p = home;speed = 0.0;return
	speed += SPRING*delta
	left -= speed*delta
	if left <= 0:
		if not landing.is_empty():kit._play(id,landing,0.0 if landing == "kick" else -8.0);landing = ""
		speed *= -BOUNCE
		left = 0.0
		if speed > -SPRING*delta:speed = 0.0
	lv.p = home-signf(home-.5)*left

## The spring between its fixed pin and the crank's, `p` of the way closed.
func _pose_spring(p: float) -> void:
	var pivot: Vector3 = RigKit.at(MODEL,"Handle").origin
	var top: Vector3 = RigKit.at(MODEL,"Spring").origin
	var crank: Vector3 = pivot+Basis(Vector3.RIGHT,-deg_to_rad(THROW*p))*(RigKit.at(MODEL,"Rod").origin-pivot)
	var along := (crank-top).normalized()
	var turn := Basis(Vector3.RIGHT,atan2(-along.z,-along.y))
	spring.transform = Transform3D(turn,top);rod.transform = Transform3D(turn,crank)

## Review: the bar and its arm over the whole throw, in the root's frame: per
## sample, [part, size, frame]. The arm starts clear of its own bracket.
func swept() -> Array:
	return range(7).map(func(k):return boxes(k/6.0))

## The bracket the handle turns in: its plate, cheeks and valve, in the root's frame.
func bracket() -> Array:
	var at := Transform3D(BODY,-(BODY*RigKit.at(MODEL,"Handle").origin))
	return [["Plate",Vector3(.16,.023,.18),at*Transform3D(Basis.IDENTITY,Vector3(0,-.0115,0))],
		["Cheeks",Vector3(.1,.375,.134),at*Transform3D(Basis.IDENTITY,Vector3(0,-.2085,0))],
		["Valve",Vector3(.124,.115,.115),at*Transform3D(Basis.IDENTITY,Vector3(0,-.1125,-.1075))]]

## The same boxes with the handle `p` of the way closed.
func boxes(p: float) -> Array:
	var turn := Basis(Vector3.BACK,-deg_to_rad(THROW*p))
	return [["Arm",Vector3(.05,length-.09,.05),Transform3D(turn,turn*Vector3(0,(length+.09)/2,0))],
		["Bar",Vector3(.05,.05,.26),Transform3D(turn,turn*Vector3(0,length,0))]]

func _show_grip(at: Vector2) -> void:
	var hud = kit.game.get("hud")
	if hud != null and hud.has_method("show_grip"):hud.show_grip(at)
