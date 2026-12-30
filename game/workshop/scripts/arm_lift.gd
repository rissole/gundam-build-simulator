extends RefCounted
## A fall either runs directly down from the block or stays reeved round a
## swivelling guide. Points and cable lengths are in world metres.
const Shape = preload("res://scripts/rig_kit_shape.gd")
const RADIUS := .072
const SEGMENTS := 24
var wheel: MeshInstance3D
var support: MeshInstance3D
var wrap := []
var centre: Vector3
var entry: Vector3
var exit: Vector3

static func line(parent: Node3D, label: String, width := .012) -> MeshInstance3D:
	var shape := Shape.new()
	shape.rod(Vector3.ZERO,Vector3.DOWN,width,"steel")
	return shape.commit(parent,label)

static func span(node: Node3D, a: Vector3, b: Vector3) -> void:
	var d := a.distance_to(b)
	node.visible = d>.00001
	if node.visible:
		var rot := Basis(Quaternion(Vector3.DOWN,a.direction_to(b)))
		node.global_transform = Transform3D(rot.scaled_local(Vector3(1,d,1)),a)

static func near(feet: Vector3, a: Vector3, b: Vector3, margin := .30) -> bool:
	var pair := Geometry3D.get_closest_points_between_segments(feet+Vector3.UP*.25,feet+Vector3.UP*1.50,a,b)
	return pair[0].distance_to(pair[1])<margin

func mount(parent: Node3D, axle: Vector3) -> void:
	centre = axle
	var bracket := Shape.new()
	bracket.rod(axle+Vector3.FORWARD*.44,axle+Vector3.FORWARD*.20,.019,"steel")
	support = line(parent,"AxleArm",.011)
	bracket.commit(parent,"SwivelSupport")
	var disc := Shape.new()
	disc.rod(Vector3.FORWARD*.14,Vector3.FORWARD*.034,.014,"steel")
	for z in [-.028,.028]:
		disc.rod(Vector3.BACK*(z-.006),Vector3.BACK*(z+.006),.085,"ochre",36)
	disc.rod(Vector3.FORWARD*.022,Vector3.BACK*.022,.06,"steel",36)
	wheel = disc.commit(parent,"BeamSheave")
	wheel.position = axle
	span(support,axle+Vector3.FORWARD*.20,axle+Vector3.FORWARD*.14)
	for i in SEGMENTS:
		wrap.append(line(parent,"Groove"))
		wrap.back().hide()

func tangent(point: Vector3, normal: Vector3, sign_angle: float) -> Vector3:
	var ray := point-centre
	return ray.normalized().rotated(normal,sign_angle*acos(RADIUS/ray.length()))*RADIUS

func reeve(first: Node3D, last: Node3D, hook: Vector3, pickup: Vector3) -> void:
	var n := (hook-centre).cross(pickup-centre).normalized()
	var a := tangent(hook,n,-1)
	var b := tangent(pickup,n,1)
	wheel.global_basis = Basis(a.normalized(),n.cross(a.normalized()),n)
	span(support,centre+Vector3.FORWARD*.20,centre-n*.14)
	entry = centre+a
	exit = centre+b
	span(first,hook,entry)
	span(last,exit,pickup)
	var sweep := fposmod(a.signed_angle_to(b,n),TAU)-TAU
	var prior := entry
	for i in SEGMENTS:
		var next := centre+a.rotated(n,sweep*(i+1)/SEGMENTS)
		span(wrap[i],prior,next)
		prior = next

func clear_wrap() -> void:
	for part in wrap:part.hide()

# Two travelling beams carry independent blocks so the first half can
# remain suspended while its mate crosses. Both run on the same rails.
var extension: MeshInstance3D
var bridge: MeshInstance3D
var block: MeshInstance3D
var fall: MeshInstance3D
var sling: MeshInstance3D
var contacts := PackedVector3Array()
var offset: Vector3
var track: float

