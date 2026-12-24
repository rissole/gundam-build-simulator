extends RefCounted
## Kit type "ride" (rig_controls.gd): the drive bar of a machine you ride (kit
## ride_bar). Hold E to tip the bar and lift the brake, then W and S drive
## (toward the bar, back from it); let go and it stops. The kit steers with the
## walking keys, so the rider stands still while the bar is in hand (even one
## who ran aboard); the view stays free. The machine carries the rider with its floor
## (EquipmentRegistry.physics). Beyond a jog lever's interface it asks for:
##   kit_aboard(id) -> bool   the player stands where the machine carries them
##   kit_value(id) -> float   metres along the way, for the wheels over the
##                            rail joints
## Handle frame: the bar's axle; +z toward the rider, +y up.
const RigKit = preload("res://scripts/rig_kit.gd")
const MODEL = "ride_bar"
## The bar's tip with the brake off (radians, toward the rider) and how fast.
const TIP = .35
const TIP_TIME = .12
## Seconds from rest to full speed, and from full speed to rest.
const PICK_UP = .8
const BRAKE = .3
## Its speed while something holds the machine up, so it moves off gently.
const CREEP = .15
const JOINT = 1.1
const POST_HEAD = .07

var kit: Node3D
var id: String
var record: Dictionary
## The way asked for now, and the way whose stop was just reached.
var key := 0
var ended := 0
var joint := INF

func _init(owner: Node3D, spec: Dictionary, control: Dictionary) -> void:
	kit = owner;record = control;id = str(spec.id)
	var root: Node3D = record.root
	var axle: Transform3D = RigKit.at(MODEL,"Bar")
	var face := Transform3D(Basis.IDENTITY,-axle.origin)
	RigKit.add(root,MODEL,"RideBar",face)
	kit._lens(spec,record,root,MODEL,"Lamp",face)
	var hand: Vector3 = (axle.affine_inverse()*RigKit.at(MODEL,"Hand")).origin
	record.grip.position = hand
	kit._mark_hand(record,RigKit.add(record.grip,MODEL,"Bar",Transform3D(Basis.IDENTITY,-hand)),MODEL,"Bar")
	kit._base(record,root,face.origin,Vector2(.18,.13))

func entry() -> Dictionary:
	return {"stands":true,"held_key":"W / S"} if kit.held_id() == id else {"stands":true}
func verb() -> String:return "Drive"
func grip_point() -> Vector3:return record.grip.global_position

func begin() -> void:
	key = 0;ended = 0
	# Whoever ran aboard stops here, not off the far side of the step.
	kit.game.player.velocity.x = 0;kit.game.player.velocity.z = 0
	kit._play(id,"hiss")

## The brake takes the machine to rest from there (pose).
func release() -> void:pass

func tick(delta: float) -> void:
	var machine: Node = kit.machine;var lv: Dictionary = kit.live[id]
	if not machine.kit_aboard(id):
		kit._release();kit.grab = {"id":id,"spent":true};return
	var keys = kit.game.player_controller
	var want: int = int(keys.movement_pressed(KEY_W))-int(keys.movement_pressed(KEY_S))
	if want != key:key = want;kit.grab.told = false
	if want != 0:
		# Held on past a stop it just reached, it rests there without a knock.
		if want == ended:want = 0
		elif want*lv.rate >= 0:
			ended = 0
			var refusal: String = machine.kit_error(id,want)
			if not refusal.is_empty():
				if not kit.grab.told:kit._refuse(id,want,refusal)
				want = 0
	var braking: bool = want == 0 or want*lv.rate < 0
	lv.rate = move_toward(lv.rate,0.0 if braking else float(want),delta/(BRAKE if braking else PICK_UP))
	if not braking and not str(machine.get("blocked_reason")).is_empty():lv.rate = clampf(lv.rate,-CREEP,CREEP)
	machine.kit_rate(id,lv.rate)
	if machine.kit_status(id) == "stop":
		ended = int(signf(lv.rate));lv.rate = 0.0
		machine.kit_rate(id,0.0);kit._play(id,"thud")

func pose(delta: float) -> void:
	var lv: Dictionary = kit.live[id]
	var held: bool = kit.held_id() == id and not kit.grab.get("spent",false)
	# Let go, the bar springs up and the brake takes the machine to rest.
	if not held and absf(lv.rate) > 0 and delta > 0:
		lv.rate = move_toward(lv.rate,0.0,delta/BRAKE)
		kit.machine.kit_rate(id,lv.rate)
		if is_zero_approx(lv.rate):kit._play(id,"clunk",-8)
	lv.p = move_toward(lv.p,1.0 if held else 0.0,delta/TIP_TIME)
	record.arm.basis = Basis(Vector3.RIGHT,TIP*lv.p)
	# The wheels tick over each joint of the rails.
	var now := floorf(float(kit.machine.kit_value(id))/JOINT)
	if now != joint and joint != INF and absf(lv.rate) > 0:kit._play(id,"tick",2)
	joint = now

## Review: the bar's box, tipped through its range, in its root's frame. Its
## foot, up to POST_HEAD, straddles the head of its own post.
func swept() -> Array:
	var bar: AABB = RigKit.mesh(MODEL,"Bar").get_aabb()
	bar.size.y = bar.end.y-POST_HEAD;bar.position.y = POST_HEAD
	return range(5).map(func(k):return [["Bar",bar.size,Transform3D(Basis(Vector3.RIGHT,TIP*k/4.0),Vector3.ZERO)*Transform3D(Basis.IDENTITY,bar.get_center())]])
