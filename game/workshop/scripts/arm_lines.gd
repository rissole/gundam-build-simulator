extends "res://scripts/arm_elbow.gd"
const Rams = preload("res://scripts/arm_rams.gd")
const Body = preload("res://scripts/arm_line_body.gd")
const Cart = preload("res://scripts/arm_mast_cart.gd")
const START = {"lines":true,"step":0,"held":false,"stroke":0.0}
const UP = 52
const DOWN = 53
const DOCK = 57
const END = 59
const SHELL_END = 18
var arm := Rams.new()
var hoses := Body.new()
var fittings := []
var shells := false
const Lift = preload("res://scripts/arm_lift.gd")
# Mesh row, travelling beam and the first operation carried by the seat.
# The jaws wait for both ties, the rails for their four screws, the shield
# and cheeks for their screws. Both clamp stops positively hook the rails.
const LOADS = [[0,0,3],[1,1,3],[4,0,6],[5,1,6],[10,0,8],[15,0,11],[16,1,12],[25,0,13],[26,1,14]]
var lifts := []
var carrying := {}
var angle := -1.0
var reason := ""
var refused_stroke := 0.0
var grip: MeshInstance3D
var nozzle := Node3D.new()
var opening := 0.0
var supply: MeshInstance3D
var jaws := []
var sleeve := []
var preview := MeshInstance3D.new()
var blade: MeshInstance3D
const CUT = .08
const BENDS = [[124,170,236,368,480],[134,179,255,391,480],[133,178,243,380,480]]

func book() -> String:return "arm_shells" if shells else "arm_lines"
func driving() -> bool:return not shells and step==DOCK
func capture() -> Dictionary:
	var data := super.capture()
	data.lines = true
	data.shells = shells
	return data

static func lines_valid(state: Dictionary) -> bool:
	var s: Dictionary = state.job
	if s.size()!=5 or not s.has_all(START.keys()) or s.lines!=true or not s.get("shells") is bool:return false
	var last := SHELL_END if s.shells else END
	if not s.step is float or not is_finite(s.step) or floor(s.step)!=s.step or s.step<0 or s.step>last:return false
	if not s.held is bool or not s.stroke is float or not is_finite(s.stroke) or s.stroke<0 or s.stroke>=1:return false
	if s.step==last and (s.held or s.stroke!=0):return false
	if not s.shells and (s.step>=47 or int(s.step) in [39,40,43,44]):
		if s.held or (s.step==DOCK and s.stroke!=0):return false
	elif not s.held and s.stroke!=0:return false
	if s.shells or s.step>DOCK:
		if state.travel!=Cart.END:return false
	elif s.step<DOCK and state.travel!=0:return false
	var prior := state.duplicate()
	prior.travel = 0.0
	prior.job = {"rams":true,"step":62.0,"held":false,"stroke":0.0,"bend":0.0}
	return Rams.rams_valid(prior)

