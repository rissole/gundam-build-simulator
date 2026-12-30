extends "res://scripts/walk_cart.gd"
## The four forks steer in parallel. WalkCart's +x runs towards the bar (hall +z).
const Kit = preload("res://scripts/rig_kit.gd")
const Hold = preload("res://scripts/equipment_button.gd")
const BAY := Vector3(17.74,0,-1.465)
const DOCK := Vector3(23.29,0,-3.595)
const MID := 1.135
const TURN := Basis(Vector3.UP,-PI/2)
var mast: Node
var bed: Node3D
var bar: Node3D
var bone := Node3D.new()
var load_body := StaticBody3D.new()
var load_shapes := []
var trestles: Node3D
var wheels := []
var hooks := []
var lamp: MeshInstance3D
var ball_halves := []
var tool_solids := []
# The pallet rest occupies the straight line in the placement sketch.
# Turn the bar east before traversing the aisle between glove and benches.
# Each span is measured at the faster of the operator and the cart.
const ROUTE = [
	[0.0,BAY,0.0], [.49,Vector3(17.25,0,-1.465),0.0],
	[3.19,Vector3(17.25,0,-1.465),PI/2], [4.55,Vector3(17.25,0,-.19),PI/2],
	[10.06,Vector3(22.76,0,-.19),PI/2], [11.20,Vector3(22.76,0,-1.245),PI/2],
	[11.90,Vector3(23.29,0,-1.72),PI/2], [14.60,Vector3(23.29,0,-1.72),0.0],
	[18.66,DOCK,0.0]]
const END := 18.66
var travel := 0.0

static func route(t: float, second := false) -> Transform3D:
	for i in range(1,ROUTE.size()):
		var a: Array = ROUTE[i-1]
		var b: Array = ROUTE[i]
		if t>b[0]:continue
		if second and i==ROUTE.size()-1:return Transform3D(TURN,a[1].lerp(DOCK+Vector3.FORWARD*.496447,inverse_lerp(a[0],b[0],t)))
		var u := inverse_lerp(a[0],b[0],t)
		return Transform3D(Basis(Vector3.UP,lerpf(a[2],b[2],u))*TURN,a[1].lerp(b[1],u))
	return Transform3D(TURN,DOCK)

var roll := 0.0
var steer := 0.0
var away := false
var locked := false
var reason := ""

func _half() -> Vector2:return Vector2(MID,.47)
func docked() -> bool:return travel==END
func parked() -> bool:return travel==0

func build(owner_mast: Node) -> void:
	mast = owner_mast
	game = mast.game
	body = AnimatableBody3D.new()
	body.sync_to_physics = false
	body.collision_mask = 0
	add_child(body)
	top_level = true
	global_transform = Transform3D(TURN,BAY)
	bed = mast.rig._part("arm_cart",self)
	bar = bed.find_child("Bar",true,false)
	Hold.set_hold_handler(bar,_bar_hold)
	trestles = mast.rig._part("cart_trestles",bed)
	for side in ["L","R"]:
		hooks.append(mast.rig.find_child("Hook_"+side,true,false))
		for end in ["F","R"]:
			wheels.append([bed.find_child("Fork_"+end+side,true,false),bed.find_child("Wheel_"+end+side,true,false)])
	var mount := bed.find_child("Mount_Lamp",true,false)
	mast.rig._hardware(mount,"wall_lamp")
	lamp = mount.find_child("Lens",true,false)
	mast.rig._hardware(bed.find_child("Mount_Bar_Pin",true,false),"lock_pin")
	mast.add_child(bone)
	bone.add_child(load_body)
	for id in ["arms_bone_box","arms_bone_simple","bone_fill"]:
		var group: Node3D = load(Kit.DIR+"arm-mast/"+id+".glb").instantiate()
		preload("res://scripts/robot_kit_finish.gd").apply(group)
		bone.add_child(group)
		for mesh in group.get_children():
			if id=="bone_fill":mesh.mesh = _casting(mesh)
			if mesh.name.begins_with("AR-164"):ball_halves.append(mesh)
			if mesh.name.begins_with("AR-185") or mesh.name.begins_with("AR-186"):mesh.free()
	var ball := SphereShape3D.new()
	ball.radius = .338
	_load_shape(ball,Vector3.ZERO)
	for box in [AABB(Vector3(-.11,-.45,-.11),Vector3(.22,.2,.22)),
			AABB(Vector3(-.15,-1.55,-.15),Vector3(.3,1.1,.3)),
			AABB(Vector3(-.25,-1.58,-.25),Vector3(.50,.03,.50)),
			AABB(Vector3(.15,-1.35,-.42),Vector3(.18,.65,.84))]:
		var shape := BoxShape3D.new()
		shape.size = box.size
		_load_shape(shape,box.get_center())
	# In bed coordinates the first guard spans the nose of the rear
	# trestle. Once it comes out, only the short bed projects here.
	for box in _hulls():
		var col := CollisionShape3D.new()
		col.shape = BoxShape3D.new()
		col.shape.size = box.size
		body.add_child(col)
		col.position = box.get_center()
	for box in [AABB(Vector3(-.22,.24,-.14),Vector3(.18,.92,.28)),
			AABB(Vector3(.52,.24,-.14),Vector3(.28,.60,.28)),
			AABB(Vector3(-1.06,.235,-.425),Vector3(1.22,.27,.27))]:
		var col := CollisionShape3D.new()
		col.shape = BoxShape3D.new()
		col.shape.size = box.size
		body.add_child(col)
		col.position = box.get_center()
		col.disabled = true
		tool_solids.append(col)
	pose()

