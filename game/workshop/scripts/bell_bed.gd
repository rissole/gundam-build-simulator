extends CraneParticipant
## Two saddles rise astride the emptied chamber bed. The first bell rides
## the right one. Its three axial dogs stay engaged throughout the lap.
const Rig = preload("res://scripts/bell_bed_rig.gd")
const Layout = preload("res://scripts/hangar_layout.gd")
const EquipmentButton = preload("res://scripts/equipment_button.gd")
const Marker = preload("res://scripts/manual_cue_marker.gd")
const Target = preload("res://scripts/rig_target.gd")
const Arrows = preload("res://scripts/way_arrows.gd")
const Motion = preload("res://scripts/equipment_motion.gd")
var common: Node
var suffix := ""
var side := "R"
var BELL := "booster_bell_1"
var TRIP := "bell_over_1"
var BERTH := "support:bell_bed_1"
var SEAL := "BP-276__001"
const LABELS := {"rise":"Raise the cradle","pin":"Pin the crossbars","lock":"Lock the catches","lap":"Turn the bell one lap"}
const RESULTS := {"rise":"raised","pin":"pinned","lock":"locked","lap":"proved"}
const RISE_TIME := 4.0
const HAUL := 34.0*PI/180
const SPEED := 35.0*PI/180
const PITCH := TAU/24
var bed: Rig
var ride: Node
var seat: Transform3D
var ghost: Target
var arrows: Arrows
var height := 0.0
var span := 0.0
var pins := 0.0
var catch_progress := 0.0
var angle := 0.0
var wrong_way := false
var raised: bool:
	get:return common.raised if common!=null else height==1.0
var pinned: bool:
	get:return common.pinned if common!=null else pins==1.0
var locked: bool:
	get:return catch_progress==1.0
var proved: bool:
	get:return angle==TAU
var moving := false
var held := ""
var want := 0.0
var start := -1.0
var opening := 0
var armed := false
var lips := {}
var geometry := MotionSweep.RigidGeometry.new()
var envelope: CylinderShape3D
var envelope_at: Transform3D
var way := ""

func configure_second(shared: Node) -> void:
	common = shared
	suffix = "_2"
	side = "L"
	BELL = "booster_bell_2"
	TRIP = "bell_over_2"
	BERTH = "support:bell_bed_2"
	SEAL = "BP-276__002"

func setup(workshop: Node, crane: Node) -> void:
	game = workshop
	equipment_id = "bell_bed"+suffix
	click_operates = false
	if crane==null or not game.model.assemblies.has(BELL) or not crane.tasks.has(TRIP):return
	seat = Layout.authored_pose(crane.tasks[TRIP].receiver_pose)
	ride = crane.ride
	if common==null:
		bed = Rig.new()
		add_child(bed)
		bed.build(game,ride.platform)
		EquipmentButton.set_hold_handler(bed.parts.RiseCap,_hold.bind("rise"))
		EquipmentButton.set_hold_handler(bed.grip,_hold_catches)
	else:bed = common.bed
	hardware = [bed.body.get_rid()]
	ghost = Target.new(game.runtime)
	add_child(ghost)
	arrows = Arrows.new()
	add_child(arrows)
	arrows.setup(game.runtime)
	_restore_pose()
	crane.changed.connect(_follow)
	_follow()

func _turnover() -> Node:return game.equipment.get_equipment("bell_turnover"+suffix)

func _hold_catches(down: bool, delta: float) -> void:
	var saddle: Node = self if bed.remote_side=="R" else game.equipment.get_equipment("bell_bed_2")
	saddle._hold(down,delta,"lock")

func _follow() -> void:
	if common==null:
		bed.remote.visible = ride.crane.task in [TRIP,"bell_over_2"] and ride.visible
		bed.remote_side = "L" if ride.crane.task=="bell_over_2" else "R"
	if common==null and height==0 and not armed and _engines_clear():
		armed = true
		bed.press(false,true)
	var seated := _landed()
	if active==seated:
		if bed.remote_side==side and bed.remote.visible:bed.pose(side,active,catch_progress,angle,false)
		return
	active = seated
	bed.pose(side,active,catch_progress,angle,false)

func _landed(model: AssemblyModel = null) -> bool:
	var state: AssemblyModel = model if model!=null else game.model
	return state.assemblies[BELL].location==BERTH

