extends Node3D
## One operation per loose seat, plus transfers and tool strokes. Mesh coordinates
## are in the bone's frame, with the wheel drawn at the centre mark.
const Shape = preload("res://scripts/rig_kit_shape.gd")
const Hold = preload("res://scripts/equipment_button.gd")
const Motor = preload("res://scripts/shoulder_motor.gd")
const HOME = {"step":0,"angle":-20.0,"held":false,"stroke":0.0}
const CLEAR = 44
const HAUL = 140
const END = 141
const Drive = preload("res://scripts/arm_ring_drive.gd")
var drive := Drive.new()
const Walk = preload("res://scripts/arm_capstan.gd")
var walk := Walk.new()
const PIN = Vector3(.227688,-1.635,.227688)
var mast: Node
var guide: Node
var cart: Node
var rows: Array
var ops := []
var pads := []
var step := 0
var held := false
var dragging := false
var stroke := 0.0

static func valid(state: Dictionary) -> bool:
	if not state.has("motor") or state.motor.step!=8 or state.bone.count!=165 or state.trip!=preload("res://scripts/arm_forearm.gd").HOME:return false
	if state.height<3 or state.height>4.5 or not state.closed or state.phase!=1:return false
	var s = state.ring
	if not s is Dictionary or s.size()!=HOME.size() or not s.has_all(HOME.keys()):return false
	if not s.held is bool or not s.step is float or not s.stroke is float:return false
	if not is_finite(s.step) or s.step!=floor(s.step) or s.step<0 or s.step>END:return false
	if not is_finite(s.stroke) or s.stroke<0 or s.stroke>=1:return false
	if s.step<HAUL and state.height!=3 or s.step==END and state.height!=4.5:return false
	if int(s.step) in [0,CLEAR,HAUL,END] and (s.held or s.stroke!=0):return false
	if not s.angle is float or not is_finite(s.angle):return false
	if s.angle< -20 or s.angle>60:return false
	if s.step<70 and s.angle!=-20 or s.step==71 and s.angle!=60:return false
	if s.step==72 and s.angle<0 or s.step>72 and s.angle!=0:return false
	if int(s.step) in [70,72] and s.stroke!=0:return false
	if int(s.step) in [21,70,71,72,96,113] and s.held:return false
	if s.stroke>0 and not s.held and int(s.step) not in [21,71,96,113]:return false
	return int(s.step) in [0,CLEAR] or state.travel==(preload("res://scripts/arm_mast_cart.gd").END if s.step<CLEAR else 0)

func capture() -> Dictionary:
	return {"step":step,"angle":snappedf(walk.angle,.000001),"held":held,"stroke":minf(.999999,roundf(stroke*1e6)/1e6)}

func restore(s: Dictionary) -> void:
	step = int(s.step)
	walk.angle = s.angle
	stroke = s.stroke
	held = s.held
	dragging = false
	refresh()

func vec(a: Array) -> Vector3:return Vector3(a[0],a[1],a[2])

