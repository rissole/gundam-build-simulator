extends CraneParticipant
## What comes with the crane's hook to hold one kind of load: it hangs reeled up under the magnets, goes
## down round its load or into it and grips it. Where the trip says so, the button on the crane's platform
## turns the load over in the air. chamber_frames.gd and engine_head.gd are two. A trip's numbers
## (tools/chamber_crane.py, engine_crane.py) are its `hanger`: the `pivot` the load hangs and turns about,
## how far it turns and which way round, how high for that, and how long the rig is.
const RigKit = preload("res://scripts/rig_kit.gd")
const WayArrows = preload("res://scripts/way_arrows.gd")
const RAISED := "Raise the crane"
const BUTTON := "over"
const BUTTON_AT := Vector3(-.455,.89,.52)
const BUTTON_SCALE := .65
## Seconds for half a turn over.
const TURNING := 6.0
## How fast the empty rig is let down and reeled up again, metres a second.
const REEL_SPEED := 1.2
## The magnets' lands over the pivot, and a magnet's middle over its face.
const LANDS := .900
const MAGNET := .045
## The arrowheads on the turn's way, so many degrees apart.
const HEADS := 3
const APART := 15.0
const HEAD := 2.2
## Of two places on the load, how much one on its far side counts against one the player looks at.
const FAR_SIDE := .3
var kit: RigControls
var ride: Node3D
var frame: Node3D
## 0 open to 1 shut; 0 down at the load to 1 reeled up; how far over the load is.
var grip := 0.0
var reel := 1.0
var over := 0.0
## How fast the button turns the load now, and whether it has run onto the stop.
var rate := 0.0
var post: CollisionShape3D
var arrows: WayArrows
## A place on the turn's way while all of it is out of the player's view, or null.
var out_of_view: Variant = null

## The empty node its pieces hang in, and the button.
func _begin(workshop: Node, id: String, crane: Node) -> void:
	game = workshop;equipment_id = id;name = id.to_pascal_case()
	ride = crane.ride
	frame = Node3D.new();frame.name = "Frame";add_child(frame);frame.top_level = true
	_build()
	for piece in frame.find_children("*","MeshInstance3D",true,false):piece.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	frame.visible = false
	_build_button()
	arrows = WayArrows.new()
	add_child(arrows)
	arrows.setup(game.runtime)
	crane.changed.connect(_follow)

# What each rig has of its own.
func _build() -> void:pass
## Its pieces as `grip`, `reel` and `over` have them.
func _pose() -> void:pass
## Seconds for a grip.
func _gripping() -> float:return 1.0
## What the crane waits for.
func _wait() -> String:return "Wait for the frame"
## The empty rig's size under the magnets.
func _size() -> Vector3:return Vector3.ONE
## Places on the load, from its pivot, that may show its way round.
func _spots() -> Array:return []
## Command -> its words.
func _labels() -> Dictionary:return {}

## The kit's hold button on a post on the platform's free corner, facing whoever stands at the controls.
func _build_button() -> void:
	kit = RigControls.new();add_child(kit);kit.setup(game,self)
	var toward := Basis(Vector3.UP,atan2(.355,-.37))*Basis(Vector3.RIGHT,deg_to_rad(25.0))
	kit.add({"id":BUTTON,"type":"press","label":"Load","mount":ride.platform,"at":BUTTON_AT,"basis":toward.scaled(Vector3.ONE*BUTTON_SCALE),
		"post":true,"stand_on_mount":true,"radius":.13,"lamp":true,"allowed":[ride.body],"stand_offset":Vector3(.355,0,-.37)})
	# The platform's own body has the post, so that it goes along in the crane's sweeps.
	var column: StaticBody3D = kit.parts[BUTTON].post
	column.collision_layer = 0
	post = column.get_child(0).duplicate();post.name = "Collision_"+name+"Post"
	post.set_meta("authored",ride.MODEL_PLATFORM+ride.platform.global_transform.affine_inverse()*column.global_position)
	ride.body.add_child(post)
	_show_button()

# ------------------------------------------------------------------ what the crane carries
## The trip it is out for: its `hanger`, or {}.
func _trip() -> Dictionary:
	var crane := _crane()
	return crane.config.spec.hanger if crane != null and crane._adapter() == self else {}

func _turns() -> bool:return float(_trip().get("turn",0.0)) != 0.0

func _load_task(uid: String) -> Dictionary:
	for task in _crane().tasks.values():
		if task.get("rig_adapter","") == equipment_id and task.load_uid == uid:return task
	return {}

func _carried(uid: String = "") -> bool:
	var crane := _crane()
	return not _trip().is_empty() and crane._crane_owned() and (uid.is_empty() or crane.uid == uid)

func _held() -> bool:return not _trip().is_empty() and _crane().attached_count() > 0

## How far over a load hangs, 0 to 1, from how it is turned: a save needs no more.
func _over_at(pose: Transform3D) -> float:
	if not _turns():return 0.0
	var up: Vector3 = (pose.basis*_crane().source_pose.basis.inverse()).y.normalized()
	var turned: float = atan2(Vector2(up.x,up.z).length(),up.y)/deg_to_rad(absf(_trip().turn))
	return 0.0 if turned < .0005 else 1.0 if turned > .9995 else turned

