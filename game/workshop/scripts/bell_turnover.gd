extends CraneParticipant
## The crane carries the level bridge. The bell turns about the fixed
## trunnion centre in three independent strokes, always under four jaws.
const Yoke = preload("res://scripts/bell_yoke.gd")
const Target = preload("res://scripts/rig_target.gd")
const Marker = preload("res://scripts/manual_cue_marker.gd")
const Ring = preload("res://scripts/rig_ring.gd")
var suffix := ""
var berth := "support:bell_bed_1"
var BELL := "booster_bell_1"
var TRIP := "bell_over_1"
const LABELS := {"grip":"Pull the jaw bar","roll":"Roll the bell over","slew":"Select the right cradle","rake":"Turn the rake wheel","clear":"Lift the frame clear"}
const NAMES := {"grip":"Jaw bar","roll":"Roll pins","slew":"Cradle selector","rake":"Rake wheel"}
const VERBS := {"grip":"Pull","roll":"Haul","slew":"Select","rake":"Turn"}
const ABOVE := 2.80
const CLEAR := 5.30
var ride: Node3D
var yoke: Yoke
var ghost: Target
var pivot: Vector3
var stop: Vector3
var grip := 0.0
var roll := 0.0
var slew := 0.0
var rake := 0.0
var notch := 0.0
var held := ""
var gesture := {}
var attached := false
var opening := false
var moving := false

func configure_second(_shared: Node) -> void:
	suffix = "_2"
	berth = "support:bell_bed_2"
	BELL = "booster_bell_2"
	TRIP = "bell_over_2"

func setup(workshop: Node, crane: Node) -> void:
	game = workshop
	equipment_id = "bell_turnover"+suffix
	click_operates = false
	if crane==null or not crane.tasks.has(TRIP) or not game.model.assemblies.has(BELL):return
	ride = crane.ride
	spec = crane.tasks[TRIP]
	pivot = AssemblyRuntime.vec(spec.pivot_local)
	stop = AssemblyRuntime.vec(spec.turn_degrees)*PI/180
	yoke = Yoke.new()
	add_child(yoke)
	yoke.setup(game,ride.platform,_hold)
	ghost = Target.new(game.runtime)
	add_child(ghost)
	crane.changed.connect(_follow)
	_follow()

func _follow() -> void:
	var out: bool = ride.crane.task==TRIP and ride.visible
	if out!=yoke.visible:yoke.show_frame(out)
	if not out:return
	# The source still supports a stopped, just-released load on a return.
	if attached and ride.crane.attached_count()==0 and (ride.docked() or _landed()):opening = true
	attached = ride.crane.attached_count()>0

func _landed() -> bool:return game.model.assemblies[BELL].location==berth
func can_lock() -> bool:
	return ride!=null and ride.crane.task==TRIP and ride.crane.attached_count()==4 and _landed() and oriented() and ride.crane.motion.is_empty()

func clear_of_bed() -> bool:
	if not _landed() or not game.equipment.get_equipment("bell_bed"+suffix).locked:return false
	if ride==null or ride.crane.task!=TRIP:return true
	if ride.crane.attached_count()>0 or grip!=0:return false
	return yoke.global_position.y>=CLEAR-.001 or _aside(ride.crane._beam_pose())

func _aside(beam: Transform3D) -> bool:
	return (beam.origin-beam_for_load(ride.crane.receiver_pose).origin).slide(Vector3.UP).length()>=2.5

func raised_target() -> Variant:
	if not _landed() or clear_of_bed():return null
	var target := beam_for_load(ride.crane.receiver_pose)
	target.origin.y = CLEAR+ABOVE
	return target

func pickup_error() -> String:
	if ride==null or ride.crane.task!=TRIP:return ""
	var platform: Node = game.equipment.get_equipment("mobile_platform")
	if platform!=null:
		var stops: Array = game.leg_layout.layout().workshop.bell_bed.platform_stops
		for stop_at in stops:
			if absf(platform.position.x-stop_at[0])<3.23 and absf(platform.position.z-stop_at[1])<3.0:
				return "Move the mobile platform"
		if platform.height>platform.spec.heights[0]+.001:return "Lower the mobile platform"
		if platform.rider()!=null:return "Step off the platform"
	return Refusal.MOVING if opening else ""

