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

func pose(sid: String) -> Transform3D:
	return Core.seat(sid).translated(-CENTRE)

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
