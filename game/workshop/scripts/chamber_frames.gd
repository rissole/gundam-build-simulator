extends CraneParticipant
## The two frames that come with the crane's hook for the combustion chambers: a hanger under the
## magnets and in it a collar, which grips a chamber by its rim or a finished pair of rings by four
## hooks. In the air the button on the crane's platform turns the load over about the hanger's pins.
## The low bed is the station: a chamber stands on its pads one way up and on its guide vanes the other.
const RigKit = preload("res://scripts/rig_kit.gd")
const Layout = preload("res://scripts/hangar_layout.gd")
const WayArrows = preload("res://scripts/way_arrows.gd")
const RAISED := "Raise the crane"
const LABELS := {"chamber":"Turn the chamber over","rings":"Turn the rings over","away":RAISED,"clear":RAISED}
const BUTTON := "over"
const BUTTON_AT := Vector3(-.455,.89,.52)
const BUTTON_SCALE := .65
## A turn takes this many seconds, a grip this many.
const TURNING := 6.0
const GRIPPING := {"rim":.7,"ring":1.4}
## How fast the empty frame is let down round its load and reeled up again, metres a second.
const REEL_SPEED := 1.2
## Reeled up empty its fingers are folded in; they open over the first of the way down.
const OPENING := .12
## A lock pin comes this far out for the turn.
const PIN := .030
const PIN_TIME := .2
## The hanger's magnets over its pins, and a magnet's middle over its face.
const LANDS := .900
const MAGNET := .045
## The arrowheads on the turn's way: on the hoop, by how far under the pins it is and how far out,
## a twelfth of the turn apart.
const HOOP := {"rim":Vector2(-.400,.64),"ring":Vector2(-.015,.64)}
const HEADS := 3
## Places round the hoop that may show them.
const SPOTS := 16
const HEAD := 2.2
## Of two places on the hoop, how much one on its far side counts against one the player looks at.
const FAR_SIDE := .3
## The collars' fingers and hooks, by bearing (models/rigs/chamber-frames/spec.json).
const RIM := [56.25,146.25,236.25,326.25]
const HOOKS := [85.0,175.0,265.0,355.0]
const FINGERS := [["Upper",-.340,-95.0],["Lower",-.440,120.0]]
var kit: RigControls
var ride: Node3D
## Each chamber and the pair of rings that goes on it.
var pairs := {}
## Nodes by name; the collars, fingers and hooks by kind.
var parts := {}
var grips := {"rim":[],"ring":[]}
## 0 open to 1 shut; 0 down round the load to 1 reeled up; how far over the frame is; its pins out.
var grip := 0.0
var reel := 1.0
var over := 0.0
var pins := 0.0
## How fast the button turns the load now, and whether it has run onto the stop.
var rate := 0.0
var post: CollisionShape3D
var arrows: WayArrows
## A place on the turn's way while all of it is out of the player's view, or null.
var out_of_view: Variant = null

func setup(workshop: Node, crane: Node) -> void:
	game = workshop
	equipment_id = "chamber_frames"
	pairs = pairs_in(game.model)
	if crane == null or game.leg_layout.blockout.pieces.get("chamber_bed") == null:return
	ride = crane.ride
	for id in game.leg_layout.blockout.pieces:
		for own in ["chamber_seat_","chamber_guide_"]:
			if id.begins_with(own):hardware.append(game.leg_layout.blockout.pieces[id].body.get_rid())
	_build_frames()
	_build_button()
	arrows = WayArrows.new()
	add_child(arrows)
	arrows.setup(game.runtime)
	crane.changed.connect(_follow)

static func pairs_in(model: AssemblyModel) -> Dictionary:
	var result := {}
	for id in model.assemblies:
		var ring: String = model.definitions.assemblies[model.assemblies[id].definition].get("chamber",{}).get("ring","")
		if not ring.is_empty():result[id] = ring
	return result

func _build_frames() -> void:
	var frame := Node3D.new();frame.name = "Frame";add_child(frame);frame.top_level = true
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
	for piece in frame.find_children("*","MeshInstance3D",true,false):piece.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	frame.visible = false

