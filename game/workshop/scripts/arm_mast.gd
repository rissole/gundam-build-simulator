extends WorkshopEquipment
## Standalone mast and first load. No crane handover in this stage.
const Bone = preload("res://scripts/arm_bone.gd")
var build: Node
const Motor = preload("res://scripts/shoulder_motor.gd")
var motor: Node
const Ring = preload("res://scripts/arm_ring.gd")
var ring: Node
const Elbow = preload("res://scripts/arm_elbow.gd")
var job: Node

const Frame = preload("res://scripts/arm_frame.gd")

const Joint = preload("res://scripts/arm_joint.gd")

const Rams = preload("res://scripts/arm_rams.gd")

const Lines = preload("res://scripts/arm_lines.gd")

func start_lines(shells: bool) -> void:
	start_ring()
	var state := capture()
	state.height = 4.5
	state.ring.merge({"step":Ring.END,"angle":0.0},true)
	state.job = Lines.START.duplicate()
	state.job.shells = shells
	state.trip = {"step":"pin_R","progress":0.0}
	if shells:state.travel = Cart.END
	apply(state)

const Oil = preload("res://scripts/arm_oil.gd")
const Tray = preload("res://scripts/arm_tray.gd")
const HAND = ["arm_palm","arm_fingers","arm_grip"]
const BENCHES = {"arm_tray":Tray,"arm_cooler":preload("res://scripts/arm_cooler.gd"),
	"arm_wrist":preload("res://scripts/arm_wrist.gd"),
	"arm_ball":preload("res://scripts/arm_ball.gd"),
	"arm_wrist_rams":preload("res://scripts/arm_wrist_rams.gd"),
	"arm_wrist_power":preload("res://scripts/arm_wrist_power.gd"),
	"arm_palm":preload("res://scripts/arm_palm.gd"),
	"arm_fingers":preload("res://scripts/arm_fingers.gd"),
	"arm_grip":preload("res://scripts/arm_grip.gd")}

func start_joint(rams := false, bench := "") -> void:
	start_ring()
	var state := capture()
	state.height = 4.5
	state.ring.merge({"step":Ring.END,"angle":0.0},true)
	state.job = Rams.INITIAL if rams else Joint.START
	if bench!="":
		state.travel = 0.0 if bench in HAND else Cart.END
		state.job = Oil.initial(bench)
	state.trip = {"step":"pin_R" if rams else "in","progress":0.0}
	apply(state)

func start_elbow(frame := false) -> void:
	start_ring()
	var state := capture()
	state.height = 4.5
	state.ring.merge({"step":Ring.END,"angle":0.0},true)
	state.job = Frame.FRAME_HOME if frame else Elbow.HOME
	apply(state)

func start_ring() -> void:
	var state := HOME.duplicate()
	state.merge({"height":3.0,"closed":true,"phase":1.0,"swap":2,
		"bone":{"count":Bone.LIMIT,"turn":4,"held":false,"stroke":0},
		"motor":{"count":Motor.LIMIT,"held":false,"stroke":0,"trial":false,"run":Motor.CYCLE,"powered":false,"copy":2,"step":8},
		"ring":Ring.HOME},true)
	apply(state)

func start_motor(data: Dictionary = Motor.HOME) -> void:
	if motor==null:
		motor = Motor.new()
		add_child(motor)
		motor.setup(self)
	motor.restore(data)

func start_bone(data: Dictionary = Bone.HOME) -> void:
	if build==null:
		build = Bone.new()
		add_child(build)
		build.build(self)
	build.restore(data)

const Cart = preload("res://scripts/arm_mast_cart.gd")
const Trip = preload("res://scripts/arm_forearm.gd")
var trip := Trip.new()
var cart := Cart.new()
var guide := preload("res://scripts/arm_mast_guidance.gd").new()
const Model = preload("res://scripts/arm_mast_model.gd")
const Kit = preload("res://scripts/rig_kit.gd")
const Motion = preload("res://scripts/equipment_motion.gd")
const HEIGHTS = [.99,3.0,4.5,7.8]
const HOME = {"fixture":false,"height":.99,"phase":0.0,"closed":false,"travel":0.0,
	"roll":0.0,"steer":0.0,"swap":0,"empty":false,"trip":Trip.HOME}
