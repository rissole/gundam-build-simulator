extends "res://scripts/turn_rig.gd"
## What comes with the crane's hook for the thrust frame (models/rigs/engine-stands): a bridge under the
## four magnets and on it the head its trip asks for. The plate head goes down through a plate's round
## opening and presses six chucks outwards; the rim head shuts four pairs of fingers round a turned
## chamber's rim. The axle head takes a finished axle between two grips over its
## shoulder and swings it from its tongue to lying, in the air. Trips and numbers: tools/engine_crane.py.
const LABELS := {"clear":RAISED,"axle_1":"Lay the axle down","axle_1_off":RAISED,"axle_2":"Lay the axle down","axle_2_off":RAISED,"axle_3":"Lay the axle down","axle_3_off":RAISED,"axle_4":"Lay the axle down","axle_4_off":RAISED,"base_off":RAISED,"served":RAISED,"joined_off":RAISED}
const AXLES := {"axle_1":"booster_axle_1","axle_2":"booster_axle_2","axle_3":"booster_axle_3","axle_4":"booster_axle_4"}
const GRIPPING := {"plate":.8,"axle":1.2,"rim":.7}
## How far a chuck travels; an axle grip, and then its quill.
const CHUCK := .012
const GRIP := .1295
const QUILL := .065
## The rim fingers' way from open to shut, in degrees about their pins.
const FINGERS := {"Upper":-110.0,"Lower":120.0}
var heads := {}
var chucks: Array = []
var trunnions: Array = []
var fingers: Array = []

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

	heads.rim = RigKit.add(frame,"transfer_head","TransferHead",RigKit.at("transfer_head","TransferHead"))
	for finger in FINGERS:
		for i in 4:fingers.append({"node":RigKit.add(heads.rim,"transfer_head",finger+str(i)),"at":RigKit.at("transfer_head","Pivot"+finger+str(i)),"open":deg_to_rad(FINGERS[finger])})

func _pose() -> void:
	for kind in heads:heads[kind].visible = kind == _trip().kind
	for chuck in chucks:chuck.node.transform = chuck.at.translated_local(Vector3.RIGHT*CHUCK*grip)
	for finger in fingers:finger.node.transform = finger.at*Transform3D(Basis(Vector3.BACK,finger.open*(1.0-grip)))
	heads.axle.basis = _yaw(over)
	# The grips close first, then their quills go into the shoulder.
	var shut := clampf(grip/.7,0,1);var bitten := clampf((grip-.7)/.3,0,1)
	for side in trunnions:
		side.node.transform = Transform3D(_roll(over))*side.at
		side.grip.position = Vector3.RIGHT*(.275-GRIP*shut)
		side.quill.position = Vector3.RIGHT*(.300-GRIP*shut-QUILL*bitten)

func _gripping() -> float:return GRIPPING[_trip().kind]
func _wait() -> String:return "Wait for the head"
func _size() -> Vector3:return {"plate":Vector3(.60,.95,.44),"axle":Vector3(.79,1.0,.32),"rim":Vector3(1.14,.95,1.14)}[_trip().kind]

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
	if _trip().kind == "rim":
		_box(result,at,Vector3(0,.783,0),Vector3(.60,.09,.60))
		for i in 4:_box(result,at*Transform3D(Basis(Vector3.UP,-deg_to_rad(56.25+90.0*i))),Vector3(.545,.435,0),Vector3(.040,.79,.10))
		return result
	var head := at*Transform3D(_yaw(_over_at(pose)))
	_box(result,head,Vector3(0,.785,0),Vector3(.690,.085,.244))
	for side in [-1.0,1.0]:
		_box(result,head,Vector3(side*.279,.675,0),Vector3(.132,.150,.162))
		_box(result,head,Vector3(side*.325,.350,0),Vector3(.040,.500,.132))
		_box(result,head,Vector3(side*.346,.0,0),Vector3(.090,.146,.146))
	return result

# ------------------------------------------------------------------ the chamber's way to its service bed
func source_error(uid: String = "") -> String:return "" if game.model.milestone(uid,"ready") else "Finish the chamber"
## The magnets keep it on the bed until the shoes are in under it.
func release_error(uid: String = "") -> String:
	return game.equipment.get_equipment("engine_bed").release_error(uid)

# ------------------------------------------------------------------ the manual
func _labels() -> Dictionary:return LABELS
func kit_verb(_id: String) -> String:return "Lay down"

## The axle lies level in the air or has been put on; or the hook is up off what its trip put down.
func manual_proves(condition: Dictionary) -> bool:
	var id := str(condition.get("owner",""));var made := str(condition.get("turned",""))
	if ride == null or not game.model.assemblies.has(id) or not LABELS.has(made):return false
	if AXLES.has(made):return _is_over(AXLES[made])
	var crane := _crane()
	var unit := id.right(1)
	if made == "served" and crane.task == "joined_"+unit:return true
	var laid: String = "booster_chamber_"+unit if made in ["served","joined_off"] else id if made == "clear" else "BP-212__00"+unit if made == "base_off" else AXLES[made.trim_suffix("_off")]
	return _is_over(laid) and not _carried(laid) and (crane.uid != laid or _up())