func _sealed(model: AssemblyModel = null) -> bool:
	var state: AssemblyModel = model if model!=null else game.model
	return not str(state.assemblies[BELL].slots[SEAL]).is_empty()

func _engines_clear() -> bool:
	for i in [1,2]:
		var id := "booster_engine_"+str(i)
		var cart := "support:engine_cart" if i==1 else "support:engine_cart_2"
		if game.model.assemblies.get(id,{}).get("location")!=cart or not game.model.milestone(id,"ready"):return false
	return true

func receiving_error(uid: String = "", destination: String = "") -> String:
	if uid!=BELL or not destination.is_empty() and "support:"+destination!=BERTH:return Refusal.WRONG_LOAD
	if not raised:return ask("rise",LABELS.rise)
	if not pinned:return ask("pin",LABELS.pin)
	if ride!=null and ride.carrying() and ride.crane.task==TRIP and not _turnover().oriented():
		return Refusal.to("bell_turnover"+suffix,_turnover().next_axis(),"Turn the bell")
	return ""

func support_secured(uid: String = "", model: AssemblyModel = null, state: Dictionary = {}) -> bool:
	return uid in ["",BELL] and _landed(model) and (common!=null or state.get("pins",pins)==1.0) and state.get("catch_progress",catch_progress)==1.0

func retention_error(_uid: String = "") -> String:return "" if support_secured() else ask("lock",LABELS.lock)
func reacquire_error(_uid: String = "") -> String:return Refusal.FITTED if catch_progress>0.0 else ""

func _cap() -> Vector3:
	var point: Vector3 = bed.parts.RiseHand.global_position
	point.y = maxf(point.y,.005)
	return point

func _grip() -> Vector3:return bed.grip.to_global(Vector3.UP*.052)

func _rim(bearing: int, travel: float = 0.0) -> Vector3:
	return bed.parts["Mouth_"+side].global_transform*Vector3(.856,.0465,0).rotated(Vector3.UP,bearing*PITCH+travel)

## Each BP-275 has four hand openings. Take the one at the south face
## until the hand is released, then offer the one that just came round.
func _nearest() -> int:
	if start>=0:return opening
	var south: Vector3 = bed.parts["Mouth_"+side].global_basis.inverse()*Vector3.BACK
	return posmod(roundi((atan2(-south.z,south.x)-angle)/PITCH),24)

func _lip(index: int) -> Node3D:
	var sid := "BP-275__%03d"%((1 if side=="R" else 7)+floori(index/4.0))
	if not is_instance_valid(lips.get(sid)) or lips[sid].is_queued_for_deletion():
		for part in game.assembly_node(BELL).get_children():
			if part is MeshInstance3D and not part.is_queued_for_deletion() and str(part.get_meta("slot_id","")).begins_with("BP-275__"):
				lips[part.get_meta("slot_id")] = part
				EquipmentButton.set_hold_handler(part,_hold.bind("lap"))
	return lips.get(sid)

func controls() -> Array[Dictionary]:
	var entries: Array[Dictionary] = []
	if bed==null or (height==0 and not _engines_clear()):return entries
	if common==null:
		entries.append(control_entry(bed.parts.RiseCap,"rise","Cradle",.09,
			{"point":_cap(),"verb":"Raise","stands":true,"allowed":[bed.body]}))
	if common==null and raised:
		entries.append(control_entry(bed.parts.PullGrabHandle,"pin","Crossbars",.09,
			{"point":bed.parts.PullHand.global_position,"input":"drag","drag_verb":"Pin","allowed":[bed.body]}))
	if bed.remote.visible and ride.crane.task==TRIP:
		entries.append(control_entry(bed.grip,"lock","Catches",.095,
			{"point":_grip(),"verb":"Lock","stands":true,"allowed":[ride.body]}))
	if locked and _landed():
		var index := _nearest()
		var lip := _lip(index)
		if lip!=null:
			entries.append(control_entry(lip,"lap","Bell lip",.09,
				{"point":_rim(index,angle),"input":"spin","verb":"Turn","stands":true,
				"on_work":true,"on_build":BELL,"allowed":[game.assembly_node(BELL)]}))
	return entries

