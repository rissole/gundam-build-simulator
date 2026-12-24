extends "res://tests/kit/model_fit.gd"
## The knee fork's model (LG-110-L in robot-look/knee-left.glb, mirrored for the
## right leg) against what holds it and what it holds, read from the layout
## without booting the workshop: the knee and beam braces, the storage rack, the
## crane's magnets, the beam's flange, the knee stops, covers and guards, and
## the axle's parts.
const ORIGIN := Vector3(0,5.1,0)
## The knee's parts on the fork: the way each pulls off it, and the area of its
## face there (0: a running fit with no seat). The cap sits on the axle's end.
const PARTS := {
	"LG-155__001":[Vector3.LEFT,.009],"LG-155__002":[Vector3.RIGHT,.009],
	"LG-330__001":[Vector3.LEFT,.10],"LG-330__002":[Vector3.RIGHT,.10],
	"LG-320-L__001":[Vector3.LEFT,.007],"LG-325-L__001":[Vector3.RIGHT,.007],
	"LG-140__001":[Vector3.LEFT,.02],"LG-150__001":[Vector3.RIGHT,0.0],
	"LG-135__001":[Vector3.RIGHT,0.0],"LG-135__002":[Vector3.LEFT,0.0],
	"LG-130__001":[Vector3.RIGHT,0.0],"LG-130__002":[Vector3.LEFT,0.0]}
## Screws that end in the fork: family, first and last number, radius.
const SCREWS := [["H-24070",1,4,.012],["H-12040",1,8,.006],["S-24090",9,12,.012],["LG-H24100",1,4,.012]]
var layout: Dictionary
var solids: Dictionary = {}

func _initialize() -> void:run.call_deferred()

func run() -> void:
	layout = Layout.layout()
	for owner in ["left_leg","right_leg"]:against(owner)
	none_sinks()
	var passed: bool = checks.all(func(check):return check.passed)
	print("FORK_FIT ","PASS " if passed else "FAIL ",checks.size()," checks")
	quit(0 if passed else 1)

func against(owner: String) -> void:
	var right: bool = owner=="right_leg"
	var entry: Dictionary = Models.part_entry(Models.registry(),("R-" if right else "")+"LG-110__001","")
	expect(entry.get("node","")=="LG-110-L__001","%s: the fork shows its model"%owner)
	if entry.is_empty():return
	var faces := triangles(entry)
	expect(faces.size()>10000,"%s: the fork's model is whole (%d triangles)"%[owner,faces.size()])
	braces_seat(faces,owner,"shin","moving_y",2,"knee")
	braces_seat(faces,owner,"fork","fixed_y",0)
	var task: Dictionary = layout.crane.tasks["right_fork" if right else "fork"]
	rack_seats(faces,owner,task,ORIGIN)
	for point in ["load_near","load_far"]:magnet_seats(faces,owner,{"magnetic_points":{"load_near":task.magnetic_points[point]}},ORIGIN)
	parts(faces,owner,right)
	if right:return
	for by: Vector3 in [Vector3(.005,0,0),Vector3(0,.012,0),Vector3(0,0,.012)]:
		var shifted: Array = faces.map(func(tri):return [AABB(tri[0].position+by,tri[0].size),tri[1]+by,tri[2]+by,tri[3]+by])
		expect(not misfits(shifted,right).is_empty(),"%s: a fork out of place by %s is caught"%[owner,str(by)])

func solid(node: String, right: bool) -> Array:
	var key := [node,right]
	if not solids.has(key):solids[key] = triangles({"source":"knee-left","node":node,"mirror":right})
	return solids[key]

func parts(faces: Array, owner: String, right: bool) -> void:
	var wrong := misfits(faces,right)
	expect(wrong.is_empty(),"%s: the knee's parts seat on the fork and its screws end in their holes %s"%[owner,str(wrong)])

## Whether any of the knee's parts, pulled 1.5 mm off its seat, still cuts the
## fork: their edges against each other's triangles. The right knee is the same
## models mirrored.
func none_sinks() -> void:
	var data := Models.registry();var hits: Array = []
	var fork := Models.model_node(data,"knee-left","LG-110-L__001")
	var fork_tree: TriangleMesh = fork.mesh.generate_triangle_mesh();var fork_faces: PackedVector3Array = fork.mesh.get_faces()
	for node in PARTS:
		var model := Models.model_node(data,"knee-left",node)
		var pose: Transform3D = fork.transform.affine_inverse()*Transform3D(Basis.IDENTITY,PARTS[node][0]*.0015)*model.transform
		var count := pierced(fork_tree,pose*model.mesh.get_faces())+pierced(model.mesh.generate_triangle_mesh(),pose.affine_inverse()*fork_faces)
		if count>0:hits.append("%s (%d)"%[node,count])
	expect(hits.is_empty(),"none of the knee's parts sinks into the fork %s"%str(hits))

func pierced(tree: TriangleMesh, points: PackedVector3Array) -> int:
	var count := 0
	for i in range(0,points.size(),3):
		for k in 3:
			if not tree.intersect_segment(points[i+k],points[i+(k+1)%3]).is_empty():count += 1
	return count

func misfits(faces: Array, right: bool) -> Array:
	var out: Array = []
	var flat: Array = faces.filter(func(tri):return tri[0].size.x<.0002)
	for node in PARTS:
		if PARTS[node][1]==0.0:continue
		var area := touching(flat,solid(node,right))
		if area<PARTS[node][1]:out.append("%s touches %.4f m2"%[node,area])
	for row in SCREWS:
		for n in range(row[1],row[2]+1):
			var node := "%s__%03d"%[row[0],n]
			var box: AABB = solid(node,right).map(func(tri):return tri[0]).reduce(func(a: AABB,b: AABB):return a.merge(b))
			var axis := box.size.max_axis_index();var middle := box.get_center()
			# The tip points at the fork's middle, or down.
			var tip: float = box.position[axis] if axis==1 or middle[axis]>0 else box.end[axis]
			middle[axis] = tip+(.012 if axis==1 or middle[axis]>0 else -.012)
			var core := Vector3.ONE*float(row[3])*1.1;core[axis] = .02
			var around := Vector3.ONE*float(row[3])*3;around[axis] = .02
			var near: Array = faces.filter(func(tri):return AABB(middle-around/2,around).intersects(tri[0]))
			if enters(near,AABB(middle-core/2,core)):out.append(node+" ends in solid metal")
			if not enters(near,AABB(middle-around/2,around)):out.append(node+" ends in air")
	return out

## The area of `part`'s flat faces across X that lie against `flat`, the fork's.
func touching(flat: Array, part: Array) -> float:
	var area := 0.0
	for tri in part:
		if tri[0].size.x>.0002:continue
		var way: Vector3 = (tri[2]-tri[1]).cross(tri[3]-tri[1]);var middle: Vector3 = (tri[1]+tri[2]+tri[3])/3
		for other in flat:
			if absf(other[1].x-middle.x)>.0005 or not other[0].grow(.001).has_point(middle):continue
			if way.x*(other[2]-other[1]).cross(other[3]-other[1]).x>=0:continue
			if Geometry2D.point_is_inside_triangle(Vector2(middle.y,middle.z),Vector2(other[1].y,other[1].z),Vector2(other[2].y,other[2].z),Vector2(other[3].y,other[3].z)):
				area += way.length()/2;break
	return area
