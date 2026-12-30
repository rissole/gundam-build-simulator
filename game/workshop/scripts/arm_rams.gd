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
var rear_pads := []
var straps := []
var stays := []
var return_line: MeshInstance3D
var blocked := false
const Lift = preload("res://scripts/arm_lift.gd")
const SHEAVE = Vector3(23.12,3.118,-6.14)
var reeving := Lift.new()
const PICKUP = Vector3(0,.235,.58)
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
	# Both blocks sit on the shelf. The rod jacks telescope from their
	# top faces, between the two halves of each barrel seat.
	for z in [.34,.82]:
		var insert := Shape.new()
		insert.box(Transform3D(Basis.IDENTITY,Vector3.UP*.5),Vector3(.044,1,.055),"steel")
		inserts.append(insert.commit(self,"RodSupport"))
		inserts.back().position = BENCH+Vector3(0,-.15,z)
		var width := .50 if z==.82 else .32
		rest.box(Transform3D(Basis.IDENTITY,Vector3(0,-.185,z)),Vector3(width,.07,.086),"slate")
		for side in [-1,1]:
			var pad := Shape.new()
			# Keep the original 45 degree seat for the lower tie rods.
			var tangent := .084+.0949-.013*sqrt(2)
			pad.prism([Vector3(side*.03,0,-.043),Vector3(side*.13,0,-.043),
				Vector3(side*.13,.28-tangent,-.043),Vector3(side*.03,.18-tangent,-.043)],
				Vector3.BACK*.086,"ochre")
			var shoe := pad.commit(self,"BarrelPad")
			shoe.position = BENCH+Vector3(0,-.15,z)
			if z==.82:rear_pads.append(shoe)
	block = rest.commit(self,"RamBlocks")
	block.position = BENCH
	reeving.mount(self,SHEAVE)
	return_line = Lift.line(self,"ReevedFall")
	for side in 2:
		var rig := Shape.new()
		for z in [.46,.72]:
			for x in [-.1237,.1237]:
				rig.rod(Vector3(x,-.1237,z),Vector3(x,.1237,z),.011,"rubber")
				rig.rod(Vector3(x,.1237,z),PICKUP,.011,"rubber")
			rig.rod(Vector3(-.1237,-.1237,z),Vector3(.1237,-.1237,z),.011,"rubber")
		straps.append(rig.commit(self,"RamSling"))
		var stay := Shape.new()
		stay.rod(Vector3.ZERO,Vector3.DOWN,.009,"steel")
		stays.append(stay.commit(self,"MastStay"))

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
	if step>26+side*SPAN or (step==26+side*SPAN and held):return hung(side,k<5 or k in [39,40,41])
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

func point(marker: Node) -> void:
	# Behind the upper fork the first lower pin is hidden by the links.
	if step==58 and held and not dragging and mast.game.player.global_position.z< -4.38:
		marker.mark(Vector3(22.11,.04,-4.04),AABB(),Transform3D.IDENTITY,"stance")
		return
	if offer() and mast.game.target.get("action")=="swap:ram":
		marker.mark(BENCH+Vector3(0,-.16,.34))
		return
	super.point(marker)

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
	blocked = false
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
	return_line.hide()
	reeving.clear_wrap()
	mast.build.rope.rotation = Vector3.ZERO
	mast.build.rope.scale = Vector3.ONE
	mast.build._jog(Vector3(19.35,2.19,-2.75))
	var u := progress(5 if step<SPAN else 32)
	# Clear the leading lip before it reaches each jack. Open the rear
	# seat for both sling loops, then close it under the barrel.
	var opening := smoothstep(.48,.55,u)-smoothstep(.96,1,u)
	for i in 2:
		var end := .30 if i==1 else .78
		inserts[i].visible = step<54 and u<end
		inserts[i].scale.y = maxf(.0001,.117*(1-smoothstep(end-.10,end,u)))
		rear_pads[i].position.x = BENCH.x+(-.112 if i==0 else .112)*opening
	for side in 2:
		var n := 26+SPAN*side
		var secured := step>=LAST
		straps[side].visible = (step==5+SPAN*side and held) or (step>=n and not secured)
		stays[side].visible = step>n and not secured and side==0
		if step<n or secured:continue
		if step==n:
			strap(side,hoist(side,stroke))
			jib(straps[side].to_global(PICKUP))
		else:
			strap(side,hung(side,false))
			var end: Vector3 = straps[side].to_global(PICKUP)
			if side==1 or (step<53 and not (step==32 and held)):jib(end)
			var anchor := Vector3(23.1045+.371*side,4.1051,-5.411)
			var line := end-anchor
			var down := Basis(Quaternion(Vector3.DOWN,line.normalized()))
			stays[side].global_transform = Transform3D(down.scaled_local(Vector3(1,line.length(),1)),anchor)

func jib(tip: Vector3) -> void:
	var rig = mast.build
	if lifting() or (step>26 and not (step==32 and held)):
		var hook := hook_at(SHEAVE)+Vector3(0,.115,0)
		rig._jog(hook)
		reeving.reeve(rig.rope,return_line,hook,tip)
	else:
		var hook := hook_at(tip)
		rig._jog(hook)
		Lift.span(rig.rope,hook,tip)

