extends Node3D
## All rests in mast space. The import roots already include the mounting offsets.
const Kit = preload("res://scripts/rig_kit.gd")
const RUN := 1.0264
var parts := {}
var rest := {}
var feelers: MeshInstance3D

func build(mast: Node3D) -> void:
	_import("hand_bench_rails",mast)
	_import("kneeling_mat",mast).position = Vector3(1.4,0,-3.7)
	_import("hand_bench",self)
	for suffix in ["slots","under","side_arm","front_post","finger_post","lifting_head"]:
		_import("hand_bench_"+suffix,parts.Bench)
	# Only the two nylon length feelers telescope. The outer fork, jaws
	# and sleeve bearings keep their machined positions throughout feed.
	var path := "hand-bench/hand_bench_finger_post"
	parts.Fork_Out.mesh = Kit.mesh(path,"Fork_Out",["nylon"])
	feelers = Kit.add(parts.Fork_Out,path,"Fork_Out",Transform3D.IDENTITY,
		["yellow","steel","bronze","graphite"],{"nylon":"grip"})
	feelers.name = "LengthFeelers"
	parts.Head_Base.reparent(parts.Bridge)
	parts.Head_Base.transform = Transform3D.IDENTITY

func _import(id: String, parent: Node3D) -> Node3D:
	var path := "hand-bench/"+id
	var scene: Node3D = load(Kit.DIR+path+".glb").instantiate()
	parent.add_child(scene)
	for mesh in scene.find_children("*","MeshInstance3D",true,false):
		var key := str(mesh.name)
		var single := Kit.mesh(path,key,[],{"nylon":"grip"})
		mesh.mesh = _flex(mesh.mesh,single) if mesh.mesh.get_blend_shape_count() else single
		parts[key] = mesh
		rest[key] = mesh.position
	return scene

## The kit folds surfaces in source order. Keep the matching shape keys for
## the coiled air hose and the two jaws of each pilot in that same order.
func _flex(source: ArrayMesh, single: ArrayMesh) -> ArrayMesh:
	var result := ArrayMesh.new()
	result.blend_shape_mode = source.blend_shape_mode
	result.add_blend_shape("Drawn")
	var shape := []
	shape.resize(Mesh.ARRAY_MAX)
	for attr in [Mesh.ARRAY_VERTEX,Mesh.ARRAY_NORMAL]:
		var all := PackedVector3Array()
		for i in source.get_surface_count():
			all.append_array(source.surface_get_blend_shape_arrays(i)[0][attr])
		shape[attr] = all
	result.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,single.surface_get_arrays(0),[shape])
	result.surface_set_material(0,Kit.material())
	return result

func shift(key: String, delta: Vector3) -> void:
	parts[key].position = rest[key]+delta

func pose(s: Dictionary, held: String) -> void:
	var pushing := held=="bar"
	parts.Bail.rotation.x = deg_to_rad(30) if pushing else 0
	shift("Latch",Vector3.UP*(.045 if pushing or s.away not in [0.0,2.3] else 0.0))
	var across := float(s.bridge)
	var sliding := held in ["bridge","far_bridge"]
	var free := sliding or across not in [0.0,RUN]
	shift("Bridge",Vector3.BACK*across)
	for side in ["L","R"]:
		parts["Brake_"+side].rotation.x = deg_to_rad(4) if pushing else 0
		for end in ["F","B"]:
			parts["Wheel_"+end+side].rotation.x = (2.3-s.away)/.098
			parts["Roller_"+end+side].rotation.x = across/.0505
		parts["Trigger_"+side].rotation.x = deg_to_rad(-9) if sliding else 0
		shift("Track_Pin_"+side,Vector3.RIGHT*(.045 if side=="L" else -.045)*float(free))
		parts["Arm_"+side].position.y = s[side]
	for key in ["Lift_2","Lift_3","Lift_4","Spider"]:
		shift(key,Vector3.UP*s.lift*.25)
	parts.Front_Post.position.x = s.front
	shift("Front_Grip",Vector3.UP*.01*float(held=="front"))
	shift("Front_Pin",Vector3.UP*.012*float(held=="front" or s.front not in [.06,.68]))
	_finger(s,held)
	_head(s,held)

func select_length(short: bool, selected: bool) -> void:
	shift("Fork_Out",Vector3.RIGHT*(.0312 if short else 0.0))
	# Retract to 22 mm projection from the 20 mm shoulder.
	feelers.scale.z = .022/.172 if selected else 1.0
	feelers.position.z = .020*(1-feelers.scale.z)

func _finger(s: Dictionary, held: String) -> void:
	parts.Finger_Post.position.x = s.post
	parts.Post_Lever.rotation.z = deg_to_rad(35) if held=="post" else 0
	shift("Place_Pin",Vector3.UP*.016*float(held=="post" or s.post not in [-.30,.62]))
	shift("Carriage",Vector3.UP*(s.row-.95))
	shift("Row_Trigger",Vector3.FORWARD*.008*float(held=="row"))
	for i in 12:
		var link: MeshInstance3D = parts["Chain_%02d"%i]
		link.visible = s.row+.075+link.position.y+link.mesh.get_aabb().end.y<=2.2125
	shift("Beam",Vector3.FORWARD*maxf(0,s.feed))
	shift("Ram",Vector3.FORWARD*minf(0,s.feed))
	parts.Bar.rotation.z = s.turn*PI/2
	shift("Hub_Pin",Vector3.DOWN*.012*float(held=="hub" or s.turn not in [0.0,1.0]))

