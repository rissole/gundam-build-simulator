extends "res://scripts/head_drive.gd"
## Native arm axes in Godot. The finger points down Y with the worm along X.
const ID = "arm_finger"
const LABELS = {
	"tip":"Turn the tip motor", "middle":"Turn the middle motor", "base":"Turn the first motor",
	"spin":"Spin the brass gear", "curl":"Curl the finger", "open":"Open the finger",
	"thread":"Pull the lead", "close":"Curl the finger", "shelve":"Carry the finger to aisle 5"
}
const CENTRE = Vector3(.06,-7.10,-.14)
var records := {}

func _init() -> void:
	build_id = ID
	labels = LABELS

func setup(workshop: Node) -> void:
	records = Core.data(Core.FINGER).sources
	setup_drive(workshop,ID,"finger_drive",LABELS,Core.FINGER)

func pending() -> String:
	for cmd in triggers:
		if made.has(cmd):continue
		for sid in triggers[cmd]:
			if game.model.assemblies[ID].slots[sid]=="":return ""
		return cmd
	return ""

const MOTORS = ["tip","middle","base"]
const JOINTS = [0.0,.52,.92]

func pose(sid: String) -> Transform3D:
	var part: Dictionary = records[sid]
	var frame := Transform3D(game.runtime.sources[sid].transform).translated(-CENTRE)
	var cmd := pending()
	var link := int(part.segment)
	if part.family=="AR-544":
		var lock: String = MOTORS[3-link]
		if not made.has(lock):
			var shaft := Vector3(0,.5-JOINTS[link-1]-.134,0)
			frame = _rotate(frame,shaft,Vector3.RIGHT,PI/2*(1-(amount if cmd==lock else 0.0)))
	if link==1 and part.family in ["AR-545","AR-546","AR-547","AR-567"]:
		var turns := amount if cmd=="spin" else (1.0 if made.has("spin") else 0.0)
		var motor: bool = part.family=="AR-546"
		var axis := Vector3(0,.5-(.134 if motor else .072),0)
		frame = _rotate(frame,axis,Vector3.RIGHT,TAU*turns*(44.0/18 if motor else -1.0))
	return frame

func controls() -> Array[Dictionary]:
	if not _on_stand():return []
	var cmd := pending()
	var node: MeshInstance3D
	var label: String
	if cmd in MOTORS:
		node = _mesh(seats["AR-544"][MOTORS.find(cmd)])
		label = "Finger motor"
	elif cmd=="spin":
		node = _mesh(seats["AR-547"].back())
		label = "Brass gear"
	if node==null:return []
	var extra := {"allowed":[game.assembly_node(ID)],"on_build":ID,"on_work":true,
		"point":node.global_position,"manual_command":cmd,"input":"drag"}
	return [control_entry(node,cmd+":"+ID,label,.05,extra)]

func action_error(action: String) -> String:
	if not _on_stand() or pending().is_empty() or action!=pending()+":"+ID:return "Fit the finger parts"
	if game.model.hands_occupied():return Refusal.HANDS_FULL
	return ""

func turns_needed(cmd: String) -> float:
	return .25 if cmd in MOTORS else 1.0

func physics(delta: float) -> void:
	if not game.paused and _on_stand():handle_grip(delta)

func work_freedom(station: String) -> Variant:
	return Vector3.RIGHT if _here(station) else Vector3.ZERO

func _here(station: String) -> bool:
	return not triggers.is_empty() and game.model.assemblies[ID].location=="station:"+station

func seat_work(station: String, turn: Basis) -> Basis:
	return Basis(Vector3.RIGHT,atan2(turn.y.z,turn.y.y)) if _here(station) else turn

func work_goal(_station: String) -> Variant:return null

func capture() -> Dictionary:
	return {"made":made.duplicate(),"amount":amount}

func validate(data: Variant, candidate: AssemblyModel=null, _world: Dictionary={}) -> Array[String]:
	var bad: Array[String] = ["Invalid finger drive"]
	if not data is Dictionary or not data.get("made") is Dictionary or typeof(data.get("amount")) not in [TYPE_FLOAT,TYPE_INT] or not (data.amount>=0 and data.amount<=1):return bad
	if data.made.size()>triggers.size():return bad
	for cmd in triggers.keys().slice(0,data.made.size()):
		if data.made.get(cmd)!=true:return bad
		if candidate!=null:
			for sid in triggers[cmd]:
				if candidate.assemblies[ID].slots[sid]=="":return bad
	return []

func apply(data: Dictionary) -> void:
	_unpack()
	made = data.made.duplicate()
	amount = data.amount
	grip = ""
	show_motion()