## The kit's hold button on a post on the platform's free corner, facing whoever stands at the controls.
func _build_button() -> void:
	kit = RigControls.new();add_child(kit);kit.setup(game,self)
	var toward := Basis(Vector3.UP,atan2(.355,-.37))*Basis(Vector3.RIGHT,deg_to_rad(25.0))
	kit.add({"id":BUTTON,"type":"press","label":"Load","mount":ride.platform,"at":BUTTON_AT,"basis":toward.scaled(Vector3.ONE*BUTTON_SCALE),
		"post":true,"stand_on_mount":true,"radius":.13,"lamp":true,"allowed":[ride.body],"stand_offset":Vector3(.355,0,-.37)})
	# The platform's own body has the post, so that it goes along in the crane's sweeps.
	var column: StaticBody3D = kit.parts[BUTTON].post
	column.collision_layer = 0
	post = column.get_child(0).duplicate();post.name = "Collision_TurnPost"
	post.set_meta("authored",ride.MODEL_PLATFORM+ride.platform.global_transform.affine_inverse()*column.global_position)
	ride.body.add_child(post)
	_show_button()

# ------------------------------------------------------------------ what the crane carries
## The trip the frames are out for: its `turnover` (chamber_crane.py), or {}.
func _trip() -> Dictionary:
	var crane := _crane()
	return crane.config.spec.turnover if crane != null and crane._adapter() == self else {}

func _load_task(uid: String) -> Dictionary:
	for task in _crane().tasks.values():
		if task.has("turnover") and task.load_uid == uid:return task
	return {}

func _carried(uid: String = "") -> bool:
	var crane := _crane()
	return not _trip().is_empty() and crane._crane_owned() and (uid.is_empty() or crane.uid == uid)

func _held() -> bool:return not _trip().is_empty() and _crane().attached_count() > 0

## How far over a load hangs, 0 to 1, from how it is turned: a save needs no more.
func _over_at(frame: Transform3D, trip: Dictionary = _trip()) -> float:
	var up := frame.basis.y.normalized()
	var turned: float = atan2(Vector2(up.x,up.z).length(),up.y)/deg_to_rad(absf(trip.turn))
	return 0.0 if turned < .0005 else 1.0 if turned > .9995 else turned

func _yaw(turned: float) -> Basis:return Basis(Vector3.UP,deg_to_rad(_trip().yaw+_trip().slew*turned))

## The load turned so far over, its collar's middle at `axis`.
func _turned(turned: float, axis: Vector3) -> Transform3D:
	var trip := _trip()
	var basis: Basis = _yaw(turned)*Basis(Vector3.RIGHT,deg_to_rad(trip.turn*turned))*Basis(Vector3.UP,deg_to_rad(trip.yaw)).inverse()
	if turned == 0.0:basis = _crane().source_pose.basis
	if turned == 1.0:basis = _crane().receiver_pose.basis
	return Transform3D(basis,axis-basis*AssemblyRuntime.vec(trip.pivot))

func _axis(frame: Transform3D) -> Vector3:return frame*AssemblyRuntime.vec(_trip().pivot)

## Whether `uid` hangs in its frame, or has been, the way up it is to stand.
func _is_over(uid: String) -> bool:
	if _carried(uid):return _over_at(_crane().current_load_pose()) == 1.0
	var location := str(game.model.assemblies[uid].location)
	if pairs.has(uid):return location not in ["support:"+str(_load_task(uid).source_support),"support:crane_rigging"]
	return location == "parent"

# ------------------------------------------------------------------ the crane's rig
func beam_for_load(frame: Transform3D) -> Transform3D:
	return Transform3D(Basis.IDENTITY,_axis(frame)+Vector3.UP*float(_trip().above))

func end_transform(frame: Transform3D, index: int) -> Transform3D:
	var at: Array = _crane().config.spec.spreader_points[index]
	return Transform3D(Basis.IDENTITY,_axis(frame)+Vector3(at[0],LANDS+MAGNET,at[2]))

func cable_position(frame: Transform3D, index: int) -> Vector3:
	return end_transform(frame,index).origin+Vector3.UP*MAGNET