func _head(s: Dictionary, held: String) -> void:
	parts.Coil.set_blend_shape_value(0,s.bridge/RUN)
	shift("Feeler",Vector3.FORWARD*.008*float(s.bridge>0))
	shift("Rise",Vector3.UP*s.head)
	var pull := float(held=="up")-float(held=="down")
	parts.Rocker.rotation.x = deg_to_rad(-15)*pull
	shift("Cord_Up",Vector3.DOWN*.0134*pull)
	shift("Cord_Down",Vector3.UP*.0134*pull)
	var squeeze := float(held=="shoes")
	parts.Squeeze.rotation.x = deg_to_rad(10.7)*squeeze
	shift("Link",Vector3.BACK*.0045*squeeze)
	shift("Handle_Pin",Vector3.UP*.01*float(held=="shoes" or s.open not in [0.0,1.0]))
	var angle: float = s.open*PI/2
	parts.Leg_L.rotation.y = angle
	parts.Leg_R.rotation.y = -angle
	# While the cross-slide drives the shoes the manual grip idles on
	# its hub. Keep it aft so it clears the parked finger post.
	parts.Grip.rotation.y = angle if s.away>0 else 0.0
	parts.Trip.rotation.y = -angle
	shift("Slide",Vector3.FORWARD*.046*(1+tan(angle-PI/4)))
	shift("Trip_Rollers",Vector3.LEFT*.003*float(s.open not in [0.0,1.0]))
	var draw := clampf((s.open-.45)/.5,0,1)
	for key in ["Pilot_FL","Pilot_FR","Pilot_BL","Pilot_BR"]:
		shift(key,Vector3.UP*.018*draw)
		parts[key].set_blend_shape_value(0,draw)

# Once the palm shoes are parked, slide the left column out on the
# sill and header. Retract past the fingertips to reopen the east walk.
const OUTSET := .43
var outrigger: MeshInstance3D
var ways: MeshInstance3D
var fixed_frame: ArrayMesh
var original: ArrayMesh

func clear_fingers(out: bool, away: float) -> float:
	var slide := OUTSET*(1-smoothstep(1.35,1.95,away)) if out else 0.0
	if out and not outrigger:_split_column()
	if not outrigger:return slide
	if outrigger.visible!=out:
		parts.Bench.mesh = fixed_frame if out else original
		outrigger.visible = out
	if outrigger.position.x== -slide:return slide
	outrigger.position.x = -slide
	ways.visible = slide>0
	if slide>0:ways.scale.x = slide/OUTSET
	for key in ["Arm_L","Chain_L"]:
		parts[key].position.x = rest[key].x-slide
	return slide

func _split_column() -> void:
	# The casting is one imported node. Separate the front left post and
	# its gussets between the sill and the underside of the roller channel.
	original = parts.Bench.mesh
	var arrays: Array = original.surface_get_arrays(0)
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var ids: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	var fixed := PackedInt32Array()
	var post := PackedInt32Array()
	# Include the end caps and fillets by connectivity across split normals.
	var links := {}
	var pending := []
	for i in range(0,ids.size(),3):
		for k in 3:
			var p := points[ids[i+k]]
			if not links.has(p):links[p] = []
			links[p].append(points[ids[i+(k+1)%3]])
			if p.x< -.76 and p.z> -3.26 and p.y>.366 and p.y<2.629:pending.append(p)
	var column := {}
	while not pending.is_empty():
		var p: Vector3 = pending.pop_back()
		if column.has(p):continue
		column[p] = true
		pending.append_array(links[p])
	for index in ids:
		if column.has(points[index]):post.append(index)
		else:fixed.append(index)
	fixed_frame = _section(arrays,fixed)
	outrigger = MeshInstance3D.new()
	outrigger.hide()
	outrigger.name = "LeftColumn"
	outrigger.mesh = _section(arrays,post)
	parts.Bench.add_child(outrigger)
	var slides := preload("res://scripts/rig_kit_shape.gd").new()
	for y in [.325,2.67]:
		slides.box(Transform3D(Basis.IDENTITY,Vector3(-OUTSET*.5,y,-3.03)),Vector3(OUTSET,.08,.1),"slate")
	ways = slides.commit(parts.Bench,"ColumnSlides")
	ways.position.x = -.845
	ways.hide()

func _section(arrays: Array, indices: PackedInt32Array) -> ArrayMesh:
	var mesh := ArrayMesh.new()
	var section := []
	section.resize(Mesh.ARRAY_MAX)
	for slot in [Mesh.ARRAY_VERTEX,Mesh.ARRAY_NORMAL,Mesh.ARRAY_COLOR]:
		section[slot] = arrays[slot].slice(0,0)
	var remap := {}
	for i in indices.size():
		var index := indices[i]
		if not remap.has(index):
			remap[index] = remap.size()
			for slot in [Mesh.ARRAY_VERTEX,Mesh.ARRAY_NORMAL,Mesh.ARRAY_COLOR]:
				section[slot].append(arrays[slot][index])
		indices[i] = remap[index]
	section[Mesh.ARRAY_INDEX] = indices
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,section)
	mesh.surface_set_material(0,Kit.material())
	return mesh