func dock_height() -> float:return 1.25
func engagement_error() -> String:return "" if grip==1 and not opening else ask("grip",LABELS.grip)
func empty_hook_error() -> String:return "Wait for the jaws" if grip>0 else ""

func _angles(progress: Vector3) -> Vector3:
	return Vector3(stop.x*progress.y,stop.y*progress.z,lerpf(PI,stop.z,progress.x))

func _orientation(progress: Vector3) -> Basis:
	var a := _angles(progress)
	return Basis(Vector3.UP,a.x)*Basis(Vector3.FORWARD,a.y)*Basis(Vector3.RIGHT,a.z)

func _turned(progress: Vector3, centre: Vector3) -> Transform3D:
	var basis := _orientation(progress)
	if progress==Vector3.ONE:basis = ride.crane.receiver_pose.basis
	if progress==Vector3.ZERO:basis = ride.crane.source_pose.basis
	return Transform3D(basis,centre-basis*pivot)

func beam_for_load(frame: Transform3D) -> Transform3D:
	return Transform3D(Basis.IDENTITY,frame*pivot+Vector3.UP*ABOVE)

func end_transform(frame: Transform3D, index: int) -> Transform3D:
	return Transform3D(Basis.IDENTITY,frame*pivot+ride.crane.points[index]+Vector3.UP*.045)

func cable_position(frame: Transform3D, index: int) -> Vector3:return end_transform(frame,index).origin+Vector3.UP*.045

func refresh_rig() -> void:
	if yoke==null or ride.crane.task!=TRIP:return
	var crane: Node = ride.crane
	var axis: Vector3 = crane.beam.global_position+Vector3.DOWN*ABOVE
	yoke.pose(axis,_angles(Vector3(roll,slew,rake)),grip,notch if stop.x<0 else -notch,rake)
	for index in crane.required_ends:
		var id: String = crane.END_IDS[index]
		var contact: Vector3 = axis+crane.points[index]
		crane.end_nodes[id].global_transform = Transform3D(Basis.IDENTITY,contact+Vector3.UP*.045)
		crane._line(crane.cables[id],crane.beam.global_position+AssemblyRuntime.vec(spec.spreader_points[index]),contact+Vector3.UP*.09,1)

func rig_solids(frame: Transform3D, _amount := 0.0) -> Array[Dictionary]:
	var result: Array[Dictionary] = ride.crane.rig_solids(frame)
	var centre := Transform3D(Basis.IDENTITY,frame*pivot)
	var axis := frame.basis.x
	result.append_array(Yoke.solids(centre,frame.basis,atan2(-axis.z,axis.x)))
	return result

func hanging() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	var centre := Transform3D(Basis.IDENTITY,Vector3.DOWN*ABOVE)
	for box in Yoke.solids(centre,_orientation(Vector3(roll,slew,rake)),stop.x*slew):
		result.append({"shape":box.shape,"transform":box.world})
	for point in ride.crane.points:
		var cable := BoxShape3D.new()
		cable.size = Vector3(.12,ABOVE-1.60,.12)
		result.append({"shape":cable,"transform":Transform3D(Basis.IDENTITY,Vector3(point.x,-cable.size.y/2,point.z))})
	return result

## The moving collar must stay registered with the bell until it is clear.
## The earlier coarse collision boxes around the lip span the handholds.
func empty_contacts(from: Transform3D, to: Transform3D) -> Array[RID]:
	var seat := beam_for_load(ride.crane.receiver_pose if _landed() else ride.crane.source_pose)
	for frame in [from,to]:
		var delta: Vector3 = frame.origin-seat.origin
		if delta.y<-.001 or delta.slide(Vector3.UP).length()>.001:return []
	return [ride.crane.load_body.get_rid()]

func flight_error(from: Transform3D, to: Transform3D) -> String:
	if ride.crane._crane_owned():
		if not held.is_empty():return Refusal.MOVING
		if oriented() and to.origin.y<beam_for_load(ride.landing()).origin.y-.001:return Refusal.RAISE_CRANE
		if not oriented() and (to.origin-from.origin).slide(Vector3.UP).length()>.0001:
			return ask(next_axis(),"Turn the bell") if turn_ready() else Refusal.RAISE_CRANE
		if roll>0 and not oriented() and to.origin.y<spec.up_y+ABOVE:return Refusal.RAISE_CRANE
		return ""
	if _landed():
		if to.origin.y<CLEAR+ABOVE and not _aside(to):
			if _aside(from) or (to.origin-from.origin).slide(Vector3.UP).length()>.0001 or to.origin.y<from.origin.y:return Refusal.RAISE_CRANE
	else:
		var offset := to.origin-beam_for_load(ride.crane.source_pose).origin
		if offset.y<dock_height() and offset.slide(Vector3.UP).length()<2.35 and to.origin.y<=from.origin.y:
			return Refusal.RAISE_CRANE
	return ""

