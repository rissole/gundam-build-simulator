extends RefCounted
## The kit's "chain" (rig_controls.gd; rig redesign controls.md, Hand chain):
## an endless hand chain over a pocket wheel that drives a machine through its
## shafts. Hold E on the hauling strand: S hauls it down hand over hand, W runs
## it back, and the mouse looks freely while you stand still. Letting go holds
## the load. A hard stop ends the pull: haul again to go past it.
## The spec's `at` is the wheel's centre, `basis` its axis (+z, away from the
## bracket's upright face CHAIN_OUT behind it). Other keys: side (+1 or -1:
## which strand, along x, you haul), drop (from the wheel's centre to where the
## loop turns back, a whole number of links), hands ([high, low] of the reach,
## below the wheel's centre), per_unit (metres of chain per unit of kit_value), hauls (+1: S
## turns the machine's + way), lamp (a point on an upright face, in the
## mount's frame) with lamp_normal, and post (true: a floor post carries the
## wheel, with a bevel box at its head and the drive shaft down its hauling
## side, POST_SHAFT from its axis; the machine draws the shaft).
## Machine interface: kit_error, kit_at_end, kit_lamp, kit_value (its travel),
## kit_rate and kit_status, as a jog lever's.
const RigKit = preload("res://scripts/rig_kit.gd")
const RigShape = preload("res://scripts/rig_kit_shape.gd")
## The kit's chain: link pitch, the wheel's pitch radius (ten links a turn)
## and its plane ahead of the bracket's face.
const PITCH := .09
const PERIOD := PITCH*2
const RADIUS := PITCH*10/TAU
const CHAIN_OUT := .30
const POST_SHAFT := .125
## Hand speed along the chain, m/s: slowest at each regrip, fastest mid-pull,
## one hand's pull long, and how quickly it answers.
const SLOW := .45
const SURGE := .85
const FASTEST := SLOW+SURGE
const PULL := .65
const ANSWER := 9.0
const TICK := .13
var kit: Node3D
var id: String
var spec: Dictionary
var record: Dictionary
var chain: MultiMeshInstance3D
var wheel: MeshInstance3D
var links := 0
## The first and last link of the reach, which the grip draws and the cue lights.
var reach := Vector2i.ZERO
var held := false
var speed := 0.0
## Metres hauled since the hands took hold (their rhythm), the key held, and
## the one a stop or a refusal has used up.
var hauled := 0.0
var key := 0
var spent := 0
## The keys already down when the hands took hold, until each is let go.
var stale: Array = []
var posed := INF
var last := 0.0

