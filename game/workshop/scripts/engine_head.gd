extends CraneParticipant
## What comes with the crane's hook for the thrust frame's plates (models/rigs/engine-stands): a bridge
## under the four magnets and on it a round head, which goes down through a plate's round opening and
## presses six chucks outwards. Empty it hangs reeled up. Trips and numbers: tools/engine_crane.py.
const RigKit = preload("res://scripts/rig_kit.gd")
const RAISED := "Raise the crane"
const LABELS := {"clear":RAISED}
const WAIT := "Wait for the head"
## A grip takes this many seconds; the empty head goes down and up this fast, metres a second.
const GRIPPING := .8
const REEL_SPEED := 1.2
## The magnets' lands over the head's middle, and a magnet's middle over its face.
const LANDS := .900
const MAGNET := .045
## How far a chuck travels.
const CHUCK := .012
var ride: Node3D
var frame: Node3D
var chucks: Array = []
## 0 open to 1 shut; 0 down in the plate to 1 reeled up.
var grip := 0.0
var reel := 1.0

func setup(workshop: Node, crane: Node) -> void:
	game = workshop;equipment_id = "engine_head";name = "EngineHead"
	if crane == null:return
	ride = crane.ride
	frame = Node3D.new();frame.name = "Head";add_child(frame);frame.top_level = true
	for node in ["Bridge","Socket"]:RigKit.add(frame,"lift_bridge",node,RigKit.at("lift_bridge",node))
	RigKit.add(frame,"plate_head","PlateHead",RigKit.at("plate_head","PlateHead"))
	for i in 6:chucks.append({"node":RigKit.add(frame,"plate_head","Chuck%d"%i,RigKit.at("plate_head","Chuck%d"%i)),"at":RigKit.at("plate_head","Chuck%d"%i)})
	for piece in frame.find_children("*","MeshInstance3D",true,false):piece.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	frame.visible = false
	crane.changed.connect(_follow)

# ------------------------------------------------------------------ what the crane carries
## The trip it is out for: its `head` (engine_crane.py), or {}.
func _trip() -> Dictionary:
	var crane := _crane()
	return crane.config.spec.head if crane != null and crane._adapter() == self else {}

func _held() -> bool:return not _trip().is_empty() and _crane().attached_count() > 0
func _axis(pose: Transform3D) -> Vector3:return pose*AssemblyRuntime.vec(_trip().pivot)
## Down in a plate that waits, or with one on it.
func _down() -> bool:return _held() or ride.docked()

func beam_for_load(pose: Transform3D) -> Transform3D:
	return Transform3D(Basis.IDENTITY,_axis(pose)+Vector3.UP*float(_trip().above))

func end_transform(pose: Transform3D, index: int) -> Transform3D:
	var at: Array = _crane().config.spec.spreader_points[index]
	return Transform3D(Basis.IDENTITY,_axis(pose)+Vector3(at[0],LANDS+MAGNET,at[2]))

func cable_position(pose: Transform3D, index: int) -> Vector3:
	return end_transform(pose,index).origin+Vector3.UP*MAGNET

func rig_solids(pose: Transform3D, _amount: float = 0.0) -> Array[Dictionary]:
	var result: Array[Dictionary] = _crane().rig_solids(pose)
	var at := _axis(pose)
	for solid in [[Vector3(0,.8825,0),Vector3(.60,.035,.32)],[Vector3(0,.4495,0),Vector3(.468,.795,.438)]]:
		var box := BoxShape3D.new();box.size = solid[1]
		result.append({"shape":box,"world":Transform3D(Basis.IDENTITY,at+solid[0]),"rig_kind":"contact"})
	return result

func refresh_rig() -> void:
	if ride == null or _trip().is_empty():return
	var trip := _trip()
	var crane := _crane()
	var hanger: Vector3 = crane.beam.global_position+Vector3.DOWN*(float(trip.above)-float(trip.reel)*reel)
	frame.global_transform = Transform3D(Basis.IDENTITY,hanger)
	for chuck in chucks:chuck.node.transform = chuck.at.translated_local(Vector3.RIGHT*CHUCK*grip)
	for index in crane.required_ends:
		var id: String = crane.END_IDS[index]
		var at: Array = crane.config.spec.spreader_points[index]
		crane.end_nodes[id].global_transform = Transform3D(Basis.IDENTITY,hanger+Vector3(at[0],LANDS+MAGNET,at[2]))
		crane._line(crane.cables[id],crane.beam.global_position+AssemblyRuntime.vec(at),hanger+Vector3(at[0],LANDS+2*MAGNET,at[2]),1)

## The empty head under the spreader, from the beam: the crane's own sweep has it with a load.
func hanging() -> Array[Dictionary]:
	var box := BoxShape3D.new();box.size = Vector3(.60,.95,.44)
	return [{"shape":box,"transform":Transform3D(Basis.IDENTITY,Vector3.DOWN*(float(_trip().above)-float(_trip().reel)*reel-box.size.y/2))}]

## Out with the crane's hook for its trips alone.
func _follow() -> void:
	var out: bool = not _trip().is_empty() and ride.visible
	if frame.visible == out:return
	frame.visible = out
	if out:settle()

## As it hangs once nothing moves on it: in its load, down in one, or empty and up.
func settle() -> void:
	if _trip().is_empty():return
	grip = 1.0 if _held() else 0.0
	reel = 0.0 if _down() else 1.0
	refresh_rig()

## A save loaded into a running workshop.
func apply(_data: Dictionary) -> void:
	if ride != null:settle()

func physics(delta: float) -> void:
	if ride == null or game.paused or _trip().is_empty() or not frame.visible:return
	var before := [grip,reel]
	grip = move_toward(grip,1.0 if _held() else 0.0,delta/GRIPPING)
	if _down():reel = move_toward(reel,0.0,REEL_SPEED/float(_trip().reel)*delta)
	elif grip == 0.0:reel = move_toward(reel,1.0,REEL_SPEED/float(_trip().reel)*delta)
	if [grip,reel] != before:refresh_rig()

## Why the crane waits for it, or "".
func frame_error() -> String:
	if _trip().is_empty():return ""
	if ride.docked() and reel > 0.0 or _held() and grip < 1.0:return WAIT
	return WAIT if not _held() and not ride.docked() and _crane().station == "receiver" and not _crane().raised and reel < 1.0 else ""

func empty_hook_error() -> String:return frame_error()

# ------------------------------------------------------------------ the manual
## Whether the row asks for the crane up off what its trip `task` put down, and still does.
func wants_raised(row: Dictionary, task: String, id: String) -> bool:
	return row.get("machine","") == equipment_id and row.get("command","") == "clear" and row.get("task","") == task and not manual_proves({"owner":id,"turned":"clear"})

func manual_commands() -> Array:return LABELS.keys()
func command_label(action: String, _task: String = "") -> String:return LABELS.get(action,"")
func manual_effect(_objective: Dictionary) -> Dictionary:return {"unproven":true}

## The hook is up off the plate it laid down.
func manual_proves(condition: Dictionary) -> bool:
	var id := str(condition.get("owner",""))
	if ride == null or not game.model.assemblies.has(id) or condition.get("turned","") != "clear":return false
	var crane := _crane()
	var trips: Array = crane.tasks.values().filter(func(task):return task.owner == id and task.has("head"))
	return trips.all(func(task):return game.model.assemblies[id].location == "support:"+str(task.receiver_support)) and (crane.uid != id or crane.raised or crane.station != "receiver")

func manual_control_entries(_objective: Dictionary) -> Array[Dictionary]:
	return ride.manual_control_entries("ride_carry") if ride != null else ([] as Array[Dictionary])
