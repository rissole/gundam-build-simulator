extends "res://scripts/arm_elbow.gd"
## The cart table uses the first stop of the existing forearm pump stroke.
## Both the frame's bench pose and its later rolling pose share that datum.
const FRAME_HOME = {"step":0,"held":false,"stroke":0.0,"frame":true}
const END = 47
const KitTools = preload("res://scripts/rig_kit.gd")
var mallet: MeshInstance3D
var jack: MeshInstance3D
var clamps: Array[MeshInstance3D] = []

static func frame_valid(state: Dictionary) -> bool:
	var s = state.job
	if not s is Dictionary or s.size()!=FRAME_HOME.size() or not s.has_all(FRAME_HOME.keys()) or s.frame!=true:return false
	if not s.step is float or not is_finite(s.step) or s.step!=floor(s.step) or s.step<0 or s.step>END:return false
	if not s.held is bool or not s.stroke is float or not is_finite(s.stroke) or s.stroke<0 or s.stroke>=1:return false
	if (not s.held and s.stroke!=0) or (s.step==END and s.held):return false
	var finished := state.duplicate()
	finished.job = {"step":float(RETURN+1),"held":false,"stroke":0.0}
	return valid(finished)

func capture() -> Dictionary:
	var data := super.capture()
	data.frame = true
	return data

func book() -> String:return "arm_frame"
func driving() -> bool:return false

func setup(owner_mast: Node) -> void:
	mast = owner_mast
	cart = mast.cart
	guide = mast.guide
	top_level = true
	global_transform = Transform3D.IDENTITY
	read_parts("upper-elbow.json")
	for r in rows:r.mesh.global_transform = cart.bone.global_transform
	rows.clear()
	for i in [2,3]:
		rows.append({"uid":"fixture"+str(i),"name":guide.NAMES[i],"mesh":guide.pieces[i],
			"at":guide.CENTRES[i],"offset":Vector3.UP*.18,"page":"inserts","fixture":i})
		run_of(i-2,"Key")
	read_parts("forearm-frame.json")
	run_of(2,"Lower")
	run_of(3,"Lower")
	for i in [4,5]:run_of(i,"Thread")
	for i in [6,7]:run_of(i,"Clamp")
	for i in [8,16]:run_of(i,"Tighten",8)
	run_of(24,"Seal",2)
	for i in [26,27]:run_of(i,"Slide")
	run_of(28,"Seal",2)
	run_of(30,"Lower")
	run_of(31,"Torque",8)
	run_of(39,"Thread",4)
	run_of(43,"Seal",4)
	for i in [47,49]:run_of(i,"Thread",2)
	run_of(51,"Press",4)
	run_of(55,"Seat")
	run_of(56,"Draw")
	run_of(57,"Latch")
	for i in [58,59]:run_of(i,"Drive")
	for i in [60,61]:run_of(i,"Crimp")
	run_of(62,"Plug")
	run_of(63,"Tighten",2)
	for i in [65,66]:run_of(i,"Bond")
	for i in [67,68]:run_of(i,"Press")
	# Draw the preformed leads from the open wrist and tray ends.
	rows[56].offset = Vector3.DOWN*.52
	rows[57].offset = Vector3.FORWARD*.19
	rows[60].offset = Vector3.DOWN*.08
	rows[61].offset = Vector3.FORWARD*.08
	run_of(69,"Seal",2)
	for i in [71,72]:run_of(i,"Tap")
	run_of(73,"Jack")
	run_of(74,"Tighten",8)
	for i in [82,83]:run_of(i,"Clamp")
	run_of(84,"Torque",8)
	run_of(92,"Seal",2)
	for i in [94,95]:run_of(i,"Thread")
	for i in [96,97]:run_of(i,"Snap")
	mallet = KitTools.add(self,"mallet","Mallet")
	var shoe := Shape.new()
	shoe.box(Transform3D(Basis.IDENTITY,Vector3(0,-.45,0)),Vector3(.22,.03,.06),"ochre")
	shoe.rod(Vector3.DOWN*.46,Vector3.DOWN*.88,.032,"steel")
	shoe.box(Transform3D(Basis.IDENTITY,Vector3(0,-.89,0)),Vector3(.24,.04,.09),"slate")
	jack = shoe.commit(self,"EndJack")
	for i in [82,83]:
		var clamp := Shape.new()
		clamp.box(Transform3D(Basis.IDENTITY,Vector3(0,-.17,0)),Vector3(.08,.024,.09),"ochre")
		clamp.rod(Vector3.DOWN*.18,Vector3.DOWN*.81,.019,"steel")
		clamp.rod(Vector3.DOWN*.81,Vector3(-.445,-.81,0),.022,"slate")
		clamps.append(clamp.commit(self,"ArmClamp"))
	assert(ops.size()==END)

