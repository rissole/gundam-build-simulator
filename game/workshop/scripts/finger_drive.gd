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
const Lead = preload("res://scripts/finger_lead.gd")
var wire := Lead.new()
var detents := 0
var collar: MeshInstance3D
var pulse := 0.0
var pull := 0.0
const WIND = ["curl","open","close"]
var crank: MeshInstance3D
var handle: MeshInstance3D
var socket: MeshInstance3D

func _init() -> void:
	build_id = ID
	labels = LABELS

func setup(workshop: Node) -> void:
	records = Core.data(Core.FINGER).sources
	equipment_id = "finger_drive"
	setup_drive(workshop,Core.FINGER)

func _tool_piece(shape: Mesh, finish: String) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.mesh = shape
	node.material_override = preload("res://scripts/robot_kit_finish.gd").material("K."+finish)
	add_child(node)
	return node

func _shaft(radius: float, length: float, finish: String) -> MeshInstance3D:
	var shaft := CylinderMesh.new()
	shaft.top_radius = radius
	shaft.bottom_radius = radius
	shaft.height = length
	return _tool_piece(shaft,finish)

func _tool() -> void:
	if not _on_stand() or pending() not in WIND:
		if crank!=null:
			for piece in [crank,handle,socket]:piece.hide()
		return
	if crank==null:
		var bar := BoxMesh.new()
		bar.size = Vector3(.019,.145,.024)
		crank = _tool_piece(bar,"Ochre")
		handle = _shaft(.021,.105,"Rubber")
		socket = _shaft(.014,.205,"Steel")
	# The extension passes through the 31 mm opening in the ivory plate.
	var frame: Transform3D = game.runtime.node(ID).global_transform*Transform3D(
		Basis(Vector3.FORWARD,bend()*PI/2),Vector3.ZERO)
	frame = frame.translated_local(Vector3(0,.428,0)).rotated_local(Vector3.RIGHT,-TAU*7*bend())
	crank.global_transform = frame.translated_local(Vector3(.303,.062,0))
	handle.global_transform = frame.translated_local(Vector3(.36,.124,0)).rotated_local(Vector3.BACK,PI/2)
	socket.global_transform = frame.translated_local(Vector3(.201,0,0)).rotated_local(Vector3.BACK,PI/2)
	for piece in [crank,handle,socket]:piece.show()

func bend() -> float:
	match pending():
		"curl","close":return amount
		"open":return 1.0-amount
	return 1.0 if made.has("close") else 0.0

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
	if part.family=="AR-557":return frame
	var cmd := pending()
	var link := int(part.segment)
	if part.family=="AR-544":
		var lock: String = MOTORS[3-link]
		if not made.has(lock):
			var shaft := Vector3(0,.5-JOINTS[link-1]-.134,0)
			frame = _rotate(frame,shaft,Vector3.RIGHT,PI/2*(1-(amount if cmd==lock else 0.0)))
	if link==1 and part.family in ["AR-545","AR-546","AR-547","AR-567"]:
		var turns := amount if cmd=="spin" else (1.0 if made.has("spin") else 0.0)
		turns += 7*bend()
		var motor: bool = part.family=="AR-546"
		var axis := Vector3(0,.5-(.134 if motor else .072),0)
		frame = _rotate(frame,axis,Vector3.RIGHT,TAU*turns*(44.0/18 if motor else -1.0))
	# Move the holder with the midpoint, so the crank and the far end
	# stay within reach. Only the foot stays square to the bench.
	var angle := bend()*PI/2
	if link>0:return frame.rotated(Vector3.FORWARD,angle)
	var hinge := Vector3.UP*.5
	return frame.translated(hinge.rotated(Vector3.FORWARD,angle)-hinge)

func feed() -> float:
	return 1.0 if made.has("thread") else amount if pending()=="thread" else 0.0

func direction(cmd: String) -> Vector3:
	return Vector3.UP if cmd=="thread" else Vector3.ZERO

# Accumulate the pull even when a single mouse event crosses two sockets.
# Stop briefly on each clip so one quick stroke still gives three clicks.
func drag(action: String, motion: Vector2, reset := false) -> void:
	if action!="thread:"+ID:
		super(action,motion,reset)
		return
	if reset or not action_error(action).is_empty():return
	if grip.is_empty():
		grip = "thread"
		pull = amount
	pull = Motion.slide(Motion.ROWS.finger_pull,pull,motion,screen_axis(grip))