func action_error(action: String) -> String:
	if bed==null or not RESULTS.has(action):return Refusal.WRONG_PLACE
	if manual_state()[RESULTS[action]]:return Refusal.FITTED
	if game.model.hands_occupied():return Refusal.HANDS_FULL
	match action:
		"rise":
			if not _engines_clear():return "Finish the second engine"
			var chamber: Node = game.equipment.get_equipment("chamber_build")
			if chamber!=null and (not chamber.swing.is_empty() or not chamber.taps.is_empty() or not chamber.mallet.global_transform.is_equal_approx(chamber.MALLET_HOME)):return "Wait for the mallet"
		"pin":
			if not raised:return ask("rise",LABELS.rise)
		"lock":
			if not pinned:return ask("pin",LABELS.pin)
			if not _landed() or not _turnover().can_lock():return Refusal.crane("Land the bell")
			if ride.rider()==null:return Refusal.crane("Get on the platform")
		"lap":
			if not locked:return ask("lock",LABELS.lock)
			if not _turnover().clear_of_bed():return Refusal.crane(Refusal.RAISE_CRANE)
			if not _sealed():return "Fit BP-276"
			if not game.equipment.get_equipment("bell_table"+suffix).fit.active.is_empty():return Refusal.MOVING
			var platform: Node = game.equipment.get_equipment("mobile_platform")
			if platform!=null:
				if platform.height>platform.spec.heights[0]+.001:return Refusal.machine("mobile platform","Lower the platform")
				if platform.rider()!=null:return "Step off the platform"
	return ""

func _hold(down: bool, _delta: float, action: String) -> void:
	held = action if down else ""
	if not down:
		start = -1.0
		wrong_way = false
		moving = false
		blocked_reason = ""
		if action=="rise":bed.press(false,true)
		if action=="lap":bed.pose(side,true,catch_progress,angle,false)

func drag(action: String, motion: Vector2, reset := false) -> void:
	if reset or not action_error(action).is_empty():return
	if action=="pin":
		if start<0:
			start = span*.9+pins*.1
			want = start
		var toward := stroke_direction(bed.parts.PullHand.global_position,Vector3.RIGHT*.3)
		wrong_way = span==0 and want==0 and motion.dot(toward)<-1
		want = linear_stroke(want,motion,toward,120)
	elif action=="lap":
		if start<0:
			opening = _nearest()
			start = angle
			want = angle
		var at := _rim(opening,angle)
		var direction := stroke_direction(at,_rim(opening,angle+.1)-at)
		wrong_way = angle==0 and want==0 and motion.dot(direction)<-1
		want = clampf(want+motion.dot(direction)*HAUL/170,maxf(0,start-HAUL),minf(TAU,start+HAUL))

func physics(delta: float) -> void:
	if bed==null or game.paused:return
	_follow()
	var dragging: Dictionary = game.desktop_input.dragged()
	var sliding: bool = dragging.get("controller")==self and dragging.get("action")=="pin"
	if not sliding and held.is_empty():
		start = -1.0
		wrong_way = false
	var action := "pin" if sliding else held
	moving = false
	blocked_reason = ""
	motion_obstruction = {}
	if not action.is_empty() and not manual_state()[RESULTS[action]]:
		blocked_reason = Refusal.OTHER_WAY if wrong_way else action_error(action)
		if blocked_reason.is_empty():_advance(action,delta)
	if action=="rise":bed.press(moving,true)
	if action=="lap":bed.pose(side,true,catch_progress,angle,moving)
	if not way.is_empty():refresh_ghost()

func _advance(action: String, delta: float) -> void:
	var old: Dictionary = capture()
	match action:
		"rise":
			blocked_reason = _clearance("rise")
			if blocked_reason.is_empty():
				height = move_toward(height,1.0,delta/RISE_TIME)
				bed.deploy(height,span,pins)
		"pin":
			if start<0:return
			blocked_reason = _clearance("pin")
			if blocked_reason.is_empty():
				# Both sets of telescopes meet first. The last tenth
				# of the hand stroke then drives all six locating pins.
				var stroke := move_toward(span*.90+pins*.10,want,delta)
				span = minf(1.0,stroke/.90)
				pins = maxf(0.0,(stroke-.90)*10) if stroke<1.0 else 1.0
				bed.deploy(height,span,pins)
		"lock":
			blocked_reason = _clearance("lock")
			if blocked_reason.is_empty():
				catch_progress = move_toward(catch_progress,1.0,delta/.7)
				bed.pose(side,true,catch_progress,angle,false)
		"lap":
			if start<0:return
			var next := move_toward(angle,want,delta*SPEED)
			if next==angle:return
			blocked_reason = _lap_error(next)
			if blocked_reason.is_empty():
				angle = next
				_place()
	moving = old!=capture() and not manual_state()[RESULTS[action]]

