extends RefCounted
## Shop lifts only. Models are in the local frames of the actual carriers.
## One surface per GLB through the same loader and finish as the storage kit.
const Kit = preload("res://scripts/rig_kit.gd")
const Distance = preload("res://scripts/lift_distance.gd")
static var _fixed := {}

static func mount(parent: Node3D, part: String) -> MeshInstance3D:
	var model := "lift_"+part
	var node := Kit.add(parent,model,model)
	if part in ["side","rear"]:Distance.attach(node.mesh,part,parent.get_parent())
	return node

static func fit(node: MeshInstance3D, part: String) -> void:
	var model := "lift_"+part
	node.mesh = Kit.mesh(model,model)
	node.material_override = null

## The Blender assembly includes both fixed landing treads. Keep the game's
## original mesh nodes on the landing solids, with each tread in its own frame.
static func landings(world: Node3D, lift: Node3D) -> void:
	var side: String = lift.lift_name
	var fixed: MeshInstance3D = lift.get_node("lift_"+side+"_fixed")
	var pads: Array[MeshInstance3D] = []
	for level in ["8.4","20.6"]:
		pads.append(world.pieces["lift_"+side+"_"+level+"_landing_floor"].visual)
	if not _fixed.has(side):
		var frames := [Vector3.ZERO]
		var bounds := []
		for pad in pads:
			var centre := pad.global_position-lift.global_position
			frames.append(centre)
			bounds.append(AABB(centre-pad.mesh.size/2,pad.mesh.size).grow(.001))
		var data := fixed.mesh.surface_get_arrays(0)
		var vertices: PackedVector3Array = data[Mesh.ARRAY_VERTEX]
		var indices: PackedInt32Array = data[Mesh.ARRAY_INDEX]
		var sets := [PackedInt32Array(),PackedInt32Array(),PackedInt32Array()]
		for i in range(0,indices.size(),3):
			var mid := (vertices[indices[i]]+vertices[indices[i+1]]+vertices[indices[i+2]])/3
			var slot := 1 if bounds[0].has_point(mid) else 2 if bounds[1].has_point(mid) else 0
			for j in 3:sets[slot].append(indices[i+j])
		var pieces := []
		for slot in sets.size():
			var surface := SurfaceTool.new()
			surface.begin(Mesh.PRIMITIVE_TRIANGLES)
			surface.set_material(Kit.material())
			for index in sets[slot]:
				surface.set_normal(data[Mesh.ARRAY_NORMAL][index])
				surface.set_color(data[Mesh.ARRAY_COLOR][index])
				surface.add_vertex(vertices[index]-frames[slot])
			surface.index()
			pieces.append(surface.commit())
		_fixed[side]=pieces
	fixed.mesh=_fixed[side][0]
	Distance.attach(fixed.mesh,"fixed",lift)
	for i in pads.size():
		pads[i].mesh=_fixed[side][i+1]
		pads[i].material_override=null

## Hanging cable carrier in the back channel. The fixed leg ends at the
## mid-height feed. The bend rises half as fast as the motor, so the length
## from feed to terminal remains constant even on the last telescoping stroke.
const FEED := 10.15
const RADIUS := .018
const PITCH := .05
const LINKS := 204
var chains: Array[MultiMeshInstance3D] = []
var fine: Array[MultiMesh] = []
var plain: Array[MultiMesh] = []
var _last := -1.0

