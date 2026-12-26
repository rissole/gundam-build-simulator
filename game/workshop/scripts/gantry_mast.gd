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
		block("runner",Vector3(side*.227,0,-.091),Vector3(.050,10.5,.074),"metal","spine")
		for x in [.146,.183]:
			tube("line",Vector3(x*side,-4.95,-.161),Vector3(x*side,5,-.161),.017,"pad","spine")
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