func hook_at(end: Vector3) -> Vector3:
	var base := Vector3(19.6,2.55,-2.75)
	var r := Vector3(end.x,base.y,end.z)-base
	if r.length()<=2.48:return base+r
	var yoke := r.limit_length(2.48)
	if end.x<21.5:
		var x := lerpf(r.x,yoke.x,smoothstep(2.45,2.75,-r.z))
		yoke = Vector3(x,0,-sqrt(2.48*2.48-x*x))
	return base+yoke

func sling_frame(side: int, t: Transform3D, u: float) -> Transform3D:
	var cradle := t*bench().affine_inverse()*Transform3D(Basis.IDENTITY,BENCH)
	if side==0:return cradle
	# The outer barrel rolls over under the sling. Pay the two loops
	# around the bore so the apex keeps facing the beam during the turn.
	var angle := -deg_to_rad(60)*smoothstep(.27,.31,u)-deg_to_rad(152)*smoothstep(.31,.365,u)
	angle -= deg_to_rad(148)*smoothstep(.49,.715,u)
	return cradle.rotated_local(Vector3.BACK,angle)

func strap(side: int, t: Transform3D) -> void:
	straps[side].global_transform = sling_frame(side,t,progress(26+SPAN*side))

func hoist(side: int, u: float) -> Transform3D:
	var start := bench()
	var target := hung(side,false)
	var pivot := HEAD.lerp(EYE,.5)
	var a := start*pivot
	var b := target*pivot
	var lane := -5.53 if side==0 else -5.835
	var lift := Vector3(a.x,2.09,a.z)
	var clear := Vector3(21.26,1.62,a.z)
	var turn := Vector3(21.26,1.62,-5.51)
	var across := Vector3(b.x,2.24,-5.51)
	var p := a.lerp(lift,smoothstep(0,.13,u)).lerp(clear,smoothstep(.13,.27,u))
	p = p.lerp(turn,smoothstep(.27,.46,u))
	p = p.lerp(Vector3(22.0 if side==0 else 22.84,2.24,-5.51),smoothstep(.46,.59,u))
	p = p.lerp(across,smoothstep(.61,.75,u))
	p.z = lerpf(p.z,lane,smoothstep(22.6,22.84,p.x))
	p = p.lerp(Vector3(b.x,b.y,lane),smoothstep(.75,.82,u)).lerp(b,smoothstep(.82,1,u))
	var basis := start.basis.slerp(target.basis,smoothstep(.29,.414,u))
	return Transform3D(basis,p-basis*pivot)

func follow() -> void:
	if not glide() and not lifting():
		super.follow()
		return
	var side := int(step>=SPAN)
	var t := hoist(side,stroke) if lifting() else bench().translated(Vector3.BACK*.36*sin(PI*stroke))
	if lifting():
		strap(side,t)
		jib(straps[side].to_global(PICKUP))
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
		jib(straps[int(step>=SPAN)].to_global(PICKUP))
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

# The ram fits inside a 180 mm envelope about its bore. The strap apex
# stands beyond it. Check both, including the fall, before accepting a move.
func obstructed(u: float) -> bool:
	var side := int(step>=SPAN)
	var pose := hoist(side,u)
	var eye: Vector3 = mast.game.player.global_position+Vector3.UP*1.50
	var feet := eye-Vector3.UP*1.25
	var line := Geometry3D.get_closest_points_between_segments(feet,eye,pose*HEAD,pose*EYE)
	if line[0].distance_to(line[1])<.47:return true
	var lift := sling_frame(side,pose,u)
	var tip := lift*PICKUP
	var bend_at := SHEAVE
	var hook := hook_at(bend_at)
	line = Geometry3D.get_closest_points_between_segments(feet,eye,tip,bend_at)
	if line[0].distance_to(line[1])<.30+Lift.RADIUS:return true
	line = Geometry3D.get_closest_points_between_segments(feet,eye,bend_at,hook)
	if line[0].distance_to(line[1])<.30:return true
	for z in [.46,.72]:
		for x in [-.1237,.1237]:
			line = Geometry3D.get_closest_points_between_segments(feet,eye,tip,lift*Vector3(x,.1237,z))
			if line[0].distance_to(line[1])<.30:return true
	return false

func physics() -> void:
	if lifting() and held and blocked:blocked = obstructed(minf(1,stroke+.001))
	if dragging and (glide() or lifting()):
		var rate := .29 if glide() else .19
		var last := stroke
		var goal := move_toward(stroke,demand,rate*get_physics_process_delta_time())
		while stroke!=goal:
			var next := move_toward(stroke,goal,.001)
			if lifting() and obstructed(next):
				blocked = true
				demand = stroke
				return
			stroke = next
		if stroke==1:
			step+=1
			drop()
			return
		if glide() and last<.5 and stroke==.5:refresh()
	follow()
