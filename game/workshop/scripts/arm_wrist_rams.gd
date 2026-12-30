extends "res://scripts/arm_wrist_cart.gd"
## Local Y runs along each bore. The rear lift uses a side yoke so the
## vertical fall stays beside the neck during the last 400 mm of travel.
const SPAN = 30
const END = 69
const BENCH = Vector3(24.55,1.22,-3.126447)
const SLACK = 1.25255738-1.010
var guard := StaticBody3D.new()
var block: MeshInstance3D
var rigs := []
var hoists := []
var falls := []
var supports := []
var posts := []
var shoes := []
var stops := []

func book() -> String:return "arm_wrist_rams"

func setup(owner_mast: Node) -> void:
	super.setup(owner_mast)
	parts("wrist-rams.json")
	for side in 2:
		var i := side*52
		var prefix := "wramRear." if side==0 else "wramOuter."
		run_of(i,"Lay")
		run_of(i+1,"Thread")
		run_of(i+2,"Wrap")
		run_of(i+3,"Stretch")
		run_of(i+4,"Wrap")
		run_of(i+5,"Slide")
		action(prefix+"5",i,"Pull")
		run_of(i+6,"Fit")
		run_of(i+7,"Index")
		screws(i+8,12)
		run_of(i+20,"Press")
		run_of(i+21,"Fit")
		run_of(i+22,"Press")
		action(prefix+"8",i+21,"Tip")
		run_of(i+23,"Slide")
		run_of(i+24,"Slide")
		screws(i+25,12)
		run_of(i+37,"Tap")
		run_of(i+38,"Press")
		run_of(i+39,"Press")
		for j in [40,41]:run_of(i+j,"Thread")
		for j in [42,43]:run_of(i+j,"Hang")
		for j in [44,45]:run_of(i+j,"Rack")
		action(prefix+"16",i+5,"Hoist")
		run_of(i+46,"Close")
		run_of(i+47,"Close")
		run_of(i+48,"Torque",4)
		arrange([2,3,0,1])
		build_rig(side)
	for i in [21,73]:action("wrist.27",i,"Check")
	run_of(105,"Thread")
	run_of(104,"Thread")
	for j in [44,45]:action("wramRear.19",j,"Thread")
	action("swivel",44,"Turn")
	for j in [96,97]:action("wramOuter.19",j,"Thread")
	assert(ops.size()==END)
	build_bench()

func guard_box(at: Vector3, size: Vector3) -> void:
	var hull := CollisionShape3D.new()
	hull.shape = BoxShape3D.new()
	hull.shape.size = size
	guard.add_child(hull)
	hull.position = at

func build_bench() -> void:
	add_child(guard)
	guard_box(Vector3(BENCH.x,.79,BENCH.z+.72),Vector3(.33,1.58,1.64))
	guard_box(Vector3(25.56,.76,-2.72),Vector3(.70,1.52,1.05))
	var frame := Shape.new()
	frame.box(Transform3D(Basis.IDENTITY,Vector3(0,-.40,.51)),Vector3(.32,.08,1.16),"slate")
	for z in [.12,.84]:
		frame.rod(Vector3(0,-1.22,z),Vector3(0,-.44,z),.052,"steel")
	block = frame.commit(self,"VBlocks")
	block.position = BENCH
	for z in [.29,.46]:
		var pad := Shape.new()
		for s in [-1,1]:
			pad.rod(Vector3(s*.131,.07,0),Vector3(0,-.061,0),.011,"ochre")
		pad.rod(Vector3(0,-.06,0),Vector3(0,-.116,0),.018,"steel")
		var post := Shape.new()
		post.rod(Vector3.ZERO,Vector3.UP,.015,"steel")
		posts.append(post.commit(self,"PadPost"))
		posts.back().position = BENCH+Vector3(0,-.36,z)
		shoes.append(pad.commit(self,"VPad"))
		stops.append(z)
	var comb := Shape.new()
	for x in [25.34,25.78]:
		comb.rod(Vector3(x,0,-2.88),Vector3(x,1.21,-2.88),.022,"slate")
		comb.rod(Vector3(x,1.18,-2.88),Vector3(x,1.18,-2.29),.016,"steel")
		comb.rod(Vector3(x,1.21,-2.88),Vector3(x,1.21,-3.15),.012,"ochre")
	comb.commit(self,"CoilComb")