func setup(owner_mast: Node) -> void:
	mast = owner_mast
	guide = mast.guide
	cart = mast.cart
	top_level = true
	global_transform = Transform3D.IDENTITY
	rows = JSON.parse_string(FileAccess.get_file_as_string("res://assets/arms/roll-ring.json"))
	var slot := 0
	ops.append({"cue":"pad"})
	for i in rows.size():
		var r: Dictionary = rows[i]
		r.at = vec(r.centre)
		r.part = r.uid.get_slice("__",0)
		var shape := Shape.new()
		var colour := Color(Color(Motor.PAINT.get(r.finish,"65778a")),.8)
		var points := PackedVector3Array()
		for p in r.points:points.append(vec(p))
		var around := Motor.neighbours(points,r.faces) if i>=65 else {}
		for f in r.faces:
			var a := points[f[0]]
			var b := points[f[1]]
			var c := points[f[2]]
			var normal := (c-a).cross(b-a).normalized()
			shape.tool.set_color(Drive.paint(i,(a+b+c)/3,normal,colour))
			for j in f:
				var v := points[j]
				shape.tool.set_normal(Motor.rounded(normal,around[v],j) if i>=65 else normal)
				shape.tool.add_vertex(v)
		Drive.finish(shape,i)
		r.erase("faces")
		r.erase("points")
		r.mesh = shape.commit(self,r.uid)
		if i==0 or r.page!=rows[i-1].page:slot = 0
		var bounds: AABB = r.mesh.get_aabb()
		var home := Vector3(19.35,1.33+bounds.size.y*.5,-1.55)
		if bounds.size.x<.18:home += Vector3(-.23+.14*(slot%4),0,.44-.12*floori(slot/4.0))
		if i in [0,9]:home.z -= .1
		if i==31:home.z += .08
		if i==32:home.z -= .37
		r.stock = Transform3D(Basis.IDENTITY,home-bounds.get_center())
		slot += 1
		if i>=65:continue
		if i==41:ops.append({"cue":"clearPad"})
		if i==17:operation(12,4,"Raise",17)
		if i==19:operation(16,4,"Lift")
		r.order = ops.size()
		operation(i,r.page,verb(r))
	walk.setup(self)
	for action in ["Insert","Push","Release","Pull","Hook"]:
		ops.append({"cue":"stowBar" if action=="Hook" else "ring.13","index":16 if action=="Release" else 121,"verb":action})
	drive.setup(self)
	var rest := Shape.new()
	for side in [-1,1]:
		# Two contact points on the underside of the sector, clear of the pin.
		var tip := Motor.VISE+Vector3(.017*side,-.021,-.017*side)
		rest.rod(tip,Vector3(19.17,.99,tip.z),.007,"steel")
		rest.box(Transform3D(Basis.IDENTITY,tip),Vector3(.014,.014,.014),"ochre")
	rest.commit(self,"PinCradle")
	assert(ops.size()==END)
	for side in [-1,1]:
		var jack := Shape.new()
		jack.rod(Vector3.ZERO,Vector3.UP,.032,"steel")
		jack.rod(Vector3.ZERO,Vector3.UP*.54,.049,"slate")
		var finger := Shape.new()
		finger.box(Transform3D(Basis.IDENTITY,Vector3(0,-.014,0)),Vector3(1,.028,.034),"ochre")
		pads.append([jack.commit(self,"Ram"),finger.commit(self,"Shoe"),side])

func operation(i: int, page: int, action: String, stop := -1) -> void:
	ops.append({"cue":"ring."+str(page),"index":i,"last":maxi(i+1,stop),"verb":action})

func verb(r: Dictionary) -> String:
	if r.part.begins_with("H-"):return "Tighten"
	match r.part:
		"AR-206","AR-228":return "Wind"
		"AR-204","AR-205":return "Drop"
		"AR-210":return "Slide"
		"AR-208":return "Press"
		"AR-202","AR-203":return "Seat"
	return "Raise"

func current() -> Dictionary:return rows[ops[step].index]
func driving() -> bool:return step in [0,CLEAR]
func direct() -> bool:return step in [21,71,96,113]
func controls() -> Array[Dictionary]:
	if step==END:return []
	if step==HAUL:
		var chain: Dictionary = mast.kit.entry_for("chain")
		chain.outline = true
		return [chain]
	if walking():return [walk.entry_for("walk")]
	if driving():return [cart.entry_for("bar")]
	return [entry()]

func walking() -> bool:return step in [70,72]
func bar_step() -> bool:return step in [69,73]

func base(i: int) -> Transform3D:
	if i>=65:return drive.base(i)
	if i in range(12,17) and step<=18 and not (step==18 and held):
		return Transform3D(Basis.IDENTITY,Motor.VISE-PIN)
	var t: Transform3D = cart.bone.global_transform
	if rows[i].moving:t = t.rotated_local(Vector3.UP,deg_to_rad(walk.angle))
	if i in [13,14,16]:
		var lift := clampf(progress(21)*2,0,1)
		var twist := maxf(0,2*progress(21)-1)-progress(71)
		if step>=73:lift = 0
		var b := Basis(Vector3.UP,deg_to_rad(32)*twist)
		if i==14:b = Basis.from_scale(Vector3(1,1-.4*lift,1))
		t *= Transform3D(b,PIN-b*PIN+Vector3.UP*lift*(.018 if i==14 else .016))
	return t

func progress(n: int) -> float:return stroke if step==n else float(step>n)