func setup(owner_mast: Node) -> void:
	mast = owner_mast
	cart = mast.cart
	guide = mast.guide
	top_level = true
	global_transform = Transform3D.IDENTITY
	add_child(nozzle)
	add_child(preview)
	preview.hide()
	var cutter := Shape.new()
	cutter.box(Transform3D.IDENTITY,Vector3(.012,.058,.061),"steel")
	cutter.rod(Vector3.UP*.029,Vector3.UP*.125,.014,"ochre")
	blade = cutter.commit(self,"LineCutter")
	blade.hide()
	add_child(arm)
	arm.load_arm(mast)
	arm.step = Rams.LAST
	read_parts("elbow-lines.json")
	for i in rows.size():
		var r: Dictionary = rows[i]
		r.index = i
		if i>=42:r.mesh.mesh = hoses.full[i-42]
		if i in [2,3]:r.offset = Vector3.LEFT*signf(r.at.x)*.44
		elif r.offset.length()>.3:r.offset = Vector3.BACK*.08
	fittings = rows
	var yoke := Shape.new()
	for x in [-.05,.05]:
		yoke.rod(Vector3(x,-2,.485),Vector3(x,-2,.935),.021,"steel",18)
		yoke.rod(Vector3(x,-2,.90),Vector3(x,-2,.935),.031,"ochre",12)
	yoke.box(Transform3D(Basis.IDENTITY,Vector3(0,-2,.957)),Vector3(.164,.065,.044),"slate")
	supply = yoke.commit(self,"MastHead")
	for side in [-1,1]:
		var jaw := Shape.new()
		jaw.box(Transform3D.IDENTITY,Vector3(.013,.042,.014),"steel")
		jaws.append(jaw.commit(self,"Swage"))
	for i in [4,5]:sleeve.append(rows[i].mesh.mesh)
	if shells:
		rows = []
		read_parts("forearm-shells.json")
		for i in rows.size():rows[i].index = i
		for spec in [[0,"Clamp"],[1,"Clamp"],[2,"Thread",2],[4,"Guide"],[5,"Guide"],[6,"Torque",4],
			[10,"Lift"],[11,"Tighten",4],[15,"Slide"],[16,"Slide"],[17,"Torque",4],[21,"Torque",4],
			[25,"Slide"],[26,"Slide"],[27,"Hook"],[28,"Hook"],[29,"Tighten",4],[33,"Tighten",4]]:
			run_of.callv(spec)
		assert(ops.size()==SHELL_END)
		if mast.job==self:
			for side in 2:
				var rig := Lift.new()
				rig.travelling(self,side)
				lifts.append(rig)
		return
	for i in 10:run_of(i,["Clamp","Slide","Wind","Press","Snap"][i/2])
	for i in [10,13,16,19]:
		run_of(i,"Slide")
		run_of(i+2,"Compress")
		run_of(i+1,"Push")
	for i in range(22,28):run_of(i,"Tighten" if i>=26 else "Slide")
	for i in [28,30,32,34]:run_of(i,"Thread" if i>=32 else "Seat",2)
	run_of(36,"Push")
	run_of(37,"Slide")
	for i in [38,40]:run_of(i,"Push",2)
	for i in [42,43,44]:run_of(i,"Draw")
	for i in [38,40]:action("lines.27","Crimp",rows[i].mesh,"Pressure cuffs",i)
	for i in [45,46]:run_of(i,"Plug")
	for i in [45,46]:action("checkLatches","Pull",rows[i].mesh,rows[i].name,i)
	for i in [47,48]:run_of(i,"Plug")
	action("charge","Test",rows[32].mesh,"Isolators",32)
	action("charge","Connect",supply,"Mast head")
	action("charge","Charge",mast.kit.parts.up.grip,"Mast oil")
	var collar := Shape.new()
	for i in 16:
		var a := TAU*i/16
		var b := TAU*(i+1)/16
		collar.rod(Vector3(0,.034*cos(a),.034*sin(a)),Vector3(0,.034*cos(b),.034*sin(b)),.005,"ochre")
	grip = collar.commit(self,"WorkingGrip")
	grip.hide()
	var h: Dictionary = mast.trip.holds.R
	action("clearShoes","Pull",h.Pull,"Shoes")
	action("clearShoes","Retract",h.Hand,"Carriers")
	assert(ops.size()==UP)
	action("lines.28","Raise",mast.kit.parts.up.grip,"Mast oil")
	action("lines.28","Lower",mast.kit.parts.down.grip,"Mast oil")
	action("recapture","Advance",h.Hand,"Carriers")
	action("recapture","Push",h.Hand,"Shoes")
	action("recapture","Pin",h.Pin,"Shoe pins")
	action("redock","Push",cart.bar,"Arm cart")
	action("redock","Raise",mast.guide.pieces[3].find_child("Heel_Pad",true,false),"Heel")
	assert(ops.size()==END)

func action(cue: String, verb: String, node: Node3D, title: String, i := -1) -> void:
	ops.append({"cue":cue,"verb":verb,"node":node,"title":title,"part":i})

func direct() -> bool:return step<ops.size() and ops[step].has("node")
func supported(r: Dictionary) -> bool:return shells and r.index in [0,1,4,5,10,15,16,25,26]
func available(_r: Dictionary) -> bool:return false
func current() -> Dictionary:
	if direct():return rows[maxi(0,ops[step].part)]
	return super.current()

func advance_of(n: int) -> float:return 1.0 if shells else progress(n)
func degrees() -> float:return 100*advance_of(UP)-10*advance_of(DOWN)

func seated(r: Dictionary) -> Transform3D:
	if shells:return arm.frame.global_transform if r.index>=25 else cart.bone.global_transform
	return line_pose(r)

