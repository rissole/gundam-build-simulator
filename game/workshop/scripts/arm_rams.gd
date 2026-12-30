extends "res://scripts/arm_elbow.gd"
## Both sets use the ledger's inner ram coordinates. Roll the outer set
## half a turn around its own bore so both pairs of ports face inwards.
const Joint = preload("res://scripts/arm_joint.gd")
const INITIAL = {"step":0,"held":false,"stroke":0.0,"rams":true,"bend":0.0}
const HEAD = Vector3(.32,-1.86,.44)
const EYE = Vector3(.32,-3.02,.68)
const BENCH = Vector3(19.35,1.55,-2.10)
const SPAN = 27
const LAST = 62
var block: Node3D
var inserts := []
var straps := []
var frame := Node3D.new()
var links := Node3D.new()
var demand := 0.0
var bend := 0.0

static func rams_valid(state: Dictionary) -> bool:
	var s = state.job
	if s.size()!=INITIAL.size() or not s.has_all(INITIAL.keys()) or s.rams!=true:return false
	if not s.step is float or not is_finite(s.step) or s.step!=floor(s.step) or s.step<0 or s.step>LAST:return false
	if not s.held is bool or not s.stroke is float or not is_finite(s.stroke) or s.stroke<0 or s.stroke>=1:return false
	if (s.step==LAST and s.held) or (not s.held and s.stroke!=0):return false
	if not s.bend is float or not is_finite(s.bend) or s.bend<0 or s.bend>Joint.Trip.RUN:return false
	if s.step<LAST and s.bend!=0:return false
	var prior := state.duplicate()
	prior.job = {"joint":true,"step":45.0,"held":false,"stroke":0.0}
	return Joint.joint_valid(prior)

func book() -> String:return "arm_rams"
func driving() -> bool:return false
func capture() -> Dictionary:
	var data := super.capture()
	data.rams = true
	data.bend = bend
	return data

func restore(data: Dictionary) -> void:
	bend = data.bend
	super(data)

func load_arm(owner_mast: Node) -> void:
	mast = owner_mast
	cart = mast.cart
	guide = mast.guide
	top_level = true
	global_transform = Transform3D.IDENTITY
	add_child(frame)
	add_child(links)
	read_parts("upper-elbow.json")
	read_parts("forearm-frame.json")
	for r in rows:
		if r.at.y> -3:r.mesh.global_transform = cart.bone.global_transform
		else:r.mesh.reparent(frame,false)
	rows.clear()
	read_parts("elbow-joint.json")
	for r in rows:r.mesh.reparent(frame if r.page=="elbow.6" else links,false)
	rows.clear()
	read_parts("elbow-rams.json")
	for i in rows.size():rows[i].index = i


func setup(owner_mast: Node) -> void:
	load_arm(owner_mast)
	for base in [0,46]:
		for i in 6:run_of(base+i,["Lower","Thread","Wrap","Stretch","Wrap","Slide"][i])
		ops.append({"cue":("ramIn" if base==0 else "ramOut")+".4","members":[base],"verb":"Pull"})
		for i in 9:run_of(base+6+i,["Stick","Clamp","Tap","Slide","Slide","Press","Press","Thread","Push"][i])
		run_of(base+15,"Thread",8)
		run_of(base+23,"Slide",8)
		run_of(base+31,"Torque",8)
		var cross := []
		for i in [0,4,2,6,1,5,3,7]:
			rows[base+31+i].slot = cross.size()
			cross.append(base+31+i)
		ops.back().members = cross
		run_of(base+39,"Thread")
		for i in [40,41]:run_of(base+i,"Tap")
		for i in [42,44,43,45]:run_of(base+i,"Thread")
		ops.append({"cue":("ramIn" if base==0 else "ramOut")+".17","members":[base+5],"verb":"Hoist"})
	for i in range(92,100):run_of(i,"Tap" if i%4<2 else "Tighten")
	assert(ops.size()==LAST)
	var rest := Shape.new()
	for z in [.34,.82]:
		var insert := Shape.new()
		insert.box(Transform3D(Basis.IDENTITY,Vector3(0,-.082,z)),Vector3(.073,.094,.055),"steel")
		inserts.append(insert.commit(self,"RodSupport"))
		rest.box(Transform3D(Basis.IDENTITY,Vector3(0,-.17,z)),Vector3(.32,.10,.086),"slate")
		for side in [-1,1]:
			var rot := Basis(Vector3.BACK,side*PI/4)
			rest.box(Transform3D(rot,Vector3(side*.084,-.08005,z)),Vector3(.174,.026,.086),"ochre")
	block = rest.commit(self,"RamBlocks")
	block.position = BENCH
	for side in 2:
		var rig := Shape.new()
		for z in [.46,.72]:
			for x in [-.108,.108]:
				rig.rod(Vector3(x,-.105,z),Vector3(x,.12,z),.011,"rubber")
				rig.rod(Vector3(x,.12,z),Vector3(0,.46,.58),.011,"rubber")
			rig.rod(Vector3(-.108,-.105,z),Vector3(.108,-.105,z),.011,"rubber")
		straps.append(rig.commit(self,"RamSling"))

