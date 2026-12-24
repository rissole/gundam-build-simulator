extends RefCounted
## Kit type "press" (rig_controls.gd): one big hold-to-run palm button (kit
## palm_button) on a raked housing. Hold E and the cap sinks and the machine
## runs the only way left from where it stands; let go and it stops. At a stop
## the cap springs up: what comes next takes a fresh press. Nothing is aimed or
## moved, so the player looks where they like. Beyond a jog lever's interface
## it asks for:
##   kit_way(id) -> int       the one way it runs now, 1 or -1; 0 none (its
##                            kit_error(id, 0) says why)
##   kit_value(id) -> float   1 once its work is seated: that stop rings
## Handle frame: the middle of the housing's top face; +y the cap's axis, +z
## down the rake, toward the operator.
const RigKit = preload("res://scripts/rig_kit.gd")
const RigShape = preload("res://scripts/rig_kit_shape.gd")
const MODEL = "palm_button"
const SINK = .025
const SINK_TIME = .06
## Seconds from rest to full speed, and from full speed to rest.
const PICK_UP = .25
const BRAKE = .3
## The slate seat's half width under the housing.
const SEAT_HALF = .13

var kit: Node3D
var id: String
var record: Dictionary
## The way this press runs, and the machine's kit_value when it began.
var way := 0
var seated := 0.0

func _init(owner: Node3D, spec: Dictionary, control: Dictionary) -> void:
	kit = owner;record = control;id = str(spec.id)
	var root: Node3D = record.root
	var top: Transform3D = RigKit.at(MODEL,"Cap")
	var face := Transform3D(Basis.IDENTITY,-top.origin)
	var a := SEAT_HALF
	var shape := RigShape.new()
	var holder: Node3D = kit._build_seat(spec,record,shape,[Vector3(-a,0,a),Vector3(a,0,a),Vector3(a,0,-a),Vector3(-a,0,-a)].map(func(corner):return face*corner),[],Vector3.DOWN)
	shape.frame = holder.global_transform.affine_inverse()*root.global_transform
	shape.mesh(RigKit.mesh(MODEL,"PalmButton"),face)
	shape.commit(holder,"PalmButton")
	kit._lens(spec,record,root,MODEL,"Lamp",face)
	var hand: Vector3 = (top.affine_inverse()*RigKit.at(MODEL,"Hand")).origin
	record.grip.position = hand
	kit._mark_hand(record,RigKit.add(record.grip,MODEL,"Cap",Transform3D(Basis.IDENTITY,-hand)),MODEL,"Cap")

func entry() -> Dictionary:return {}
func verb() -> String:return "Press"
func grip_point() -> Vector3:return record.grip.global_position

func begin() -> void:
	way = kit.machine.kit_way(id);seated = kit.machine.kit_value(id)
	kit._play(id,"clunk",-10)

## The machine runs down to rest from there (pose).
func release() -> void:pass

func tick(delta: float) -> void:
	var machine: Node = kit.machine;var lv: Dictionary = kit.live[id]
	# A stop first: the way on from it is not this hold's business.
	if machine.kit_status(id) == "stop":_stop();return
	var refusal: String = machine.kit_error(id,way)
	if way == 0 or not refusal.is_empty():
		lv.rate = 0.0;machine.kit_rate(id,0.0);kit._refuse(id,way,refusal);kit.grab.spent = true;return
	lv.rate = move_toward(lv.rate,float(way),delta/PICK_UP)
	machine.kit_rate(id,lv.rate)
	if machine.kit_status(id) == "stop":_stop()

func _stop() -> void:
	kit.live[id].rate = 0.0;kit.machine.kit_rate(id,0.0);kit.grab.spent = true
	kit._play(id,"clang" if float(kit.machine.kit_value(id)) > seated else "clunk")

func pose(delta: float) -> void:
	var lv: Dictionary = kit.live[id]
	var held: bool = kit.held_id() == id and not kit.grab.get("spent",false)
	if not held and absf(lv.rate) > 0 and delta > 0:
		lv.rate = move_toward(lv.rate,0.0,delta/BRAKE)
		kit.machine.kit_rate(id,lv.rate)
	lv.p = move_toward(lv.p,1.0 if held else 0.0,delta/SINK_TIME)
	record.arm.position = Vector3.DOWN*SINK*lv.p

## Review: the cap's box, sunk through its range, in its root's frame.
func swept() -> Array:
	var cap: AABB = RigKit.mesh(MODEL,"Cap").get_aabb()
	return [0.0,.5,1.0].map(func(p):return [["Cap",cap.size,Transform3D(Basis.IDENTITY,cap.get_center()+Vector3.DOWN*SINK*p)]])
