extends "res://scripts/arm_elbow.gd"
## The cart and the shoe drive own their stroke. The manual owns the stops
## between strokes, so the press cannot run before the guides are tight.
const Trip = preload("res://scripts/arm_forearm.gd")
const START = {"step":0,"held":false,"stroke":0.0,"joint":true}
const FINISH = 45
const STOPS = {4:"in",5:"pump",15:"catch_top",16:"screw_top",17:"press_top",
	18:"catch_low",19:"screw_low",20:"press_low",33:"draw",34:"close_R",
	35:"close_L",36:"release",37:"bend",38:"level",43:"out",44:"straight"}
var moving_frame := Node3D.new()
var pilots := []

static func joint_valid(state: Dictionary) -> bool:
	var s = state.job
	if s.size()!=START.size() or not s.has_all(START.keys()) or s.joint!=true:return false
	if not s.step is float or not is_finite(s.step) or s.step!=floor(s.step) or s.step<0 or s.step>FINISH:return false
	if not s.held is bool or not s.stroke is float or not is_finite(s.stroke) or s.stroke<0 or s.stroke>=1:return false
	var n := int(s.step)
	if not s.held and s.stroke!=0 or s.held and (STOPS.has(n) or n==FINISH):return false
	if not Trip.valid(state,preload("res://scripts/arm_mast_cart.gd").END):return false
	if not STOPS.has(n) and state.trip.progress!=0:return false
	if n<4 and state.travel!=0 or n in range(39,43) and state.travel!=18.66:return false
	while n<FINISH and not STOPS.has(n):n+=1
	if state.trip.step!=STOPS.get(n,"pin_R"):return false
	var prior := state.duplicate()
	prior.trip = Trip.HOME
	prior.travel = 0.0
	prior.job = {"step":19.0,"held":false,"stroke":0.0}
	return valid(prior)

func book() -> String:return "arm_joint"
func capture() -> Dictionary:
	var s := super.capture()
	s.joint = true
	return s

func setup(owner_mast: Node) -> void:
	mast = owner_mast
	cart = mast.cart
	guide = mast.guide
	top_level = true
	global_transform = Transform3D.IDENTITY
	read_parts("upper-elbow.json")
	for r in rows:r.mesh.global_transform = cart.bone.global_transform
	rows.clear()
	add_child(moving_frame)
	read_parts("forearm-frame.json")
	for r in rows:
		if r.at.y> -3:r.mesh.global_transform = cart.bone.global_transform
		else:r.mesh.reparent(moving_frame,false)
	rows.clear()
	read_parts("elbow-joint.json")
	for i in 2:
		run_of(i,"Index")
		var pin := Shape.new()
		pin.rod(Vector3.LEFT*.24,Vector3.RIGHT*.24,.079,"steel")
		pilots.append(pin.commit(self,"Pilot"))
	for i in [2,10]:run_of(i,"Tighten",8)
	stops(2)
	for i in range(18,22):run_of(i,"Slide")
	for i in [22,23]:run_of(i,"Press")
	for i in [24,25]:run_of(i,"Hook")
	run_of(26,"Torque",4)
	stops(6)
	for i in [30,31]:rows[i].order = 17+3*(i-30)
	for i in range(32,36):run_of(i,"Slide")
	for i in range(36,40):run_of(i,"Hoist")
	for i in range(40,44):run_of(i,"Turn")
	stops(6)
	for i in range(44,48):run_of(i,"Thread")
	stops(2)
	assert(ops.size()==FINISH)

func stops(n: int) -> void:
	for i in n:ops.append({"cue":STOPS[ops.size()]})

func machine() -> bool:return STOPS.has(step)
func driving() -> bool:return step in [4,43]
func advance() -> void:
	step+=1
	refresh()

func controls() -> Array[Dictionary]:
	if not machine():return super.controls()
	if driving():return [cart.entry_for("bar")]
	var t = mast.trip
	if t.wheel()!="":
		var wheels: Array[Dictionary] = mast.kit.controls().filter(func(e):return e.action=="kit:"+t.wheel())
		for wheel in wheels:wheel.outline = true
		return wheels
	return [t.entry()]

func supported(_r: Dictionary) -> bool:return false

func seated(r: Dictionary) -> Transform3D:
	return mast.trip.frame.global_transform if r.page=="elbow.6" else mast.trip.links.global_transform

func stock(r: Dictionary) -> Transform3D:
	if r.page=="elbow.10":return seated(r).translated_local(r.offset)
	var b := Basis(Vector3.RIGHT,PI/2)
	var box: AABB = Transform3D(b,Vector3.ZERO)*r.mesh.get_aabb()
	var at := Vector3(19.35,1.33+box.size.y*.5,-1.51)
	if r.has("slot"):at+=Vector3(.09*(r.slot%4),0,.11*floori(r.slot/4.0))
	return Transform3D(b,at-box.get_center())

func motion(r: Dictionary, u: float) -> Transform3D:
	if ops[step].verb in ["Index","Turn"]:
		var angle := (PI/4 if step<2 else TAU)*(minf(u/.4,1)-1 if step<2 else u-1)
		var rot := Basis(r.offset.normalized(),angle)
		return seated(r)*Transform3D(rot,r.at-rot*r.at+r.offset*(1-smoothstep(.4,1,u)))
	if ops[step].verb in ["Hoist","Press"]:return seated(r).translated_local(r.offset*(1-smoothstep(0,1,u)))
	return hand_motion(r,u)

func stop() -> float:
	if step<2 and stroke<.4:return .4
	if step in range(29,33):return (floorf(stroke*4)+1)*.25
	return 1.0

func direction() -> Vector2:
	if step in range(29,33):return Vector2.RIGHT.rotated(PI*.5*floorf(stroke*4))
	if step<2:return Vector2.RIGHT if stroke<.4 else Vector2.DOWN
	return super.direction()

func jack_pose() -> void:
	for pair in mast.ring.pads:
		pair[0].hide()
		pair[1].hide()
	cart.fixtures(5)
	mast.trip.pose()
	cart.away = step>=43
	update_load()

func update_load() -> void:
	var t = mast.trip
	moving_frame.global_transform = t.frame.global_transform
	for r in rows:
		if r.order<step:r.mesh.global_transform = seated(r)
	for i in 2:
		var r: Dictionary = rows[30+i]
		var u: float = t.amount("press_top" if i==0 else "press_low")
		r.mesh.visible = step>=r.order-1
		r.mesh.global_transform = seated(r).translated_local(r.offset*(1-u))
		pilots[i].visible = u<1
		var base: Transform3D = t.fixed.global_transform if i==0 else t.frame.global_transform
		pilots[i].global_transform = base.translated_local(r.at+Vector3.LEFT*maxf(0,1.08*u-.23))

func physics() -> void:
	if machine():update_load()
	else:follow()

func entry() -> Dictionary:
	var e := super.entry()
	e.allowed.append(mast.trip.guard)
	if held and step<2 and stroke>=.4:e.verb = "Seat"
	return e
