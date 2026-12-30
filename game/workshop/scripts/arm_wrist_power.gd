extends "res://scripts/arm_oil.gd"
## The cart stays docked until the three centred drives have been vented,
## the shaft lock and yoke removed, and the split form removed from the seated lip.
const Pair = preload("res://scripts/arm_wrist_rams.gd")
const Hose = preload("res://scripts/arm_wrist_hose.gd")
const Tube = preload("res://scripts/arm_line_body.gd")
const BALL = Vector3(0,-5.60,0)
const DRIVE_STAND = Vector3(21.05,.04,-3.50)
const FIRST = 20
const SWEEP = 21
const SCREW = 27
const WITHDRAW = 28
const END = 29
const PLUGS = [12,14,7,9]
const COILS = [94,95,42,43]
const AXES = [Vector2.UP,Vector2.DOWN,Vector2.UP,Vector2.RIGHT,Vector2.LEFT,Vector2.RIGHT]
var pair := Pair.new()
var hoses := []
var leads := []
var blanks := []
var trim := []
var yoke: MeshInstance3D
var lock: MeshInstance3D
var form := []
var knife: MeshInstance3D
var home := [null,null,null,null]
var lever: MeshInstance3D
var last_pose := Vector3.INF

func book() -> String:return "arm_wrist_power"
func driving() -> bool:return step==WITHDRAW
func supported(_r: Dictionary) -> bool:return false
func advance_of(n: int) -> float:return 1-progress(SCREW) if n==END-1 else 1.0

static func valid_power(state: Dictionary) -> bool:
	var s: Dictionary = state.job
	if not s.get("step") is float:return false
	if s.step<WITHDRAW:return oil_valid(state,END)
	if s.get("held")!=false or (s.step==END and state.travel!=0):return false
	var prior := state.duplicate()
	prior.travel = Lines.Cart.END
	return oil_valid(prior,END)

func setup(owner_mast: Node) -> void:
	mast = owner_mast
	cart = mast.cart
	guide = mast.guide
	top_level = true
	global_transform = Transform3D.IDENTITY
	add_child(pair)
	pair.setup(mast)
	pair.step = Pair.END
	pair.refresh()
	# The empty V-block jig goes back to stores after the second pivot.
	# Keep the guarded coil comb until the last blank has been drawn.
	for node in [pair.block]+pair.posts+pair.shoes:node.hide()
	pair.guard.get_child(0).disabled = true
	dock = pair.dock
	parts("wrist-power.json")
	run_of(0,"Clamp",2)
	run_of(2,"Clamp",4)
	for i in 4:
		run_of(6+i,"Thread")
		var line := Hose.new()
		hoses.append(line)
		var r: Dictionary = pair.rows[COILS[i]]
		blanks.append(r.mesh.mesh)
		trim.append(r.mesh.global_transform)
	var cutter := Shape.new()
	cutter.box(Transform3D.IDENTITY,Vector3(.012,.058,.061),"steel")
	cutter.rod(Vector3.UP*.029,Vector3.UP*.125,.014,"ochre")
	knife = cutter.commit(self,"Cutter")
	for i in [2,3,0,1]:
		var page := "wramRear.20" if i>=2 else "wramOuter.20"
		var r: Dictionary = pair.rows[COILS[i]]
		var at: Vector3 = trim[i]*r.at
		fixture(page,"Cut",knife,"Wrist oil line",at+Vector3.LEFT*.18)
		fixture(page,"Plug",r.mesh,r.name,dock*Vector3(.028 if i%2 else -.028,-3.87 if i>=2 else -4.13,-.59))
		if i==3:fixture("proveRear","Pull",pair.rows[44].mesh,"Tray swivel",dock*Vector3(-.028,-3.87,-.59))
	run_of(10,"Slide",2)
	run_of(12,"Slide",4)
	run_of(16,"Crimp")
	var key := Shape.new()
	key.rod(Vector3(.854,-4.0075,-.133),Vector3(1.204,-4.0075,-.133),.013,"steel",6)
	lock = key.commit(self,"ShaftLock")
	var bridge := Shape.new()
	for t in [3.965,4.050]:
		bridge.rod(Vector3(.66,-t,-.26),Vector3(.66,-t,-.66),.021,"steel")
	bridge.rod(Vector3(.66,-3.965,-.4),Vector3(.66,-4.050,-.4),.018,"ochre")
	yoke = bridge.commit(self,"TestYoke")
	fixture("testSupply","Lock",lock,"Pump shaft",dock*Vector3(1.12,-4.0075,-.133))
	fixture("testSupply","Bleed",yoke,"Fill valves",dock*Vector3(.66,-4,-.55))
	var handle := Shape.new()
	handle.rod(Vector3.ZERO,Vector3.UP*.16,.017,"ochre")
	lever = handle.commit(self,"TestLever")
	for spec in [["wrist.30","Cycle"],["lines.32","Sweep"]]:
		fixture(spec[0],spec[1],lever,"Wrist drive",dock*Vector3(.66,-4,-.66))
	fixture("ventTest","Vent",yoke,"Fill valves",dock*Vector3(.66,-4,-.55))
	run_of(17,"Plug")
	run_of(18,"Stretch")
	for side in [-1,1]:
		var half := Shape.new()
		for k in 32:
			var a := PI*k/32
			var b := PI*(k+1)/32
			half.rod(Vector3(side*.599*sin(a),-5.437,.599*cos(a)),Vector3(side*.599*sin(b),-5.437,.599*cos(b)),.012,"steel")
		form.append(half.commit(self,"SplitForm"))
	fixture("form","Close",form[0],"Split form",dock*Vector3(-.60,-5.437,0))
	run_of(19,"Stretch")
	fixture("clearHeel","Lower",mast.trip.valve,"Dock screw",mast.trip.valve.global_position)
	ops.append({"cue":"clearHeel","verb":"Pull"})
	assert(ops.size()==END)
	for i in 7:
		var segment := Shape.new()
		segment.rod(Vector3.ZERO,Vector3.UP,.008,"ochre")
		leads.append(segment.commit(self,"LeadSpan"))

