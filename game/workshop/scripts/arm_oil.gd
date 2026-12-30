extends "res://scripts/arm_elbow.gd"
## Both benches use the same pinned 90 degree arm. A run has one pickup
## and a continuous stroke, with a separate seat and entry vector per part.
const Lines = preload("res://scripts/arm_lines.gd")
const PIVOT = Vector3(21.25,2.86,-1.95)
var arm: Node
var boom: MeshInstance3D
var fall: MeshInstance3D
var trolley: MeshInstance3D
var places := {}
var dock: Transform3D

static func initial(stage: String) -> Dictionary:
	return {"oil":stage,"step":0,"held":false,"stroke":0.0}

static func oil_valid(state: Dictionary, last: int) -> bool:
	var s = state.job
	if s.size()!=4 or not s.has_all(initial("").keys()):return false
	if not s.step is float or not is_finite(s.step) or s.step!=floor(s.step) or s.step<0 or s.step>last:return false
	if not s.held is bool or not s.stroke is float or not is_finite(s.stroke) or s.stroke<0 or s.stroke>=1:return false
	if (s.step==last and s.held) or (not s.held and s.stroke!=0):return false
	var prior := state.duplicate()
	prior.job = {"step":float(Lines.SHELL_END),"stroke":0.0,"held":false,"lines":true,"shells":true}
	return Lines.lines_valid(prior)

func capture() -> Dictionary:
	var data := super.capture()
	data.oil = book()
	return data

func driving() -> bool:return false
func available(_r: Dictionary) -> bool:return false
func supported(r: Dictionary) -> bool:return r.index==0

func advance_of(_index: int) -> float:return 1.0
func degrees() -> float:return 90.0

func supply_arm() -> void:
	arm = Lines.new()
	arm.shells = true
	add_child(arm)
	arm.setup(mast)
	arm.step = Lines.SHELL_END
	arm.refresh()
	dock = arm.arm.frame.global_transform

func setup(owner_mast: Node) -> void:
	mast = owner_mast
	cart = mast.cart
	guide = mast.guide
	top_level = true
	global_transform = Transform3D.IDENTITY
	supply_arm()
	var post := Shape.new()
	post.rod(Vector3(PIVOT.x,0,PIVOT.z),PIVOT,.072,"slate")
	post.commit(self,"TransferPost")
	var column := StaticBody3D.new()
	add_child(column)
	var guard := CollisionShape3D.new()
	guard.shape = CylinderShape3D.new()
	guard.shape.radius = .072
	guard.shape.height = PIVOT.y
	column.add_child(guard)
	guard.position = Vector3(PIVOT.x,PIVOT.y*.5,PIVOT.z)
	var rail := Shape.new()
	rail.box(Transform3D(Basis.IDENTITY,Vector3(1.39,0,0)),Vector3(2.87,.13,.092),"yellow")
	boom = rail.commit(self,"TransferJib")
	boom.position = PIVOT
	var line := Shape.new()
	line.rod(Vector3.ZERO,Vector3.DOWN,.009,"steel")
	fall = line.commit(boom,"Fall")
	var head := Shape.new()
	head.box(Transform3D.IDENTITY,Vector3(.16,.18,.15),"gunmetal")
	trolley = head.commit(boom,"Trolley")

func jog(point: Vector3) -> void:
	var d := point-PIVOT
	boom.rotation.y = atan2(-d.z,d.x)
	trolley.position.x = Vector2(d.x,d.z).length()
	fall.position.x = trolley.position.x
	fall.scale.y = -d.y

func parts(file: String) -> void:
	read_parts(file)
	for i in rows.size():
		rows[i].index = i
		rows[i].box = rows[i].mesh.get_aabb()

func action(page: String, index: int, verb: String) -> void:
	places[verb] = ops.size()
	ops.append({"cue":page,"members":[index],"verb":verb,"tool":true})

func tool() -> bool:return step<ops.size() and ops[step].has("tool")
func verb() -> String:return "" if step==ops.size() else ops[step].verb

func arrange(order: Array) -> void:
	var op: Dictionary = ops.back()
	var first: int = op.members[0]
	for i in order.size():
		op.members[i] = first+order[i]
		rows[first+order[i]].slot = i

