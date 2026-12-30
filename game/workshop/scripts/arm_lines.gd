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
var angle := -1.0
var reason := ""
var nozzle := Node3D.new()
var opening := 0.0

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
	if shells:
		rows = []
		read_parts("forearm-shells.json")
		for i in rows.size():rows[i].index = i
		for spec in [[0,"Clamp"],[1,"Clamp"],[2,"Thread",2],[4,"Guide"],[5,"Guide"],[6,"Torque",4],
			[10,"Lift"],[11,"Tighten",4],[15,"Slide"],[16,"Slide"],[17,"Torque",4],[21,"Torque",4],
			[25,"Slide"],[26,"Slide"],[27,"Hook"],[28,"Hook"],[29,"Tighten",4],[33,"Tighten",4]]:
			run_of.callv(spec)
		assert(ops.size()==SHELL_END)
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
	action("charge","Connect",rows[36].mesh,"Mast head",36)
	action("charge","Charge",mast.kit.parts.up.grip,"Mast oil")
	var h: Dictionary = mast.trip.holds.R
	action("clearShoes","Pull",h.Pull,"Shoes")
	action("clearShoes","Retract",h.Hand,"Carriers")
	assert(ops.size()==UP)
	action("lines.28","Hold",mast.kit.parts.up.grip,"Oil Up")
	action("lines.28","Hold",mast.kit.parts.down.grip,"Oil Down")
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
		if r.index>=42:
			var i: int = r.index-42
			r.mesh.mesh = hoses.full[i] if angle==0 else hoses.body(hoses.path(i,angle),i)

func stock(r: Dictionary) -> Transform3D:
	var p := Vector3(19.35,1.33,-1.51)
	var b := Basis.IDENTITY
	if shells and r.index==10:b = Basis(Vector3.UP,PI/2)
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
	mast.build.rope.rotation.z = 0
	cart.away = false
	mast.build._jog(Vector3(19.35,2.19,-2.75))

func refresh() -> void:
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
		return
	for item in guide.lit:item.material_overlay = null
	guide.lit.clear()
	guide.goal.clear()
	guide.arrows.clear()
	guide.active = ops[step].node
	if step in [50,51,54,55,56]:
		for h in mast.trip.holds.values():guide._colour(h.Shoe)
	else:guide._colour(guide.active)
	guide.cue = ops[step].cue
	cart.locked = true
	jack_pose()
	for r in rows:r.mesh.visible = r.order<step
	mast.game.manual_progress.mark_dirty()
	Hold.set_hold_handler(nozzle,operate.bind(step))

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
		var path := hoses.path(i,0)
		e.point = seated(current())*path[mini(path.size()-1,roundi(stroke*path.size()))]
	return e

func point(marker: Node) -> void:
	if direct() and not driving():marker.mark(entry().point)
	else:super.point(marker)

func operate(down: bool, delta: float, n: int) -> void:
	if not down or step!=n:return
	var before := stroke
	stroke = move_toward(stroke,1,delta/(9.0 if step==UP else 1.15))
	pose()
	mast.trip.pose()
	if step in [UP,DOWN] and mast.trip.blocked():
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
			var box: AABB = at*r.mesh.get_aabb()
			var feet: Vector3 = mast.game.player.global_position
			var near := Vector3(feet.x,clampf(box.get_center().y,feet.y,feet.y+1.73),feet.z)
			if box.grow(.27).has_point(near):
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
		var at := lift_pose(r,minf(1,stroke+.004))
		var box: AABB = at*r.mesh.get_aabb()
		if not box.grow(.27).has_point(Vector3(feet.x,clampf(box.get_center().y,feet.y,feet.y+1.73),feet.z)):
			reason = ""
	if reason!="" and step in [UP,DOWN] and not mast.trip.blocked():reason = ""
	return reason

func _hold(down: bool, delta: float) -> void:
	super(down,delta)
	if not down:opening = stroke

func drag(action_name: String, mouse: Vector2, reset := false) -> void:
	if reset or not dragging:return
	if supported(current()):
		opening = clampf(opening+mouse.dot(direction())/530.0,stroke,1)
	else:super(action_name,mouse,reset)

func direction() -> Vector2:
	if supported(current()):return Vector2.UP if stroke<.72 else super.direction()
	if ops[step].verb=="Wind":return Vector2.RIGHT
	if ops[step].verb=="Compress":return Vector2.DOWN
	if not shells and current().index>=42:
		if current().index>=45:return Vector2.UP
		if stroke<.38:return Vector2.DOWN
		if stroke<.52:return Vector2.RIGHT
		if stroke<.82:return Vector2.LEFT
		return Vector2.RIGHT
	return super.direction()

func stop() -> float:
	if not shells and current().index in [42,43,44]:
		for mark in [.38,.52,.82]:
			if stroke<mark:return mark
	return 1.0

func follow() -> void:
	if not held:return
	if not shells and current().index>=42:
		var r := current()
		var i: int = r.index-42
		var path := hoses.path(i,0)
		path.resize(maxi(2,roundi(stroke*path.size())))
		r.mesh.mesh = hoses.body(path,i)
		r.mesh.global_transform = seated(r)
	else:super.follow()

func motion(r: Dictionary, u: float) -> Transform3D:
	if not supported(r):return hand_motion(r,u)
	var at := lift_pose(r,u)
	var centre: Vector3 = at*r.at
	var rig = mast.build
	rig._jog(centre)
	var overhang := maxf(0,rig.head.position.x-2.48)
	rig.head.position.x -= overhang
	rig.rope.position.x = rig.head.position.x
	var drop_height: float = rig.jib.position.y-centre.y
	rig.rope.rotation.z = atan2(overhang,drop_height)
	rig.rope.scale.y = Vector2(overhang,drop_height).length()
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