func line_pose(r: Dictionary) -> Transform3D:
	var i: int = r.index
	if i==37:return arm.links.global_transform
	if i in [28,29,32,33,36,38,39] or i>=45:return cart.bone.global_transform
	var t := arm.frame.global_transform
	if i in [12,15,18,21]:
		var lane := 2 if i<16 else 0
		var pin := hoses.travel(1,angle)
		var shoe := hoses.travel(lane,angle)
		var box: AABB = r.mesh.get_aabb()
		var factor := 1+(shoe-pin)/box.size.x
		var inner := box.position.x if r.at.x>0 else box.end.x
		return t*Transform3D(Basis.from_scale(Vector3(factor,1,1)),Vector3.RIGHT*(inner*(1-factor)+signf(inner)*pin))
	if i in [2,3] or (i>=10 and i<=27):
		var lane := 2 if i in [11,12,14,15] else (0 if i in [17,18,20,21] else 1)
		t = t.translated_local(Vector3.RIGHT*signf(r.at.x)*hoses.travel(lane,angle))
	return t

func pose() -> void:
	var a := degrees()
	if angle==a:return
	angle = a
	mast.trip.pose()
	arm.frame.global_transform = mast.trip.frame.global_transform
	arm.links.global_transform = mast.trip.links.global_transform
	for r in arm.rows:r.mesh.global_transform = arm.seated(r)
	for r in fittings:
		if not shells and r.order>=step:continue
		r.mesh.global_transform = line_pose(r)
		if r.index in [4,5]:
			r.mesh.mesh = sleeve[r.index-4] if a==0 else hoses.spring(r.index-4,a)
		if r.index>=42:
			var i: int = r.index-42
			r.mesh.mesh = hoses.full[i] if angle==0 else hoses.body(hoses.path(i,angle),i)

# One mechanical sequence is also the save representation. A completed
# charge persists through the bend and the transfer back to both pins.
func pressure() -> float:return advance_of(49) if advance_of(48)==1 else 0.0

func bearing() -> bool:
	if pressure()!=1:return false
	for side in 2:
		var rod: Transform3D = arm.rows[side*46+41].mesh.global_transform
		var barrel: Transform3D = arm.rows[side*46+8].mesh.global_transform
		var offset := Vector3.LEFT*.64*side
		if (rod*Rams.EYE).distance_to(arm.links.global_transform*(Rams.EYE+offset))>.0001:return false
		if (barrel*Rams.HEAD).distance_to(cart.bone.global_transform*(Rams.HEAD+offset))>.0001:return false
	return true

func oil_pose() -> void:
	supply.visible = shells or step>=48
	supply.global_transform = cart.bone.global_transform.translated_local(Vector3.BACK*.14*(1-advance_of(48)))
	for jaw in jaws:jaw.visible = not shells and step in [39,40]
	if jaws[0].visible:
		var k := mini(1,int(2*stroke))
		var r: Dictionary = rows[38+2*(step-39)+k]
		var gap := .022+.035*(1-sin(PI*(stroke*2-k)))
		for i in 2:
			jaws[i].global_transform = seated(r).translated_local(r.at+Vector3.RIGHT*gap*(1 if i else -1))
	for i in 4:
		var r: Dictionary = fittings[38+i]
		if not shells and r.order>=step:continue
		var locked := clampf(2*advance_of(39+int(i/2))-i%2,0,1)
		var scale := 1+.085*(1-locked)
		var b := Basis.from_scale(Vector3(scale,scale,1))
		r.mesh.global_transform = line_pose(r)*Transform3D(b,r.at-b*r.at)
	if not shells and step in [43,44]:
		var i := step-40
		var points := hoses.path(i,0)
		points[1] += Vector3.BACK*.02*sin(stroke*PI)
		points[6] += Vector3.LEFT*.01*sin(stroke*PI)
		rows[i+42].mesh.mesh = hoses.body(points,i)

