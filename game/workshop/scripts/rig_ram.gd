extends RefCounted
## The kit's "ram" (rig_controls.gd; rig redesign controls.md, Ram): a heavy
## bar hung level on four slings from a trolley (kit swing_ram), swung by hand
## to drive a part home. Hold E on the bar across its tail; hold S to draw it
## back, let go of S and it swings. The mouse looks freely while you stand
## still. How far you drew it is how hard it hits; the machine says how far that
## drives the work, and the nose stays on the work while it moves. Let go of E
## with the ram drawn and it is eased back without a blow; let go once it
## swings and the blow still lands. Nothing drives through what is in its way.
## Handle frame: the root is the slings' top pins, +y up, +z toward the
## operator; the bar strikes along -z. The machine moves the root (its trolley)
## and sets `length` to hoist the bar.
## Machine interface: kit_error (direction 1), kit_lamp and
##   kit_gap(id) -> float           metres from the nose, hanging still, to the work
##   kit_strike(id, power) -> bool  a blow of `power` (0..1, energy) lands: true
##                                  when it moves the work
##   kit_status(id) -> String       "driving" while a blow still moves the work
##   kit_way(id, from, to) -> String  what is in the bar's way between two swings
const RigKit = preload("res://scripts/rig_kit.gd")
const Refusal = preload("res://scripts/refusal.gd")
const MODEL = "swing_ram"
## The model's own measures (models/rig-kit/build.py): top pins to the bar's
## axis, the slings' length and where their lugs are above the axis.
const HANG := 1.30
const SLING := 1.24
const LUG := HANG-SLING
const NOSE := .40
const TAIL := .30
const GRAVITY := 9.81
## The whole draw, along its arc, and the share of a full blow's energy that
## counts as one.
const DRAW := .45
const FULL := .92
## Metres a second drawing it: brisk off the plumb line, slow as it climbs; and
## how quickly the weight answers.
const BRISK := .72
const SLOW := .34
const ANSWER := 1.7
## Eased back by hand, and the share of its speed it keeps off the work.
const EASE := .42
const REBOUND := .24
## How quickly a ram nobody drives settles.
const SETTLE := 4.2
var kit: Node3D
var id: String
var record: Dictionary
var slings: Node3D
## Top pins to the bar's axis now: HANG, or less while it is hoisted.
var length := HANG
## Along its arc from plumb: + toward the work. Metres and metres a second.
var x := 0.0
var v := 0.0
## What it is doing: "" hangs or settles, "draw", "swing" until it lands,
## "drive" while the work moves with it, "ease" back by hand.
var state := ""
var held := false
var key := false
## S was already down when E took hold; it does nothing until pressed again.
var stale := false
var landed := 0.0
var stopped := false
var posed := Vector2(INF,INF)

func _init(owner: Node3D, spec: Dictionary, control: Dictionary) -> void:
	kit = owner;record = control;id = str(spec.id)
	var root: Node3D = record.root
	var trolley := RigKit.add(root,MODEL,"Trolley")
	kit._lens(spec,record,trolley,MODEL,"Lamp",Transform3D.IDENTITY)
	slings = RigKit.add(root,MODEL,"Slings")
	record.grip.position = Vector3(0,-HANG,0)
	kit._mark_hand(record,RigKit.add(record.grip,MODEL,"Ram"),MODEL,"Ram")
	pose(0.0)

## The hands stay on the bar: E holds you where you stand (desktop input).
func entry() -> Dictionary:
	return {"stands":true,"held_key":"S"} if kit.held_id() == id else {"stands":true}
func verb() -> String:return "Swing"
func grip_point() -> Vector3:return (record.hand as Node3D).global_position

func _pressed() -> bool:
	var player = kit.game.get("player_controller")
	return player != null and player.movement_pressed(KEY_S)

func begin() -> void:
	held = true;key = false;stale = _pressed()
	kit._play(id,"tick")

## Hands off. A ram still being drawn is eased back; one already swinging lands.
func release() -> void:
	held = false;key = false
	if state == "draw":state = "ease"
	_show_grip(Vector2(-1,-1))

func tick(_delta: float) -> void:
	if stale:stale = _pressed()
	var now: bool = _pressed() and not stale
	if now and not key:kit.grab.told = false
	key = now
	if key and state in ["","ease"]:
		var refusal: String = kit.machine.kit_error(id,1)
		if not refusal.is_empty():
			kit._refuse(id,1,refusal);stale = true;key = false
			return
		state = "draw";kit._play(id,"scrape",-14)
	elif not key and state == "draw":
		state = "swing"