func fixture(page: String, v: String, node: Node3D, title: String, at: Vector3) -> void:
	var i := rows.size()
	rows.append({"index":i,"order":ops.size(),"slot":0,"page":page,"mesh":node,"name":title,
		"fixture":true,"at":at,"uid":page+str(i),"offset":Vector3.UP})
	action(page,i,v)

func stock(r: Dictionary) -> Transform3D:
	if r.has("fixture"):return Transform3D.IDENTITY
	if r.index in [18,19]:
		return dock.translated_local(Vector3.DOWN*.8)
	if r.index in [0,1,2,3,4,5]:
		return Transform3D(Basis.IDENTITY,Vector3(19.205,1.16,-2.65+.34*(r.slot-1.5))-r.at)
	return super.stock(r)

func landing(r: Dictionary) -> Transform3D:
	if r.has("fixture"):
		if r.mesh==lock or r.mesh==yoke or r.mesh==form[0]:return dock
		return r.mesh.global_transform
	return dock

func seated(r: Dictionary) -> Transform3D:
	return Transform3D.IDENTITY if r.has("fixture") else dock

func motion(r: Dictionary, u: float) -> Transform3D:
	if r.index in [18,19]:
		# Reserve the last part of the lip stroke for opening the two halves.
		if r.index==19:u = minf(1,u/.8)
		var radial := 1+.045*smoothstep(0,.16,u)*(1-smoothstep(.8,1,u))
		return dock*Transform3D(Basis.from_scale(Vector3(radial,1,radial)),Vector3.DOWN*.8*(1-smoothstep(.12,.92,u)))
	return super.motion(r,u)

func entry() -> Dictionary:
	var e := super.entry()
	if step in PLUGS or step+1 in PLUGS:e.allowed.append(pair.guard)
	if tool():
		e.point = current().at
		if verb()=="Lower":e.point = mast.trip.valve.global_position
		if verb()=="Plug" and not held:
			var lane := PLUGS.find(step)
			e.point = trim[lane]*pair.rows[COILS[lane]].at
		if verb()=="Plug" and held and stroke>=.5:
			var i := PLUGS.find(step)
			e.point = dock*hoses[i].path[-1]
	return e