func _yaw(turned: float) -> Basis:return Basis(Vector3.UP,deg_to_rad(_trip().get("yaw",0.0)+_trip().get("slew",0.0)*turned))
func _roll(turned: float) -> Basis:return Basis(Vector3.RIGHT,deg_to_rad(_trip().get("turn",0.0)*turned))

## The load turned so far over, its pivot at `axis`.
func _turned(turned: float, axis: Vector3) -> Transform3D:
	var from: Basis = _crane().source_pose.basis
	var basis: Basis = _yaw(turned)*_roll(turned)*_yaw(0.0).inverse()*from
	if turned == 0.0:basis = from
	if turned == 1.0:basis = _crane().receiver_pose.basis
	return Transform3D(basis,axis-basis*AssemblyRuntime.vec(_trip().pivot))

func _axis(pose: Transform3D) -> Vector3:return pose*AssemblyRuntime.vec(_trip().pivot)

## Whether `uid` hangs in its frame, or has been, the way up it is to stand.
func _is_over(uid: String) -> bool:
	if _carried(uid):return _over_at(_crane().current_load_pose()) == 1.0
	var location := str(game.model.assemblies.get(uid,game.model.items.get(uid,{})).get("location",""))
	# Where its trip put it down, or wherever a later one takes it from there.
	return location in ["parent","installed"] or location.begins_with("support:") and location != "support:"+str(_load_task(uid).get("source_support",""))

# ------------------------------------------------------------------ the crane's rig
func beam_for_load(pose: Transform3D) -> Transform3D:
	return Transform3D(Basis.IDENTITY,_axis(pose)+Vector3.UP*float(_trip().above))

func end_transform(pose: Transform3D, index: int) -> Transform3D:
	var at: Array = _crane().config.spec.spreader_points[index]
	return Transform3D(Basis.IDENTITY,_axis(pose)+Vector3(at[0],LANDS+MAGNET,at[2]))

func cable_position(pose: Transform3D, index: int) -> Vector3:
	return end_transform(pose,index).origin+Vector3.UP*MAGNET

static func _box(into: Array[Dictionary], pose: Transform3D, at: Vector3, size: Vector3) -> void:
	var box := BoxShape3D.new();box.size = size
	into.append({"shape":box,"world":pose.translated_local(at),"rig_kind":"contact"})

## Down at a load that waits, or with one in it.
func _down() -> bool:return _held() or ride.docked()

func refresh_rig() -> void:
	if ride == null or _trip().is_empty():return
	var trip := _trip()
	if _held():over = _over_at(_crane().current_load_pose())
	var crane := _crane()
	var hanger: Vector3 = crane.beam.global_position+Vector3.DOWN*(float(trip.above)-float(trip.reel)*reel)
	frame.global_transform = Transform3D(Basis.IDENTITY,hanger)
	_pose()
	for index in crane.required_ends:
		var id: String = crane.END_IDS[index]
		var at: Array = crane.config.spec.spreader_points[index]
		crane.end_nodes[id].global_transform = Transform3D(Basis.IDENTITY,hanger+Vector3(at[0],LANDS+MAGNET,at[2]))
		crane._line(crane.cables[id],crane.beam.global_position+AssemblyRuntime.vec(at),hanger+Vector3(at[0],LANDS+2*MAGNET,at[2]),1)

## The empty rig under the spreader, from the beam: the crane's own sweep has it with a load.
func hanging() -> Array[Dictionary]:
	var box := BoxShape3D.new();box.size = _size()
	return [{"shape":box,"transform":Transform3D(Basis.IDENTITY,Vector3.DOWN*(float(_trip().above)-float(_trip().reel)*reel-LANDS-.02+box.size.y/2))}]

## An emptied hook leaves its load once the rig is off it.
func empty_hook_error() -> String:return frame_error()

## Out with the crane's hook for its trips alone.
func _follow() -> void:
	var out: bool = not _trip().is_empty() and ride.visible
	if frame.visible != out:
		frame.visible = out
		if out:settle()
	_show_button()

func _show_button() -> void:
	var out: bool = not _trip().is_empty() and _turns() and ride.visible
	kit.parts[BUTTON].root.visible = out
	post.disabled = not out

## As it hangs once nothing moves on it: on its load, down at one, or empty and up.
func settle() -> void:
	if _trip().is_empty():return
	grip = 1.0 if _held() else 0.0
	reel = 0.0 if _down() else 1.0
	rate = 0.0
	if not _held():over = 0.0
	refresh_rig()

## A save loaded into a running workshop.
func apply(_data: Dictionary) -> void:
	if ride != null:settle()