func build_rig(side: int) -> void:
	var sling := Shape.new()
	var first := .188 if side==0 else .337
	for z in [first,.55]:
		for s in [-1,1]:
			sling.rod(Vector3(.131*s,-.129,z),Vector3(.131*s,.17,z),.009,"rubber")
		sling.rod(Vector3(-.131,-.129,z),Vector3(.131,-.129,z),.009,"rubber")
		sling.rod(Vector3(-.131,.17,z),Vector3(.131,.17,z),.012,"steel")
	sling.rod(Vector3(0,.17,first),Vector3(0,.17,.55),.012,"steel")
	if side==0:
		sling.rod(Vector3(0,.17,.369),Vector3(.57,.17,.369),.019,"steel")
		sling.rod(Vector3(.57,.17,.369),Vector3(.57,.17,-.26),.019,"steel")
	sling.rod(tip(side)-Vector3.UP*.07,tip(side),.02,"ochre")
	rigs.append(sling.commit(self,"WristSling"))
	var saddle := Shape.new()
	saddle.rod(Vector3(0,.17,.55),Vector3(0,.17,.82),.012,"steel")
	saddle.rod(Vector3(-.043,.17,.82),Vector3(.043,.17,.82),.009,"steel")
	for x in [-.043,.043]:
		saddle.rod(Vector3(x,-.041,.82),Vector3(x,.17,.82),.009,"rubber")
	saddle.rod(Vector3(-.043,-.041,.82),Vector3(.043,-.041,.82),.009,"rubber")
	supports.append(saddle.commit(self,"RodSupport"))
	var rope := Shape.new()
	rope.rod(Vector3.ZERO,Vector3.DOWN,.008,"steel")
	falls.append(rope.commit(self,"WristFall"))
	var carriage := Shape.new()
	carriage.box(Transform3D.IDENTITY,Vector3(.14,.14,.14),"yellow")
	hoists.append(carriage.commit(self,"WristHoist"))
	var track := Shape.new()
	var z := BENCH.z+tip(side).z
	var start := 23.72 if side==0 else 22.64
	var end := BENCH.x+tip(side).x
	var y := 3.26 if side==0 else 2.96
	track.box(Transform3D(Basis.IDENTITY,Vector3((start+end)*.5,y,z)),Vector3(end-start+.22,.10,.10),"slate")
	track.box(Transform3D(Basis.IDENTITY,Vector3(end,y,z+.5)),Vector3(.1,.10,1.1),"slate")
	track.commit(self,"OverheadTrack")

func tip(side: int) -> Vector3:return Vector3(.57,.24,-.26) if side==0 else Vector3(0,.24,.369)
func offer() -> bool:return step==SPAN and not held
func swap() -> void:
	if offer():
		step += 26
		refresh()

func controls() -> Array[Dictionary]:
	var result := super.controls()
	if offer():
		result.append(mast.control_entry(block,"swap:ram","Finished ram",.1,
			{"point":BENCH+Vector3(0,-.40,.46),"verb":"Swap","outline":true,"allowed":[mast.build.rack,guard],"allow_body_hit":true}))
	return result

func point(marker: Node) -> void:
	if verb()=="Hoist" and held and not dragging and path_blocked():
		marker.mark(Vector3(23.72,1,-1.32))
		return
	if offer() and mast.game.target.get("action")=="swap:ram":
		marker.mark(controls()[1].point)
	else:super(marker)

func refresh() -> void:
	super.refresh()
	if offer():guide._colour(block)
	if held and verb()=="Hoist":
		var copies := []
		var first := 52 if step>=SPAN else 0
		for i in range(first,first+42):
			copies.append({"node":rows[i].mesh,"pose":landing(rows[i])})
		guide.goal.show_parts(copies,"sling"+str(step))

func supported(r: Dictionary) -> bool:return r.index in [5,57]

func bench(side: int) -> Transform3D:
	var z := Vector3.RIGHT if side==0 else Vector3.DOWN
	return Transform3D(Basis(Vector3.BACK.cross(z),Vector3.BACK,z),BENCH)

