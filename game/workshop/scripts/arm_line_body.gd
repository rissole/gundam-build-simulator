extends RefCounted
## Stations are measured from the upper end, in the frame of the forearm.
## The short hoses use the fixed bone frame and retain their two socket stubs.
const Kit = preload("res://scripts/rig_kit.gd")
var samples: Array
var coils := []
var full := []

func _init() -> void:
	samples = JSON.parse_string(FileAccess.get_file_as_string("res://assets/arms/elbow-travel.json"))
	for i in 7:
		var points := path(i,0)
		full.append(body(points,i))
		if i<3:
			var pitch := .045 if i==0 else .029
			var radius := sqrt(pow(4.65/4,2)-pitch*pitch)/TAU
			points.clear()
			for j in 193:
				var a := TAU*j/48
				points.append(Vector3(radius*cos(a),pitch*(j/48.0-2),radius*sin(a)))
			coils.append(body(points,i))
		else:coils.append(full[i])

func path(i: int, angle: float) -> PackedVector3Array:
	var line := PackedVector3Array()
	var a: Array = samples[floori(angle)].paths[i]
	var b: Array = samples[ceili(angle)].paths[i]
	for j in a.size():
		var p: Array = a[j]
		var q: Array = b[j]
		line.append(Vector3(p[0],p[1],p[2]).lerp(Vector3(q[0],q[1],q[2]),angle-floorf(angle)))
	return line

func travel(i: int, angle: float) -> float:
	return lerpf(samples[floori(angle)].pins[i],samples[ceili(angle)].pins[i],angle-floorf(angle))-samples[0].pins[i]

static func body(points: PackedVector3Array, i: int) -> ArrayMesh:
	var radii := [.020,.012,.012,.011,.011,.011,.011]
	var colour := Color(["191f25","526379","343941","20292f","20292f","20292f","20292f"][i],.8)
	var vertices := PackedVector3Array()
	var normals := PackedVector3Array()
	var indices := PackedInt32Array()
	var colours := PackedColorArray()
	var u := Vector3.ZERO
	for j in points.size():
		var axis := (points[mini(j+1,points.size()-1)]-points[maxi(j-1,0)]).normalized()
		if j==0:u = axis.cross(Vector3.RIGHT if absf(axis.x)<.9 else Vector3.UP)
		u = (u-axis*u.dot(axis)).normalized()
		var v := axis.cross(u)
		for k in 10:
			var n := u*cos(TAU*k/10)+v*sin(TAU*k/10)
			vertices.append(points[j]+n*float(radii[i]))
			normals.append(n)
			colours.append(colour)
			if j:
				var a := j*10+k
				var b := j*10+(k+1)%10
				indices.append_array([a-10,b,b-10,a-10,a,b])
	var data := []
	data.resize(Mesh.ARRAY_MAX)
	data[Mesh.ARRAY_VERTEX] = vertices
	data[Mesh.ARRAY_NORMAL] = normals
	data[Mesh.ARRAY_COLOR] = colours
	data[Mesh.ARRAY_INDEX] = indices
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,data)
	mesh.surface_set_material(0,Kit.material())
	return mesh

# The pressure pin sets the strip payout. Preserve the strip section while
# the wound diameter decreases, including the longer second installed tab.
func spring(side: int, angle: float) -> ArrayMesh:
	var x := .5351584-.04*side+travel(1,angle)
	var radius := sqrt(.01575**2-(.536-x)*.00025/PI)
	var z := radius-.013
	var shape := preload("res://scripts/rig_kit_shape.gd").new()
	shape.frame = Transform3D(Basis(Vector3.BACK,PI*side),Vector3(0,-3.579-.168*side,0))
	shape.rod(Vector3(.581,-.013,.395),Vector3(.581,-.013,.409),radius,"steel",32)
	shape.box(Transform3D(Basis.IDENTITY,Vector3((.593+x)/2,z-.000125,.402)),Vector3(.569-x,.00025,.014),"steel")
	shape.box(Transform3D(Basis.IDENTITY,Vector3(x+.012125,(z-.005)/2,.402)),Vector3(.00025,z+.005,.014),"steel")
	var mesh := shape.tool.commit()
	mesh.surface_set_material(0,Kit.material())
	return mesh