func direction() -> Vector2:
	if step==FIRST:return AXES[mini(5,int(stroke*6+.00001))]
	if step==SWEEP:return Vector2.LEFT if stroke>=.25 and stroke<.75 else Vector2.RIGHT
	match verb():
		"Cut","Crimp","Bleed","Lower":return Vector2.DOWN
		"Lock","Close","Thread":return Vector2.RIGHT
		"Vent","Pull","Stretch":return Vector2.UP
		"Plug":
			if tool():return Vector2.LEFT if stroke<.5 else Vector2.DOWN
	return super.direction()

func stop() -> float:
	if step==FIRST:return (int(stroke*6+.00001)+1)/6.0
	if step==SWEEP and stroke<.75:return .25 if stroke<.25 else .75
	if step in PLUGS and stroke<.5:return .5
	return super.stop()

# Aim along the side of the wrist so the flange stays beside the lever.
func approach_drive() -> bool:
	if step not in [FIRST,SWEEP]:return false
	var delta: Vector3 = mast.game.player.global_position-DRIVE_STAND
	return absf(delta.x)>.20 or absf(delta.z)>.22

func point(marker: Node) -> void:
	if approach_drive():
		guide.arrows.clear()
		marker.mark(DRIVE_STAND,AABB(),Transform3D.IDENTITY,"stance")
		return
	super.point(marker)

func controls() -> Array[Dictionary]:
	if approach_drive():return []
	if driving():return [cart.entry_for("bar")]
	return super.controls()

func path_blocked() -> bool:
	if step!=SCREW:return false
	for h in mast.trip.holds.values():
		if absf(h.Pin.position.y+.006)>.0001 or absf(h.Shoe.position.x)>.0001:return true
	return false

func refresh() -> void:
	last_pose = Vector3.INF
	super.refresh()
	if driving():cart.away = true
	if step==SCREW:rows[ops[step].members[0]].at = mast.trip.valve.global_position

func physics() -> void:
	if driving():
		if cart.parked():
			step = END
			refresh()
	else:super.physics()

# One drag to each stop and back to centre. The other two spools stay
# centred. Stroke is the sole saved coordinate, including partial reversals.
func drive() -> Vector3:
	var v := Vector3.ZERO
	if step==FIRST:
		var index := mini(5,int(stroke*6))
		var phase := stroke*6-index
		v[index/3] = lerpf([0.,1.,-1.][index%3],[1.,-1.,0.][index%3],phase)
	if step==SWEEP:v.z = 4*stroke if stroke<.25 else (2-4*stroke if stroke<.75 else 4*stroke-4)
	return v*PI*.25

func jack_pose() -> void:
	mast.trip.pose()
	var supply := progress(19)-progress(22)
	lock.visible = step>=18 and step<=22
	lock.transform = dock.translated_local(Vector3.RIGHT*.19*(1-progress(18)+smoothstep(.65,1,progress(22))))
	yoke.visible = step>=19 and step<=22
	yoke.transform = dock.translated_local(Vector3.BACK*.19*(1-smoothstep(0,.6,supply)))
	lever.visible = step in [FIRST,SWEEP]
	var pose := drive()
	lever.position = dock*Vector3(.66,-4,-.66)
	# Cant the grip towards the aisle. Up straightens it and right
	# swings it towards the flange, even when seen along the pivot.
	lever.rotation = Vector3(pose.y+pose.z,0,deg_to_rad(50)-pose.x)
	var opening := 1-progress(25)+smoothstep(.8,1,progress(26))
	for i in 2:
		form[i].visible = step in [25,26]
		form[i].transform = dock.translated_local(Vector3.RIGHT*(2*i-1)*.22*opening)
	knife.visible = step+1 in PLUGS
	if knife.visible:knife.position = current().at+Vector3.DOWN*.08*stroke
	if home[0]==null:articulate(Vector3.ZERO)
	if pose!=last_pose:
		last_pose = pose
		articulate(pose)
	for i in 4:
		var r: Dictionary = pair.rows[COILS[i]]
		var u := progress(PLUGS[i])
		if u==0:
			r.mesh.mesh = blanks[i]
			r.mesh.global_transform = trim[i]
			continue
		var path: PackedVector3Array = hoses[i].path.duplicate()
		if u<1:
			var count := clampi(2+int(u*(path.size()-2)),2,path.size())
			path = path.slice(0,count)
		if i>=2 and step==10:path[1] += Vector3.FORWARD*.009*sin(PI*stroke)
		r.mesh.mesh = Tube.body(path,3,.008)
		r.mesh.global_transform = dock
		if step>=15:rows[6+i].mesh.global_transform = dock*hoses[i].guide_pose(i)*home[i].affine_inverse()