var empty := false
var swap := 0
const LIFT_RATE := .79 # Peak m/s, averaging .5 through the kit’s hand-over-hand cycle.
const STAND = Vector3(21.05,.04,-6.68)
const JAWS = Vector3(21.67,.04,-4.28)
var kit := RigControls.new()
var rig := Model.new()
var height := .99
var phase := 0.0
var closed := false
var moving := false
var rate := 0.0
var stopped := false

static func install(workshop: Node) -> void:
	var mast := new()
	workshop.add_child(mast)
	mast.setup(workshop)
	workshop.equipment.register(mast)
	preload("res://scripts/hand_bench.gd").install(mast)

func setup(workshop: Node) -> void:
	game = workshop
	equipment_id = "arm_mast"
	name = "ArmMast"
	global_transform = Transform3D(Basis(Vector3.UP,PI),Vector3(23.29,0,-4.78))
	_stow()
	if game.manual_control_guidance:game.manual_control_guidance.clear()
	if game.manual_placement_guidance:game.manual_placement_guidance.clear()
	add_child(kit)
	kit.setup(game,self)
	add_child(rig)
	rig.build()
	rig.pose(height,phase,_caught())
	kit.add({"id":"chain","type":"chain","label":"Mast chain","mount":self,
		"at":Vector3(1.696,2.52,1.655),"basis":Basis(Vector3.FORWARD,Vector3.UP,Vector3.RIGHT),
		"lamp":Vector3(.70,2.8,1.6),"lamp_normal":Vector3.RIGHT,"side":-1,
		"drop":1.53,"hands":[.54,1.26],"per_unit":1.65,"hauls":1,"held_key":"S","stand":STAND,"radius":.08,
		"allowed":[rig.fixed],"allow_body_hit":true})
	# Align the kit plate with the underside of the cast outrigger. At the
	# loading height the throw is horizontal, so close with a downward pull.
	var mount := rig.head.find_child("Mount_Handle",true,false)
	kit.add({"id":"jaws","type":"throw","label":"Jaw handle","mount":mount,
		"at":Kit.at("throw_handle","Handle").origin,"basis":Basis(Vector3.RIGHT,Vector3.DOWN,Vector3.FORWARD),
		"lamp":true,"stand":JAWS,"radius":.14,"pull_down":true,"allowed":[rig.mobile]})
	var box := rig.buttons
	Kit.add(box,"lift_buttons","LiftButtons")
	var lens := Kit.lens(box,"lift_buttons","Lamp")
	for id in ["up","down"]:
		var cap: String = "Cap"+id.capitalize()
		kit.add({"id":id,"type":"run","label":"Oil "+id.capitalize(),"mount":box,"at":Kit.at("lift_buttons",cap).origin,
			"pair":"down" if id=="up" else "up","cap":cap,"hand":"Hand"+id.capitalize(),"leash":8.0,
			"radius":.08,"stand":STAND,"lamp_node":lens if id=="up" else null,"allowed":[rig.fixed]})

	add_child(cart)
	cart.build(self)
	add_child(guide)
	guide.build(self)
	add_child(trip)
	trip.build(self)

func _stow() -> void:
	# The standalone arm setup replaces the empty door rack at the end
	# of Workbench 4 with the hand bench rails.
	var rack: Node3D = game.equipment.get_equipment("cockpit_bench").door_rack
	rack.hide()
	for post in rack.find_children("*","StaticBody3D",true,false):
		post.collision_layer = 0
		post.collision_mask = 0
	game.leg_layout.blockout.enable_group("right_arm_store",false)
	# The left cassette is in the other bay (x 14.1).
	var body: PhysicsBody3D = game.runtime.node("right_arm")
	body.hide()
	body.collision_layer = 0
	body.collision_mask = 0