func stock(r: Dictionary) -> Transform3D:
	var p := Vector3(19.35,1.33,-1.51)
	var b := Basis.IDENTITY
	if shells and r.index==10:b = Basis(Vector3.UP,PI/2)
	if shells and r.index in [25,26]:b = Basis(Vector3.RIGHT,PI/2)
	var box: AABB = Transform3D(b,Vector3.ZERO)*r.mesh.get_aabb()
	p.y += box.size.y*.5
	var count: int = ops[r.order].members.size()
	if count>1:
		var across := (float(r.slot)-(count-1)*.5)*.055
		if box.size.x>box.size.z:p.z += across
		else:p.x += across
	return Transform3D(b,p-box.get_center())

func jack_pose() -> void:
	for pair in mast.ring.pads:
		pair[0].hide()
		pair[1].hide()
	cart.fixtures(5)
	mast.trip._cart_pose(0)
	oil_pose()
	mast.build.rope.rotation.z = 0
	cart.away = false
	mast.build._jog(Vector3(19.35,2.19,-2.75))
	if not lifts.is_empty():stage_lifts()

func stage_lifts() -> void:
	mast.build._jog(Vector3(19.60,2.19,-3.30))
	for rig in lifts:rig.park()
	carrying.clear()
	for load in LOADS:
		var r: Dictionary = rows[load[0]]
		if step<r.order or step>=load[2] or (step==r.order and not held):continue
		var rig: RefCounted = lifts[load[1]]
		var outward: Vector3 = r.offset.normalized()
		var up := Vector3.FORWARD if r.index>=25 else Vector3.UP
		rig.grips(r.mesh.mesh,outward,up.cross(outward),up,.25 if r.index<2 else .13)
		carrying[r.index] = rig
		rig.carry(seated(r) if step>r.order else lift_pose(r,stroke))

func refresh() -> void:
	if grip:grip.hide()
	blade.hide()
	opening = stroke
	reason = ""
	angle = -1
	pose()
	if not shells:
		for i in 7:
			var r: Dictionary = rows[42+i]
			if r.order>=step:r.mesh.mesh = hoses.full[i] if held and r.order==step else hoses.coils[i]
	if not direct() or driving():
		super.refresh()
		if drawing():draw_cue()
		return
	for item in guide.lit:item.material_overlay = null
	guide.lit.clear()
	guide.goal.clear()
	guide.arrows.clear()
	guide.active = ops[step].node
	if step in [50,51,54,55]:
		grip.global_transform = guide.active.global_transform
		grip.show()
		guide.active = grip
	guide._colour(guide.active)
	guide.cue = ops[step].cue
	cart.locked = true
	jack_pose()
	for r in rows:r.mesh.visible = r.order<step
	Hold.set_hold_handler(nozzle,operate.bind(step))
	if mast.game.manual_progress!=null:mast.game.manual_progress.mark_dirty()

func drawing() -> bool:return not shells and held and step in [36,37,38]

func section() -> int:
	if stroke<CUT:return -1
	return mini(4,floori(5*(stroke-CUT)/(1-CUT)+.00001))

func draw_cue() -> void:
	var r := current()
	var i: int = r.index-42
	var k := section()
	var target := seated(r)
	if k<0:
		preview.mesh = hoses.coils[i]
		target = stock(r)
	else:
		var path := hoses.path(i,0)
		var start: int = 0 if k==0 else BENDS[i][k-1]
		preview.mesh = hoses.body(path.slice(start,BENDS[i][k]+1),i)
	preview.show()
	guide.goal.show_parts([{"node":preview,"pose":target}],book()+str(step)+"/"+str(k))
	preview.hide()
	Hold.set_hold_handler(guide.goal,_hold)

func controls() -> Array[Dictionary]:
	var entries := super.controls()
	if not drawing():return entries
	var k := section()
	if k==-1 and stroke>0:
		entries.append(mast.control_entry(blade,"short_cut","Cutter",.04,
			{"point":blade.global_position+Vector3.UP*.09,"verb":"Cut","outline":true,
			"allowed":[mast.build.rack],"allow_body_hit":true}))
	elif k in [2,3]:
		var i: int = current().index-42
		for other in 3:
			if other==i:continue
			var shoe: Dictionary = rows[[[11,14],[17,20],[23,25]][other][k-2]]
			var tip := vec(hoses.samples[0].paths[other][BENDS[other][k]])
			entries.append(mast.control_entry(shoe.mesh,"groove",shoe.name,.025,
				{"point":seated(shoe)*tip,"verb":"Draw","outline":true,
				"allowed":entries[0].allowed,"allow_body_hit":true}))
	return entries

