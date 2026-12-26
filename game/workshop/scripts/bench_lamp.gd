extends Node3D
## A workbench's work lamp: a sprung arm on the post it shares with the bench it
## meets, its head out over the worker, above head height. On while work hangs on the
## bench, turned to it (work_stands.gd). It stands clear of what hangs there
## and of everything lowered onto it, and stops no part, hand or look.
const Bench = preload("res://scripts/workshop_world.gd")
const RigBuilder = preload("res://scripts/rig_builder.gd")
## From the bench's middle at floor level, metres; x is on the side of the other bench.
const FOOT = Vector3(1.30,.8,-.33)
const SHOULDER = Vector3(1.30,2.0,-.33)
const ELBOW = Vector3(1.24,2.84,.35)
## So high that a flat face shows the worker its reflection above the work, not on it.
const HEAD = Vector3(1.05,2.72,1.1)
const GLASS = .042  # The lens, in front of the head's joint.
const TINT = Color("fff1dc")
## What lands on work AWAY metres off that faces the lamp; the hall's own lamps give about 1.
const LIGHT = 1.8
const AWAY = 1.8
const REACH = 4.0
const SPREAD = 28.0
static var _meshes := {}
static var _glass: Array[StandardMaterial3D] = []
var arm := MeshInstance3D.new()
var head := MeshInstance3D.new()
var lens := MeshInstance3D.new()
var light := SpotLight3D.new()

## `side`: 1 at the bench's east end, -1 at its west.
func setup(bench: Dictionary, side: int) -> void:
	name = "Lamp_"+str(bench.id)
	position = Vector3((bench.x0+bench.x1)/2,bench.get("floor",0.0),(bench.z0+bench.z1)/2)
	arm.mesh = _arm(side);add_child(arm)
	if side == 1:
		var post := MeshInstance3D.new();post.mesh = _post();add_child(post)
	head.mesh = _head();head.position = HEAD*Vector3(side,1,1);add_child(head)
	lens.mesh = _turned([Vector2(-GLASS,.103),Vector2(-GLASS,0)]);head.add_child(lens)
	for part: MeshInstance3D in find_children("*","MeshInstance3D",true,false):part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	light.position.z = -GLASS
	light.light_color = TINT;light.shadow_enabled = false
	light.spot_range = REACH;light.spot_attenuation = 2.0
	light.light_specular = .45;light.spot_angle = SPREAD;light.spot_angle_attenuation = 1.0
	light.light_energy = LIGHT*AWAY*AWAY/pow(1-pow(AWAY/REACH,4),2)
	head.add_child(light)
	shine([])

## Lights the work at these world points, or goes out when there is none.
func shine(work: Array) -> void:
	light.visible = not work.is_empty()
	lens.material_override = _lens(light.visible)
	var way := Vector3.ZERO
	for at: Vector3 in work:way += (at-head.global_position).normalized()
	if work.is_empty():way = Vector3(-signf(head.position.x)*.6,-1,-.7)
	head.basis = Basis.looking_at(way)

static func _lens(on: bool) -> StandardMaterial3D:
	if _glass.is_empty():
		for lit in 2:
			var glass := StandardMaterial3D.new();_glass.append(glass)
			glass.albedo_color = Color("c9cfd2");glass.roughness = .25
			glass.emission_enabled = lit == 1;glass.emission = TINT;glass.emission_energy_multiplier = 1.6
	return _glass[int(on)]

static func _head() -> ArrayMesh:
	if not _meshes.has("head"):
		_meshes.head = _joined({
			"Safety orange":[[_turned([Vector2(.105,.034),Vector2(.098,.046),Vector2(.035,.058),Vector2(-.022,.108),Vector2(-.05,.114)]),Transform3D.IDENTITY]],
			"Gunmetal":[[_turned([Vector2(-.05,.114),Vector2(-.054,.112),Vector2(-.054,.103),Vector2(-GLASS,.103)]),Transform3D.IDENTITY],
				[_bar(Vector3(0,0,.145),Vector3(0,0,.105),.030),Transform3D.IDENTITY],
				[_bar(Vector3(0,0,.139),Vector3(0,0,.133),.040),Transform3D.IDENTITY],
				[_bar(Vector3(0,0,.124),Vector3(0,0,.118),.040),Transform3D.IDENTITY]],
			"Tool steel":[[_bar(Vector3(-.075,0,.03),Vector3(.075,0,.03),.011),Transform3D.IDENTITY]]})
	return _meshes.head