## The machine puts it at rest, hanging `at` metres under its pins: loaded,
## hoisted, folded away.
func rest(at: float = HANG) -> void:
	length = at;x = 0.0;v = 0.0;state = "";stopped = false
	_place()

## Plumb and still.
func still() -> bool:return state.is_empty() and absf(x) < .01 and absf(v) < .03

func pose(delta: float) -> void:
	if delta <= 0 or length != HANG:
		if state.is_empty() or length != HANG:rest(length)
		return
	var gap: float = kit.machine.kit_gap(id)
	match state:
		"draw":
			var up := clampf(-x/DRAW,0.0,1.0)
			v = move_toward(v,-lerpf(BRISK,SLOW,up) if up < 1.0 else 0.0,ANSWER*delta)
			if up < 1.0 and x+v*delta <= -DRAW:kit._play(id,"clunk",-12)
			_go(maxf(x+v*delta,-DRAW))
			if x <= -DRAW:v = 0.0
		"ease":
			v = move_toward(v,EASE*clampf(-x/.12,.15,1.0),ANSWER*2*delta)
			_go(minf(x+v*delta,0.0))
			if x >= 0:v = 0.0;state = ""
		"drive":
			# The nose is on the work for as long as the blow moves it.
			x = maxf(x,gap)
			if kit.machine.kit_status(id) != "driving":
				state = "";v = -landed*REBOUND
		_:
			v -= GRAVITY/HANG*x*delta
			if state != "swing":v *= exp(-SETTLE*delta)
			var next := x+v*delta
			if v > 0 and next >= gap:
				_go(gap)
				if x >= gap-.0005:_land()
			else:_go(next)
			if state.is_empty() and absf(x) < .002 and absf(v) < .008:x = 0.0;v = 0.0
	_place()
	if held:
		var camera: Camera3D = kit.game.camera
		var at := grip_point()
		_show_grip(Vector2(-1,-1) if camera.is_position_behind(at) else camera.unproject_position(at))

## The nose meets the work. Only a swing drives it: a ram that settles taps.
func _land() -> void:
	var fastest := DRAW*DRAW*GRAVITY/HANG
	var energy := clampf((v*v+x*x*GRAVITY/HANG)/fastest,0.0,1.0)
	var swung := state == "swing"
	landed = v
	state = ""
	if swung and kit.machine.kit_strike(id,1.0 if energy >= FULL else energy):state = "drive"
	else:
		if swung:kit._play(id,"clack",-10)
		v = -v*REBOUND

## The bar moves to `to` unless something is in its way; then it stops there.
func _go(to: float) -> void:
	if is_equal_approx(to,x):return
	var reason: String = Refusal.asked(kit.machine.kit_way.bind(id,x,to))
	if reason.is_empty():x = to;stopped = false;return
	v = 0.0
	if stopped:return
	stopped = true
	kit._play(id,"thud",-6)
	if held:kit._refuse(id,1,reason)
	elif kit.game.get("hud") != null:kit.game.hud.tell(reason)

## The bar's frame under the pins, `at` along its arc.
func frame(at: float) -> Transform3D:
	var turn := at/length
	return Transform3D(Basis.IDENTITY,Vector3(0,-length*cos(turn),-length*sin(turn)))

func _place() -> void:
	if posed == Vector2(x,length):return
	posed = Vector2(x,length)
	var bar := frame(x)
	record.grip.position = bar.origin
	# The four slings are one mesh, leant and shortened to the bar's lugs.
	var lug := bar.origin+Vector3(0,LUG,0)
	slings.transform = Transform3D(Basis(Vector3.RIGHT,-lug/SLING,Vector3.BACK),Vector3.ZERO)

## Review and sweeps: the bar and its slings, `at` along the arc, in the root's
## frame: [part, size, frame].
func boxes(at: float) -> Array:
	var bar := frame(at)
	var lug := bar.origin+Vector3(0,LUG,0)
	var lean := Basis(Vector3.RIGHT,atan2(lug.z,-lug.y))
	return [["Bar",Vector3(.21,.21,NOSE+TAIL),bar*Transform3D(Basis.IDENTITY,Vector3(0,0,(TAIL-NOSE)/2))],
		["Grips",Vector3(.34,.06,.05),bar*Transform3D(Basis.IDENTITY,Vector3(0,.13,.262))],
		["Slings",Vector3(.28,lug.length(),.48),Transform3D(lean,lug/2)]]

func swept() -> Array:
	return range(6).map(func(k):return boxes(lerpf(-DRAW,.12,k/5.0)))

func _show_grip(at: Vector2) -> void:
	var hud = kit.game.get("hud")
	if hud != null and hud.has_method("show_grip"):hud.show_grip(at)