func controls() -> Array[Dictionary]:
	var entries := kit.controls()
	for entry in entries:entry.outline = true
	if job!=null:return job.controls()
	if ring!=null:return ring.controls()
	if build!=null:
		if height==3 and rate==0:
			if swap==2:return [] if motor==null else motor.controls()
			return [guide.entry()] if cart.locked else [cart.entry_for("bar")]
		if build.building():
			if build.winding():return entries.filter(func(e):return e.action=="kit:cradle")
			return build.entries()
		entries = entries.filter(func(e):return e.action!="kit:cradle")
	if not empty:
		if trip.active():
			if trip.handles.has(trip.step):entries.append(trip.entry())
			if trip.after("in") and not trip.after("release"):entries.append(trip.button_entry())
			if trip.step in ["in","out"]:entries.append(cart.entry_for("bar"))
		elif not cart.locked:entries.append(cart.entry_for("bar"))
		elif swap<5:entries.append(guide.entry())
	return entries

func action_error(action: String) -> String:
	if game.paused:return Refusal.PAUSED
	if action=="groove":return "Wrong groove"
	if action=="short_cut":return "Too short"
	if action=="fit" and job is Rams and job.blocked:return "Path blocked"
	if action=="swap:ram":return game.hands.error() if job!=null and job.book() in ["arm_rams","arm_wrist_rams","arm_fingers"] and job.offer() else "Hands full"
	if action=="swap:motor":return game.hands.error() if motor!=null and motor.offer() else "Fit the block"
	if action=="kit:walk":return ring.walk.error()
	if action in ["fit","operate"] and job is Lines and job.refusal()!="":return job.reason
	if action=="operate":return game.hands.error() if job is Lines and job.direct() else "At stop"
	if action=="fit":
		if job==null:return "At stop"
		if job.book()=="arm_grip" and job.on_glove() and not job.at_view():return "Stand on marker"
		if job.book() in ["arm_fingers","arm_grip"] and job.transferring():
			var reason: String = job.transfer_error()
			if reason!="":return reason
		if job is Joint and job.in_way():return "Step back"
		if job is Oil and job.path_blocked():return "Path blocked"
		return game.hands.error(equipment_id)
	if action=="ring":return game.hands.error(equipment_id) if ring!=null else "At stop"
	if action=="motor":return game.hands.error(equipment_id) if motor!=null and not motor.done() else "At stop"
	if action=="bone":return game.hands.error(equipment_id) if build!=null and build.building() else "At stop"
	if action=="insert":
		if not cart.locked or swap>=5:return "Park the cart"
		return game.hands.error(equipment_id)
	var hands: String = game.hands.error()
	if hands!="":return hands
	if action=="release":
		if trip.step!="release":return "Close both shoes"
		if trip.sinking:return "Still moving"
		if trip.reason!="":return trip.reason
		return ""
	if action.trim_prefix("kit:")==trip.step and trip.active():
		if trip.tool_blocked(trip.step):return "Path blocked"
		return trip.reason
	return kit_error(action.trim_prefix("kit:"),0)

func request(action: String) -> String:
	var error := action_error(action)
	if not error.is_empty():return error
	if action=="swap:ram":job.swap();return ""
	if action=="swap:motor":motor.swap();return ""
	if action=="fit":job.take();return ""
	if action=="ring":ring.take();return ""
	if action=="motor":motor.take();return ""
	if action=="bone":build.take();return ""
	if action=="insert":guide.use();return ""
	if action=="release":trip.release_table();return ""
	return kit.press(action.trim_prefix("kit:")) if action in ["kit:up","kit:down"] else ""

func hand_payload() -> String:
	if job!=null and job.held:return job.label()
	if ring!=null and ring.held:return ring.current().name
	if motor!=null and motor.held:return "Shoulder motor" if motor.hanging() else motor.current().name
	if build!=null and build.held:return build.current().name
	return guide.NAMES[swap] if guide.held else ""

func drop() -> Dictionary:
	if job!=null and job.held:
		job.drop()
		return {"handled":true,"error":""}
	if ring!=null and ring.held:
		ring.drop()
		return {"handled":true,"error":""}
	if motor!=null and motor.held:
		motor.drop()
		return {"handled":true,"error":""}
	if build!=null and build.held:
		build.drop()
		return {"handled":true,"error":""}
	if not guide.held:return super()
	guide.sync()
	return {"handled":true,"error":""}