func fixtures(swapped: int) -> void:
	body.get_child(0).disabled = swapped>=1
	for i in 2:body.get_child(i+3).disabled = swapped>i
	for i in 3:tool_solids[i].disabled = swapped<=i+2

func seated() -> bool:
	return docked() and ball_halves.size()==2 and bone.global_position.distance_to(mast.rig.head.global_position)<.001

func _load_shape(shape: Shape3D, at: Vector3) -> void:
	var col := CollisionShape3D.new()
	col.shape = shape
	load_body.add_child(col)
	col.position = at
	load_shapes.append({"shape":shape,"transform":col.transform})

func _hulls() -> Array[AABB]:
	return [AABB(Vector3(-1.56,.12,-.31),Vector3(1.04,.17,.62)),
		AABB(Vector3(-1.07,.05,-.47),Vector3(2.02,.21,.94)),
		AABB(Vector3(.95,.20,-.45),Vector3(.19,.83,.90)),
		AABB(Vector3(-.64,.24,-.08),Vector3(.16,.59,.16)),
		AABB(Vector3(.33,.24,-.07),Vector3(.10,.51,.14))]

static func bed_at(at: Transform3D) -> Transform3D:
	var center := at.origin
	var front := 0.0
	var rear := 0.0
	if absf(center.x-DOCK.x)<.002 and at.basis.is_equal_approx(TURN):
		var f := center.z-DOCK.z+.05
		front = .02*clampf((2.25-f-.25)/.15,0,1)
		rear = .02*clampf((2.25-f-1.80)/.15,0,1)
	var tilt := asin((front-rear)/1.55)
	return at*Transform3D(TURN*Basis(Vector3.RIGHT,-tilt),Vector3(-MID,front+.25*sin(tilt),0))

func load_at(at: Transform3D) -> Transform3D:
	return bed_at(at)*Transform3D(Basis(Vector3.RIGHT,PI/2),Vector3(0,.97,.05))

func pose() -> void:
	bed.global_transform = bed_at(global_transform)
	bone.transform = mast.rig.head.transform if mast.height>.99 else mast.global_transform.affine_inverse()*load_at(global_transform)
	for pair in wheels:
		pair[0].rotation.y = steer
		pair[1].rotation.x = roll
	for hook in hooks:hook.rotation.x = 0 if docked() else deg_to_rad(-4.8)
	if lamp:lamp.material_override = mast.kit.mat(Color("42ef76") if docked() else Color("303a3f"),docked())

func _bar_hold(down: bool, delta: float) -> void:
	if mast.trip.held=="pump" or (down and mast.trip.active() and mast.trip.step=="pump"):
		mast.trip._hold(down,delta)
	else:_hold(down,delta,1)

func entry_for(_id: String) -> Dictionary:
	var extra := {"point":bar.to_global(Vector3(0,.76,-.13)),"verb":"Pull" if away else "Push","allowed":[body],
		"allow_body_hit":true,"kit":self,"kit_id":"bar","stands":true,"outline":true}
	if grip!=0:extra.held_key = "S" if away else "W"
	return mast.control_entry(bar,"kit:bar","Arm cart",.23,extra)

func error() -> String:
	if locked:return "Cart parked"
	if docked() and mast.height<3:return "Lift the bone" if mast.closed else "Close the jaws"
	if grip!=0:return reason
	var feet := to_local(game.player.global_position)
	if feet.x<MID+.30 or absf(feet.z)>.95:return "Stand behind the bar"
	return ""