## The folded north and south packs rise clear of the bed between them.
## Only their horizontal stroke crosses the chamber stools (top y=.44).
func _clearance(action: String) -> String:
	var ignored: Array[RID] = hardware.duplicate()
	var shapes: Array
	if action=="lock":
		shapes = bed.stops[side]
		MotionSweep.collect_rids(game.assembly_node(BELL),ignored)
	else:
		var bands := [[1.20,1.48],[2.71,2.98]] if action=="rise" else [[1.20,2.98]]
		var bottom := .008 if action=="rise" else .47
		shapes = []
		for band in bands:
			var box := BoxShape3D.new()
			box.size = Vector3(4.73,.95-bottom,band[1]-band[0])
			var centre := Vector3(2.425,(.95+bottom)/2,(band[0]+band[1])/2)
			shapes.append({"shape":box,"transform":Transform3D(Basis.IDENTITY,centre)})
	var space := get_world_3d().direct_space_state
	for shape in shapes:
		var hit := MotionSweep.overlap(space,shape.shape,shape.transform,PhysicsLayers.ALL,ignored,0)
		if not hit.is_empty():return Motion.describe(self,hit).error
	return ""

## Bound every corner of the compound for all possible lap angles. The
## fitted load is now rigid. Only the broad shape is reused, never a hit.
func _bound_turn() -> void:
	var low := INF
	var high := -INF
	var radius := 0.0
	for member in geometry.shapes:
		var box: Variant = MotionSweep.local_bounds(member.shape)
		if box==null:return
		for corner in 8:
			var p: Vector3 = member.transform*box.get_endpoint(corner)
			low = minf(low,p.y)
			high = maxf(high,p.y)
			radius = maxf(radius,Vector2(p.x,p.z).length())
	if low>=high:return
	envelope = CylinderShape3D.new()
	envelope.radius = radius+.01
	envelope.height = high-low+.02
	envelope_at = seat.translated_local(Vector3.UP*(low+high)*.5)

## The rim, shield and seal move as one. Preserve the bore and
## check even a partial stroke against loose stock and nearby equipment.
func _lap_error(next: float) -> String:
	var bell: Node3D = game.assembly_node(BELL)
	if geometry.shapes.is_empty():
		geometry.read(bell)
		_bound_turn()
	var ignored: Array[RID] = hardware.duplicate()
	ignored.append_array(geometry.rids)
	if envelope!=null and MotionSweep.overlap(get_world_3d().direct_space_state,envelope,envelope_at,PhysicsLayers.ALL,ignored,0).is_empty():return ""
	var turn := next-angle
	var hit := Motion.sweep(self,[{"shapes":geometry.shapes}],
		maxi(1,ceili(absf(turn)/.02)),func(t):return seat.rotated_local(Vector3.UP,angle+turn*t),ignored)
	return hit.get("error","")

func _place() -> void:
	if not _landed():return
	var bell: Node3D = game.assembly_node(BELL)
	bell.global_transform = seat if angle==0.0 or proved else seat.rotated_local(Vector3.UP,angle)
	bell.force_update_transform()

func manual_commands() -> Array:return RESULTS.keys()
func command_label(action: String, _task: String = "") -> String:return LABELS.get(action,"")
func manual_state() -> Dictionary:return {"raised":raised,"pinned":pinned,"locked":locked,"proved":proved}
func manual_effect(objective: Dictionary) -> Dictionary:
	var key: String = RESULTS.get(objective.get("command",""),"")
	return {} if key.is_empty() else {key:true}

func manual_control_entries(objective: Dictionary) -> Array[Dictionary]:
	if objective.command=="lock" and ride!=null and _landed() and ride.out_of_reach():return _crane().console_entries()
	return super(objective)

func manual_target(_objective: Dictionary) -> Variant:
	if way=="lap":return arrows.ghost.bounds()
	return ghost.bounds() if ghost!=null else null