func kit_way(id: String) -> int:return 1 if id=="up" else -1
func kit_goal(id: String, target: float) -> void:
	if id=="cradle":build.wind(target)
	else:trip.goal(id,target)
func kit_value(id: String) -> float:
	if id=="cradle":return build.turn
	if id in ["elbow","press"]:return trip.value(id)
	return height-.99 if id=="chain" else float(closed)
func kit_status(_id: String) -> String:return "stop" if stopped else ""
func kit_at_end(id: String, way: int) -> bool:
	return id=="chain" and ((way>0 and height==7.8) or (way<0 and height==.99))

func kit_error(id: String, way: int) -> String:
	if build!=null and build.building() and id!="cradle":return "Finish the bone"
	if id=="cradle":return "" if build.winding() and way>=0 else "Wheel locked"
	if id in ["elbow","press"]:
		if not trip.active() or trip.wheel()!=id:return "Wheel locked"
		if not trip.hand_trial() and way!=0 and (way<0)!=(trip.step=="level"):return "Other way"
		return trip.reason if kit.held_id()==id else ""
	if ring!=null and id=="chain":
		if ring.step!=Ring.HAUL:return "At stop"
		return "Raise the mast" if way<0 else ""
	if trip.active() and id=="chain":
		if trip.step!="raise":return "Mast locked"
		if get_node("HandBench").state.away!=2.3:return "Park the bench"
		if way<0:return "Raise the mast"
		return ""
	match id:
		"bar":return get_node("HandBench").cart_error()
		"up":return "Connect both oil hoses"
		"down":return "Raise the arm fully"
		"chain":
			if phase != float(closed):return "Wait for the jaws"
			if not closed:return Refusal.to(equipment_id,"kit:jaws","Close the jaws")
			if not empty and height==3 and way>=0:return "Return the cart" if cart.docked() else "At stop"
			if not empty and height==3 and not cart.docked():return "Dock the cart"
			if kit_at_end(id,way):return "At stop"
		"jaws":
			if rate!=0:return "Stop the mast"
			if not empty:
				if height>.99:return "Bone suspended"
				if not cart.seated():return "Dock the cart"
			if phase != float(closed) and blocked_reason.is_empty():return "Wait for the jaws"
	return ""

func kit_set(_id: String, shut: bool) -> String:
	closed = shut
	blocked_reason = ""
	return ""

func kit_rate(_id: String, value: float) -> void:
	rate = value
	if rate==0:
		stopped = false
		if moving:
			moving = false
			rig.pose(height,phase,_caught())

func _caught() -> bool:
	return not moving and (height==.99 or is_zero_approx(fposmod(height,.25)))

func kit_lamp(id: String) -> int:
	if id=="up" and job is Lines:return int(job.bearing())
	if id=="cradle":return int(not build.winding())
	if id=="jaws":return int(phase==1)
	if id in ["elbow","press"]:return int(trip.active() and trip.after("pump") and trip.wheel()!=id)
	if id!="chain":return -1
	if not blocked_reason.is_empty():return -1
	return int(not moving)

func _next_height() -> float:
	var goal := height
	for stop in HEIGHTS:
		if rate>0 and stop>height:
			return stop
		if rate<0 and stop<height:goal = stop
	return goal

func physics(delta: float) -> void:
	if game.paused:return
	if not empty:
		cart.physics(delta)
		if trip.active():trip.physics(delta)
		if build!=null and build.building():build.follow()
		if job!=null:job.physics()
		elif ring!=null:ring.physics(delta)
		elif motor!=null:motor.physics(delta)
		guide.follow()
		guide.refresh(delta)
	var next := height
	var lock := phase
	if phase!=float(closed):
		lock = move_toward(phase,float(closed),delta/.85)
	elif rate!=0:
		var goal := _next_height()
		next = move_toward(height,goal,absf(rate)*LIFT_RATE*delta)
		stopped = next==goal
	else:return
	var hit := _sweep(next,lock)
	blocked_reason = hit.get("error","")
	if not hit.is_empty():
		moving = false
		stopped = rate!=0
		rig.pose(height,phase,_caught())
		return
	motion_obstruction = {}
	height = next
	phase = lock
	moving = not stopped and (rate!=0 or phase!=float(closed))
	rig.pose(height,phase,_caught())

	if not empty:
		if not trip.active():cart.away = height==3
		cart.pose()
		if trip.active():trip.pose()
		if ring!=null:ring.lifted()

