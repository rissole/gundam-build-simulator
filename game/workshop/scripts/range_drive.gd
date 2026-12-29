extends "res://scripts/head_drive.gd"
## Angle is measured back from upright. The counter springs return the bare fork,
## but the assembled mast's weight wins as soon as the catch is clear.
const ID = "head_range"
const LABELS = {
	"press":"Press the mast base", "lower":"Lower the mast base", "raise":"Lift the mast base",
	"pull":"Pull the yellow knob", "fold":"Fold the mast base",
	"release":"Pull the yellow knob", "lift":"Lift the mast base",
}
const PULL = ["pull","release"]
const UP = ["raise","lift"]
const DOWN = ["lower","fold"]
var pivot: Vector3
var swing_parts := {}
var rebound := 0.0
var falling := false


func _init() -> void:
	build_id = ID
	labels = LABELS

func setup(workshop: Node) -> void:
	setup_drive(workshop,ID,"range_drive",LABELS)
	if triggers.is_empty():return
	var joint: Dictionary = Core.data(Core.EYE).motions.finder
	pivot = game.runtime.source_to_local(ID)*AssemblyRuntime.vec(joint.pivot)
	for sid in joint.sources:swing_parts[sid] = true

func inclination() -> float:
	var cmd := pending()
	if cmd=="press":return maxf(rebound,amount*.45)
	if cmd in UP:return 1.0-amount
	if cmd in DOWN:return amount
	if cmd=="release" or (made.has("lower") and not made.has("raise")):return 1
	return rebound

func pose(sid: String) -> Transform3D:
	var frame := super(sid)
	var family: String = Core.data(Core.EYE).sources[sid].family
	var cmd := pending()
	var pull := amount if cmd in PULL else (1.0 if (cmd in DOWN+UP and cmd!="lower") or (made.has("lower") and not made.has("raise")) else 0.0)
	if family in ["HD-669","HD-672"]:frame.origin.x += .008*pull
	if family=="HD-670":
		frame = frame.scaled_local(Vector3(1-.54*pull,1,1))
		frame.origin.x += .004*pull
	if swing_parts.has(sid):frame = _rotate(frame,pivot,Vector3.RIGHT,inclination()*PI/2)
	return frame

func show_motion() -> void:
	super()
	# The long spring arm turns with the fork. The short leg stays against the foot.
	for family in ["HD-665-R","HD-665-L"]:
		var spring := _mesh(seats[family][0])
		if spring==null:continue
		if spring.material_override==null:
			var wire := ShaderMaterial.new()
			wire.shader = preload("res://scripts/range_spring.gdshader")
			wire.set_shader_parameter("hinge",pivot-spring.position)
			spring.material_override = wire
			spring.extra_cull_margin = .1
		spring.material_override.set_shader_parameter("angle",inclination()*PI/2)

func direction(cmd: String) -> Vector3:
	if cmd in PULL:return Vector3.RIGHT
	var tangent := (Vector3.BACK+Vector3.DOWN).normalized()
	return -tangent if cmd in UP else tangent

func controls() -> Array[Dictionary]:
	var cmd := pending()
	if not _on_stand() or cmd.is_empty() or falling:return []
	var knob := cmd in PULL
	var node := _mesh(seats["HD-672" if knob else "HD-666"][0])
	if node==null:return []
	var point := node.global_position
	if not knob:
		point = game.runtime.node(ID).to_global(pivot+Vector3.UP.rotated(Vector3.RIGHT,inclination()*PI/2)*.08)
	var extra := {"allowed":[game.assembly_node(ID)],"on_build":ID,"on_work":true,
		"point":point,"manual_command":cmd,"input":"drag"}
	return [control_entry(node,cmd+":"+ID,"Yellow knob" if knob else "Mast base",.05,extra)]

func action_error(action: String) -> String:
	if falling:return Refusal.MOVING
	if not _on_stand() or pending().is_empty() or action!=pending()+":"+ID:return "Fit the finder parts"
	if game.model.hands_occupied():return Refusal.HANDS_FULL
	return ""

func released(cmd: String) -> void:
	if cmd=="press":
		rebound = amount*.45
		if amount<1:amount = 0
	elif cmd in PULL and amount<1:amount = 0
	elif cmd in UP+DOWN and amount<1:
		falling = true
		return
	super(cmd)
	show_motion()

func physics(delta: float) -> void:
	if game.paused or not _on_stand():return
	if rebound>0:
		rebound = move_toward(rebound,0,delta*2)
		show_motion()
	if falling:
		var down := pending() in DOWN
		amount = move_toward(amount,1 if down else 0,delta*1.65)
		falling = amount>0 and amount<1
		if not falling and down:work(ID,pending())
		else:show_motion()
		return
	handle_grip(delta)

func capture() -> Dictionary:
	return {"made":made.duplicate(),"amount":amount}

func validate(data: Variant, candidate: AssemblyModel=null, _world: Dictionary={}) -> Array[String]:
	var bad: Array[String] = ["Invalid range finder drive"]
	if not data is Dictionary or not data.get("made") is Dictionary or typeof(data.get("amount")) not in [TYPE_FLOAT,TYPE_INT] or not (data.amount>=0 and data.amount<=1):return bad
	if data.made.size()>triggers.size():return bad
	for cmd in triggers.keys().slice(0,data.made.size()):
		if data.made.get(cmd)!=true or (candidate!=null and candidate.assemblies[ID].slots[triggers[cmd]]==""):return bad
	return []

func apply(data: Dictionary) -> void:
	_unpack()
	made = data.made.duplicate()
	amount = data.amount
	grip = ""
	rebound = 0
	falling = amount>0 and pending() in UP+DOWN
	if pending()=="press" or pending() in PULL:amount = 0
	show_motion()