## The post on its foot, one for both benches: the west one's.
static func _post() -> ArrayMesh:
	if not _meshes.has("post"):
		var bolts := [];var up := Vector3.UP
		for x in [-.035,.035]:
			for z in [-.045,.045]:bolts.append([_bar(FOOT+Vector3(x,.028,z),FOOT+Vector3(x,.037,z),.008,6),Transform3D.IDENTITY])
		_meshes.post = _joined({"Tool steel":bolts,"Gunmetal":[[_bar(FOOT+up*.028,SHOULDER,.019),Transform3D.IDENTITY]],
			"Safety orange":[[RigBuilder.plain_box(Vector3(.10,.028,.12)),Transform3D(Basis.IDENTITY,FOOT+up*.014)],
				[_bar(FOOT+up*.028,FOOT+up*.12,.027),Transform3D.IDENTITY]]})
	return _meshes.post

## Two sprung arms and the fork the head swings in.
static func _arm(side: int) -> ArrayMesh:
	if not _meshes.has(side):
		var by := Vector3(side,1,1)
		var shoulder := SHOULDER*by;var elbow := ELBOW*by;var tip := HEAD*by
		var neck := tip+Vector3(0,.13,0)
		var dark := [];var steel := [];var paint := []
		var put := func(list: Array, mesh: Mesh, xf := Transform3D.IDENTITY):list.append([mesh,xf])
		for run in [[shoulder,elbow],[elbow,neck]]:
			var along: Vector3 = (run[1]-run[0]).normalized()
			var across := along.cross(Vector3.UP).normalized()
			var over := across.cross(along).normalized()*.022
			for lift: Vector3 in [over,-over]:put.call(dark,_bar(run[0]+lift,run[1]+lift,.0085,12))
			put.call(steel,_bar(run[0]-across*.034,run[0]+across*.034,.024))
			put.call(paint,_bar(run[0]-across*.022,run[0]+across*.022,.040))
			# The spring that carries the arm, between its two bars.
			var spring := Basis(across,across.cross(along),-along)
			put.call(steel,RigBuilder.coil_mesh(.26,.012,.0028,26,8,5),Transform3D(spring,run[0]+along*.07))
		put.call(paint,_bar(neck+Vector3.LEFT*.024,neck+Vector3.RIGHT*.024,.030))
		# The fork: down from the last joint to the pin through the head.
		put.call(dark,_bar(neck,tip+Vector3.UP*.118,.012))
		_meshes[side] = _joined({"Safety orange":paint,"Gunmetal":dark,"Tool steel":steel})
	return _meshes[side]

static func _bar(from: Vector3, to: Vector3, radius: float, sides := 20) -> ArrayMesh:
	var length := from.distance_to(to);var way := (to-from)/length
	var up := Vector3.RIGHT if absf(way.y) > .9 else Vector3.UP
	return _turned([Vector2(length,0),Vector2(length,radius),Vector2(0,radius),Vector2(0,0)],sides,Transform3D(Basis.looking_at(-way,up),from))

## A profile of (z, radius) turned about Z, drawn from the back to the front.
static func _turned(profile: Array, sides := 28, xf := Transform3D.IDENTITY) -> ArrayMesh:
	var tool := SurfaceTool.new();tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in profile.size()-1:
		var a: Vector2 = profile[i];var b: Vector2 = profile[i+1]
		var slope := Vector2(b.y-a.y,a.x-b.x).normalized()  # (z, outward)
		for n in sides:
			var corners := []
			for pick in [[a,n],[b,n],[b,n+1],[a,n+1]]:
				var turn := Vector3(cos(TAU*pick[1]/sides),sin(TAU*pick[1]/sides),0)
				corners.append([xf*(turn*pick[0].y+Vector3.BACK*pick[0].x),(xf.basis*(turn*slope.y+Vector3.BACK*slope.x)).normalized()])
			for c in [0,2,1,0,3,2]:tool.set_normal(corners[c][1]);tool.add_vertex(corners[c][0])
	tool.index()
	return tool.commit()

## One surface a finish, in the bench's own paints.
static func _joined(groups: Dictionary) -> ArrayMesh:
	var paints := {};var model := Bench.BENCH.instantiate()
	for node: MeshInstance3D in model.find_children("*","MeshInstance3D"):
		for i in node.mesh.get_surface_count():paints[node.mesh.surface_get_material(i).resource_name] = node.mesh.surface_get_material(i)
	model.free()
	var out := ArrayMesh.new()
	for paint in groups:
		var tool := SurfaceTool.new();tool.begin(Mesh.PRIMITIVE_TRIANGLES)
		for part in groups[paint]:
			var arrays: Array = part[0].surface_get_arrays(0);var kept := [];kept.resize(Mesh.ARRAY_MAX)
			for field in [Mesh.ARRAY_VERTEX,Mesh.ARRAY_NORMAL,Mesh.ARRAY_INDEX]:kept[field] = arrays[field]
			var bare := ArrayMesh.new();bare.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,kept)
			tool.append_from(bare,0,part[1])
		tool.commit(out);out.surface_set_material(out.get_surface_count()-1,paints[paint])
	return out