func next_axis() -> String:return "roll" if roll<1 else "slew" if slew<1 else "rake"
func oriented() -> bool:return roll==1 and slew==1 and rake==1
func turn_ready() -> bool:
	return ride!=null and ride.crane.task==TRIP and ride.phase=="fly" and ride.crane._crane_owned() and (ride.load_frame*pivot).y>=spec.up_y-.001

func turning_target() -> Variant:
	if ride==null or ride.phase!="fly" or not ride.crane._crane_owned() or oriented():return null
	var centre: Vector3 = ride.load_frame*pivot
	centre.y = maxf(centre.y,spec.up_y)
	var next := Vector3(roll,slew,rake)
	next[["roll","slew","rake"].find(next_axis())] = 1
	return _turned(next,centre)

func controls() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	if yoke==null or not yoke.visible:return result
	for action in NAMES:
		for i in (3 if action=="roll" else 1):
			result.append(control_entry(yoke.controls[action],action,NAMES[action],.038 if action=="roll" else .065,
				{"point":yoke.point(action,i),"verb":VERBS[action],"input":"spin","allowed":[ride.body]}))
	return result

func action_error(action: String) -> String:
	if game.model.hands_occupied():return Refusal.HANDS_FULL
	if ride==null or ride.crane.task!=TRIP:return Refusal.LOWER_CRANE
	if action=="grip":
		if opening:return Refusal.MOVING
		if grip==1 or _landed():return Refusal.FITTED
		if not ride.docked():return Refusal.LOWER_CRANE
		return ride._pickup_error()
	if _landed() or oriented() or get(action)==1:return "Already there"
	if ride.crane.attached_count()==0:return Refusal.to("service_crane","ride:magnets","Engage the magnets") if grip==1 else ask("grip",LABELS.grip)
	if not turn_ready():return Refusal.to("service_crane","ride:operate",Refusal.RAISE_CRANE)
	if action!=next_axis():return ask(next_axis(),command_label(next_axis()))
	return ""

func _hold(down: bool, _delta: float, action: String) -> void:
	if not down:
		if action=="slew" and notch<1:notch = 0
		held = ""
		gesture.clear()
		blocked_reason = ""
		return
	if held.is_empty() and action_error(action).is_empty():
		held = action
		gesture = {"start":float(get(action)),"target":float(get(action))}
		ride.velocity = Vector3.ZERO

func drag(action: String, motion: Vector2, reset := false) -> void:
	if reset or held!=action or gesture.is_empty():return
	match action:
		"grip":gesture.target = linear_stroke(gesture.target,motion,Vector2.DOWN)
		"roll":
			var limit := 180.0-rad_to_deg(stop.z)
			gesture.target = clampf(gesture.target+motion.y*Ring.PER_PIXEL/limit,0,minf(1,gesture.start+Ring.HAUL/limit))
		"slew":
			var toward := 1.0 if stop.x<0 else -1.0
			if motion.x*toward<0 and notch==0:
				blocked_reason = "Wrong side"
				return
			notch = linear_stroke(notch,motion,Vector2.RIGHT*toward,85)
		"rake":gesture.target = clampf(gesture.target+RigControls.circle_travel(gesture,motion)/TAU,0,1)