func _init(owner: Node3D, control_spec: Dictionary, control: Dictionary) -> void:
	kit = owner;spec = control_spec;record = control;id = str(spec.id)
	var root: Node3D = record.root
	var fixed := RigShape.new()
	var bracket := Transform3D(Basis.IDENTITY,Vector3(0,0,-CHAIN_OUT))
	var holder: Node3D = root
	if spec.get("post",false):
		holder = Node3D.new();holder.name = "Post";root.add_child(holder)
		var axis: Vector3 = root.global_transform*Vector3(0,0,-CHAIN_OUT-.05)
		holder.global_transform = Transform3D(root.global_basis,Vector3(axis.x,0,axis.z))
		kit._column(fixed,holder,record,axis.y-.09)
	else:kit._base(record,root,Vector3(0,-.075,-CHAIN_OUT-.02),Vector2(.12,.05))
	fixed.frame = holder.global_transform.affine_inverse()*root.global_transform
	if spec.get("post",false):
		var side: float = spec.get("side",1.0)
		fixed.box(bracket*Transform3D(Basis.IDENTITY,Vector3(side*.05,0,-.05)),Vector3(.27,.20,.10),"deep_slate")
		for y: float in [-.62,-1.30]:fixed.box(bracket*Transform3D(Basis.IDENTITY,Vector3(side*.095,y,-.05)),Vector3(.10,.05,.07),"deep_slate")
	fixed.mesh(RigKit.mesh("chain_wheel","ChainWheel"),bracket)
	var mount: Node3D = spec.mount
	var normal: Vector3 = spec.lamp_normal
	var lamp := Transform3D(Basis(Vector3.UP.cross(normal),Vector3.UP,normal),spec.lamp)
	var to_root: Transform3D = root.global_transform.affine_inverse()*mount.global_transform*lamp
	fixed.mesh(RigKit.mesh("wall_lamp","WallLamp"),to_root)
	fixed.commit(holder,"ChainWheel")
	record.lamp = RigKit.lens(root,"wall_lamp","Lens",to_root*RigKit.at("wall_lamp","Lens"))
	record.lamp.material_override = kit.mat(kit.LAMP_OFF)
	wheel = RigKit.add(root,"chain_wheel","Wheel")
	links = roundi((2*float(spec.drop)+TAU*RADIUS)/PITCH)
	assert(links%2==0)
	reach = Vector2i(roundi(float(spec.hands[0])/PERIOD)*2,roundi(float(spec.hands[1])/PERIOD)*2)
	# The links in reach are one mesh under the grip: the part you hold.
	var strand := RigShape.new()
	for k in range(reach.x,reach.y):strand.mesh(RigKit.mesh("chain_link","Link"),_link(k*PITCH,k))
	var middle := _link((reach.x+reach.y)*PITCH/2,0).origin
	record.grip.position = middle
	var hand := strand.commit(record.grip,"Strand");hand.position = -middle
	record["strand"] = hand;record["hand"] = record.grip
	chain = MultiMeshInstance3D.new();chain.name = "Chain";root.add_child(chain)
	chain.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	chain.multimesh = MultiMesh.new();chain.multimesh.transform_format = MultiMesh.TRANSFORM_3D
	chain.multimesh.mesh = RigKit.mesh("chain_link","LinkFar");chain.multimesh.instance_count = links-(reach.y-reach.x)
	last = _travel()
	pose(0.0)

## The hands stay on the chain: E holds you where you stand (desktop input).
func entry() -> Dictionary:
	if held and spec.has("held_key"):return {"stands":true,"held_key":spec.held_key}
	return {"stands":true}
func verb() -> String:return "Haul"

## The wheel's turn, radians, for `metres` of chain hauled.
static func turned(metres: float) -> float:return metres/RADIUS

## Chain run off the hauling side, metres, from the machine's own travel.
func _travel() -> float:return float(kit.machine.kit_value(id))*float(spec.per_unit)*float(spec.hauls)

## The link `along` metres down the loop from the wheel's hauling side; odd
## links lie across even ones.
func _link(along: float, k: int) -> Transform3D:
	var side: float = spec.get("side",1.0)
	var drop: float = spec.drop
	var bend := PI*RADIUS
	var s := fposmod(along,2*drop+2*bend)
	var at: Vector2;var run: Vector2
	if s < drop:at = Vector2(RADIUS,-s);run = Vector2.DOWN
	elif s < drop+bend:
		var turn := (s-drop)/RADIUS
		at = Vector2(cos(turn)*RADIUS,-drop-sin(turn)*RADIUS);run = Vector2(-sin(turn),-cos(turn))
	elif s < 2*drop+bend:at = Vector2(-RADIUS,s-bend-2*drop);run = Vector2(0,1)
	else:
		var turn := PI-(s-2*drop-bend)/RADIUS
		at = Vector2(cos(turn)*RADIUS,sin(turn)*RADIUS);run = Vector2(sin(turn),-cos(turn))
	var y := Vector3(run.x*side,run.y,0)
	var flat := Vector3(0,0,1)
	var x := y.cross(flat)
	var turned := Basis(x,y,flat) if k%2==0 else Basis(flat,y,-x)
	return Transform3D(turned,Vector3(at.x*side,at.y,0))

## The hauling strand where you look at it, within the hands' reach; its middle
## from afar. In hand it is where the pulling hand is.
func grip_point() -> Vector3:
	var frame: Transform3D = record.root.global_transform
	var x: float = RADIUS*float(spec.get("side",1.0))
	var top := frame*Vector3(x,-float(spec.hands[0]),0);var low := frame*Vector3(x,-float(spec.hands[1]),0)
	if held:return top.lerp(low,fposmod(hauled/PULL,1.0)*.8+.1)
	if kit.game.camera == null:return record.grip.global_position
	var eye: Transform3D = kit._eye()
	if eye.origin.distance_to(record.grip.global_position) > float(kit.game.REACH)+1.0:return record.grip.global_position
	var near := Geometry3D.get_closest_points_between_segments(top,low,eye.origin,eye.origin-eye.basis.z*4.0)
	return near[0]