func _pull(delta: float) -> void:
	if pulse>0 or grip!="thread" or amount==pull:return
	var next := Motion.advance(Motion.ROWS.finger_pull,amount,pull,delta)
	if detents<Lead.SOCKETS.size() and next>amount:
		var stop := inverse_lerp(Lead.NOSE,Lead.END,Lead.SOCKETS[detents]+.014)
		next = minf(next,stop+.00001)
	amount = next
	show_motion()

func show_motion() -> void:
	_wire()
	super()

func _wire() -> void:
	var node := _mesh(seats["AR-557"][0])
	if node==null:return
	wire.update(node,feed(),bend()*PI/2)
	if pending()!="thread":
		if collar!=null:collar.hide()
		return
	if collar==null:collar = _shaft(.013,.03,"Bronze")
	collar.show()
	var nose := Lead.nose(amount)
	var through := 0
	for socket in Lead.SOCKETS:
		if nose>=socket+.014:through+=1
	if through!=detents:
		detents = through
		pulse = .14
	var click := pulse/.14
	var at := Vector3(.024,nose-.015,-.045)
	if pulse>0 and detents>0:at.y = Lead.SOCKETS[detents-1]
	collar.global_transform = game.runtime.node(ID).global_transform*Transform3D(Basis.IDENTITY.scaled(Vector3.ONE*(1+.65*click)),at)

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
	elif cmd=="thread":
		if collar==null:_wire()
		node = collar
		label = "Finger lead"
	elif cmd in WIND:
		_tool()
		node = handle
		label = "Crank"
	if node==null:return []
	var extra := {"allowed":[game.assembly_node(ID)],"on_build":ID,"on_work":true,
		"point":node.global_position,"allow_body_hit":cmd=="thread","manual_command":cmd,"input":"drag"}
	if cmd in MOTORS:extra.drag_verb = "Spin"
	elif cmd=="thread":extra.drag_verb = "Pull"
	var entry := control_entry(node,cmd+":"+ID,label,.05,extra)
	# Keep one grip and one set of arrows. Aiming along the arm or
	# extension of the same crank should also take the handle.
	if cmd in WIND:
		entry.grip_segments = [
			[handle.to_global(Vector3.DOWN*.0525),handle.to_global(Vector3.UP*.0525)],
			[crank.to_global(Vector3.DOWN*.0725),crank.to_global(Vector3.UP*.0725)],
			[socket.to_global(Vector3.DOWN*.1025),socket.to_global(Vector3.UP*.1025)]]
	return [entry]

func action_error(action: String) -> String:
	if not _on_stand() or pending().is_empty() or action!=pending()+":"+ID:return "Fit the finger parts"
	if game.model.hands_occupied():return Refusal.HANDS_FULL
	if _needs_roll():return "Roll the finger flat"
	return ""

# A vertical curl would drive the far end through the bench. The normal
# work-stand turn arrow points back to the level position before winding.
func _needs_roll() -> bool:
	return pending() in WIND and _on_stand() and game.runtime.node(ID).global_basis.z.y < cos(PI/12)

func manual_control_entries(objective: Dictionary) -> Array[Dictionary]:
	return [] if _needs_roll() else super(objective)

func winding_sign(cmd: String) -> float:return -1.0 if cmd=="open" else 1.0

func turns_needed(cmd: String) -> float:
	if cmd in WIND:return 7.0
	return .25 if cmd in MOTORS else 1.0

func physics(delta: float) -> void:
	if game.paused or triggers.is_empty():return
	if not _on_stand():
		if made.has("close") and not made.has("shelve") and stored():work(ID,"shelve")
		if crank!=null and crank.visible:_tool()
		return
	handle_grip(delta)
	if pending()=="thread":
		pulse = maxf(0,pulse-delta)
		_pull(delta)
		_wire()
	_tool()

func work_freedom(station: String) -> Variant:
	if not _here(station):return Vector3.ZERO
	return null if bend()>0 else Vector3.RIGHT

func _here(station: String) -> bool:
	return not triggers.is_empty() and game.model.assemblies[ID].location=="station:"+station

func seat_work(station: String, turn: Basis) -> Basis:
	return Basis(Vector3.RIGHT,atan2(turn.y.z,turn.y.y)) if _here(station) else turn

func work_goal(station: String) -> Variant:
	if _here(station) and _needs_roll():return Basis.IDENTITY
	return null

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
	# Equipment is restored before the fitted meshes. Rebuild the flex and
	# its compound after sync_all, before the shelf clearance check.
	if made.has("thread") or pending()=="thread":
		game.model.changed.connect(show_motion,CONNECT_ONE_SHOT)
	show_motion()
