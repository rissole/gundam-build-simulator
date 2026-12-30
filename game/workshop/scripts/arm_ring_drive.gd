extends RefCounted
## Two open cradles on the vacated vise shelf. All groups share the drawing's
## drive axis, so a transfer moves the very meshes used on the bench.
const Shape = preload("res://scripts/rig_kit_shape.gd")
const DRIVE = Vector3(18.88,1.08,-2.52)
const CRADLE = Vector3(18.88,1.08,-2.82)
const HOME = Vector3(18.88,1.08,-3.08)
const AXIS = Vector3(.330,-1.58,0)
const PLUG = 120
var m: Node
var feed: MeshInstance3D

func setup(owner: Node) -> void:
	m = owner
	m.mast.motor.get_node("BlockVise").hide()
	m.mast.motor.get_node("Supply").hide()
	var jig := Shape.new()
	for p in [DRIVE,CRADLE,HOME]:
		var r := .078 if p==DRIVE else .033
		var y := .0 if p==DRIVE else .036
		for s in [-1,1]:
			var tip: Vector3 = p+Vector3(0,y-.01,r*s)
			jig.rod(tip,Vector3(19.22,.98,tip.z),.011,"steel")
			jig.box(Transform3D(Basis.IDENTITY,tip),Vector3(.048,.02,.016),"ochre")
			jig.box(Transform3D(Basis.IDENTITY,Vector3(19.22,.99,tip.z)),Vector3(.086,.03,.04),"slate")
	jig.commit(m,"WindingCradle")
	for i in [65,66,PLUG,67]:part(i)
	for j in 6:
		part(68+j)
		part(74+j)
		group(68+j,15,"Lower",[68+j,74+j])
	group(PLUG,15,"Lift",[PLUG])
	for i in range(80,91):part(i)
	group(80,16,"Lower",range(80,91))
	for i in range(91,95):part(i)
	group(92,18,"Spin",range(80,95))
	for i in range(95,101):part(i)
	group(65,20,"Mesh",range(65,101))
	for i in range(101,120):part(i)
	m.ops.append({"cue":"raise"})

func group(i: int, page: int, action: String, members: Array) -> void:
	m.operation(i,page,action)
	m.ops.back().members = members

func part(i: int) -> void:
	var r: Dictionary = m.rows[i]
	r.order = m.ops.size()
	var action := "Lower"
	match r.part:
		"AR-215","centre_plug","AR-183","AR-224":action = "Press"
		"AR-217":action = "Push"
		"AR-222":action = "Bond"
		"AR-225","AR-226":action = "Raise"
		"AR-227":action = "Plug"
		"AR-352":action = "Draw"
		"AR-182","AR-184","AR-186":action = "Slide"
		"AR-185":action = "Turn"
		_:
			if r.part.begins_with("H-") or r.part.begins_with("L-"):action = "Tighten"
	group(i,r.page,action,[i])
	if r.page>=22:m.ops.back().cue = ["lines.2","bone.15b","bone.16"][int(r.page)-22]
	if i==PLUG:r.stock = frame(HOME)
	if i==106:
		var b := Basis(Vector3.RIGHT,PI/2)
		r.stock = Transform3D(b,Vector3(19.35,1.39,-1.64)-b*r.at)
	if i==107:r.stock.origin.z -= .24
	if i==108:r.stock.origin.z -= .57
	if i==113:r.stock.origin.z -= .18
	if i in range(114,119):r.stock.origin.z += .055
	if i==119:r.stock.origin.z = -1.06

func frame(p: Vector3) -> Transform3D:return Transform3D(Basis.IDENTITY,p-AXIS)

func base(i: int) -> Transform3D:
	if i==PLUG:
		if m.step>96:return frame(HOME)
		return frame(DRIVE).translated_local(Vector3.UP*.45*m.progress(96))
	if i>100 or m.step>120 or (m.step==120 and m.held):return m.cart.bone.global_transform
	var t := frame(DRIVE)
	if i==66:
		# The spigot locates first. Only the last 14 mm drive the race.
		var gap: float = .45*(1-m.progress(76))
		t = t.translated_local(Vector3.UP*minf(.014,gap))
	if i>=68 and i<=79:
		var lower := 80+3*((i-68)%6)
		if m.step<lower or (m.step==lower and not m.held):return frame(CRADLE)
	if i in range(80,91) and (m.step<108 or (m.step==108 and not m.held)):return frame(CRADLE)
	if i in range(80,95) and m.step==113:t *= pivot(Basis(Vector3.UP,TAU*m.stroke),AXIS)
	return t