func _let_go() -> void:
	super()
	speed = 0
	reason = ""

func physics(delta: float) -> void:
	if grip==0:return
	var walk := _walk_keys(delta)
	if grip==0:return
	_step_in(delta)
	if _strain(global_transform,game.player.global_position).y>ARM:return
	if locked or (docked() and mast.height<3):return
	_accelerate(walk.x,HEAVIEST,delta)
	if mast.trip.active() and away and speed<0:speed = 0
	var goal := clampf(travel-speed*delta,0,END)
	reason = ""
	while travel!=goal:
		if not _advance(move_toward(travel,goal,.025)):
			speed = 0
			reason = "Path blocked"
			return
		if docked() or locked:
			game.desktop_input.release_control()
			return

func _advance(next: float) -> bool:
	var to := route(next,mast.trip.active())
	var ignored := _ignored()
	ignored.append(load_body.get_rid())
	if mast.trip.active():ignored.append(mast.trip.guard.get_rid())
	# On the straight final approach the ball deliberately enters the
	# bell and the trestle nose enters the two windows in the base.
	if next>=14.60:
		ignored.append(mast.rig.mobile.get_rid())
		ignored.append(mast.rig.fixed.get_rid())
	if not _clear(global_transform,to,ignored,0):return false
	if mast.trip.active():
		if not mast.trip.clear_cart(to):return false
	elif not away and mast.ring==null:
		for item in load_shapes:
			if not preload("res://scripts/equipment_motion.gd").overlap(mast,item.shape,load_at(to)*item.transform,ignored).is_empty():
				return false
	var motion := global_basis.inverse()*(to.origin-global_position)
	var yaw := (global_basis.inverse()*to.basis).get_euler().y
	var direction := 1.0 if motion.x>=0 else -1.0
	# Suppress sub-millimetre basis noise during in-place turns and
	# side travel. A sign flip would reverse all four wheels.
	if absf(motion.x)<.00001:
		motion.x = 0
		direction = signf(next-travel)
	if absf(motion.z)<.00001:motion.z = 0
	steer = 0.0 if motion.z==0 else clampf(-atan2(motion.z*direction,motion.x*direction),-PI/2,PI/2)
	roll -= direction*(motion.length()+absf(yaw)*.88)/.11
	travel = next
	_stand(to)
	game.player.global_position = _feet
	game.player.rotate_y(yaw)
	_place_player()
	locked = away and parked()
	pose()
	if mast.trip.active():mast.trip.pose()
	return true

# The temporary GLB has no material slots. Keep the exported normals and
# classify whole triangles so the finish never interpolates across a rim.
static var castings := {}
static func _casting(part: MeshInstance3D) -> Mesh:
	if castings.has(part.name):return castings[part.name]
	var number := int(str(part.name).substr(3,3))
	var coat: Color = Kit.color("graphite")
	var steel: Color = Kit.color("steel")
	var arrays := part.mesh.surface_get_arrays(0)
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var normals: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
	var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	tool.set_material(Kit.material())
	for i in range(0,indices.size(),3):
		var a := points[indices[i]]
		var b := points[indices[i+1]]
		var c := points[indices[i+2]]
		var n := (c-a).cross(b-a).normalized()
		var centre := (a+b+c)/3
		tool.set_color(steel if _machined(number,centre,n) else coat)
		for j in range(i,i+3):
			tool.set_normal(normals[indices[j]])
			tool.add_vertex(points[indices[j]])
	tool.index()
	castings[part.name] = tool.commit()
	return castings[part.name]

static func _machined(number: int, p: Vector3, n: Vector3) -> bool:
	match number:
		164:return true # Ground hanging ball.
		160,161:
			var angle := deg_to_rad(225 if number==161 else (145 if p.x<0 else 305))
			var radial := Vector3(cos(angle),0,-sin(angle))
			return absf(radial.dot(p)-.34)<.025 and Vector2(radial.dot(p)-.34,p.y+1.50).length()<.025
		169:return n.y<-.99 and absf(p.y+.86)<.001
		170:return absf(n.x)>.99 or Vector2(p.y+1.07,p.z).length()<.201
		171:return absf(n.x)>.99 and p.x>.299 or Vector2(absf(p.z)-.36,minf(absf(p.y+.80),absf(p.y+1.16))).length()<.019
		174:return Vector2(p.y+.925,p.z+.05).length()<.015 or (p.y< -1.04 and Vector2(p.x-.205,absf(p.z)-.045).length()<.011)
	return false
