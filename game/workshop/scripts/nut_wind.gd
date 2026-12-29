extends RefCounted
## A union nut wound tight by the rigs' hand wheels' gesture, as on the leg (line_couplings.gd): E held,
## the mouse circled, one circle one turn, clockwise on. Let go, it stays. The machine that owns the nut
## says where it is and how far it goes.
const RING_PX := 26.0 # the hand's circle round a nut, on screen
var game: Node
## The nut in hand, "" for none; `spent` once it is home, until E is let go.
var held := ""
var spent := false
var _wound := 0.0
var _heading := INF
var _pending := Vector2.ZERO
var _idle := 0.0
var _rate := 0.0
## Where the hand is, in radians clockwise from the top. It circles by itself until the mouse first
## moves, to show what to do.
var _hand := 0.0
var _shown := false

func _init(workshop: Node) -> void:game = workshop

func take(nut: String) -> void:
	held = nut;spent = false;_wound = 0.0;_heading = INF;_pending = Vector2.ZERO;_idle = 0.0;_rate = 0.0;_hand = 0.0;_shown = false

func let_go() -> void:
	held = "";spent = false
	_ring(Vector2(-1,-1))

func finish() -> void:
	spent = true
	_ring(Vector2(-1,-1))

func move(motion: Vector2) -> void:
	if held.is_empty() or spent:return
	_idle = 0.0;_pending += motion
	if _pending.length() < 2.0:return
	var now := _pending.angle()
	_pending = Vector2.ZERO;_shown = true
	if _heading != INF:
		var turned := wrapf(now-_heading,-PI,PI)
		if absf(turned) < deg_to_rad(120.0):_wound += turned
	_heading = now

## Turns made since the last tick, clockwise positive, with the grip drawn round the nut at `at`.
func turns(delta: float, at: Vector3) -> float:
	# A sixth of a second without circling starts a fresh gesture.
	_idle += delta
	if _idle > .16:_heading = INF;_pending = Vector2.ZERO
	var turn := _wound
	_wound = 0.0
	_hand += turn if _shown else delta*TAU/1.5
	_ring(Vector2(-1,-1) if game.camera.is_position_behind(at) else game.camera.unproject_position(at)+Vector2.UP.rotated(_hand)*RING_PX)
	# Faster than a turn a second gears up, to 4x at 2.5 turns a second.
	_rate = lerpf(_rate,absf(turn)/maxf(delta,.001)/TAU,clampf(delta*8.0,0.0,1.0))
	return turn*(1.0+3.0*clampf((_rate-1.0)/1.5,0.0,1.0))/TAU

func _ring(at: Vector2) -> void:
	if game.get("hud") != null and game.hud.has_method("show_grip"):game.hud.show_grip(at)
