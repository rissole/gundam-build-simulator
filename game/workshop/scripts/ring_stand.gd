extends Node3D
## The stand that holds a chamber ring over the workbench (assets/rig-kit/ring_stand.glb): the arm
## swings about its foot, the yoke tips between the arm's end and the ring, and the cradle under
## the ring turns with it. The arm keeps to the ring's sides and back, never before the player. At
## the end of its way it goes round the back to the other side, quickly, never in one frame.
const RigKit = preload("res://scripts/rig_kit.gd")
const World = preload("res://scripts/workshop_world.gd")
const HUNG := Vector3.LEFT
## Where the arm waits for the crane to fetch the finished rings: in the gap of their frame.
const FETCHED := Vector3(-.70710678,0,-.70710678)
## How far to the front the arm's end comes before it changes sides.
const FRONT := .35
## Radians a second: half round in a fifth of a second.
const SWING := PI/.2
var station: Node3D
var arm: MeshInstance3D
var yoke: MeshInstance3D
var cradle: MeshInstance3D
## The side the arm belongs on, and the turn from the back it has now.
var _side := HUNG
var _at := 0.0
var fetched := false

func setup(at: Node3D) -> void:
	station = at
	name = "RingStand"
	position = at.position
	at.get_parent().add_child(self)
	RigKit.add(self,"ring_stand","Base")
	arm = RigKit.add(self,"ring_stand","Arm")
	yoke = RigKit.add(self,"ring_stand","Yoke")
	cradle = RigKit.add(self,"ring_stand","Cradle")
	for piece: MeshInstance3D in get_children():piece.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	hold(false)

## Up with a ring on it, away without. A ring just hung finds the arm on the player's left, and one
## that is level brings it back there.
func hold(on: bool) -> void:
	if on and not visible:
		_side = HUNG
		_follow(INF)
	visible = on
	set_process(on)

func _process(delta: float) -> void:_follow(delta)

func _follow(delta: float) -> void:
	var ring: Basis = station.basis*World.PREP_BASIS.inverse()
	var up := ring.y
	var side := Vector3.UP.cross(up)
	if side.length() > .02:
		side = side.normalized()
		_side = side if side.dot(_side) >= 0.0 else -side
		if _side.z > FRONT:_side = -_side
	elif up.is_equal_approx(Vector3.UP):_side = FETCHED if fetched else HUNG
	var to := atan2(-_side.x,-_side.z)
	_at = to if delta == INF else move_toward(_at,to,SWING*delta)
	arm.basis = Basis(Vector3.UP,_at-PI/2)
	# The yoke is as far behind its place, round the ring, as the arm is round its foot.
	var x := (-_side-up*up.dot(-_side)).normalized()
	yoke.basis = Basis(up,(_at-to)*(1.0 if up.y >= 0.0 else -1.0))*Basis(x,up,x.cross(up))
	cradle.basis = ring