func hung(side: int) -> Transform3D:
	var top := dock*(Vector3(0,-4.35,.44) if side==0 else Vector3(.44,-4.35,0))
	var foot := dock*(Vector3(0,-5.60,.36) if side==0 else Vector3(.36,-5.60,0))
	var y := top.direction_to(foot)
	var z := bench(side).basis.z
	return Transform3D(Basis(y.cross(z),y,z),top)

func route(side: int, u: float) -> Transform3D:
	var a := bench(side)
	var b := hung(side)
	var p := a.origin
	if side==0:
		p.y += .30*smoothstep(0,.12,u)
		p.x = lerpf(p.x,23.75,smoothstep(.12,.30,u))
		p.y = lerpf(p.y,b.origin.y-.20,smoothstep(.30,.55,u))
		p.x = lerpf(p.x,b.origin.x,smoothstep(.55,.78,u))
		p.y = lerpf(p.y,b.origin.y,smoothstep(.78,1,u))
	else:
		p.y = lerpf(p.y,b.origin.y+.8,smoothstep(0,.25,u))
		p.x = lerpf(p.x,b.origin.x-.083,smoothstep(.25,.57,u))
		p.y = lerpf(p.y,b.origin.y,smoothstep(.57,.86,u))
		p.x = lerpf(p.x,b.origin.x,smoothstep(.86,1,u))
	return Transform3D(a.basis.slerp(b.basis,smoothstep(.12,.30,u)),p)

func rig_frame(side: int, u: float) -> Transform3D:
	var t := route(side,u)
	return Transform3D(t.basis*bench(side).basis.inverse(),t.origin)

func ram_pose(side: int, k: int, u: float) -> Transform3D:
	var t := route(side,u)
	if k<5 or k>=46:t = t.translated_local(Vector3.UP*SLACK*smoothstep(.14,.48,u))
	return t

func stock(r: Dictionary) -> Transform3D:
	if supported(r):return bench(int(r.index>=52)).translated(Vector3.BACK*.90)
	return super.stock(r)

func tray_pose(r: Dictionary) -> Transform3D:
	var p := Vector3(-.028 if r.index%2==0 else .028,-3.87 if r.index<52 else -4.13,-.54)
	var rot := Basis(Vector3.RIGHT,PI*.5)
	if r.index<52:rot = Basis(Vector3.BACK,PI*.5*progress(66))*rot
	return dock*Transform3D(rot,p-rot*Vector3(.22,.10,r.at.z))

func seated(r: Dictionary) -> Transform3D:
	if r.index>=104:return dock
	var side := int(r.index>=52)
	var k: int = r.index%52
	if k in [42,43,44,45]:
		if k>=44 and step>64+side*3+k-44:return tray_pose(r)
		var p := Vector3(25.34+side*.44,1.18,-2.7+(k%2)*.23)
		if k>=44:p = Vector3(p.x,1.235,-3.08+(k%2)*.10)
		var b := bench(0).basis
		return Transform3D(b,p-b*r.at)
	return ram_pose(side,k,progress(side*SPAN+26))

func landing(r: Dictionary) -> Transform3D:
	if verb()=="Hoist":return ram_pose(int(r.index>=52),r.index%52,1)
	if step>=64 and r.index%52 in [44,45]:return tray_pose(r)
	if verb()=="Pull":return bench(int(r.index>=52)).translated(Vector3.BACK*.510)
	return seated(r)

func label() -> String:
	if verb()=="Hoist":return "Wrist ram"
	return super.label()

func entry() -> Dictionary:
	var e := super.entry()
	e.allowed.append(guard)
	if verb()=="Hoist" and not held:e.verb = "Hook"
	if verb()=="Pull":
		e.point = BENCH+Vector3.BACK*(.94+extension())
		if held:e.verb = "Pull" if stroke<.5 else "Push"
	return e

func extension() -> float:return .51*(1-absf(2*stroke-1))