func pivot(b: Basis, at: Vector3) -> Transform3D:return Transform3D(b,at-b*at)

func split() -> bool:
	return m.step in [101,103,105,107,120]

func direction() -> Vector2:
	if split():return Vector2.RIGHT if m.stroke<.5 else Vector2.DOWN
	match m.ops[m.step].verb:
		"Spin","Tighten","Turn","Push","Bond":return Vector2.RIGHT
		"Slide":return Vector2.LEFT
		"Raise","Lift":return Vector2.UP
	if m.step in [109,127,128]:return Vector2.LEFT
	return Vector2.DOWN

func follow() -> void:
	var r: Dictionary = m.current()
	var op: Dictionary = m.ops[m.step]
	var u: float = m.stroke
	if m.direct():
		for i in op.members:m.rows[i].mesh.transform = base(i)
		return
	var t := base(op.index)
	if u==0:
		var eye: Transform3D = m.mast.game.camera.global_transform
		t = Transform3D(eye.basis,eye*Vector3(.21,-.19,-.65)-eye.basis*r.at)
	else:
		var offset: Vector3 = m.vec(r.way[0])
		var shift := offset*(1-u)
		var rot := Basis.IDENTITY
		if op.verb=="Tighten":rot = Basis(offset.normalized(),TAU*2*(u-1))
		if op.verb=="Turn":
			shift = offset*maxf(0,1-2*u)
			rot = Basis(offset.normalized(),-PI*.5*minf(1,2-2*u))
		if split() and m.step!=120:
			rot = Basis(offset.normalized(),PI*maxf(0,1-2*u))
			shift = offset*minf(1,2-2*u)
		if op.members.size()==2:shift = Vector3.UP*.4*(1-u)
		if m.step==76:
			shift = Vector3.UP*.45*(1-u)
			m.rows[66].mesh.transform = base(66)
		if m.step==120:shift = Vector3(.45*maxf(0,1-2*u),.10*minf(1,2-2*u),0)
		t *= Transform3D(rot,shift+r.at-rot*r.at)
	for i in op.members:
		var pose := t
		if m.step==120 and i in range(80,95) and u>0:
			pose *= pivot(Basis(Vector3.UP,deg_to_rad(9)*maxf(0,1-2*u)),AXIS)
		m.rows[i].mesh.transform = pose
	if m.step==126:
		if u>0:draw_wire(r,u)
		else:
			clear_feed()
			r.mesh.visible = true

func clear_feed() -> void:
	if feed!=null:
		feed.free()
		feed = null

func draw_wire(r: Dictionary, u: float) -> void:
	clear_feed()
	var route := []
	var length := 0.0
	for p in r.route:
		var v: Vector3 = m.vec(p)
		if route.size():length += v.distance_to(route.back())
		route.append(v)
	var left := length*u
	var path := [route[0]]
	for i in range(1,route.size()):
		var leg: Vector3 = route[i]-route[i-1]
		if left<.00001:break
		path.append(route[i-1]+leg.limit_length(left))
		left -= leg.length()
	if path.size()<2:return
	var wire := Shape.new()
	wire.tube(path,.005,"rubber",10)
	feed = wire.commit(m,"RollLead")
	feed.transform = m.cart.bone.global_transform
	feed.material_overlay = m.guide.amber
	r.mesh.visible = false

static func finish(shape: RefCounted, i: int) -> void:
	if i in [65,67,96]:
		var lo: float = {65:-1.565,67:-1.544,96:-1.16}[i]
		var hi: float = {65:-1.544,67:-1.16,96:-1.124}[i]
		shape.box(Transform3D(Basis.IDENTITY,Vector3(.26785,(lo+hi)*.5,0)),Vector3(.0002,hi-lo,.012),"chrome")

static func paint(i: int, p: Vector3, normal: Vector3, original: Color) -> Color:
	if i<83 or i>90 or absf(normal.y)<.98:return original
	var ray := (p-AXIS).rotated(Vector3.UP,-(i-83)*PI/4)
	return Color(Color("cc3731" if (ray.z<0)==(i%2==0) else "f4eace"),.8)