func install(lift: Node3D) -> void:
	mount(lift,lift.lift_name+"_fixed")
	Distance.attach(mount(lift.deck,lift.lift_name+"_car").mesh,"car",lift)
	var link := BoxMesh.new()
	link.size=Vector3(.016,.046,.016)
	var paint := StandardMaterial3D.new()
	paint.albedo_color=Color("24282d")
	paint.roughness=.58
	link.material=paint
	for i in lift._guide_carriages.size():
		Distance.attach(mount(lift._guide_carriages[i],lift.lift_name+"_carriage_"+str(i)).mesh,"shoe",lift,i)
		var guide: Array = lift.layout_options.guide_positions[i]
		var chain := MultiMeshInstance3D.new()
		chain.name="CableCarrier"+str(i)
		chain.position=Vector3(guide[0],0,guide[1]+.059)
		chain.rotation.y=PI if guide[0]<0 else 0
		chain.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		# Both guides see the same poses in local space, even on the
		# mirrored mast. Only their distance choices are independent.
		if i:
			chain.multimesh=fine[0]
			lift.add_child(chain)
			chains.append(chain)
			fine.append(fine[0])
			plain.append(plain[0])
			continue
		chain.multimesh=MultiMesh.new()
		chain.multimesh.transform_format=MultiMesh.TRANSFORM_3D
		chain.multimesh.mesh=link
		chain.multimesh.instance_count=LINKS
		lift.add_child(chain)
		chains.append(chain)
		fine.append(chain.multimesh)
		var strip := MultiMesh.new()
		strip.transform_format=MultiMesh.TRANSFORM_3D
		strip.mesh=link
		strip.instance_count=3
		plain.append(strip)

func detail(eye: Vector3) -> void:
	for i in chains.size():
		var chain := chains[i]
		var local := chain.to_local(eye)
		var y := clampf(local.y,(_last+.063+FEED+PI*RADIUS-LINKS*PITCH)/2-RADIUS,maxf(FEED,_last+.063))
		var distance := local.distance_to(Vector3.UP*y)
		if distance>12.25 and chain.multimesh!=plain[i]:chain.multimesh=plain[i]
		elif distance<12 and chain.multimesh!=fine[i]:chain.multimesh=fine[i]

static func _pin(i: int, shoe: float) -> Vector3:
	var terminal := shoe+.063
	var bend := (terminal+FEED+PI*RADIUS-LINKS*PITCH)/2
	var t := i*PITCH-(FEED-bend)
	var angle := clampf(t/RADIUS,0,PI)
	var straight := maxf(maxf(-t,t-PI*RADIUS),0)
	return Vector3(-RADIUS*cos(angle),bend-RADIUS*sin(angle)+straight,0)

static func link_pose(i: int, shoe: float) -> Transform3D:
	# Use the chord between pins at the return bend. A full straight
	# link tangent to the curve would project through the channel walls.
	var a := _pin(i,shoe)
	var b := _pin(i+1,shoe)
	var y := (b-a).normalized()
	return Transform3D(Basis(y.cross(Vector3.BACK),(b-a)/PITCH,Vector3.BACK),(a+b)/2)

static func _return_start(shoe: float) -> float:
	return (FEED-shoe-.063-PI*RADIUS+LINKS*PITCH)/2

static func _straight_or_bend(i: int, shoe: float, start: float) -> Transform3D:
	if (i+1)*PITCH<=start:
		return Transform3D(Basis(Vector3.LEFT,Vector3.DOWN,Vector3.BACK),Vector3(-RADIUS,FEED-(i+.5)*PITCH,0))
	if i*PITCH>=start+PI*RADIUS:
		return Transform3D(Basis.IDENTITY,Vector3(RADIUS,shoe+.063-(LINKS-i-.5)*PITCH,0))
	return link_pose(i,shoe)

func follow(shoe: float) -> void:
	if shoe==_last:return
	var start := _return_start(shoe)
	# Leave links on the fixed leg alone. On descent include those that
	# have just come round the bend and must straighten one last time.
	var first := 0 if _last<0 else floori(minf(start,_return_start(_last))/PITCH)
	_last=shoe
	for i in range(first,LINKS):
		fine[0].set_instance_transform(i,_straight_or_bend(i,shoe,start))
	var bottom := FEED-start-RADIUS
	var links := plain[0]
	for i in 2:
		var end := _pin(i*LINKS,shoe)
		var origin := Vector3(end.x,(end.y+bottom)/2,0)
		links.set_instance_transform(i,Transform3D(Basis.from_scale(Vector3(1,(end.y-bottom)/.046,1)),origin))
	links.set_instance_transform(2,Transform3D(Basis.from_scale(Vector3(2.25,.35,1)),Vector3.UP*(bottom+.008)))