# The aimed target previews the same clearance check as the next hand
# stroke. Motion.describe records hits for the red banner. Only a real
# hold or drag gets to leave one there.
func _stroke_clear(action: String) -> bool:
	if not blocked_reason.is_empty():return false
	var before := motion_obstruction
	var error: String
	if action=="lap":
		var toward := want if start>=0 and want!=angle else TAU
		error = _lap_error(move_toward(angle,toward,SPEED*get_physics_process_delta_time()))
	else:
		error = _clearance(action)
	motion_obstruction = before
	return error.is_empty()

func refresh_ghost() -> void:
	if ghost==null:return
	ghost.clear()
	arrows.clear()
	clear_arrows()
	way = ""
	var guide: Node = game.get("manual_control_guidance")
	if guide==null or guide.machine!=self:return
	way = guide.objective.command
	var entries: Array[Dictionary] = manual_control_entries(guide.objective)
	if entries.is_empty() or entries[0].controller!=self:return
	var selected := entries[0]
	var ready: bool = game.target.get("controller")==self and game.target.get("action")==way and game.targeting.control_accessible(selected) and _stroke_clear(way)
	match way:
		"rise":
			ghost.show_node(bed.parts.Lift,way,Transform3D.IDENTITY)
		"pin":
			ghost.show_node(bed.parts.Crossbar,way,bed.rest.Crossbar)
			if not game.camera.is_position_behind(selected.point):
				show_arrows(selected.point,stroke_direction(selected.point,Vector3.RIGHT*.30),false,ready)
		"lock":
			ghost.show_node(bed.grip,way,bed.remote.global_transform)
		"lap":
			var index := _nearest()
			var points := []
			for i in 4:points.append(_rim(index,angle+i*HAUL/3))
			arrows.along(points,game.camera.global_position,.95)
			arrows.show_ready(ready)
			if not ready:arrows.ghost.material.set_shader_parameter("glow_color",Marker.AMBER)
	Target.show_ready(ghost.material,ready)
	if not ready:ghost.material.set_shader_parameter("glow_color",Marker.AMBER)

func capture() -> Dictionary:
	if common!=null:return {"catch_progress":catch_progress,"turn":angle/TAU}
	return {"height":height,"span":span,"pins":pins,"catch_progress":catch_progress,"turn":angle/TAU}

func validate(data: Variant, candidate: AssemblyModel = null, _world: Dictionary = {}) -> Array[String]:
	var bad: Array[String] = ["Invalid bell cradle position."]
	if not data is Dictionary:return bad
	for key in capture():
		if not data.get(key) is float and not data.get(key) is int:return bad
		if not is_finite(data[key]) or data[key]<0 or data[key]>1:return bad
	if common==null and (data.span>0 and data.height<1 or data.pins>0 and data.span<1):return bad
	if bed!=null:
		if common==null and data.pins<1 and (_landed(candidate) or (candidate!=null and candidate.assemblies.booster_bell_2.location=="support:bell_bed_2")):return bad
		if data.catch_progress>0 and not _landed(candidate):return bad
		if data.turn>0 and (data.catch_progress<1 or not _sealed(candidate)):return bad
	return []

func apply(data: Dictionary) -> void:
	if common==null:
		height = data.height
		span = data.span
		pins = data.pins
	catch_progress = data.catch_progress
	angle = data.turn*TAU
	_restore_pose()

func _restore_pose() -> void:
	moving = false
	blocked_reason = ""
	held = ""
	start = -1
	wrong_way = false
	lips.clear()
	geometry.invalidate()
	envelope = null
	if bed==null:return
	active = _landed()
	if common==null:
		bed.deploy(height,span,pins)
		armed = height>0 or _engines_clear()
		bed.press(false,armed)
	bed.pose(side,active,catch_progress,angle,false)
	_place()

## Stage jumps and manual walks only. Landing belongs to the crane.
func set_stage(command: String) -> void:
	if common==null:
		height = 1.0
		if command!="rise":
			span = 1.0
			pins = 1.0
	if command in ["lock","lap"] and _landed():catch_progress = 1.0
	if command=="lap" and locked and _sealed():angle = TAU
	_restore_pose()

func supply() -> void:set_stage("lap")
