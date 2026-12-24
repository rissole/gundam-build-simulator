extends RefCounted
## Kit type "run" (rig_controls.gd): one of a pair of palm buttons, one way
## each (kit lift_buttons, foot rig lift). One press of E and the machine runs
## that way to its next stop by itself; a press of either button on the way
## stops it. The cap stays down while it runs. Nothing is held, so the player
## looks and walks where they like, within `leash`; past it the run stops.
## The dock button (rig_palm_button.gd) is the held one.
## The two caps sit in one housing, which the machine draws. Spec keys: pair
## (the other button's id), cap and hand (their nodes in the model), leash
## (metres), and lamp_node (the housing's lens) on the button that has it.
## Beyond a jog lever's interface it asks the machine for:
##   kit_way(id) -> int         the way this button runs, 1 or -1
##   kit_blocked(id) -> String  what holds its run up now, "" when nothing does
##   kit_left(id) -> String     the reason to show once the player walked off
##   kit_halt(id, reason)       the run ends here: keep the reason, lamp red
## Handle frame: where the cap stands at rest; +y the cap's axis, +z down the
## rake, toward the operator.
const RigKit = preload("res://scripts/rig_kit.gd")
const MODEL := "lift_buttons"
const SINK := .02
const SINK_TIME := .06
## How long a press that only stops the run shows its cap down (seconds).
const TAP := .15
## Seconds from rest to full rate (the machine eases its own start), and from
## full rate to rest when a press stops it.
const PICK_UP := .25
const BRAKE := .3

var kit: Node3D
var id: String
var record: Dictionary
var running := false
var _tap := 0.0

func _init(owner: Node3D, spec: Dictionary, control: Dictionary) -> void:
	kit = owner;record = control;id = str(spec.id)
	var hand: Vector3 = RigKit.at(MODEL,str(spec.cap)).affine_inverse()*RigKit.at(MODEL,str(spec.hand)).origin
	record.grip.position = hand
	RigKit.add(record.grip,MODEL,str(spec.cap),Transform3D(Basis.IDENTITY,-hand))
	var mark := Node3D.new();mark.name = "Hand";record.grip.add_child(mark);record["hand"] = mark
	if spec.get("lamp_node") is MeshInstance3D:
		record.lamp = spec.lamp_node;record.lamp.material_override = kit.mat(kit.LAMP_OFF)

func entry() -> Dictionary:return {}
func verb() -> String:return "Press"
func grip_point() -> Vector3:return record.grip.global_position
func begin() -> void:pass
func release() -> void:pass
func tick(_delta: float) -> void:pass

func _other() -> RefCounted:return kit.own[str(kit.specs[id].pair)]

## E: starts the run, or stops whichever of the pair is running. Returns why not.
func press() -> String:
	var other := _other()
	if running or other.running:
		running = false;other.running = false;_tap = TAP
		kit._play(id,"clunk",-8)
		return ""
	var refusal: String = kit.machine.kit_error(id,kit.machine.kit_way(id))
	if not refusal.is_empty():
		kit._play(id,"clack")
		return refusal
	other.halt();running = true
	kit._play(id,"clunk",-8)
	return ""

## The machine goes its own way (a load, automation): forget the run.
func halt() -> void:
	running = false;kit.live[id].rate = 0.0

func pose(delta: float) -> void:
	var lv: Dictionary = kit.live[id]
	if delta > 0 and (running or absf(lv.rate) > 0):_run(lv,delta)
	_tap = maxf(0.0,_tap-delta)
	lv.p = move_toward(lv.p,1.0 if running or _tap > 0 else 0.0,delta/SINK_TIME)
	record.arm.position = Vector3.DOWN*SINK*lv.p

func _run(lv: Dictionary, delta: float) -> void:
	var machine: Node = kit.machine
	if machine.kit_status(id) == "stop":
		halt();machine.kit_rate(id,0.0);kit._play(id,"clunk",-10)
		return
	if not running:
		lv.rate = move_toward(lv.rate,0.0,delta/BRAKE)
		machine.kit_rate(id,lv.rate)
		return
	var way: int = machine.kit_way(id)
	var reason: String = machine.kit_blocked(id)
	if reason.is_empty():reason = machine.kit_error(id,way)
	if reason.is_empty() and kit._eye().origin.distance_to(grip_point()) > float(kit.specs[id].leash):reason = machine.kit_left(id)
	if not reason.is_empty():
		halt();machine.kit_halt(id,reason);kit._play(id,"clunk",-10)
		return
	lv.rate = move_toward(lv.rate,float(way),delta/PICK_UP)
	machine.kit_rate(id,lv.rate)

## Review: the cap's box, sunk through its range, in its root's frame.
func swept() -> Array:
	var cap: AABB = RigKit.mesh(MODEL,str(kit.specs[id].cap)).get_aabb()
	return [0.0,.5,1.0].map(func(p):return [["Cap",cap.size,Transform3D(Basis.IDENTITY,cap.get_center()+Vector3.DOWN*SINK*p)]])