func rig_solids(frame: Transform3D, _amount: float = 0.0) -> Array[Dictionary]:
	var trip := _trip()
	var result: Array[Dictionary] = _crane().rig_solids(frame)
	var hanger := Transform3D(Basis.IDENTITY,_axis(frame))
	var yoke := hanger*Transform3D(_yaw(_over_at(frame)))
	var collar := Transform3D(frame.basis*Basis(Vector3.UP,deg_to_rad(trip.yaw)),hanger.origin)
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

static func _box(into: Array[Dictionary], frame: Transform3D, at: Vector3, size: Vector3) -> void:
	var box := BoxShape3D.new();box.size = size
	into.append({"shape":box,"world":frame.translated_local(at),"rig_kind":"contact"})

## Down round a load that waits, or with a load in it.
func _down() -> bool:return _held() or ride.docked()

func refresh_rig() -> void:
	if ride == null:return
	var trip := _trip()
	if _held():over = _over_at(_crane().current_load_pose())
	var crane := _crane()
	var hanger: Vector3 = crane.beam.global_position+Vector3.DOWN*(float(trip.above)-float(trip.reel)*reel)
	parts.frame.global_transform = Transform3D(Basis.IDENTITY,hanger)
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
	for index in crane.required_ends:
		var id: String = crane.END_IDS[index]
		var at: Array = crane.config.spec.spreader_points[index]
		crane.end_nodes[id].global_transform = Transform3D(Basis.IDENTITY,hanger+Vector3(at[0],LANDS+MAGNET,at[2]))
		crane._line(crane.cables[id],crane.beam.global_position+AssemblyRuntime.vec(at),hanger+Vector3(at[0],LANDS+2*MAGNET,at[2]),1)

## The empty frame under the spreader, from the beam: the crane's own sweep has it with a load.
func hanging() -> Array[Dictionary]:
	var box := BoxShape3D.new();box.size = Vector3(1.28,1.38 if _trip().kind == "rim" else 1.26,1.28)
	return [{"shape":box,"transform":Transform3D(Basis.IDENTITY,Vector3.DOWN*(float(_trip().above)-float(_trip().reel)*reel-.92+box.size.y/2))}]

## An emptied hook leaves its load once the frame is off it.
func empty_hook_error() -> String:return frame_error()

## Out with the crane's hook for its trips alone.
func _follow() -> void:
	var out: bool = not _trip().is_empty() and ride.visible
	if parts.frame.visible != out:
		parts.frame.visible = out
		if out:settle()
	_show_button()

func _show_button() -> void:
	var out: bool = not _trip().is_empty() and ride.visible
	kit.parts[BUTTON].root.visible = out
	post.disabled = not out

## As the frame hangs once nothing moves on it: on its load, down round one, or empty and up.
func settle() -> void:
	if _trip().is_empty():return
	grip = 1.0 if _held() else 0.0
	reel = 0.0 if _down() else 1.0
	pins = 0.0
	rate = 0.0
	if not _held():over = 0.0
	refresh_rig()

func physics(delta: float) -> void:
	if ride == null or game.paused:return
	_show_way()
	if _trip().is_empty() or not parts.frame.visible:return
	var before := [grip,reel,over,pins]
	if rate > 0.0:_turn(delta)
	var held := _held()
	grip = move_toward(grip,1.0 if held else 0.0,delta/GRIPPING[_trip().kind])
	# It comes down only the way up its load waits, and goes up only with its grip open.
	if _down():
		if held or over == 0.0:reel = move_toward(reel,0.0,REEL_SPEED/float(_trip().reel)*delta)
	elif grip == 0.0:reel = move_toward(reel,1.0,REEL_SPEED/float(_trip().reel)*delta)
	if not held and reel == 1.0:over = move_toward(over,0.0,delta/2.0)
	pins = move_toward(pins,1.0 if rate > 0.0 or over > 0.0 and over < 1.0 else 0.0,delta/PIN_TIME)
	if [grip,reel,over,pins] != before:refresh_rig()

## Why the crane waits for its frame, or "".
func frame_error() -> String:
	if _trip().is_empty():return ""
	if ride.docked() and (reel > 0.0 or over > 0.0) or _held() and grip < 1.0:return "Wait for the frame"
	return "Wait for the frame" if not _held() and not ride.docked() and _crane().station == "receiver" and not _crane().raised and reel < 1.0 else ""

