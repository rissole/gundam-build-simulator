extends Node3D
## The split pad carries the plate above the blade. The gear pair travels
## upright behind them. A wrench run advances one fastener at a time.
const Shape = preload("res://scripts/rig_kit_shape.gd")
const Motor = preload("res://scripts/shoulder_motor.gd")
const Hold = preload("res://scripts/equipment_button.gd")
const HOME = {"step":0,"held":false,"stroke":0.0}
const BOOK = "arm_elbow"
const RETURN = 18
var mast: Node
var cart: Node
var guide: Node
var rows := []
var ops := []
var step := 0
var held := false
var dragging := false
var stroke := 0.0
var drag_tick := -1
var tick_start := 0.0
const MAX_TRAVEL := .08
var cradle: MeshInstance3D
var lift: MeshInstance3D
var sling: MeshInstance3D
var carriers: MeshInstance3D

static func valid(state: Dictionary) -> bool:
	var s = state.job
	if not s is Dictionary or s.size()!=HOME.size() or not s.has_all(HOME.keys()):return false
	if not s.step is float or not is_finite(s.step) or s.step!=floor(s.step) or s.step<0 or s.step>RETURN+1:return false
	if not s.held is bool or not s.stroke is float or not is_finite(s.stroke) or s.stroke<0 or s.stroke>=1:return false
	if not s.held and s.stroke!=0:return false
	if int(s.step) in [0,RETURN,RETURN+1] and s.held:return false
	if not state.get("ring") is Dictionary or state.ring.get("step")!=141:return false
	var parked := state.duplicate()
	parked.travel = 0.0
	if not preload("res://scripts/arm_ring.gd").valid(parked):return false
	if s.step==RETURN+1:return state.travel==0
	return s.step==0 or s.step==RETURN or state.travel==preload("res://scripts/arm_mast_cart.gd").END

func capture() -> Dictionary:
	return {"step":step,"held":held,"stroke":minf(.999999,snappedf(stroke,.000001))}

func restore(data: Dictionary) -> void:
	step = int(data.step)
	held = data.held
	stroke = data.stroke
	dragging = false
	refresh()

func vec(a: Array) -> Vector3:return Vector3(a[0],a[1],a[2])

func read_parts(file: String) -> void:
	for r in JSON.parse_string(FileAccess.get_file_as_string("res://assets/arms/"+file)):
		r.at = vec(r.centre)
		r.offset = vec(r.way)
		if r.offset.is_zero_approx():r.offset = Vector3.BACK*.38
		if not r.has("points"):
			r.mesh = MeshInstance3D.new()
			r.mesh.name = r.uid
			add_child(r.mesh)
			rows.append(r)
			continue
		var shape := Shape.new()
		shape.tool.set_color(Color(Color(Motor.PAINT.get(r.finish,"65778a")),.8))
		var points := PackedVector3Array()
		for v in r.points:points.append(vec(v))
		var around := Motor.neighbours(points,r.faces)
		for f in r.faces:
			var a := points[f[0]]
			var n := (points[f[2]]-a).cross(points[f[1]]-a).normalized()
			for j in f:
				shape.tool.set_normal(Motor.rounded(n,around[points[j]],j))
				shape.tool.add_vertex(points[j])
		r.erase("faces")
		r.erase("points")
		r.mesh = shape.commit(self,r.uid)
		rows.append(r)

func run_of(first: int, verb: String, count := 1) -> void:
	var members := range(first,first+count)
	for i in members:
		rows[i].order = ops.size()
		rows[i].slot = i-first
	ops.append({"members":members,"cue":rows[first].page,"verb":verb})

func setup(owner_mast: Node) -> void:
	mast = owner_mast
	cart = mast.cart
	guide = mast.guide
	top_level = true
	global_transform = Transform3D.IDENTITY
	read_parts("upper-elbow.json")
	ops.append({"cue":"jack"})
	run_of(0,"Raise")
	run_of(1,"Tighten",8)
	run_of(9,"Jack")
	run_of(10,"Torque",4)
	run_of(14,"Torque",4)
	run_of(18,"Plug")
	run_of(19,"Crimp",2)
	run_of(21,"Crimp",2)
	for i in [23,24]:run_of(i,"Thread")
	for i in [25,26]:run_of(i,"Press")
	run_of(27,"Tighten",4)
	for i in [31,32]:run_of(i,"Slide")
	run_of(33,"Torque",8)
	run_of(41,"Torque",8)
	assert(ops.size()==RETURN)
	ops.append({"cue":"elbow.5"})
	var rests := Shape.new()
	for side in [-1,1]:
		for z in [-1.22,-1.42]:
			rests.box(Transform3D(Basis.IDENTITY,Vector3(.14*side,.297,z)),Vector3(.082,.114,.048),"ochre")
	carriers = rests.commit(self,"WheelSeats")
	var shoe := Shape.new()
	for side in [-1,1]:
		shoe.box(Transform3D(Basis.IDENTITY,Vector3(.055*side,-.02,0)),Vector3(.065,.04,.04),"ochre")
	cradle = shoe.commit(self,"BladeSaddle")
	var ram := Shape.new()
	ram.rod(Vector3.ZERO,Vector3.UP,.042,"steel")
	lift = ram.commit(self,"BladeJack")
	var strap := Shape.new()
	for side in [-1,1]:
		var end := Vector3(side*.32,-1.93,.415)
		strap.rod(end,Vector3(.09*side,-2.94,-.20),.012,"rubber")
		strap.rod(end,Vector3(side*.32,-1.83,.46),.012,"rubber")
	sling = strap.commit(self,"ForkSlings")