func offer() -> bool:return step==SPAN and not held
func swap() -> void:
	if not offer():return
	step = SPAN+24 # Factory delivery still needs both block ports and the sling.
	refresh()

func controls() -> Array[Dictionary]:
	if step==LAST:
		var wheel: Dictionary = mast.kit.entry_for("elbow")
		wheel.outline = true
		return [wheel]
	var result := super.controls()
	if offer():
		result.append(mast.control_entry(block,"swap:ram","Finished ram",.1,
			{"point":BENCH+Vector3(0,-.16,.34),"verb":"Swap","outline":true,"allowed":[mast.build.rack],"allow_body_hit":true}))
	return result

static func axes(x: Vector3, z: Vector3) -> Basis:
	var axis := z.normalized()
	return Basis(x,axis.cross(x),axis)

static func aligned(b: Basis, at: Vector3) -> Transform3D:
	var turn := b*axes(Vector3.RIGHT,EYE-HEAD).inverse()
	return Transform3D(turn,at-turn*HEAD)

func bench() -> Transform3D:return aligned(axes(Vector3.DOWN,Vector3.BACK),BENCH)

func hung(side: int, rod: bool) -> Transform3D:
	var x := Vector3.RIGHT if side==0 else Vector3.LEFT
	var top: Vector3 = cart.bone.global_transform*(HEAD if side==0 else HEAD-Vector3.RIGHT*.64)
	var eye: Vector3 = links.global_transform*(EYE if side==0 else EYE-Vector3.RIGHT*.64)
	var t := aligned(axes(cart.bone.global_basis*x,eye-top),top)
	return t.translated(eye-t*EYE) if rod else t

func glide() -> bool:return step in [6,33]
func lifting() -> bool:return step in [26,53]
func supported(r: Dictionary) -> bool:return r.index in [5,51]
func available(_r: Dictionary) -> bool:return false

func seated(r: Dictionary) -> Transform3D:
	var i: int = r.index
	if i>=92:return cart.bone.global_transform if i<96 else links.global_transform
	var side := int(i>=46)
	var k := i%46
	if k in [43,45]:return cart.bone.global_transform.translated_local(Vector3.LEFT*.29*side)
	if step>=26+side*SPAN:return hung(side,k<5 or k in [39,40,41])
	return bench()

func stock(r: Dictionary) -> Transform3D:
	var b := Basis(Vector3.RIGHT,-atan2(1.16,.24)) if r.uid.begins_with("AR-313") else bench().basis
	if not r.has("box"):
		var points: PackedVector3Array = Transform3D(b,Vector3.ZERO)*r.mesh.mesh.get_faces()
		r.box = AABB(points[0],Vector3.ZERO)
		for point in points:r.box = r.box.expand(point)
	var box: AABB = r.box
	var p := Vector3(19.29,.99+box.size.y*.5,-2.75)
	if ops[r.order].members.size()>1:p.x += (r.slot-3.5)*.055
	return Transform3D(b,p-box.get_center())

func label() -> String:return "Elbow ram" if lifting() else super.label()

func entry() -> Dictionary:
	var e := super.entry()
	e.allowed.append(mast.trip.guard)
	if glide() or lifting():
		e.point = (hung(int(step>=SPAN),false) if held and lifting() else bench())*current().at
		if glide():
			e.point = BENCH+Vector3.BACK*1.03
			e.verb = ("Pull" if stroke<.5 else "Push") if held else "Grip"
	return e

func refresh() -> void:
	demand = stroke
	# Resolve the pin frames before placing either set, including on a cold restore.
	mast.trip.pose()
	frame.global_transform = mast.trip.frame.global_transform
	links.global_transform = mast.trip.links.global_transform
	super.refresh()
	if offer():guide._colour(block)
	if held and (lifting() or glide()):
		var copies := []
		var first := 46 if step>=SPAN else 0
		for i in range(first,first+(43 if lifting() else 5)):
			var r: Dictionary = rows[i]
			var t := seated(r)
			if glide() and stroke<.5:t = t.translated(Vector3.BACK*.36)
			copies.append({"node":r.mesh,"pose":t})
		guide.goal.show_parts(copies,"ram load"+str(step))