func jack_pose() -> void:
	super.jack_pose()
	var side := int(step>=SPAN)
	var barrel := progress(side*SPAN+5)
	# Drop below the lower strap before it reaches either V. Raise the
	# blocks under the barrel only after both straps have passed.
	# The mouth reaches the rod at 7.67%. Keep the first V bearing
	# until the nose is well inside, and the second until the barrel
	# approaches its own station. The last strap passes at 88.7%.
	for i in shoes.size():
		var start := .43 if i==1 else .59
		var depth := .228*smoothstep(start,start+.12,barrel)-.10374*smoothstep(.95,1,barrel)
		shoes[i].position = BENCH+Vector3(0,-depth,stops[i])
		posts[i].scale.y = .244-depth
	for j in 2:
		var k := step-j*SPAN
		var active := (k==5 or (k>=26 and step<64))
		for node in [rigs[j],falls[j],hoists[j]]:node.visible = active
		supports[j].visible = active and k>=26
		if not active:continue
		var t := rig_frame(j,progress(j*SPAN+26))
		if k==5:t = t.translated(Vector3.BACK*.90*(1-stroke))
		rigs[j].transform = t
		supports[j].transform = t
		var apex := t*tip(j)
		var top := Vector3(apex.x,3.139 if j==0 else 2.839,apex.z)
		hoists[j].position = top
		falls[j].position = top-Vector3.UP*.07
		falls[j].scale.y = top.y-.07-apex.y
	if verb()=="Pull":
		var first := side*52
		for i in range(first,first+5):rows[i].mesh.global_transform = bench(side).translated(Vector3.BACK*extension())
	if verb()=="Check":
		# The eye pivots about its centre. Bring each bore onto its
		# own pin axis, with both slings still engaged.
		var eye := int(current().index>=52)
		current().mesh.global_transform = hung(eye).rotated_local(Vector3.RIGHT,deg_to_rad(10)*(1-stroke))
	if verb()=="Tip":
		var angle := deg_to_rad(10)*sin(TAU*stroke)
		current().mesh.global_transform = bench(side)*Transform3D(Basis(Vector3.RIGHT,angle),Vector3.ZERO)
	if verb()=="Turn":
		for i in [44,45]:rows[i].mesh.global_transform = tray_pose(rows[i])

func follow() -> void:
	if not held:return
	if verb()=="Hoist":
		var first := 52 if step>=SPAN else 0
		for i in range(first,first+42):rows[i].mesh.global_transform = seated(rows[i])
	elif step>=64 and verb()=="Thread":
		var r := current()
		var rot := Basis(Vector3.UP,TAU*2*stroke)
		r.mesh.global_transform = tray_pose(r)*Transform3D(rot,r.at-rot*r.at+Vector3.DOWN*.12*(1-stroke))
	else:super.follow()

func motion(r: Dictionary, u: float) -> Transform3D:
	if supported(r):return bench(int(r.index>=52)).translated(Vector3.BACK*.9*(1-u))
	return super.motion(r,u)

func direction() -> Vector2:
	match verb():
		"Pull":return Vector2.RIGHT if stroke<.5 else Vector2.LEFT
		"Tip":return Vector2.LEFT if stroke>=.25 and stroke<.75 else Vector2.RIGHT
		"Wrap","Turn","Check":return Vector2.RIGHT
		"Hang","Close":return Vector2.DOWN
		"Stretch","Rack":return Vector2.UP
		"Hoist":
			if step==26:return Vector2.UP if stroke<.30 or stroke>=.78 else Vector2.DOWN
			return Vector2.UP if stroke<.57 else (Vector2.DOWN if stroke<.86 else Vector2.RIGHT)
	return super.direction()

func stop() -> float:
	if verb()=="Pull" and stroke<.5:return .5
	if verb()=="Tip" and stroke<.75:return .25 if stroke<.25 else .75
	if verb()=="Hoist":
		for u in ([.30,.78] if step==26 else [.57,.86]):
			if stroke<u:return u
	return super.stop()

func path_blocked() -> bool:
	if not held or not supported(current()):return false
	var feet: Vector3 = mast.game.player.global_position
	var side := int(step>=SPAN)
	var load_box := AABB(Vector3(-.15,-.15,-.05),Vector3(.30,.30,1.27))
	for i in 51:
		var u := lerpf(stroke,stop(),i/50.0)
		var t := rig_frame(side,u) if tool() else Transform3D(Basis.IDENTITY,BENCH+Vector3.BACK*.90*(1-u))
		var box: AABB = t*rigs[side].get_aabb()
		box = box.merge(t*load_box if tool() else t*AABB(Vector3(-.12,-.12,.111),Vector3(.24,.24,.524)))
		if box.position.y<feet.y+1.8 and box.grow(.30).has_point(Vector3(feet.x,box.get_center().y,feet.z)):return true
	return false