func seated(r: Dictionary) -> Transform3D:
	if r.has("fixture"):return mast.trip.table.global_transform
	if r.at.y> -3:return cart.bone.global_transform
	return cart.bed.global_transform*mast.trip._bed_frame(0)

func supported(r: Dictionary) -> bool:return r.uid.get_slice("__",0) in ["AR-331","AR-332","AR-333-I","AR-333-O","AR-337","AR-345"]

func available(r: Dictionary) -> bool:
	# The eye and heel share one delivery. The rail tray comes after the bushes.
	return (r.order in [2,3] and step<=3) or (r.order in [6,7] and step in [6,7])

func stock(r: Dictionary) -> Transform3D:
	if r.has("fixture"):return guide.rests[r.fixture]
	var box: AABB = r.mesh.get_aabb()
	var b := Basis(Vector3.RIGHT,PI/2)
	var bounds := Transform3D(b,Vector3.ZERO)*box
	var p := Vector3(19.35,1.33+bounds.size.y*.5,-1.51)
	if r.order in [2,3]:p.x += -.175 if r.order==2 else .175
	elif r.order in [6,7]:p.x += -.14 if r.order==6 else .14
	elif bounds.size.x<.13:p += Vector3(-.19+.12*(r.slot%4),0,.12-.19*floori(r.slot/4.0))
	return Transform3D(b,p-bounds.get_center())

# Guide the castings by hand for the last span beyond the end of the
# boom. Keep the trolley on its rail and incline the fall to the load.
func guide_hoist(p: Vector3) -> void:
	var rig = mast.build
	rig._jog(p)
	var reach: float = rig.head.position.x
	var overhang := maxf(0,reach-2.48)
	rig.head.position.x -= overhang
	rig.rope.position.x = rig.head.position.x
	var drop: float = rig.jib.position.y-p.y
	rig.rope.rotation.z = atan2(overhang,drop)
	rig.rope.scale.y = Vector2(overhang,drop).length()

func jack_pose() -> void:
	for pair in mast.ring.pads:
		pair[0].hide()
		pair[1].hide()
	mast.trip._cart_pose(0)
	cart.fixtures(2+mini(step,2))
	for i in 2:
		if step<=i:rows[i].mesh.global_transform = stock(rows[i])
	mallet.hide()
	jack.visible = step in [37,38]
	jack.global_transform = end_jack(progress(37))
	for i in 2:
		var rail := step>6+i and step<=8+i
		clamps[i].visible = rail or (step>39+i and step<42)
		var part: Dictionary = rows[(6 if rail else 82)+i]
		clamps[i].rotation.y = PI if part.at.x>0 else 0.0
		clamps[i].global_position = seated(part)*part.at
	if step!=15 and (step==ops.size() or not supported(current())):
		guide_hoist(Vector3(19.35,2.19,-2.75))
	if step==15:guide_hoist(seated(rows[30])*rows[30].at)
	if step<ops.size() and supported(current()) and not held:
		guide_hoist(stock(current())*current().at)

# At the end of the cart the bar leaves 118 mm in front of the face.
# Pick up at the limit of the jib, traverse clear of the dowels, then close.
func end_jack(u: float) -> Transform3D:
	var centre: Vector3 = seated(rows[73])*rows[73].at
	return Transform3D(Basis.IDENTITY,centre+Vector3(.71*(1-smoothstep(.5,.8,u)),0,.08*(1-smoothstep(.8,1,u))))