func physics(delta: float) -> void:
	if yoke==null or not yoke.visible or game.paused:return
	# Looking at the bar and retracting the jaws change readiness even
	# when the manual is still on the same objective.
	var guide: Node = game.get("manual_control_guidance")
	if guide!=null and guide.machine==self and guide.objective.command in ["grip","clear"]:refresh_ghost()
	moving = false
	if opening:
		grip = move_toward(grip,0,delta/.65)
		opening = grip>0
		moving = opening
		refresh_rig()
		return
	if held.is_empty() or action_error(held)!="" or ride.rider()==null:return
	var next: float = gesture.target
	if held=="grip":
		grip = move_toward(grip,next,delta/.55)
		refresh_rig()
		return
	if held=="slew":next = float(notch==1)
	var step: float = {"roll":20.0/(180.0-rad_to_deg(stop.z)),"slew":.35,"rake":.5}[held]
	var proposed := move_toward(float(get(held)),next,step*delta)
	if proposed==get(held):return
	var progress := Vector3(roll,slew,rake)
	progress[["roll","slew","rake"].find(held)] = proposed
	var load_pose := _turned(progress,ride.load_frame*pivot)
	blocked_reason = ride.crane._sweep(ride.load_frame,load_pose)
	if not blocked_reason.is_empty():return
	moving = true
	set(held,proposed)
	ride.load_frame = load_pose
	ride.crane._refresh()

func manual_commands() -> Array:return LABELS.keys()
func command_label(action: String, _task: String = "") -> String:
	if action=="slew" and suffix=="_2":return "Select the left cradle"
	return LABELS.get(action,"")
func manual_effect(objective: Dictionary) -> Dictionary:return {str(objective.command):true}
func manual_state() -> Dictionary:
	return {"grip":grip==1,"roll":roll==1,"slew":slew==1,"rake":rake==1,"clear":clear_of_bed()}

func wants_raised(row: Dictionary, task: String, _id: String) -> bool:
	return row.get("machine")==equipment_id and row.get("command")=="clear" and task==TRIP and not clear_of_bed()

func manual_control_entries(objective: Dictionary) -> Array[Dictionary]:
	if ride==null:return []
	if ride.out_of_reach():return ride.crane.console_entries()
	if objective.command=="clear" or objective.command!="grip" and not turn_ready():return ride.manual_control_entries("ride_carry")
	return super(objective)

func _manual_refusal(objective: Dictionary) -> String:
	return "" if objective.command=="clear" or objective.command!="grip" and not turn_ready() else super(objective)

func manual_target(objective: Dictionary) -> Variant:
	if ride==null:return null
	if objective.command=="clear" or objective.command=="grip":return ghost.bounds()
	return ride.load_ghost.bounds() if ride.load_ghost.visible else null

func refresh_ghost() -> void:
	if ghost==null:return
	var guide: Node = game.manual_control_guidance
	if guide.machine!=self or not yoke.visible:
		ghost.clear()
		return
	match guide.objective.command:
		"grip":
			var pos := yoke.panel.global_transform*Vector3(-.10,1.18,.54)
			ghost.show_node(yoke.bar,"grip",Transform3D(yoke.bar.global_basis,pos))
			var ready: bool = game.target.get("controller")==self and game.target.get("action")=="grip" and action_error("grip").is_empty()
			Target.show_ready(ghost.material,ready)
			if not ready:ghost.material.set_shader_parameter("glow_color",Marker.AMBER)
		"clear":
			var at := yoke.global_transform
			at.origin.y = CLEAR
			ghost.show_node(yoke,"clear",at)
			Target.show_ready(ghost.material,grip==0)
		_:ghost.clear()

## Stage jumps only. At a loaded source the supplied jaws are already closed.
func settle() -> void:
	if ride==null:return
	grip = float(ride.crane.attached_count()>0)
	roll = float(_landed())
	slew = roll
	notch = slew
	rake = roll
	opening = false
	refresh_rig()

func saves_in_motion() -> bool:return true
func capture() -> Dictionary:
	return {"grip":grip,"roll":roll,"slew":slew,"rake":rake,"opening":opening}

func validate(data: Variant, _candidate: AssemblyModel = null, _world: Dictionary = {}) -> Array[String]:
	var error: Array[String] = ["Invalid lifting frame position."]
	if not data is Dictionary or not data.get("opening") is bool:return error
	for key in ["grip","roll","slew","rake"]:
		if data.get(key) is not float and data.get(key) is not int:return error
		if not is_finite(data[key]) or data[key]<0 or data[key]>1:return error
	if data.slew>0 and data.roll<1 or data.rake>0 and data.slew<1:return error
	return []

func apply(data: Dictionary) -> void:
	for key in capture():set(key,data[key])
	notch = float(slew>0)
	moving = false
	held = ""
	gesture.clear()
	blocked_reason = ""
	refresh_rig()