func support() -> void:
	# The two jacks telescope on the empty bed. Retract the inner fingers
	# as the plate takes over. Leave the entire collar bore open below.
	var h := .24
	var inner := .28
	if step>0 and step<CLEAR:
		h = 1.25+.15*progress(1)
		inner = .145
		if step>=2:h = 1.40
		if step>=10:h = 1.40
		if progress(22)>0:h = 1.24+.15*progress(22)
		if progress(23)>0:
			inner = .24
			h = 1.19+.15*progress(23)
		if progress(24)>0:
			inner = .287
			h = 1.166+.15*progress(24)
	for pair in pads:
		var root: Transform3D = cart.bed.global_transform.translated_local(Vector3(0,0,.05))
		var x: float = .314*pair[2]
		var foot := root*Vector3(x,.22,0)
		var height := maxf(.04,h-foot.y-.028)
		pair[0].transform = Transform3D(root.basis.scaled_local(Vector3(1,height,1)),foot)
		pair[1].transform = Transform3D(root.basis.scaled_local(Vector3(.353-inner,1,1)),root*Vector3(pair[2]*(.353+inner)*.5,.248+height,0))

func refresh() -> void:
	for item in guide.lit:item.material_overlay = null
	guide.lit.clear()
	guide.active = null
	guide.operating = false
	guide.goal.clear()
	guide.Target.show_ready(guide.goal.material,false)
	guide.arrows.clear()
	guide.stand_here = null
	guide.cue = "done" if step==END else ops[step].cue
	if mast.game.manual_progress!=null:mast.game.manual_progress.mark_dirty()
	cart.locked = not driving()
	cart.away = step>=CLEAR
	walk.pose()
	drive.clear_feed()
	get_node("PinCradle").visible = step<74
	get_node("WindingCradle").visible = step>=74 and step<END
	for i in 121:
		var r: Dictionary = rows[i]
		r.mesh.visible = (i==Drive.PLUG and step>=74) or r.order<step or ops[r.order].cue==guide.cue
		r.mesh.transform = base(i) if r.order<step else r.stock
	support()
	if step==END:return
	if step==HAUL:
		guide.active = mast.kit.parts.chain.grip
		guide._colour(guide.active)
		guide.goal.show_node(cart.bone,"ring lift",mast.global_transform.translated_local(Vector3.UP*4.5))
		return
	guide.active = cart.bar if driving() else current().mesh
	guide._colour(guide.active)
	if driving():
		guide.goal.show_node(cart.bed,guide.cue,cart.bed_at(cart.route(cart.END if step==0 else 0)))
		return
	if walking():
		Hold.set_hold_handler(walk.bar,walk.hold)
		guide.goal.show_node(walk.bar,guide.cue+str(step),walk.socket(60 if step==70 else 0))
		return
	if bar_step():
		if held:
			guide.goal.show_node(walk.bar,"bar"+str(step),walk.destination())
			Hold.set_hold_handler(guide.goal,_hold)
		follow()
		return
	if held:
		var copies := []
		for i in ops[step].get("members",range(ops[step].index,ops[step].last)):
			copies.append({"node":rows[i].mesh,"pose":base(i)})
		guide.goal.show_parts(copies,"ring"+str(step))
	if held or direct():Hold.set_hold_handler(guide.goal if held else guide.active,_hold)
	follow()

func physics(_delta: float) -> void:
	if driving():
		support()
		if (step==0 and cart.docked()) or (step==CLEAR and cart.parked()):
			step += 1
			refresh()
	else:follow()

func guards() -> Array:
	var wheel := CylinderShape3D.new()
	wheel.radius = .58
	wheel.height = .16
	var cap := BoxShape3D.new()
	cap.size = Vector3(.355,.594,.594)
	var wire := CylinderShape3D.new()
	wire.radius = .005
	wire.height = .534
	return [{"shape":wheel,"transform":Transform3D(Basis.IDENTITY,Vector3.DOWN*1.66)},
		{"shape":cap,"transform":Transform3D(Basis.IDENTITY,Vector3(.3775,-1.07,0))},
		{"shape":wire,"transform":Transform3D(Basis.IDENTITY,Vector3.DOWN*2.007)}]

func lifted() -> void:
	mast.motor.hang.select()
	mast.motor.hang.stays[2].visible = true
	for i in 120:rows[i].mesh.transform = base(i)
	if mast.height==4.5:
		step = END
		refresh()

