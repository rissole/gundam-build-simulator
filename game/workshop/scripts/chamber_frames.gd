extends "res://scripts/turn_rig.gd"
## The two frames that come with the crane's hook for the combustion chambers: a hanger under the
## magnets and in it a collar, which grips a chamber by its rim or a finished pair of rings by four
## hooks. In the air the button on the crane's platform turns the load over about the hanger's pins.
## The low bed is the station: a chamber stands on its pads one way up and on its guide vanes the other.
const Layout = preload("res://scripts/hangar_layout.gd")
const LABELS := {"chamber":"Turn the chamber over","rings":"Turn the rings over","away":RAISED,"clear":RAISED}
## A grip takes this many seconds.
const GRIPPING := {"rim":.7,"ring":1.4}
## Reeled up empty its fingers are folded in; they open over the first of the way down.
const OPENING := .12
## A lock pin comes this far out for the turn.
const PIN := .030
const PIN_TIME := .2
## Where the arrowheads may show the turn: on the hoop, by how far under the pins it is and how far out.
const HOOP := {"rim":Vector2(-.400,.64),"ring":Vector2(-.015,.64)}
const SPOTS := 16
## The collars' fingers and hooks, by bearing (models/rigs/chamber-frames/spec.json).
const RIM := [56.25,146.25,236.25,326.25]
const HOOKS := [85.0,175.0,265.0,355.0]
const FINGERS := [["Upper",-.340,-95.0],["Lower",-.440,120.0]]
## Each chamber and the pair of rings that goes on it.
var pairs := {}
## Nodes by name; the collars, fingers and hooks by kind.
var parts := {}
var grips := {"rim":[],"ring":[]}
## How far its lock pins are out.
var pins := 0.0

func setup(workshop: Node, crane: Node) -> void:
	game = workshop
	equipment_id = "chamber_frames"
	pairs = pairs_in(game.model)
	if crane == null or game.leg_layout.blockout.pieces.get("chamber_bed") == null:return
	for id in game.leg_layout.blockout.pieces:
		for own in ["chamber_seat_","chamber_guide_"]:
			if id.begins_with(own):hardware.append(game.leg_layout.blockout.pieces[id].body.get_rid())
	_begin(workshop,equipment_id,crane)

static func pairs_in(model: AssemblyModel) -> Dictionary:
	var result := {}
	for id in model.assemblies:
		var ring: String = model.definitions.assemblies[model.assemblies[id].definition].get("chamber",{}).get("ring","")
		if not ring.is_empty():result[id] = ring
	return result

func _build() -> void:
	parts.frame = frame
	parts.bridge = RigKit.add(frame,"frame_hanger","Bridge")
	parts.yoke = RigKit.add(frame,"frame_hanger","Yoke")
	parts.pins = [0.0,PI].map(func(turned):return RigKit.add(parts.yoke,"frame_hanger","Index",Transform3D(Basis(Vector3.UP,turned))))
	for kind in grips:
		parts[kind] = RigKit.add(parts.yoke,"frame_"+kind,"Collar")
	for bearing in RIM:
		for finger in FINGERS:
			grips.rim.append({"node":RigKit.add(parts.rim,"frame_rim",finger[0]),"at":Transform3D(Basis(Vector3.UP,deg_to_rad(bearing)))*Transform3D(Basis.IDENTITY,Vector3(.545,finger[1],0)),"open":deg_to_rad(finger[2])})
	for bearing in HOOKS:
		var hook := RigKit.add(parts.ring,"frame_ring","Hook")
		grips.ring.append({"node":hook,"tooth":RigKit.add(hook,"frame_ring","Tooth"),"bearing":deg_to_rad(bearing),"fold":PI/2 if bearing == 355.0 else -PI/2})

func _gripping() -> float:return GRIPPING[_trip().kind]
func _size() -> Vector3:return Vector3(1.28,1.38 if _trip().kind == "rim" else 1.26,1.28)

func _spots() -> Array:
	var trip := _trip()
	var hoop: Vector2 = HOOP[trip.kind]
	return range(SPOTS).map(func(i):return AssemblyRuntime.vec(trip.pivot)+Vector3(0,hoop.x,hoop.y).rotated(Vector3.UP,TAU*i/SPOTS+deg_to_rad(trip.yaw)))

func settle() -> void:
	pins = 0.0
	super()

func _move(delta: float) -> void:pins = move_toward(pins,1.0 if rate > 0.0 or over > 0.0 and over < 1.0 else 0.0,delta/PIN_TIME)
func _state() -> Array:return super()+[pins]

func _pose() -> void:
	var trip := _trip()
	parts.yoke.basis = _yaw(over)
	for i in 2:parts.pins[i].position = parts.pins[i].basis.x*PIN*pins
	for kind in grips:
		parts[kind].visible = kind == trip.kind
		parts[kind].basis = Basis(Vector3.RIGHT,deg_to_rad(trip.turn*over))
	var shut := 1.0-(1.0-grip)*clampf((1.0-reel)/OPENING,0,1)
	for finger in grips.rim:finger.node.transform = finger.at*Transform3D(Basis(Vector3.BACK,finger.open*(1.0-shut)))
	# A hook swings in under the rings, comes up to them and shuts its tooth over the inner lip.
	for hook in grips.ring:
		var swung := clampf(shut/.4,0,1);var raised := clampf((shut-.4)/.4,0,1);var bitten := clampf((shut-.8)/.2,0,1)
		hook.node.transform = Transform3D(Basis(Vector3.UP,hook.bearing-PI/2+hook.fold*(1.0-swung)),
			Vector3(.542*sin(hook.bearing),-.155-.160*(1.0-raised),.040+.542*cos(hook.bearing)))
		hook.tooth.position = Vector3(-.020*(1.0-bitten),0,0)