# ------------------------------------------------------------------ the turn
## Where the load is wanted next, for the crane's ghost: turned over where it hangs, high enough. null once it is.
func turning_target() -> Variant:
	if not _carried() or ride.phase != "fly":return null
	var axis := _axis(ride.load_frame)
	if _over_at(ride.load_frame) == 1.0:return null
	return _turned(1.0,Vector3(axis.x,maxf(axis.y,float(_trip().clear)),axis.z))

func turn_ready() -> bool:return kit_error(BUTTON,1).is_empty()

func _turn(delta: float) -> void:
	var from: Transform3D = ride.load_frame
	var to := _turned(minf(1.0,_over_at(from)+rate*delta/TURNING),_axis(from))
	blocked_reason = _crane()._sweep(from,to)
	if not blocked_reason.is_empty():rate = 0.0;return
	ride.velocity = Vector3.ZERO
	ride.load_frame = to
	_crane()._refresh()

## The way the hoop is about to go, where the player sees it go furthest: in view, if any of it is.
func _show_way() -> void:
	out_of_view = null
	if rate > 0.0 or _trip().is_empty() or not turn_ready():arrows.clear();return
	var trip := _trip()
	var now := _over_at(ride.load_frame)
	var axis := _axis(ride.load_frame)
	var eye: Vector3 = game.camera.global_position
	var hoop: Vector2 = HOOP[trip.kind]
	var best := []
	var furthest := 0.0
	var some := false
	for i in SPOTS:
		var spot: Vector3 = AssemblyRuntime.vec(trip.pivot)+Vector3(0,hoop.x,hoop.y).rotated(Vector3.UP,TAU*i/SPOTS+deg_to_rad(trip.yaw))
		var points: Array = range(HEADS+1).map(func(k):return _turned(minf(1.0,now+k/12.0),axis)*spot)
		var seen: float = (points[1]-points[0]).slide((eye-points[0]).normalized()).length()
		# Past half way the whole hoop can lie beyond its pins: the way still shows then, through it.
		if (points[0]-axis).slide(Vector3.UP).dot((eye-axis).slide(Vector3.UP)) < -.01:seen *= FAR_SIDE
		var shown: int = points.slice(1).filter(_in_view).size()
		if shown > 0 and not some:furthest = 0.0;some = true
		if some:seen *= float(shown)/HEADS
		if seen > furthest+.001:
			furthest = seen
			best = points
	arrows.along(best,eye,HEAD)
	if not some and not best.is_empty():out_of_view = best[1]

## Whether an arrowhead there is all on the screen.
func _in_view(point: Vector3) -> bool:
	var camera: Camera3D = game.camera
	if camera.is_position_behind(point):return false
	var screen := camera.get_viewport().get_visible_rect()
	var long: float = arrows.head.mesh.get_aabb().size.length()*.5*HEAD
	var axes := camera.global_basis
	return [axes.x,-axes.x,axes.y,-axes.y].all(func(way):return screen.has_point(camera.unproject_position(point+way*long)))

## Where to look for the turn's way, while none of it is in view; else null.
func manual_way() -> Variant:return out_of_view

func kit_way(_id: String) -> int:return 1 if _held() and not _is_over(_crane().uid) else 0
func kit_value(_id: String) -> float:return float(_held() and _is_over(_crane().uid))
func kit_status(_id: String) -> String:return "stop" if kit_value(BUTTON) == 1.0 and rate > 0.0 else ""
func kit_lamp(_id: String) -> int:return int(kit_value(BUTTON))
func kit_verb(_id: String) -> String:return "Turn over"
func kit_at_end(_id: String, _direction: int) -> bool:return false

func kit_rate(_id: String, value: float) -> void:
	if value == 0.0:blocked_reason = ""
	rate = value

func kit_error(_id: String, _direction: int) -> String:
	if not _held():return Refusal.to("service_crane","ride:magnets","Engage the magnets") if ride.docked() else Refusal.LOWER_CRANE
	if _is_over(_crane().uid):return "Already there"
	if ride.phase != "fly" or _axis(ride.load_frame).y < float(_trip().clear)-.001:return Refusal.to("service_crane","ride:operate",Refusal.RAISE_CRANE)
	return hold_reason() if not blocked_reason.is_empty() else ""