func _sweep(next: float, lock: float) -> Dictionary:
	# Use the sweep parameter as the travel fraction. Each moving group has
	# its own frame, including the weight going the opposite way.
	var groups := []
	for key in rig.members:
		if height==next and key not in ["left","right"]:continue
		var frame := func(t: Transform3D) -> Transform3D:
			return global_transform*Model.frames(lerpf(height,next,t.origin.x),lerpf(phase,lock,t.origin.x))[key]
		groups.append({"frame":frame,"shapes":rig.members[key]})
	if not empty and height!=next:
		var load_frame := func(t: Transform3D) -> Transform3D:
			return global_transform*Model.frames(lerpf(height,next,t.origin.x),1).head
		var payload: Array = cart.load_shapes
		if ring!=null:payload = payload+ring.guards()
		groups.append({"frame":load_frame,"shapes":payload})
	var samples := maxi(1,ceili(maxf(absf(next-height)*3,absf(lock-phase)*2.5)/.025))
	return Motion.sweep(self,groups,samples,func(p):return Transform3D(Basis.IDENTITY,Vector3.RIGHT*p),
		[rig.fixed.get_rid(),rig.mobile.get_rid(),cart.load_body.get_rid(),cart.body.get_rid()])

func saves_in_motion() -> bool:return true
func capture() -> Dictionary:
	# Record cart coordinates to a micrometre and angles to a microradian.
	# JSON drops digits on near-zero floats. Keep detents exact across restores.
	var result := {"fixture":guide.held,"height":height,"phase":phase,"closed":closed,"travel":roundf(cart.travel*1e6)/1e6,
		"roll":roundf(cart.roll*1e6)/1e6,"steer":roundf(cart.steer*1e6)/1e6,"swap":swap,"empty":empty,
		"trip":trip.capture()}
	if build!=null:result.bone = build.capture()
	if job!=null:result.job = job.capture()
	if ring!=null:result.ring = ring.capture()
	if motor!=null:result.motor = motor.capture()
	return result

static func valid(state: Variant) -> bool:
	if not state is Dictionary:return false
	if state.size()==3 and state.has_all(["height","phase","closed"]):
		state.merge(HOME)
		state.empty = true
		state.swap = 0.0
	if not state.has("fixture"):state.fixture = false
	if not state.fixture is bool:return false
	# AI2/HB1 saves end at the insert exchange.
	if not state.has("trip") and state.has("height") and state.height is float and state.height<=3:state.trip = Trip.HOME.duplicate()
	if not state.has_all(HOME.keys()) or not state.empty is bool or not state.closed is bool:return false
	for key in ["height","phase","travel","roll","steer","swap"]:
		if not state[key] is float or not is_finite(state[key]):return false
	if state.fixture and (state.empty or state.height!=3 or state.travel!=0 or state.swap>=5 or (state.has("bone") and state.swap>=2)):return false
	if state.height<.99 or state.height>7.8 or state.phase<0 or state.phase>1:return false
	if state.travel<0 or state.travel>Cart.END or state.swap!=floor(state.swap) or state.swap<0 or state.swap>5:return false
	if state.has("bone") and not Bone.valid(state):return false
	if state.has("motor") and (not state.has("bone") or state.swap!=2 or not Motor.valid(state.motor)):return false
	if state.has("job"):
		if state.job is Dictionary and state.job.has("lines"):return Lines.lines_valid(state)
		if state.job is Dictionary and state.job.has("oil"):
			if state.job.oil=="arm_wrist_power":return BENCHES.arm_wrist_power.valid_power(state)
			if state.job.oil=="arm_ball":return BENCHES.arm_ball.valid_ball(state)
			if state.job.oil in HAND:
				if state.travel!=0:return false
				var prior: Dictionary = state.duplicate()
				prior.travel = Cart.END
				if state.job.oil=="arm_palm":return BENCHES.arm_palm.valid_palm(prior)
				return BENCHES[state.job.oil].valid_transfer(prior,BENCHES[state.job.oil].END)
			return BENCHES.has(state.job.oil) and Oil.oil_valid(state,BENCHES[state.job.oil].END)
		if state.job is Dictionary and state.job.has("rams"):return Rams.rams_valid(state)
		if state.job is Dictionary and state.job.has("joint"):return Joint.joint_valid(state)
		if state.job is Dictionary and state.job.has("frame"):return Frame.frame_valid(state)
		return Elbow.valid(state)
	if state.has("ring"):return Ring.valid(state)
	if state.swap==5:
		return not state.empty and state.closed and state.phase==1 and Trip.valid(state,Cart.END)
	if state.trip!=Trip.HOME:return false
	if state.empty:return state.travel==0 and state.swap==0
	if state.height>3 or (state.height>.99 and (state.phase!=1 or not state.closed)):return false
	if state.height<3 and (state.closed or state.phase>0) and state.travel!=Cart.END:return false
	return state.swap==0 or (state.travel==0 and state.height==3)