func book() -> String:return BOOK
func machine() -> bool:return false
func driving() -> bool:return step in [0,RETURN]
func current() -> Dictionary:return rows[ops[step].members[0]]
func seated(_r: Dictionary) -> Transform3D:return cart.bone.global_transform

func cargo() -> Transform3D:
	return cart.bed.global_transform.translated_local(Vector3(0,-.02,.05))

func stock(r: Dictionary) -> Transform3D:
	var t := cargo()
	match r.order:
		1:return t.translated_local(Vector3.UP*3.50)
		3:return t.translated_local(Vector3.UP*3.31)
		14,15:return t.translated_local(Vector3(0,3.35,-1.12))
	var p := Vector3(19.12+.115*(r.slot%4),1.36,-1.48-.11*floori(r.slot/4.0))
	if r.page=="lines.4":p.y += .23
	return Transform3D(Basis.IDENTITY,p-r.at)

func jack_pose() -> void:
	var t := cargo()
	carriers.transform = t
	var h := 1.74+progress(1)
	for pair in mast.ring.pads:
		var post: MeshInstance3D = pair[0]
		var pad: MeshInstance3D = pair[1]
		post.visible = step<3
		pad.visible = post.visible
		var x: float = pair[2]*.33
		post.transform = t.translated_local(Vector3(x,.24,-.36)).scaled_local(Vector3(1,h-.268,1))
		pad.transform = t.translated_local(Vector3(x,h-.014,-.30)).scaled_local(Vector3(.05,1,5))
	var y := .37+1.19*progress(3)
	cradle.visible = step<6
	lift.visible = cradle.visible
	sling.visible = cradle.visible
	cradle.transform = t.translated_local(Vector3(0,y,-.20))
	lift.transform = t.translated_local(Vector3(0,.24,-.20)).scaled_local(Vector3(1,y-.28,1))
	sling.transform = t.translated_local(Vector3.UP*(y+2.94))

func progress(n: int) -> float:return stroke if step==n else float(step>n)
func supported(r: Dictionary) -> bool:return r.order in [1,3,14,15]

func available(r: Dictionary) -> bool:return supported(r)
func landing(r: Dictionary) -> Transform3D:return seated(r)
func label() -> String:return "Valve leads" if current().page=="lines.4" else current().name

func refresh() -> void:
	for item in guide.lit:item.material_overlay = null
	guide.lit.clear()
	guide.active = null
	guide.operating = false
	guide.goal.clear()
	guide.Target.show_ready(guide.goal.material,false)
	guide.arrows.clear()
	guide.cue = "done" if step==ops.size() else ops[step].cue
	if mast.game.manual_progress!=null:mast.game.manual_progress.mark_dirty()
	cart.locked = not driving()
	cart.away = step>=RETURN
	for r in rows:
		if r.has("fixture"):continue
		r.mesh.visible = r.order<=step or available(r)
		r.mesh.global_transform = seated(r) if r.order<step else stock(r)
	jack_pose()
	if step==ops.size():return
	if machine():
		guide.cue = ""
		guide.refresh()
		return
	if driving():
		guide.active = cart.bar
		guide._colour(cart.bar)
		guide.goal.show_node(cart.bed,guide.cue,cart.bed_at(cart.route(0 if cart.away else cart.END)))
		return
	guide.active = next_seat().mesh
	for i in ops[step].members:
		var r: Dictionary = rows[i]
		if not held:guide._colour(r.mesh)
	if held:
		show_run()
		Hold.set_hold_handler(guide.goal,_hold)
	follow()

func physics() -> void:
	if driving():
		jack_pose()
		for r in rows:
			if supported(r) and r.order>step:r.mesh.global_transform = stock(r)
		if (cart.away and cart.parked()) or (not cart.away and cart.docked()):
			step += 1
			refresh()
	else:follow()

func motion(r: Dictionary, u: float) -> Transform3D:
	var t := seated(r)
	var a := stock(r)
	if r.order in [1,3]:return a.interpolate_with(t,u)
	if supported(r):
		var b := t.translated_local(r.offset)
		var side := a.translated_local(r.offset)
		if u<.25:return a.interpolate_with(side,4*u)
		if u<.75:return side.interpolate_with(b,2*u-.5)
		return b.interpolate_with(t,4*u-3)
	return hand_motion(r,u)