func controls() -> Array[Dictionary]:
	return kit.controls() if kit != null and kit.parts[BUTTON].root.visible else ([] as Array[Dictionary])

func action_error(action: String) -> String:
	if action != "kit:"+BUTTON or kit == null:return super(action)
	return kit_error(BUTTON,0)

# ------------------------------------------------------------------ the low bed as a station
## Whether the row asks for the crane up off what its trip `task` put down, and still does.
func wants_raised(row: Dictionary, task: String, id: String) -> bool:
	return row.get("machine","") == equipment_id and LABELS.get(row.get("command",""),"") == RAISED and row.get("task","") == task and not manual_proves({"owner":id,"turned":row.command})

## A load goes down only turned over; the rings only on a chamber that is.
func receiving_error(uid: String = "", _destination: String = "") -> String:
	if ride.carrying() and _carried(uid) and not _is_over(uid):return ask("kit:"+BUTTON,LABELS["chamber" if pairs.has(uid) else "rings"])
	if pairs.has(uid):return ""
	return "" if _is_over(pairs.find_key(uid)) else "Turn the chamber over"

func source_error(uid: String = "") -> String:
	return "" if game.model.milestone(uid,"valved") else "Finish the chamber"

func lift_error(_uid: String = "") -> String:return frame_error()
func seat_holds(_uid: String = "") -> bool:return true

## The rings' screws wait until the crane is out of the way.
func placement_error(owner: String, sid: String) -> String:
	if not pairs.has(owner) or not "ring" in game.model.slot_definition(owner,sid).get("requires",[]) or _trip().get("kind","") != "ring":return ""
	var crane := _crane()
	if crane.load_owner != owner or crane.station != "receiver":return ""
	if crane.attached_count() > 0:return Refusal.crane(Refusal.MAGNETS_OFF)
	return Refusal.crane(Refusal.RAISE_CRANE) if not crane.raised else ""

# ------------------------------------------------------------------ the manual
func manual_commands() -> Array:return LABELS.keys()
func command_label(action: String, _task: String = "") -> String:return LABELS.get(action,"")
func manual_effect(_objective: Dictionary) -> Dictionary:return {"unproven":true}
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
		"clear":return _is_over(id) and not _carried(id) and (_crane().uid != id or _up())
	return false

## Whether the crane has brought `id` what its trips put on it and is out of the way of the screws.
func _left(id: String) -> bool:
	var trips: Array = _crane().tasks.values().filter(func(task):return task.owner == id and not str(task.slot).is_empty())
	return not trips.is_empty() and trips.all(func(task):return not str(game.model.assemblies[id].slots[task.slot]).is_empty()) and (_crane().load_owner != id or _up())

## Whether the hook is up off what it put down.
func _up() -> bool:return _crane().raised or _crane().station != "receiver"

## Up first, at the crane's own controls; then the button.
func manual_control_entries(objective: Dictionary) -> Array[Dictionary]:
	if ride == null:return []
	if LABELS[objective.command] == RAISED:return ride.manual_control_entries("ride_carry")
	if ride.out_of_reach():return _crane().console_entries()
	if turn_ready():return controls()
	return ride.manual_control_entries("ride_carry")

func manual_target(_objective: Dictionary) -> Variant:
	return ride.load_ghost.bounds() if ride != null and ride.load_ghost.visible else null

func _manual_refusal(objective: Dictionary) -> String:return kit_error(BUTTON,1) if LABELS[objective.command] != RAISED else ""

## A chamber turned over stands on the bed as it was put down.
func stand(id: String) -> void:
	var spec := _load_task(id)
	if game.model.assemblies[id].location == "support:"+str(spec.receiver_support):game.assembly_node(id).global_transform = Layout.authored_pose(spec.receiver_pose)

func apply(_data: Dictionary) -> void:
	if ride == null:return
	for id in pairs:
		if game.model.assemblies.has(id):stand(id)
	settle()