func entry() -> Dictionary:
	if direct():
		var op: Dictionary = ops[step]
		var p: Vector3 = op.node.global_position
		if op.part>=0:p = seated(current())*current().at
		elif op.node is MeshInstance3D:p = op.node.to_global(op.node.get_aabb().get_center())
		nozzle.global_position = p
		return mast.control_entry(nozzle,"operate",op.title,.09,{"point":p,"verb":op.verb,"outline":true,
			"allowed":[mast.trip.guard,mast.rig.fixed,mast.rig.mobile,cart.body],"allow_body_hit":true})
	var e := super.entry()
	e.allowed.append_array([mast.trip.guard,mast.rig.fixed,mast.rig.mobile])
	if not held:e.point = stock(current())*current().mesh.get_aabb().get_center()
	elif not shells and current().index>=42:
		var i: int = current().index-42
		var path: Array = hoses.samples[0].paths[i]
		if i<3 and stroke<CUT:
			e.verb = "Cut"
			e.point = stock(current())*current().mesh.get_aabb().get_center()
		else:
			var j := section()
			var tip := 8
			if i<3:
				tip = BENDS[i][j] if j>0 else (31 if i==0 else 24)
			e.point = seated(current())*vec(path[tip])
	return e

# Show the working aisle before Slide, while the ghost still marks the seat.
# The player can use any clear stance once on that side of the mast.
func slide_stand() -> Vector3:
	var side := 1.0 if entry().point.x<mast.global_position.x else -1.0
	return mast.to_global(Vector3(side*1.66,.04,-.54))

# Use the same shell, hook and sling test as the brake, including
# the descent ahead of us when resuming a partially completed slide.
func slide_crosses(feet: Vector3) -> bool:
	var r := current()
	var box: AABB = r.mesh.get_aabb()
	var lift = carrying[r.index]
	for k in range(ceili(stroke*100),101):
		if lift.blocked(lift_pose(r,k*.01),box,feet):return true
	return false

func point(marker: Node) -> void:
	if shells and held and not dragging and supported(current()) and ops[step].verb=="Slide":
		var spot := slide_stand()
		var feet: Vector3 = mast.game.player.global_position
		if (feet.x-mast.global_position.x)*signf(spot.x-mast.global_position.x)<.9 or absf(feet.z-spot.z)>1.5 or slide_crosses(feet):
			marker.mark(spot)
			return
	if direct() and not driving():
		var ready: bool = mast.game.target.get("action")=="operate" and mast.game.targeting.press_error()==""
		marker.mark(entry().point,AABB(),Transform3D.IDENTITY,"",AABB(),ready)
	else:super.point(marker)

func operate(down: bool, delta: float, n: int) -> void:
	if not down or step!=n:return
	if step in [50,51,UP,DOWN,54] and not bearing():
		reason = "Charge the rams"
		return
	var before := stroke
	stroke = move_toward(stroke,1,delta/(9.0 if step==UP else 1.15))
	pose()
	oil_pose()
	mast.trip.pose()
	if step in [50,51,54,55]:grip.global_transform = ops[step].node.global_transform
	if step in [UP,DOWN] and mast.trip.blocked():
		refused_stroke = stroke
		stroke = before
		pose()
		reason = "Path blocked"
		return
	reason = ""
	if stroke==1:
		step+=1
		drop()

func physics() -> void:
	if driving():
		if cart.docked():
			step+=1
			refresh()
	elif held and supported(current()):
		if dragging:
			var next := move_toward(stroke,opening,.24*get_physics_process_delta_time())
			var r := current()
			var at := lift_pose(r,next)
			if carrying[r.index].blocked(at,r.mesh.get_aabb(),mast.game.player.global_position):
				refused_stroke = next
				reason = "Path blocked"
				return
			reason = ""
			stroke = next
			if stroke==1:
				step+=1
				drop()
				return
		follow()
	elif held and (shells or current().index<42):follow()

func refusal() -> String:
	if reason!="" and held and supported(current()):
		var feet: Vector3 = mast.game.player.global_position
		var r := current()
		var at := lift_pose(r,refused_stroke)
		if not carrying[r.index].blocked(at,r.mesh.get_aabb(),feet):
			reason = ""
	if reason=="Path blocked" and step in [UP,DOWN]:
		# Test the rejected increment, not the safe pose we braked at.
		var safe := stroke
		stroke = refused_stroke
		mast.trip.pose()
		var blocked: bool = mast.trip.blocked()
		stroke = safe
		mast.trip.pose()
		if not blocked:reason = ""
	return reason