func landing(r: Dictionary) -> Transform3D:
	var t := seated(r)
	if step!=37:return t
	var u := 0.0 if stroke<.5 else .8 if stroke<.8 else 1.0
	return t.translated(end_jack(u).origin-t*r.at)

func drag(action: String, mouse: Vector2, reset := false) -> void:
	var old := stroke
	super(action,mouse,reset)
	if step==37 and stroke!=old and held:
		guide.goal.show_parts([{"node":current().mesh,"pose":landing(current())}],book()+str(step))

# Interpolate about the pickup rather than the shoulder ball, four metres away.
func crossing(a: Transform3D, b: Transform3D, at: Vector3, u: float) -> Transform3D:
	var basis := a.basis.slerp(b.basis,u)
	return Transform3D(basis,(a*at).lerp(b*at,u)-basis*at)

func motion(r: Dictionary, u: float) -> Transform3D:
	if ops[step].verb=="Tap" and u>0:
		var hit := fmod(u*2,1)
		var advance := (floorf(u*2)+smoothstep(.5,1,hit))*.5
		var pin := hand_motion(r,advance)
		var tip: Vector3 = pin*r.at+Vector3.BACK*.02
		var grip := Vector3(0,.055,.21025)
		var swing := Basis(Vector3.RIGHT,.68*(1-hit*hit))
		mallet.show()
		mallet.global_transform = Transform3D(Basis(Vector3.BACK,signf(r.at.x)*PI/2)*Basis(Vector3.RIGHT,PI/2),tip)*Transform3D(swing,grip-swing*grip)
		return pin
	if r.uid.begins_with("AR-345"):
		var target := seated(r)
		var start := stock(r)
		var landing := target.translated(end_jack(u).origin-target*r.at)
		if u>=.5:
			guide_hoist(Vector3(19.35,2.19,-2.75))
			return landing
		var top := start.translated(Vector3.UP*(1.93-(start*r.at).y))
		var over := landing.translated(Vector3.UP*(1.93-(landing*r.at).y))
		var pose := crossing(top,over,r.at,smoothstep(.1,.3,u))
		if u<.1:pose = start.interpolate_with(top,smoothstep(0,.1,u))
		if u>.3:pose = over.interpolate_with(landing,smoothstep(.3,.5,u))
		guide_hoist(pose*r.at)
		return pose
	if not supported(r):
		if ops[step].verb=="Press":u = smoothstep(0,.98,u)
		if ops[step].verb=="Snap":u = .78*u+.22*smoothstep(.92,1,u)
		return hand_motion(r,u)
	var t := seated(r)
	var a := stock(r)
	var b := t.translated_local(r.offset if ops[step].verb=="Clamp" else Vector3.FORWARD*.23)
	var high := a.translated(Vector3.UP*(2.02-(a*r.at).y))
	var across := b.translated(Vector3.UP*(2.02-(b*r.at).y))
	var pose: Transform3D
	if u<.2:pose = a.interpolate_with(high,u*5)
	elif u<.6:pose = crossing(high,across,r.at,(u-.2)*2.5)
	elif u<.8:pose = across.interpolate_with(b,(u-.6)*5)
	else:pose = b.interpolate_with(t,(u-.8)*5)
	guide_hoist(pose*r.at)
	return pose

func stop() -> float:
	if step==37 and stroke<.8:return .5 if stroke<.5 else .8
	if ops[step].verb=="Tap" and stroke<.5:return .5
	return 1.0

func entry() -> Dictionary:
	var e := super.entry()
	if held and step==37:e.verb = "Lower" if stroke<.5 else "Slide" if stroke<.8 else "Jack"
	return e

func direction() -> Vector2:
	if step==37:
		if stroke<.5:return Vector2.DOWN
		if stroke<.8:return Vector2.LEFT
		return Vector2.UP
	if ops[step].verb in ["Key","Lower","Tap"]:return Vector2.DOWN
	return super.direction()