func begin() -> void:
	held = true;speed = 0.0;hauled = PULL*.35;key = 0;spent = 0
	# A key you walked up with does not haul until it is pressed again.
	stale = [KEY_S,KEY_W].filter(_pressed)
	kit._play(id,"tick")

func release() -> void:
	if held and absf(speed) > .1:kit._play(id,"clunk",-8)
	held = false;speed = 0.0
	kit.machine.kit_rate(id,0.0)
	_show_grip(Vector2(-1,-1))

func _pressed(code: Key) -> bool:
	var player = kit.game.get("player_controller")
	return player != null and player.movement_pressed(code)

func _fresh(code: Key) -> bool:return _pressed(code) and not code in stale

func tick(delta: float) -> void:
	var machine: Node = kit.machine
	stale = stale.filter(_pressed)
	var now := int(_fresh(KEY_S))-int(_fresh(KEY_W))
	# A fresh press may meet a stop, or say why it is refused, again.
	if now != key:key = now;spent = 0;kit.grab.told = false
	# Before anything asks about the way on from the stop, whose interlock is
	# not this pull's business (a seated ring refuses the prop).
	_stop_at_end()
	var want := key if spent==0 else 0
	if want != 0:
		var direction: int = want*int(spec.hauls)
		var refusal: String = machine.kit_error(id,direction)
		if not refusal.is_empty():
			kit._refuse(id,direction,refusal);spent = key;want = 0
	# Hand over hand: each pull starts and ends slower than its middle.
	var surge := .5-.5*cos(TAU*hauled/PULL)
	speed = lerpf(speed,want*(SLOW+SURGE*surge),1.0-exp(-ANSWER*delta))
	if want==0 and absf(speed) < .04:speed = 0.0
	if spent != 0 and signf(speed)==spent:speed = 0.0
	machine.kit_rate(id,speed/FASTEST*float(spec.hauls))
	_stop_at_end()

func _stop_at_end() -> void:
	if kit.machine.kit_status(id) != "stop":return
	spent = key;speed = 0.0;kit.machine.kit_rate(id,0.0)
	kit._play(id,"thud");kit._play(id,"clunk",-4)

## Every physics tick: the chain, its wheel and their clicks follow the load,
## whoever moves it.
func pose(_delta: float) -> void:
	var travel := _travel()
	if held:hauled += absf(travel-last)
	if travel != last:
		if floori(travel/TICK) != floori(last/TICK):kit._play(id,"tick",-2)
		if held and floori(hauled/PULL*2) != floori((hauled-absf(travel-last))/PULL*2):kit._play(id,"snap",-16)
		last = travel
	if travel != posed:
		posed = travel
		var offset := fposmod(travel,PERIOD)
		var n := 0
		for k in links:
			if k >= reach.x and k < reach.y:continue
			chain.multimesh.set_instance_transform(n,_link(k*PITCH+offset,k));n += 1
		record.strand.position = -record.grip.position+Vector3(0,-offset,0)
		wheel.basis = Basis(Vector3.BACK,-turned(travel)*float(spec.get("side",1.0)))
	if held:
		var camera: Camera3D = kit.game.camera
		var at := grip_point()
		_show_grip(Vector2(-1,-1) if camera.is_position_behind(at) else camera.unproject_position(at))

## Review: what the running chain passes through, in its root's frame: one
## sample of [part, size, frame] boxes, its two strands and its lowest bend.
func swept() -> Array:
	var drop: float = spec.drop
	var pieces: Array = [["Chain",Vector3(RADIUS*2+.05,RADIUS+.02,.05),Transform3D(Basis.IDENTITY,Vector3(0,-drop-RADIUS/2,0))]]
	for side in [-1,1]:pieces.append(["Chain",Vector3(.05,drop,.05),Transform3D(Basis.IDENTITY,Vector3(side*RADIUS,-drop/2,0))])
	return [pieces]

func _show_grip(at: Vector2) -> void:
	var hud = kit.game.get("hud")
	if hud != null and hud.has_method("show_grip"):hud.show_grip(at)
