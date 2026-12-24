extends RefCounted
## The kit's "ring" (rig_controls.gd; rig redesign controls.md, Roll ring): an
## arc of hand pins on a turning yoke, or a 60 degree piece of it where the
## whole arc has no room. Hold E on a pin and pull the mouse: the
## load turns with your hand, up to one HAUL either way; let go, the detent
## holds it, and you catch the next pin. Within PLAY of a stop the load runs
## home onto it and stays, held or let go. The view follows by a third of the
## pull and stops before the load leaves the frame.
## The spec's `mount` is the turning part itself, `at` the back of its hub on
## the axis and `basis` faces the operator (+z), so the ring rides the machine.
## Other keys: model (one of MODELS, default the roll ring), speed (degrees per
## second at full rate), arcs (degrees round the axis: one ring for each,
## default [0]; a load that turns half round needs [0, 120, 240], or its pins
## end up at your feet), range ([low, high], degrees), down (+1: pulling down
## turns the machine's + way), detent ({mount, at}: where the fixed detent and
## lamp bolt on; without one the lamp is on the model's own hub) and keep (the
## world points of the load to hold in view, a Callable).
## Machine interface: kit_error, kit_at_end, kit_lamp, kit_value (degrees) and
## kit_rate, as a jog lever's.
const RigKit = preload("res://scripts/rig_kit.gd")
const HANDS := ["Hand_1","Hand_2","Hand_3"]
## Each ring model: its body's node, and its arc's bearings (degrees), radius,
## middle along the axis and half depth, for the review's sweep.
const MODELS := {"roll_ring":{"body":"RollRing","arc":[45,150],"radius":.86,"z":.086},
	"tip_ring":{"body":"TipRing","arc":[70,135],"radius":.80,"z":.026}}
## Degrees of the hand's arc for each pixel pulled, and the longest one haul.
const PER_PIXEL := .2
const HAUL := 34.0
## The view's share of the pull, and the least angle it leaves between the
## load and the frame's edge.
const FOLLOW := 1.0/3.0
const MARGIN := 4.0
## How hard the load chases the hand (per second), and the ring's play
## (degrees): what a locked ring takes up before it clacks, and how close to a
## stop the load settles onto it.
const GAIN := 9.0
const PLAY := 3.0
const TICK := 10.0
var kit: Node3D
var id: String
var spec: Dictionary
var record: Dictionary
var model: String
var arcs: Array
## Where a hand goes on each pin, in the grip's frame.
var hands: Array[Vector3] = []
## The pin in hand, the machine's angle when it was caught, and the pull since.
var pin := -1
var from := 0.0
var pull := 0.0
var last := 0.0
var bumped := false
## The stop the load runs on to after the hand let go; NAN when none.
var home := NAN

func _init(owner: Node3D, control_spec: Dictionary, control: Dictionary) -> void:
	kit = owner;spec = control_spec;record = control;id = str(spec.id)
	model = str(spec.get("model","roll_ring"))
	# Under the grip with its pins: a cue lights the whole ring.
	arcs = spec.get("arcs",[0.0])
	for arc in arcs:
		var turn := Transform3D(Basis(Vector3.BACK,deg_to_rad(arc)),Vector3.ZERO)
		RigKit.add(record.grip,model,MODELS[model].body,turn).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
		RigKit.add(record.grip,model,"Pins",turn)
		for name in HANDS:hands.append(turn*RigKit.at(model,name).origin)
	var hand := Node3D.new();hand.name = "Hand";record.grip.add_child(hand)
	hand.transform = RigKit.at(model,HANDS[1]);record["hand"] = hand
	if spec.has("detent"):
		var foot := Node3D.new();foot.name = "Detent_"+id;(spec.detent.mount as Node3D).add_child(foot)
		foot.transform = Transform3D(spec.basis,spec.detent.at)
		RigKit.add(foot,"ring_pawl","RingPawl")
		record.lamp = RigKit.lens(foot,"ring_pawl","Lamp")
	else:record.lamp = RigKit.lens(record.root,model,"Lamp")
	record.lamp.material_override = kit.mat(kit.LAMP_OFF)
	last = kit.machine.kit_value(id)