func articulate(pose: Vector3) -> void:
	var roll := Basis(Vector3.UP,pose.z)
	var b := roll*Basis(Vector3.RIGHT,pose.x)*Basis(Vector3.FORWARD,pose.y)
	var ball := Transform3D(b,BALL-b*BALL)
	for uid in pair.supplied:
		var id := int(str(uid).substr(3,3))
		if id in [466,467,470,471,473,474]:pair.supplied[uid].global_transform = dock*Transform3D(roll,Vector3.ZERO)
		if id in [472,475,476]:pair.supplied[uid].global_transform = dock*ball
	if step>=18:rows[16].mesh.global_transform = dock*ball
	for side in 2:
		var radial := Vector3.BACK if side==0 else Vector3.RIGHT
		var a := roll*(Vector3.DOWN*4.35+radial*.44)
		var foot := ball*(BALL+radial*.36)
		var y := a.direction_to(foot)
		var pin := roll*(Vector3.LEFT if side==0 else Vector3.FORWARD)
		var x := pin.cross(y).normalized()
		var axis := y.cross(x)
		var body := Transform3D(Basis(x,y,-axis),a)
		for i in range(2):
			var lane := (1-side)*2+i
			hoses[lane].route(lane,pose.z,body)
			if home[lane]==null:home[lane] = hoses[lane].guide_pose(lane)
		# Preserve the installed clocking of the rear ram. Its through
		# pin runs in the opposite direction to the local port order.
		var frame := body
		if side==0:frame.basis *= Basis(Vector3.UP,PI)
		var rod := frame.translated_local(Vector3.UP*(a.distance_to(foot)-1.010))
		for k in 52:
			if k in [42,43,44,45]:continue
			var t := rod if k<5 or k>=46 else frame
			if k==21:
				var z := -pin if side==0 else pin
				t.basis = Basis(y.cross(z).normalized(),z.cross(y.cross(z)).normalized(),z)
			pair.rows[side*52+k].mesh.global_transform = dock*t
		pair.rows[105-side].mesh.global_transform = dock*Transform3D(roll,Vector3.ZERO)
	lead(b)

func lead(b: Basis) -> void:
	var straight := b.is_equal_approx(Basis.IDENTITY)
	pair.supplied["AR-478__AR001"].visible = straight
	for span in leads:span.visible = not straight
	if straight:return
	var guide_at := Vector3.UP*-5.33
	var knee := BALL+(Vector3.UP+b.y).normalized()*.130
	var spare := .678-guide_at.distance_to(knee)
	var bow := sqrt(maxf(0,spare*spare*.25-.0625))
	var path := [Vector3.UP*-4.25,Vector3.UP*-4.60,b.x*bow+Vector3.DOWN*4.85,Vector3.UP*-5.1,
		guide_at,knee,BALL,BALL-b.y*.174]
	for i in leads.size():
		var d: Vector3 = path[i+1]-path[i]
		var rot := Basis(Quaternion(Vector3.UP,d.normalized()))
		leads[i].transform = dock*Transform3D(rot.scaled_local(Vector3(1,d.length(),1)),path[i])
