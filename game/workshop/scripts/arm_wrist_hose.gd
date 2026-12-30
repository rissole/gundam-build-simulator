extends RefCounted
## Same stations and tangent arcs as services_fit.hose_route. The moving
## bight pays out both legs, so a radian changes length by 612 + 520 mm.
const CUTS = [2.360,2.505,3.731,3.605]
const LEVEL = [4.339,4.314,4.364,4.389]
const START = [80,68,115,105]
var turn := 0.0
var path := PackedVector3Array()
var length := 0.0

func radial(r: float, angle: float, depth: float) -> Vector3:
	return Vector3(r*cos(angle),-depth,-r*sin(angle))

func rounded(points: Array, radius: float) -> PackedVector3Array:
	var result := PackedVector3Array([points[0]])
	for i in range(1,points.size()-1):
		var b: Vector3 = points[i]
		var u := -b.direction_to(points[i-1])
		var v := b.direction_to(points[i+1])
		var a := u.angle_to(v)
		var start := b-u*radius*tan(a*.5)
		var normal := u.cross(v).cross(u).normalized()
		var steps := maxi(1,ceili(rad_to_deg(a)/12))
		for j in steps+1:
			var t := a*j/steps
			result.append(start+radius*(u*sin(t)+normal*(1-cos(t))))
	result.append(points.back())
	return result

func arc(radius: float, a: float, b: float, depth: float) -> PackedVector3Array:
	var count := maxi(1,ceili(absf(rad_to_deg(b-a))/6))
	var result := PackedVector3Array()
	for i in count+1:result.append(radial(radius,lerpf(a,b,float(i)/count),depth))
	return result

func route(i: int, twist: float, head: Transform3D) -> void:
	var spin := 1 if i>=2 else -1
	var port := Vector3(.028 if i%2 else -.028,-3.870 if i>=2 else -4.130,-.54)
	var tail := head*Vector3(0,.05,.093 if i%2==0 else -.093)
	var level: float = LEVEL[i]
	var start := deg_to_rad(START[i])
	var end := twist+deg_to_rad((270 if i>=2 else 0)+(-11 if i%2==0 else 11))
	turn = deg_to_rad(322 if i>=2 else -52)+.46*twist
	for iteration in 4:
		var outer := arc(.612,start,turn,level)
		path = rounded([port+Vector3.FORWARD*.050,port+Vector3.FORWARD*.092,
			Vector3(outer[0].x,port.y-.075,-.653),outer[0],outer[1]],.035)
		path.append_array(outer.slice(2))
		var centre := radial(.566,turn,level)
		for j in range(10,180,10):path.append(centre+radial(.046,turn+spin*deg_to_rad(j),0))
		path.append_array(arc(.520,turn,end,level))
		var last := rounded([path[-2],path[-1],tail-head.basis.y*.045,tail],.023)
		path.resize(path.size()-2)
		path.append_array(last)
		length = .024
		for j in range(1,path.size()):length += path[j].distance_to(path[j-1])
		if absf(CUTS[i]-length)<.00001 or iteration==3:break
		turn += spin*(CUTS[i]-length)/1.132
	path.insert(0,port+Vector3.FORWARD*.038)
	path.append(tail+head.basis.y*.012)

func guide_pose(i: int) -> Transform3D:
	var b := Basis(Vector3.UP,turn)
	if i<2:b *= Basis(Vector3.RIGHT,PI)
	return Transform3D(b,radial(.566,turn,LEVEL[i]))
