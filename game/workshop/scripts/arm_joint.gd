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
var slings := []
const PRESS_RUN = 1.01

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
		# A Ø70 passage through each temporary Ø158 pilot takes the draw screw.
		for sector in 32:
			var a := Vector3.UP.rotated(Vector3.RIGHT,TAU*sector/32)
			var b := Vector3.UP.rotated(Vector3.RIGHT,TAU*(sector+1)/32)
			var end := Vector3.LEFT*.41
			pin.prism([end+a*.035,end+a*.079,end+b*.079,end+b*.035],Vector3.RIGHT*.82,"steel")
		pilots.append(pin.commit(self,"Pilot"))
		var straps := Shape.new()
		for x in [-.24,.24]:
			for z in [-.084,.084]:
				straps.rod(Vector3(x,-.082,z),Vector3(x,.11,z),.008,"rubber")
				straps.rod(Vector3(x,.11,z),Vector3(0,.68,0),.008,"rubber")
			straps.rod(Vector3(x,-.082,-.084),Vector3(x,-.082,.084),.008,"rubber")
		slings.append(straps.commit(self,"AxleSling"))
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

func supported(r: Dictionary) -> bool:return r.page in ["elbow.6","elbow.8","elbow.12"] and not r.uid.begins_with("H-")
func available(_r: Dictionary) -> bool:return false

func seated(r: Dictionary) -> Transform3D:
	return mast.trip.frame.global_transform if r.page=="elbow.6" else mast.trip.links.global_transform

func stock(r: Dictionary) -> Transform3D:
	if r.page=="elbow.10":return seated(r).translated_local(Vector3.RIGHT*PRESS_RUN)
	var b := Basis(Vector3.RIGHT,PI/2)
	var box: AABB = Transform3D(b,Vector3.ZERO)*r.mesh.get_aabb()
	var at := Vector3(19.35,1.33+box.size.y*.5,-1.51)
	if r.has("slot"):at+=Vector3(.10*(r.slot%4),0,.11*floori(r.slot/4.0))
	return Transform3D(b,at-box.get_center())

# Leave the side of the cart clear for the links and drums. Aim from
# outside the load, including its approach before the axial stroke.
func side_lift() -> bool:
	return held and step>=2 and supported(current())

func lift_stand() -> Vector3:
	var p: Vector3 = entry().point
	return Vector3(23.29+signf(p.x-23.29)*1.64,.04,p.z+.13)

func in_way() -> bool:
	if not side_lift():return false
	var spot := lift_stand()
	var feet: Vector3 = mast.game.player.global_position
	return (feet.x-23.29)*signf(spot.x-23.29)<1.56

func point(marker: Node) -> void:
	if side_lift() and (in_way() or mast.game.player.global_position.distance_to(lift_stand())>1.5):
		marker.mark(lift_stand())
	else:super.point(marker)

func drag(action: String, mouse: Vector2, reset := false) -> void:
	if not in_way():super.drag(action,mouse,reset)

func motion(r: Dictionary, u: float) -> Transform3D:
	if supported(r):
		var a := stock(r)
		var b := seated(r).translated_local(r.offset)
		if step>=2:
			# Face the pilot in front of the cart. Approach inside the
			# operator's stance, then feed straight along the bore.
			var start: Vector3 = a*r.at
			var seat := seated(r)
			var end: Vector3 = seat*r.at
			var approach: Vector3 = b*r.at+seat.basis*r.offset.normalized()*.24
			var travel := smoothstep(0,.70,u)
			var centre := start.lerp(Vector3(approach.x,2.14,start.z),minf(1,travel/.58))
			centre.y = lerpf(start.y,2.14,smoothstep(0,.36,travel))
			centre.z = lerpf(start.z,approach.z,smoothstep(.58,.88,travel))
			centre.y = lerpf(centre.y,approach.y,smoothstep(.62,.90,travel))
			centre = centre.lerp(b*r.at,smoothstep(.90,1,travel))
			centre = centre.lerp(end,smoothstep(.70,1,u))
			var turn := a.basis.slerp(seat.basis,smoothstep(.15,.55,travel))
			return Transform3D(turn,centre-turn*r.at)
		var rot := Basis(r.offset.normalized(),-PI/4)
		b *= Transform3D(rot,r.at-rot*r.at)
		var cross_end := .25
		if u<cross_end:
			var transit := smoothstep(0,cross_end,u)
			var centre: Vector3 = (a*r.at).lerp(b*r.at,transit)
			centre.y += .57*sin(PI*transit)
			var turn := a.basis.slerp(b.basis,transit)
			return Transform3D(turn,centre-turn*r.at)
	if ops[step].verb in ["Index","Turn"]:
		var angle := (PI/4 if step<2 else TAU)*(smoothstep(.25,.4,u)-1 if step<2 else u-1)
		var rot := Basis(r.offset.normalized(),angle)
		return seated(r)*Transform3D(rot,r.at-rot*r.at+r.offset*(1-smoothstep(.4,1,u)))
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
		# The plate and the axle share a stroke. The leading thread starts
		# at +410 mm, flush with the pilot, and finishes at -600 mm.
		r.mesh.global_transform = seated(r).translated_local(Vector3.RIGHT*PRESS_RUN*(1-u))
		slings[i].visible = r.mesh.visible and u<.36
		slings[i].global_position = r.mesh.global_transform*r.at
		pilots[i].visible = u<1
		var base: Transform3D = t.fixed.global_transform if i==0 else t.frame.global_transform
		pilots[i].global_transform = base.translated_local(r.at+Vector3.LEFT*PRESS_RUN*u)

func physics() -> void:
	if machine():update_load()
	else:follow()

func entry() -> Dictionary:
	var e := super.entry()
	e.allowed.append(mast.trip.guard)
	if held and step<2 and stroke>=.4:e.verb = "Seat"
	return e