func travelling(parent: Node3D, lane: int) -> void:
	track = 3.68-.37*lane
	var rail := Shape.new()
	var z := -1.14+.32*lane
	rail.box(Transform3D(Basis.IDENTITY,Vector3(21.9,track+.13,z)),Vector3(6.4,.12,.18),"slate")
	for x in [18.8,25.0]:rail.rod(Vector3(x,track+.19,z),Vector3(x,5.85,z),.025,"steel")
	rail.commit(parent,"ShellRails"+str(lane))
	var beam := Shape.new()
	beam.box(Transform3D(Basis.IDENTITY,Vector3(0,0,z-1)),Vector3(.074,.06,2.10),"yellow")
	beam.box(Transform3D(Basis.IDENTITY,Vector3(0,.05,z)),Vector3(.19,.04,.16),"steel")
	var way := Shape.new()
	way.box(Transform3D(Basis.IDENTITY,Vector3(0,0,-.5)),Vector3(.054,.044,1),"slate")
	extension = way.commit(parent,"Extend"+str(lane))
	bridge = beam.commit(parent,"ShellBridge")
	var head := Shape.new()
	head.box(Transform3D.IDENTITY,Vector3(.13,.14,.14),"gunmetal")
	block = head.commit(parent,"ShellBlock")
	fall = line(parent,"ShellFall",.008)
	sling = MeshInstance3D.new()
	parent.add_child(sling)
	sling.name = "ShellSling"
	park()

func park() -> void:
	bridge.position = Vector3(18.95 if track>3.6 else 24.94,track,0)
	extension.hide()
	block.position = bridge.position+Vector3(0,-.10,-1.36)
	fall.hide()
	sling.hide()

# Clamp onto two actual boundary vertices, selected on the exposed face.
# Keep the cable above the top edge, outboard of already fitted hardware.
func grips(mesh: Mesh, direction: Vector3, across: Vector3, up: Vector3, reach: float) -> void:
	var faces := mesh.get_faces()
	var high := -INF
	var outside := -INF
	for p in faces:
		high = maxf(high,p.dot(up))
		outside = maxf(outside,p.dot(direction))
	contacts.clear()
	for side in [-1,1]:
		var best := -INF
		var point := Vector3.ZERO
		for p in faces:
			if p.dot(direction)<outside-.0001:continue
			var weight: float = side*p.dot(across)+.13*p.dot(up)
			if weight>best:
				best = weight
				point = p
		contacts.append(point)
	offset = (contacts[0]+contacts[1])*.5+direction*reach
	offset += up*(high+.065-offset.dot(up))
	var yoke := Shape.new()
	for p in contacts:
		var jaw := p+direction*reach
		yoke.rod(p,jaw,.013,"ochre")
		yoke.rod(jaw,offset,.009,"rubber")
	sling.mesh = yoke.tool.commit()
	sling.mesh.surface_set_material(0,preload("res://scripts/rig_kit.gd").material())

func carry(at: Transform3D) -> void:
	sling.show()
	sling.global_transform = at
	var hook := at*offset
	bridge.position.x = hook.x
	extension.position = Vector3(hook.x,track,-3.19 if track>3.6 else -2.87)
	extension.visible = hook.z<extension.position.z
	extension.scale.z = maxf(.001,extension.position.z-hook.z)
	block.position = Vector3(hook.x,track-.10,hook.z)
	span(fall,block.position+Vector3.DOWN*.07,hook)

func blocked(at: Transform3D, box: AABB, feet: Vector3) -> bool:
	var hull := at*box
	var closest := Vector3(feet.x,clampf(hull.get_center().y,feet.y,feet.y+1.73),feet.z)
	if hull.grow(.27).has_point(closest):return true
	var tip := at*offset
	if near(feet,tip,Vector3(tip.x,track,tip.z)):return true
	for p in contacts:
		if near(feet,at*p,tip,.34):return true
	return false