func _hold(down: bool, delta: float) -> void:
	super(down,delta)
	if not down:opening = stroke

func drag(action_name: String, mouse: Vector2, reset := false) -> void:
	if reset or not dragging:return
	if supported(current()):
		opening = clampf(opening+mouse.dot(direction())/530.0,stroke,1)
	elif drawing():
		if mouse.dot(direction())<=0:return
		var k := section()
		super(action_name,mouse,reset)
		if drawing() and section()!=k:
			mast.game.desktop_input.release_control()
			draw_cue()
	else:super(action_name,mouse,reset)

func direction() -> Vector2:
	if supported(current()):return Vector2.UP if stroke<.72 else super.direction()
	if ops[step].verb=="Wind":return Vector2.RIGHT
	if ops[step].verb=="Compress":return Vector2.DOWN
	if not shells and current().index>=42:
		if current().index>=45:return Vector2.UP
		if stroke<CUT:return Vector2.RIGHT
		return [Vector2.DOWN,Vector2.DOWN,Vector2.RIGHT,Vector2.LEFT,Vector2.RIGHT][section()]
	return super.direction()

func stop() -> float:
	if drawing():
		for k in 5:
			var mark := CUT+(1-CUT)*k/5.0
			if stroke+.000001<mark:return mark
	return 1.0

func follow() -> void:
	if not held:return
	if not shells and current().index>=42:
		var r := current()
		var i: int = r.index-42
		var path := hoses.path(i,0)
		if i<3:
			if stroke<CUT:
				r.mesh.mesh = hoses.coils[i]
				r.mesh.global_transform = stock(r)
				blade.show()
				var mark := float([4.572,4.517,4.559][i])
				var pitch := .045 if i==0 else .029
				var a := TAU*4*mark/4.65
				blade.global_position = r.mesh.global_transform*Vector3(.185*cos(a),pitch*(a/TAU-2)+.075-.045*stroke/CUT,.185*sin(a))
				return
			blade.hide()
			var u := 5*(stroke-CUT)/(1-CUT)
			var k := mini(4,floori(u))
			var last := roundi(lerpf(0 if k==0 else BENDS[i][k-1],BENDS[i][k],u-k))
			path.resize(maxi(2,last+1))
		else:path.resize(maxi(2,roundi(stroke*path.size())))
		r.mesh.mesh = hoses.body(path,i)
		r.mesh.global_transform = seated(r)
	else:super.follow()

func motion(r: Dictionary, u: float) -> Transform3D:
	if not shells and r.index in [4,5] and u>0:
		var centre := Vector3(.581,-3.592,.402) if r.index==4 else Vector3(-.581,-3.734,.402)
		var rot := Basis(Vector3.BACK,signf(centre.x)*TAU*2*u)
		return seated(r)*Transform3D(rot,centre-rot*centre+Vector3.BACK*.06*(1-u))
	if not supported(r):return hand_motion(r,u)
	var at := lift_pose(r,u)
	carrying[r.index].carry(at)
	return at

# Cross in front of the folded cart tools before turning down either side.
func lift_pose(r: Dictionary, u: float) -> Transform3D:
	var t := seated(r)
	var stock_pose := stock(r)
	var start: Vector3 = stock_pose*r.at
	var end: Vector3 = t*r.at
	var approach: Vector3 = t*(r.at+r.offset)
	var lift := Vector3(start.x,2.11,start.z)
	var across := Vector3(approach.x,2.11,-2.38)
	var high := Vector3(approach.x,maxf(2.11,approach.y),approach.z)
	var p := start.lerp(lift,smoothstep(0,.16,u)).lerp(across,smoothstep(.16,.53,u))
	p = p.lerp(high,smoothstep(.53,.72,u)).lerp(approach,smoothstep(.72,.84,u))
	p = p.lerp(end,smoothstep(.84,1,u))
	var b := stock_pose.basis.slerp(t.basis,smoothstep(.22,.52,u))
	return Transform3D(b,p-b*r.at)