func entry() -> Dictionary:return {"input":"spin","drag_target":kit}
func verb() -> String:return "Haul"

func _pin(k: int) -> Vector3:return record.grip.global_transform*hands[k]

## The pin in hand, or the one nearest your aim (the middle one from afar).
func grip_point() -> Vector3:
	if pin >= 0:return _pin(pin)
	var k := _nearest()
	record.hand.position = hands[k]
	return _pin(k)

func _nearest() -> int:
	if kit.game.camera == null:return 1
	var eye: Transform3D = kit._eye()
	var best := 1;var cost := INF
	for k in hands.size():
		var to := _pin(k)-eye.origin
		if to.length() > float(kit.game.REACH):continue
		var off := (-eye.basis.z).angle_to(to)
		if off < cost:cost = off;best = k
	return best

func begin() -> void:
	pin = _nearest();from = kit.machine.kit_value(id);pull = 0.0;last = from;bumped = false;home = NAN
	kit._play(id,"tick")

func release() -> void:
	var value: float = kit.machine.kit_value(id)
	home = _stop_at(value)
	if value == home:home = NAN
	if pin >= 0 and is_nan(home) and absf(last-from) > .5:kit._play(id,"clunk",-8)
	pin = -1;pull = 0.0
	kit.machine.kit_rate(id,0.0)
	_show_grip(Vector2(-1,-1))

## Mouse motion while E holds a pin: down the screen pulls it down.
func drag(motion: Vector2) -> void:
	var before := pull
	pull = clampf(pull+motion.y*PER_PIXEL*float(spec.get("down",1.0)),maxf(-HAUL,float(spec.range[0])-from-PLAY),minf(HAUL,float(spec.range[1])-from+PLAY))
	# An arm at full stretch, or a ring against its stop: the view stops with it.
	if not is_equal_approx(pull,before):_follow_view(motion.y*FOLLOW)

## Turns the view by `pixels` of mouse, as far as the load stays in frame. A
## load already past the edge may only come back.
func _follow_view(pixels: float) -> void:
	var game: Node = kit.game
	if game.get("player_controller") == null:return
	var camera: Camera3D = game.camera
	var half: float = deg_to_rad(camera.fov/2-MARGIN)
	var up := Vector3.UP;var ahead := -camera.global_basis.z;ahead.y = 0;ahead = ahead.normalized()
	var low := -INF;var high := INF
	for point: Vector3 in (spec.keep as Callable).call():
		var to := point-camera.global_position
		if to.dot(ahead) <= .1:continue
		var angle := atan2(to.dot(up),to.dot(ahead))
		low = maxf(low,angle-half);high = minf(high,angle+half)
	var pitch: float = camera.rotation.x
	var before := pitch
	game.player_controller.look(Vector2(0,pixels))
	var after: float = camera.rotation.x
	if after < before:after = maxf(after,minf(low,before))
	else:after = minf(after,maxf(high,before))
	camera.rotation.x = after

## The stop within the ring's play of `degrees`; NAN when none is.
func _stop_at(degrees: float) -> float:
	for stop in spec.range:
		if absf(degrees-float(stop)) < PLAY:return float(stop)
	return NAN

func tick(_delta: float) -> void:
	var machine: Node = kit.machine
	var value: float = machine.kit_value(id)
	var hand := from+pull
	var goal := clampf(hand,float(spec.range[0]),float(spec.range[1]))
	var past := hand-goal
	var stop := _stop_at(goal)
	if not is_nan(stop):goal = stop
	# At its stop, a pull through the ring's play clacks, once until it runs back.
	if absf(hand-value) < PLAY/2:bumped = false
	elif value == goal and not bumped and absf(past) >= PLAY-.01:bumped = true;kit._play(id,"clack")
	var direction := int(signf(goal-value)) if absf(goal-value) > (.05 if is_nan(stop) else 0.0) else 0
	if direction != 0:
		var refusal: String = machine.kit_error(id,direction)
		if not refusal.is_empty():
			if absf(hand-value) >= PLAY-.01 and not bumped:bumped = true;kit._refuse(id,direction,refusal)
			pull = clampf(pull,value-from-PLAY,value-from+PLAY)
			direction = 0
	_run(value,goal,direction,not is_nan(stop))