func rig_solids(pose: Transform3D, _amount: float = 0.0) -> Array[Dictionary]:
	var trip := _trip()
	var result: Array[Dictionary] = _crane().rig_solids(pose)
	var hanger := Transform3D(Basis.IDENTITY,_axis(pose))
	var yoke := hanger*Transform3D(_yaw(_over_at(pose)))
	var collar := Transform3D(pose.basis*Basis(Vector3.UP,deg_to_rad(trip.yaw)),hanger.origin)
	_box(result,hanger,Vector3(0,.8825,0),Vector3(.60,.035,.32))
	_box(result,yoke,Vector3(0,.827,0),Vector3(1.28,.085,.18))
	var rim: bool = trip.kind == "rim"
	for side in [-1.0,1.0]:
		_box(result,yoke,Vector3(side*.615,.3975,0),Vector3(.05,.945,.18))
		_box(result,collar,Vector3(side*.572,-.155 if rim else 0.0,0),Vector3(.034,.55 if rim else .24,.30))
	# The hoop with its lugs and fingers, or its feet and hooks, a twelfth of it at a time.
	for i in 12:
		var way := Basis(Vector3.UP,TAU*(i+.5)/12)
		if rim:_box(result,collar*Transform3D(way),Vector3(.555,-.400,0),Vector3(.062,.120,.30))
		else:_box(result,collar*Transform3D(way,Vector3(0,0,.04)),Vector3(.572,-.015,0),Vector3(.036,.070,.31))
	if not rim:
		for hook in grips.ring:_box(result,collar*Transform3D(Basis(Vector3.UP,hook.bearing-PI/2),Vector3(0,0,.04)),Vector3(.515,.0,0),Vector3(.08,.39,.03))
	return result

# ------------------------------------------------------------------ the low bed as a station
## A load goes down only turned over; the rings only on a chamber that is.
func receiving_error(uid: String = "", _destination: String = "") -> String:
	if ride.carrying() and _carried(uid) and not _is_over(uid):return ask("kit:"+BUTTON,LABELS["chamber" if pairs.has(uid) else "rings"])
	if pairs.has(uid):return ""
	return "" if _is_over(pairs.find_key(uid)) else "Turn the chamber over"

func source_error(uid: String = "") -> String:
	return "" if game.model.milestone(uid,"valved") else "Finish the chamber"

func seat_holds(_uid: String = "") -> bool:return true

## The rings' screws wait until the crane is out of the way.
func placement_error(owner: String, sid: String) -> String:
	if not pairs.has(owner) or not "ring" in game.model.slot_definition(owner,sid).get("requires",[]) or _trip().get("kind","") != "ring":return ""
	var crane := _crane()
	if crane.load_owner != owner or crane.station != "receiver":return ""
	if crane.attached_count() > 0:return Refusal.crane(Refusal.MAGNETS_OFF)
	return Refusal.crane(Refusal.RAISE_CRANE) if not crane.raised else ""

# ------------------------------------------------------------------ the manual
func _labels() -> Dictionary:return LABELS

func manual_state() -> Dictionary:
	return {"over":",".join((pairs.keys()+pairs.values()).filter(func(id):return game.model.assemblies.has(id) and _is_over(id)))}

func manual_proves(condition: Dictionary) -> bool:
	var id := str(condition.get("owner",""))
	if ride != null and condition.get("turned","") == "away" and game.model.assemblies.has(id):return _left(id)
	if ride == null or not pairs.has(id) or not game.model.assemblies.has(id):return false
	match str(condition.get("turned","")):
		"chamber":return _is_over(id)
		"rings":return _is_over(pairs[id])
		"level":return game.equipment.get_equipment("ring_catch").lifting(pairs[id])
		"clear":return _is_over(id) and not _carried(id) and (_trip().is_empty() or _crane().uid != id or _up())
	return false

## Whether the crane has brought `id` what its trips put on it and is out of the way of the screws.
func _left(id: String) -> bool:
	var trips: Array = _crane().tasks.values().filter(func(task):return task.owner == id and not str(task.slot).is_empty())
	return not trips.is_empty() and trips.all(func(task):return not str(game.model.assemblies[id].slots[task.slot]).is_empty()) and (_trip().is_empty() or _crane().load_owner != id or _up())

## A chamber turned over stands on the bed as it was put down.
func stand(id: String) -> void:
	var spec := _load_task(id)
	if game.model.assemblies[id].location == "support:"+str(spec.receiver_support):game.assembly_node(id).global_transform = Layout.authored_pose(spec.receiver_pose)

func apply(_data: Dictionary) -> void:
	if ride == null:return
	for id in pairs:
		if game.model.assemblies.has(id):stand(id)
	settle()