func apply(state: Dictionary) -> void:
	if cart.grip!=0 or trip.held!="" or kit.held_id()!="":game.desktop_input.release_control()
	if job!=null and (not state.has("job") or state.job.get("oil","")!=(job.book() if BENCHES.has(job.book()) else "") or (job is Lines)!=state.job.has("lines") or (job is Lines and job.shells!=state.job.shells) or (job.book()=="arm_rams")!=state.job.has("rams") or (job.book()=="arm_joint")!=state.job.has("joint") or (job.book()=="arm_frame")!=state.job.has("frame")):
		guide.lit.clear()
		job.free()
		job = null
	if ring!=null and not state.has("ring"):
		ring.free()
		ring = null
	if motor!=null and (not state.has("bone") or state.swap!=2):
		for stay in motor.hang.stays:stay.free()
		motor.free()
		motor = null
	empty = state.empty
	swap = int(state.swap)
	cart.visible = not empty
	cart.bone.visible = not empty
	cart.body.collision_layer = 0 if empty else 1
	cart.load_body.collision_layer = 0 if empty else 1
	trip.restore(state.trip)
	cart.travel = state.travel
	cart._stand(Cart.route(cart.travel,trip.active() or state.get("job",{}).has("joint") or state.get("job",{}).has("lines") or state.get("job",{}).has("oil")))
	cart.away = trip.step=="out" if trip.active() else state.height==3
	cart.locked = trip.step not in ["in","out"] if trip.active() else cart.away and cart.parked()
	cart.roll = state.roll
	cart.steer = state.steer
	height = state.height
	phase = state.phase
	closed = state.closed
	moving = false
	rate = 0
	stopped = false
	blocked_reason = ""
	rig.pose(height,phase,_caught())
	cart.pose()
	guide.sync()
	if state.get("fixture",false):guide.use()
	if state.has("bone"):
		start_bone(state.bone)
		if swap==2:start_motor(state.get("motor",Motor.HOME))
	if state.has("ring"):
		if ring==null:
			ring = Ring.new()
			add_child(ring)
			ring.setup(self)
		ring.restore(state.ring)
	if state.has("job"):
		if job==null:
			job = BENCHES[state.job.oil].new() if state.job.has("oil") else Lines.new() if state.job.has("lines") else Rams.new() if state.job.has("rams") else Joint.new() if state.job.has("joint") else Frame.new() if state.job.has("frame") else Elbow.new()
			add_child(job)
			if job is Lines:job.shells = state.job.shells
			job.setup(self)
		job.restore(state.job)
	for id in kit.specs:kit._pose_rest(id,true)