func stock(r: Dictionary) -> Transform3D:
	var box: AABB = r.box
	# Present the long side along the shelf, clear of the old jib column.
	var b := Basis.IDENTITY
	if box.size.x>box.size.y and box.size.x>box.size.z:b = Basis(Vector3.UP,PI*.5)
	elif box.size.y>box.size.z:b = Basis(Vector3.RIGHT,PI*.5)
	var size := (Transform3D(b,Vector3.ZERO)*box).size
	var p := Vector3(19.205,.99+size.y*.5,-2.65)
	var count: int = ops[r.order].members.size()
	if count>1:
		var columns := 1 if size.x>.08 else mini(count,4)
		p.x += (r.slot%columns-(columns-1)*.5)*.085
		p.z += (floorf(float(r.slot)/columns)-floorf(float(count-1)/columns)*.5)*(size.z+.03)
	return Transform3D(b,p-b*box.get_center())

func entry() -> Dictionary:
	var e := super.entry()
	e.allowed.append(mast.trip.guard)
	if tool():
		e.point = (landing(current()) if held else current().mesh.global_transform)*current().at
		if not held:e.verb = "Grip"
	return e

func jack_pose() -> void:
	jog(PIVOT+Vector3(.4,-.28,0))


func motion(r: Dictionary, u: float) -> Transform3D:
	if supported(r):
		var a := stock(r)
		var b := seated(r)
		var pivot: Vector3 = r.box.get_center()
		var first := a*pivot
		var last := b*pivot
		var rot := a.basis.slerp(b.basis,smoothstep(.25,.75,u))
		var p := first.lerp(Vector3(first.x,2.20,first.z),smoothstep(0,.25,u))
		p = p.lerp(Vector3(last.x,2.20,last.z),smoothstep(.25,.75,u)).lerp(last,smoothstep(.75,1,u))
		jog(p)
		return Transform3D(rot,p-rot*pivot)
	var rot := Basis.IDENTITY
	if verb() in ["Torque","Thread","Tighten","Wind"]:rot = Basis(r.offset.normalized(),TAU*2*(u-1))
	if verb()=="Tap":u = .5*(floorf(2*u)+smoothstep(.48,1,fposmod(2*u,1)))
	return seated(r)*Transform3D(rot,r.at-rot*r.at+r.offset*(1-u))

func follow() -> void:
	if not held or tool():return
	var members: Array = ops[step].members
	for i in members:
		var r: Dictionary = rows[i]
		var u := stroke*members.size()-float(r.slot)
		r.mesh.global_transform = stock(r) if u<0 else motion(r,minf(1,u))

func direction() -> Vector2:
	match verb():
		"Lower","Tap","Clamp","Pull","Pulse":return Vector2.DOWN
		"Turn","Spin","Wind","Roll":return Vector2.RIGHT
		"Lift","Hoist":return Vector2.UP
	return super.direction()

func stop() -> float:
	if verb()=="Tap" and stroke<.5:return .5
	return 1.0

# Check both landing and departure before accepting the drag. Only the
# elevated section crosses the aisle. The floor cart needs the whole lane.
func path_blocked() -> bool:
	if not held:return false
	var feet: Vector3 = mast.game.player.global_position
	if verb()=="Push":
		return feet.x>20.23 and feet.x<22.95 and feet.z> -4.32 and feet.z< -2.46
	if verb()=="Pull":
		return absf(feet.z+3.476)<.50 and absf(feet.x-23.29)<.74
	if not supported(current()):return false
	var r := current()
	for t in [stock(r),seated(r)]:
		var box: AABB = t*r.box
		if box.grow(.28).has_point(Vector3(feet.x,box.get_center().y,feet.z)):return true
	return false

func drag(action_id: String, mouse: Vector2, reset := false) -> void:
	if not path_blocked():super(action_id,mouse,reset)

# One continuous run still follows the specified driver order. Every
# unfilled seat and every matching loose piece accepts the same gesture.
func controls() -> Array[Dictionary]:
	var result := super.controls()
	if result.is_empty() or tool() or ops[step].members.size()==1:return result
	result.clear()
	for index in ops[step].members:
		var r: Dictionary = rows[index]
		if held and r.slot+1<=stroke*ops[step].members.size():continue
		var e := entry()
		e.point = (landing(r) if held else stock(r))*r.at
		if not held:e.node = r.mesh
		e.control_id = "fit:"+str(index)
		result.append(e)
	return result
