extends "res://scripts/rig_builder.gd"
## All parts sit inside the original 600 mm square pier. Front is -Z.
func build() -> ArrayMesh:
	_mast()
	return baked_mesh()

## A threaded shaft. Encode turns at the corners so interpolated phase
## follows the helix without a seam, even on the last facet. A negative
## second UV height distinguishes the thread from plain steel end caps.
func _screw(x: float, z: float, bottom: float, top: float, radius: float, pitch: float) -> void:
	var mesh := _tube_mesh(top-bottom,radius,12)
	var arrays := mesh.surface_get_arrays(0)
	var uv: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
	var extents: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV2]
	var normals: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
	for i in uv.size():
		if absf(normals[i].y)>.5:continue
		var turn: float = uv[i].x/(TAU*radius)
		if turn<-.49 and normals[i].z>0:turn+=1
		uv[i].y = uv[i].y/pitch-turn
		extents[i].y = -1
	arrays[Mesh.ARRAY_TEX_UV] = uv
	arrays[Mesh.ARRAY_TEX_UV2] = extents
	var thread := ArrayMesh.new()
	thread.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	_add("screw",thread,Transform3D(Basis.IDENTITY,Vector3(x,(bottom+top)/2,z)))

func _mast() -> void:
	# Front face is -Z. The keyway and pipes sit between the outer cheeks.
	block("spine",Vector3(0,0,.123),Vector3(.6,10.5,.354),"frame","base")
	for side in [-1,1]:
		block("cheek",Vector3(side*.276,0,-.177),Vector3(.048,10.5,.246),"frame","spine")
		block("runner",Vector3(side*.227,0,-.091),Vector3(.050,10.49,.074),"metal","spine")
		for x in [.146,.183]:
			tube("line",Vector3(x*side,-4.94,-.161),Vector3(x*side,5,-.161),.017,"pad","spine")
		for y in [-4.27,-2.60,-1.0,.6,2.2,3.8]:
			block("clip",Vector3(side*.165,y,-.120),Vector3(.078,.048,.132),"screw","spine")
		gusset("web",Vector3(side*.212,-4.69,-.054),Vector3.FORWARD,Vector3.UP,.22,.40,.026,"frame","cap")
	for y in [-4.82,5.12]:
		box("cap",Vector3(0,y,-.177),Vector3(.504,.26,.198),"foundation","spine")
		for x in [-.176,.176]:bolt(Vector3(x,y,-.276),Vector3.FORWARD,1.8)
	_screw(0,-.172,-4.69,4.99,.083,.041)
	for y in [-3.63,-3.06]:
		tube("nut",Vector3(0,y-.06,-.172),Vector3(0,y+.06,-.172),.113,"bronze","slide",12)
	var cover := Geometry.box(Vector3(.48,.51,.246),.012,{"2-":[{"rect":Rect2(-.21,-.225,.42,.45),"depth":.003}]})
	_add("moving",cover,Transform3D(Basis.IDENTITY,Vector3(0,-3.345,-.177)))

## Hinge steel, header channels and the two moving tie rods.
## The access controller owns the entire swept space above the bearing.
func support(id: String, size: Vector3) -> ArrayMesh:
	var half := size/2
	if id.ends_with("_tie_member"):
		tube("rod",Vector3.LEFT*(half.x-.135),Vector3.RIGHT*(half.x-.135),.027,"frame","socket")
		for s in [-1,1]:
			var end: Vector3 = Vector3.RIGHT*s
			tube("socket",end*(half.x-.155),end*(half.x-.08),.040,"metal","eye")
			block("eye",end*(half.x-.04),Vector3.ONE*.08,"foundation","mast")
		return baked_mesh()
	if size.y>1:
		var wall := .023
		for s in [-1,1]:
			block("flange",Vector3.BACK*s*(half.z-wall/2),Vector3(size.x,size.y,wall),"frame","foot")
			block("rib",Vector3.RIGHT*s*(half.x-.034),Vector3(.018,size.y-.136,size.z-2*wall),"frame","foot")
			block("cap",Vector3.UP*s*(half.y-.034),Vector3(size.x,.068,size.z-2*wall),"foundation","flange")
		for h in range(4,int(size.y),4):
			block("diaphragm",Vector3.UP*(h-half.y),Vector3(size.x,.025,size.z-2*wall),"screw","rib")
		return baked_mesh()
	# Local X along the support, with the free end at -X.
	var axis := size.max_axis_index()
	var span_x := size[axis]
	var width := size[2-axis]
	var frame := Basis(Vector3.UP,-PI/2) if axis==2 else Basis.IDENTITY
	var pivot := id.ends_with("_arm")
	var reach := .24 if pivot else 0.0
	var length := span_x-reach
	var depth := half.y-.022
	for s in [-1,1]:
		block("flange",frame*Vector3(reach/2,s*(half.y-.011),0),Vector3(length,.022,width),"frame","web",frame)
		block("plate",frame*Vector3(reach/2+s*(length/2-.014),0,0),Vector3(.028,depth*2,width),"foundation","web",frame)
		var z: float = s*width*.32
		gusset("knee",frame*Vector3(span_x/2-.028,depth,z),frame*Vector3.LEFT,Vector3.DOWN,.28,depth*2,.012,"frame","plate")
	block("web",frame*Vector3(reach/2,0,0),Vector3(length-.056,depth*2,.022),"frame","plate",frame)
	if pivot:
		var hub := frame*Vector3(.12-span_x/2,0,0)
		block("neck",hub+frame.x*.091,Vector3(.058,.176,.136),"foundation","web",frame)
		tube("housing",hub-Vector3.UP*(half.y-.02),hub+Vector3.UP*(half.y-.04),.116,"foundation","neck",12)
		tube("race",hub+Vector3.UP*(half.y-.04),hub+Vector3.UP*half.y,.102,"metal","housing",12)
		tube("pin",hub-Vector3.UP*half.y,hub-Vector3.UP*(half.y-.02),.12,"bronze","housing",12)
	return baked_mesh()