func physics(delta: float) -> void:
	if ride == null or game.paused:return
	_show_way()
	if _trip().is_empty() or not frame.visible:return
	var before := _state()
	if rate > 0.0:_turn(delta)
	var held := _held()
	grip = move_toward(grip,1.0 if held else 0.0,delta/_gripping())
	# It comes down only the way up its load waits, and goes up only with its grip open.
	if _down():
		if held or over == 0.0:reel = move_toward(reel,0.0,REEL_SPEED/float(_trip().reel)*delta)
	elif grip == 0.0:reel = move_toward(reel,1.0,REEL_SPEED/float(_trip().reel)*delta)
	if not held and reel == 1.0:over = move_toward(over,0.0,delta/2.0)
	_move(delta)
	if _state() != before:refresh_rig()

## What else of it moves by itself, and all that shows.
func _move(_delta: float) -> void:pass
func _state() -> Array:return [grip,reel,over]

## Why the crane waits for it, or "".
func frame_error() -> String:
	if _trip().is_empty():return ""
	if ride.docked() and (reel > 0.0 or over > 0.0) or _held() and grip < 1.0:return _wait()
	return _wait() if not _held() and not ride.docked() and _crane().station == "receiver" and not _crane().raised and reel < 1.0 else ""

# ------------------------------------------------------------------ the turn
## Where the load is wanted next, for the crane's ghost: turned over where it hangs, high enough. null once it is.
func turning_target() -> Variant:
	if not _turns() or not _carried() or ride.phase != "fly":return null
	var axis := _axis(ride.load_frame)
	if _over_at(ride.load_frame) == 1.0:return null
	return _turned(1.0,Vector3(axis.x,maxf(axis.y,float(_trip().clear)),axis.z))

func turn_ready() -> bool:return kit_error(BUTTON,1).is_empty()

func _turn(delta: float) -> void:
	var from: Transform3D = ride.load_frame
	var to := _turned(minf(1.0,_over_at(from)+rate*delta/(TURNING*_whole())),_axis(from))
	blocked_reason = _crane()._sweep(from,to)
	if not blocked_reason.is_empty():rate = 0.0;return
	ride.velocity = Vector3.ZERO
	ride.load_frame = to
	_crane()._refresh()

## The trip's turn as a share of half a turn over.
func _whole() -> float:return absf(float(_trip().turn))/180.0

## The way the load is about to go, where the player sees it go furthest: in view, if any of it is.
func _show_way() -> void:
	out_of_view = null
	if rate > 0.0 or _trip().is_empty() or not turn_ready():arrows.clear();return
	var now := _over_at(ride.load_frame)
	var axis := _axis(ride.load_frame)
	var eye: Vector3 = game.camera.global_position
	var step := APART/absf(float(_trip().turn))
	var best := []
	var furthest := 0.0
	var some := false
	for spot in _spots():
		var points: Array = range(HEADS+1).map(func(k):return _turned(minf(1.0,now+k*step),axis)*(spot as Vector3))
		var seen: float = (points[1]-points[0]).slide((eye-points[0]).normalized()).length()
		# Past half way the whole load can lie beyond its pins: the way still shows then, through it.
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
	if not _turns() or _is_over(_crane().uid):return "Already there"
	if ride.phase != "fly" or _axis(ride.load_frame).y < float(_trip().clear)-.001:return Refusal.to("service_crane","ride:operate",Refusal.RAISE_CRANE)
	return hold_reason() if not blocked_reason.is_empty() else ""

func controls() -> Array[Dictionary]:
	return kit.controls() if kit != null and kit.parts[BUTTON].root.visible else ([] as Array[Dictionary])

func action_error(action: String) -> String:
	if action != "kit:"+BUTTON or kit == null:return super(action)
	return kit_error(BUTTON,0)

func lift_error(_uid: String = "") -> String:return frame_error()

# ------------------------------------------------------------------ the manual
## Whether the row asks for the crane up off what its trip `task` put down, and still does.
func wants_raised(row: Dictionary, task: String, id: String) -> bool:
	return row.get("machine","") == equipment_id and _labels().get(row.get("command",""),"") == RAISED and row.get("task","") == task and not manual_proves({"owner":id,"turned":row.command})

func manual_commands() -> Array:return _labels().keys()
func command_label(action: String, _task: String = "") -> String:return _labels().get(action,"")
func manual_effect(_objective: Dictionary) -> Dictionary:return {"unproven":true}

## Whether the hook is up off what it put down.
func _up() -> bool:return _crane().raised or _crane().station != "receiver"

## Up first, at the crane's own controls; then the button.
func manual_control_entries(objective: Dictionary) -> Array[Dictionary]:
	if ride == null:return []
	if _labels()[objective.command] == RAISED:return ride.manual_control_entries("ride_carry")
	if ride.out_of_reach():return _crane().console_entries()
	if turn_ready():return controls()
	return ride.manual_control_entries("ride_carry")

func manual_target(objective: Dictionary) -> Variant:
	if ride != null and _labels()[objective.command] == RAISED:return ride.manual_target()
	return ride.load_ghost.bounds() if ride != null and ride.load_ghost.visible else null

func _manual_refusal(objective: Dictionary) -> String:return kit_error(BUTTON,1) if _labels()[objective.command] != RAISED else ""