## Turns the load toward `goal`; onto a stop it runs home instead of easing up to it.
func _run(value: float, goal: float, direction: int, ended: bool) -> void:
	var reach := goal+(direction*2.0 if ended else 0.0)
	kit.machine.kit_rate(id,clampf((reach-value)*GAIN/float(spec.speed),-1.0,1.0) if direction != 0 else 0.0)

## Let go within the ring's play of a stop, the load runs on to it, unless
## something holds it up.
func _settle(value: float) -> void:
	var direction := int(signf(home-value))
	if direction == 0 or absf(home-value) >= PLAY or kit.machine.kit_lamp(id) < 0 or not str(kit.machine.kit_error(id,direction)).is_empty():
		home = NAN;direction = 0
	_run(value,home,direction,true)

## Every physics tick: the detent's clicks follow the load, whoever turns it;
## the grip ring stays on the pin in hand.
func pose(_delta: float) -> void:
	var value: float = kit.machine.kit_value(id)
	if value != last:
		if floori(value/TICK) != floori(last/TICK):kit._play(id,"tick")
		if value in [float(spec.range[0]),float(spec.range[1])] and (pin >= 0 or not is_nan(home)):
			kit._play(id,"thud");kit._play(id,"clunk",-4)
			# The hand arrives with it: what it pulls on is the stop.
			pull = value-from
		last = value
	if pin < 0 and not is_nan(home):_settle(value)
	if pin >= 0:
		var camera: Camera3D = kit.game.camera
		var at := _pin(pin)
		_show_grip(Vector2(-1,-1) if camera.is_position_behind(at) else camera.unproject_position(at))

## Review: what the ring sweeps from where it is now over its whole range, in
## its root's frame: per sample, [part, size, frame] boxes along its arc and
## round its pins. One its machine will not turn from here stays where it is.
func swept() -> Array:
	var out: Array = []
	var value: float = kit.machine.kit_value(id)
	var shape: Dictionary = MODELS[model]
	# The machine's + way brings the operator's left side down.
	var turns: bool = [1,-1].any(func(way):return str(kit.machine.kit_error(id,way)).is_empty())
	for k in (10 if turns else 1):
		var turn := Basis(Vector3.BACK,deg_to_rad((lerpf(spec.range[0],spec.range[1],k/9.0) if turns else value)-value)*float(spec.get("down",1.0)))
		var pieces: Array = []
		# 0.10 m boxes end to end inside the arc.
		var half := rad_to_deg(.05/float(shape.radius));var bars := ceili((shape.arc[1]-shape.arc[0])/half/2)
		for bar in bars*arcs.size():
			var out_to := Basis(Vector3.BACK,deg_to_rad(float(arcs[bar/bars])+lerpf(shape.arc[0]+half,shape.arc[1]-half,(bar%bars)/(bars-1.0))))
			pieces.append([shape.body,Vector3(.06,.10,.03),Transform3D(turn*out_to,turn*(out_to*Vector3(shape.radius,0,shape.z)))])
		var pins: AABB = RigKit.mesh(model,"Pins").get_aabb()
		for hand in hands:pieces.append(["Pins",Vector3(.04,.04,pins.size.z-.04),Transform3D(turn,turn*hand)])
		out.append(pieces)
	return out

func _show_grip(at: Vector2) -> void:
	var hud = kit.game.get("hud")
	if hud != null and hud.has_method("show_grip"):hud.show_grip(at)