func hand_motion(r: Dictionary, u: float) -> Transform3D:
	if stroke==0:
		var eye: Transform3D = mast.game.camera.global_transform
		return Transform3D(eye.basis,eye*Vector3(.21+.035*r.slot,-.23,-.72)-eye.basis*r.at)
	var rot := Basis.IDENTITY
	if ops[step].verb in ["Tighten","Torque","Thread"]:rot = Basis(r.offset.normalized(),TAU*2*(u-1))
	return seated(r)*Transform3D(rot,r.at-rot*r.at+r.offset*(1-u))

func follow() -> void:
	if not held:return
	var members: Array = ops[step].members
	for i in members:
		var r: Dictionary = rows[i]
		r.mesh.global_transform = motion(r,clampf(stroke*members.size()-r.slot,0,1))

func direction() -> Vector2:
	var r := current()
	match ops[step].verb:
		"Tighten","Torque","Thread":return Vector2.RIGHT
		"Raise","Jack":return Vector2.UP
		"Crimp":return Vector2.DOWN
	var projected: Vector3 = mast.game.camera.global_basis.inverse()*(seated(r).basis*(-r.offset.normalized()))
	var screen := Vector2(projected.x,-projected.y)
	return screen.normalized() if screen.length()>.14 else Vector2.UP

func controls() -> Array[Dictionary]:
	if step==ops.size():return []
	return [cart.entry_for("bar") if driving() else entry()]

# Only the unfinished suffix can receive a driver after a release.
func next_slot() -> int:
	return floori(stroke*ops[step].members.size()) if held else 0

func next_seat() -> Dictionary:
	return rows[ops[step].members[next_slot()]]

func show_run() -> void:
	var copies := []
	for i in ops[step].members.slice(next_slot()):
		var r: Dictionary = rows[i]
		copies.append({"node":r.mesh,"pose":landing(r)})
	guide.goal.show_parts(copies,book()+str(step)+":"+str(next_slot()))

func entry() -> Dictionary:
	var r := next_seat()
	var p: Vector3 = (landing(r) if held else stock(r))*r.at
	var extra := {"point":p,"verb":ops[step].verb if held else ("Hook" if supported(r) else "Take"),
		"outline":true,"allowed":[mast.build.rack,guide.shelf,cart.body,cart.load_body],"allow_body_hit":true}
	if held:extra.merge({"input":"spin","drag_target":self})
	return mast.control_entry(guide.goal if held else r.mesh,"fit",label(),.075,extra)

func point(marker: Node) -> void:
	if step==ops.size():return
	if driving():
		marker.mark(cart.to_global(Vector3(cart.MID+cart.STAND_OFF,.04,0)) if cart.error()=="Stand behind the bar" else cart.entry_for("bar").point)
		return
	var p: Vector3 = entry().point
	var ready: bool = held and mast.game.target.get("action")=="fit" and mast.game.targeting.press_error()==""
	if ready or dragging:
		var eye: Basis = mast.game.camera.global_basis
		var d := direction()
		var along := eye.x*d.x-eye.y*d.y
		var way := Basis(along,eye.z,along.cross(eye.z))
		var arrows := []
		for i in [1,2,3]:arrows.append({"node":guide.head,"pose":Transform3D(way,p+along*i*.075+eye.z*.08)})
		guide.arrows.show_parts(arrows,book())
	else:guide.arrows.clear()
	guide.Target.show_ready(guide.goal.material,ready)
	marker.mark(p,AABB(),Transform3D.IDENTITY,next_seat().uid,AABB(),ready)

func take() -> void:
	held = true
	refresh()

func drop() -> void:
	held = false
	dragging = false
	stroke = 0
	refresh()

func _hold(down: bool, _delta: float) -> void:dragging = held and down

func stop() -> float:return 1.0

func begin_tick() -> bool:
	# Discard excess travel. A stopped mouse leaves no queued movement.
	var tick := Engine.get_physics_frames()
	if tick!=drag_tick:
		drag_tick = tick
		tick_start = stroke
		return true
	return false

func limited(value: float, low: float, high: float) -> float:
	begin_tick()
	return clampf(value,maxf(low,tick_start-MAX_TRAVEL),minf(high,tick_start+MAX_TRAVEL))

func drag(_action: String, mouse: Vector2, reset := false) -> void:
	if reset or not dragging:return
	var prior := next_slot()
	var travel: float = mouse.dot(direction())/(145+40*ops[step].members.size())
	stroke = limited(stroke+travel,0,stop())
	if stroke<1 and next_slot()!=prior:
		guide.active = next_seat().mesh
		show_run()
	if stroke==1:
		step += 1
		drop()
	else:
		jack_pose()
		follow()
