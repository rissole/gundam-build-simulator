extends "res://scripts/turn_rig.gd"
## What comes with the crane's hook for the thrust frame (models/rigs/engine-stands): a bridge under the
## four magnets and on it the head its trip asks for. The plate head goes down through a plate's round
## opening and presses six chucks outwards. The axle head takes a finished axle between two grips over its
## shoulder and swings it from its tongue to lying, in the air. Trips and numbers: tools/engine_crane.py.
const ENGINE := "booster_engine_1"
const LABELS := {"clear":RAISED,"axle_1":"Lay the axle down","axle_1_off":RAISED,"axle_2":"Lay the axle down","axle_2_off":RAISED,"base_off":RAISED}
const AXLES := {"axle_1":"booster_axle_1","axle_2":"booster_axle_2"}
const PLATE := "BP-212__001"
const GRIPPING := {"plate":.8,"axle":1.2}
## How far a chuck travels; an axle grip, and then its quill.
const CHUCK := .012
const GRIP := .1295
const QUILL := .065
var heads := {}
var chucks: Array = []
var trunnions: Array = []

func setup(workshop: Node, crane: Node) -> void:
	if crane == null:
		game = workshop;equipment_id = "engine_head";name = "EngineHead"
		return
	_begin(workshop,"engine_head",crane)

func _build() -> void:
	for node in ["Bridge","Socket"]:RigKit.add(frame,"lift_bridge",node,RigKit.at("lift_bridge",node))
	heads.plate = RigKit.add(frame,"plate_head","PlateHead",RigKit.at("plate_head","PlateHead"))
	for i in 6:chucks.append({"node":RigKit.add(heads.plate,"plate_head","Chuck%d"%i,RigKit.at("plate_head","Chuck%d"%i)),"at":RigKit.at("plate_head","Chuck%d"%i)})
	heads.axle = RigKit.add(frame,"axle_head","AxleHead",RigKit.at("axle_head","AxleHead"))
	for i in 2:
		var pin := Node3D.new();heads.axle.add_child(pin)
		trunnions.append({"node":pin,"at":RigKit.at("axle_head","Trunnion%d"%i),
			"grip":RigKit.add(pin,"axle_head","Grip%d"%i),"quill":RigKit.add(pin,"axle_head","Quill%d"%i)})

func _pose() -> void:
	for kind in heads:heads[kind].visible = kind == _trip().kind
	for chuck in chucks:chuck.node.transform = chuck.at.translated_local(Vector3.RIGHT*CHUCK*grip)
	heads.axle.basis = _yaw(over)
	# The grips close first, then their quills go into the shoulder.
	var shut := clampf(grip/.7,0,1);var bitten := clampf((grip-.7)/.3,0,1)
	for side in trunnions:
		side.node.transform = Transform3D(_roll(over))*side.at
		side.grip.position = Vector3.RIGHT*(.275-GRIP*shut)
		side.quill.position = Vector3.RIGHT*(.300-GRIP*shut-QUILL*bitten)

func _gripping() -> float:return GRIPPING[_trip().kind]
func _wait() -> String:return "Wait for the head"
func _size() -> Vector3:return Vector3(.60,.95,.44) if _trip().kind == "plate" else Vector3(.79,1.0,.32)

## The two ends of an axle, on both sides of it.
func _spots() -> Array:
	var from: Basis = _crane().source_pose.basis.inverse()
	var result: Array = []
	for down in [-.20,.24]:
		for side in [Vector3(.12,0,0),Vector3(-.12,0,0)]:result.append(AssemblyRuntime.vec(_trip().pivot)+from*(side+Vector3.UP*down))
	return result

func rig_solids(pose: Transform3D, _amount: float = 0.0) -> Array[Dictionary]:
	var result: Array[Dictionary] = _crane().rig_solids(pose)
	var at := Transform3D(Basis.IDENTITY,_axis(pose))
	_box(result,at,Vector3(0,.8825,0),Vector3(.60,.035,.32))
	if _trip().kind == "plate":
		_box(result,at,Vector3(0,.4495,0),Vector3(.468,.795,.438))
		return result
	var head := at*Transform3D(_yaw(_over_at(pose)))
	_box(result,head,Vector3(0,.785,0),Vector3(.690,.085,.244))
	for side in [-1.0,1.0]:
		_box(result,head,Vector3(side*.279,.675,0),Vector3(.132,.150,.162))
		_box(result,head,Vector3(side*.325,.350,0),Vector3(.040,.500,.132))
		_box(result,head,Vector3(side*.346,.0,0),Vector3(.090,.146,.146))
	return result

# ------------------------------------------------------------------ the manual
func _labels() -> Dictionary:return LABELS
func kit_verb(_id: String) -> String:return "Lay down"

## The axle lies level in the air or has been put on; or the hook is up off what its trip put down.
func manual_proves(condition: Dictionary) -> bool:
	var id := str(condition.get("owner",""));var made := str(condition.get("turned",""))
	if ride == null or not game.model.assemblies.has(id) or not LABELS.has(made):return false
	if AXLES.has(made):return _is_over(AXLES[made])
	var crane := _crane()
	var laid: String = id if made == "clear" else PLATE if made == "base_off" else AXLES[made.trim_suffix("_off")]
	return _is_over(laid) and not _carried(laid) and (crane.uid != laid or _up())