func jack_pose() -> void:
	for pair in mast.ring.pads:
		pair[0].hide()
		pair[1].hide()
	cart.fixtures(5)
	mast.build._jog(Vector3(19.35,2.19,-2.75))
	for i in 2:
		var u := progress(5 if step<SPAN else 32)
		inserts[i].visible = step<54 and u<1
		inserts[i].position = BENCH+Vector3(0,-.103*smoothstep(.19+.38*(1-i),.31+.38*(1-i),u),.34+.48*i)
	for side in 2:
		straps[side].visible = (step==5+SPAN*side and held) or (step>=26+SPAN*side and step<60)
		if step>=26+SPAN*side:strap(side,hung(side,false))

func strap(side: int, t: Transform3D) -> void:
	straps[side].global_transform = t*bench().affine_inverse()*Transform3D(Basis.IDENTITY,BENCH)

func hoist(side: int, u: float) -> Transform3D:
	var start := bench()
	var target := hung(side,false)
	var pivot := HEAD.lerp(EYE,.5)
	var a := start*pivot
	var b := target*pivot
	var rear := b+Vector3.FORWARD*.36
	var from := Vector3(a.x,2.07,a.z)
	var to := Vector3(b.x,2.07,rear.z)
	var p := a.lerp(from,smoothstep(0,.2,u)).lerp(to,smoothstep(.2,.75,u))
	p = p.lerp(rear,smoothstep(.75,.84,u)).lerp(b,smoothstep(.84,1,u))
	var basis := start.basis.slerp(target.basis,smoothstep(.32,.73,u))
	return Transform3D(basis,p-basis*pivot)

func follow() -> void:
	if not glide() and not lifting():
		super.follow()
		return
	var side := int(step>=SPAN)
	var t := hoist(side,stroke) if lifting() else bench().translated(Vector3.BACK*.36*sin(PI*stroke))
	if lifting():strap(side,t)
	for k in (46 if lifting() else 5):
		if k not in [43,45]:rows[46*side+k].mesh.global_transform = t

func motion(r: Dictionary, u: float) -> Transform3D:
	var t := seated(r)
	var verb: String = ops[step].verb
	if verb=="Lower":return t.translated(Vector3.UP*.23*(1-u))
	if verb in ["Wrap","Stretch"]:
		var f := 1+.115*(1-smoothstep(.68,1,u))
		var scale := Basis.from_scale(Vector3(f,f,1))
		var p: Vector3 = t*r.at
		return Transform3D(scale,p-scale*p+Vector3.FORWARD*.12*(1-smoothstep(0,.68,u)))*t
	if verb=="Tap":u = .5*(floorf(u*2)+smoothstep(.52,1,fposmod(u*2,1)))
	var rot := Basis.IDENTITY
	if verb in ["Thread","Torque","Tighten"]:rot = Basis(r.offset.normalized(),TAU*2*(u-1))
	var pose := t*Transform3D(rot,r.at-rot*r.at+r.offset*(1-u))
	if supported(r):
		strap(int(step>=SPAN),pose)
		mast.build._jog(straps[int(step>=SPAN)].to_global(Vector3(0,.46,.58)))
	return pose

func direction() -> Vector2:
	if glide():return Vector2.RIGHT if stroke<.5 else Vector2.LEFT
	if lifting():return Vector2.UP
	match ops[step].verb:
		"Lower","Tap","Clamp":return Vector2.DOWN
		"Stretch":return Vector2.UP
		"Wrap":return Vector2.RIGHT
	return super.direction()

func stop() -> float:
	if (glide() or ops[step].verb=="Tap") and stroke<.5:return .5
	return 1.0

func _hold(down: bool, delta: float) -> void:
	super(down,delta)
	if not down:demand = stroke

func drag(action: String, mouse: Vector2, reset := false) -> void:
	if not (glide() or lifting()):super(action,mouse,reset);return
	if reset or not dragging:return
	demand = clampf(demand+mouse.dot(direction())/530.0,stroke,stop())

# The dry trial is optional. The shoes still take the load and the circuit
# stays shut. Derive both extensions from the two pin centres on every tick.
func crank(target: float) -> void:
	var before := bend
	var next := move_toward(bend,target,.073*get_physics_process_delta_time())
	for i in range(1,3):
		bend = lerpf(before,next,.5*i)
		mast.trip.pose()
		if mast.trip.blocked():
			bend = before
			mast.trip.pose()
			mast.trip.reason = "Path blocked"
			return
	mast.trip.reason = ""
	frame.global_transform = mast.trip.frame.global_transform
	links.global_transform = mast.trip.links.global_transform
	for r in rows:r.mesh.global_transform = seated(r)

func physics() -> void:
	if dragging and (glide() or lifting()):
		var rate := .29 if glide() else .19
		var last := stroke
		stroke = move_toward(stroke,demand,rate*get_physics_process_delta_time())
		if stroke==1:
			step+=1
			drop()
			return
		if glide() and last<.5 and stroke==.5:refresh()
	follow()