func follow() -> void:
	if step>=74 and (held or direct()):drive.follow();return
	if not held:return
	if bar_step():walk.pose();return
	var r := current()
	var t := base(ops[step].index)
	if stroke==0:
		var eye: Transform3D = mast.game.camera.global_transform
		t = Transform3D(eye.basis,eye*Vector3(.23,-.24,-.72)-eye.basis*r.at)
	else:
		var offset := vec(r.way[0])
		var b := Basis.IDENTITY
		if ops[step].verb in ["Tighten","Wind"]:b = Basis(offset.normalized(),TAU*(stroke-1)*2)
		t *= Transform3D(b,offset*(1-stroke)+r.at-b*r.at)
	for i in range(ops[step].index,ops[step].last):rows[i].mesh.transform = t

func direction() -> Vector2:
	if step>=74:return drive.direction()
	if step==71:return Vector2.LEFT
	if step==69:return Vector2.UP
	if step==21:return Vector2.UP if stroke<.5 else Vector2.RIGHT
	match ops[step].verb:
		"Wind","Tighten":return Vector2.RIGHT
		"Raise","Slide","Press":return Vector2.UP
	return Vector2.DOWN

func entry() -> Dictionary:
	if bar_step():return walk.transfer()
	if walking():return walk.entry_for("walk")
	var r := current()
	var work := held or direct()
	var p: Vector3 = base(ops[step].index)*r.at if work else r.mesh.transform*r.at
	var extra := {"point":p,"verb":ops[step].verb if work else "Take","outline":true,
		"allowed":[mast.build.rack,cart.load_body],"allow_body_hit":true}
	if work:extra.merge({"input":"spin","drag_target":self})
	if step==125 and work:extra.point = cart.bone.global_transform*Vector3(.33,-1.124,-.05)
	if step==126 and work:extra.point = cart.bone.global_transform*Vector3(.205,-1.04,-.045)
	if step>=74 and drive.split() and held:extra.verb = "Turn" if stroke<.5 else ops[step].verb
	if step==21 and stroke>=.5:extra.verb = "Turn"
	return mast.control_entry(guide.goal if held else r.mesh,"ring",r.name,.075,extra)

func point(marker: Node) -> void:
	if step==END:return
	if step==HAUL:
		marker.mark(mast.kit.grip_point("chain"))
		return
	if driving():
		if cart.grip==0 and cart.error()=="Stand behind the bar":
			marker.mark(cart.to_global(Vector3(cart.MID+cart.STAND_OFF,.04,0)))
		else:marker.mark(cart.entry_for("bar").point)
		return
	var p: Vector3 = entry().point
	var ready: bool = mast.game.target.get("action")=="ring" and (held or direct()) and mast.game.targeting.press_error()==""
	if walking():
		var along := walk.socket(walk.angle).basis.z*(1.0 if step==72 else -1.0)
		var way := Basis(along,Vector3.UP,along.cross(Vector3.UP))
		var arrows := []
		for i in [1,2,3]:
			arrows.append({"node":guide.head,"pose":Transform3D(way,p+Vector3.UP*.12+along*i*.085)})
		guide.arrows.show_parts(arrows,"walk")
	elif ready or dragging:
		var eye: Basis = mast.game.camera.global_basis
		var axis := direction()
		var along := eye.x*axis.x-eye.y*axis.y
		var way := Basis(along,eye.z,along.cross(eye.z))
		var arrows := []
		for i in [1,2,3]:
			arrows.append({"node":guide.head,"pose":Transform3D(way,p+along*i*.075+eye.z*.08)})
		guide.arrows.show_parts(arrows,"ring")
	else:guide.arrows.clear()
	guide.Target.show_ready(guide.goal.material,ready)
	marker.mark(p,AABB(),Transform3D.IDENTITY,current().uid,AABB(),ready)

func take() -> void:
	held = true
	refresh()

func drop() -> void:
	dragging = false
	held = false
	stroke = 0
	refresh()

func _hold(down: bool, _delta: float) -> void:
	dragging = down and (held or direct())

func drag(_action: String, mouse: Vector2, reset := false) -> void:
	if not dragging or reset:return
	var limit := .5 if (step==21 or drive.split()) and stroke<.5 else 1.0
	if drive.split() and stroke<.5 and mouse.y>absf(mouse.x):
		mast.game.hud.toast("Wrong way round")
		return
	stroke = clampf(stroke+mouse.dot(direction())/(320 if step==21 or drive.split() else 180),0,limit)
	if stroke>=1:
		step += 1
		drop()
	elif direct() and step<74:
		for i in [13,14,16]:rows[i].mesh.transform = base(i)
	else:
		support()
		follow()
