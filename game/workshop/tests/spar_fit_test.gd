extends "res://tests/kit/model_fit.gd"
## The upper-leg beam's model (robot-look/spar-left.glb, mirrored for the right
## leg) against what holds it, read from the layout without booting the
## workshop: the beam flange braces, the storage racks, the crane's magnets, its
## flange bolts, and the three hip cylinders in the docked hip.
const ORIGIN := Vector3(0,5.94,0)
## The leg's hip ball in the pelvis's frame is its centre: leg-local (0, 9.2, 0).
const BALL := 9.2
const HIP_X := 1.1
var loaded: Dictionary = {}

func _initialize() -> void:run.call_deferred()

func run() -> void:
	var content: Dictionary = preload("res://scripts/workshop_content.gd").load_workshop().content
	preload("res://scripts/leg_source_geometry.gd").add_sources(loaded,content)
	for n in range(1,4):preload("res://scripts/mirrored_sources.gd").ensure(loaded,"R-PV-200__%03d"%n,"PV-200__%03d"%n)
	for owner in ["left_leg","right_leg"]:against(owner)
	var passed: bool = checks.all(func(check):return check.passed)
	print("SPAR_FIT ","PASS " if passed else "FAIL ",checks.size()," checks")
	quit(0 if passed else 1)

func against(owner: String) -> void:
	var right: bool = owner=="right_leg"
	var entry: Dictionary = Models.part_entry(Models.registry(),("R-" if right else "")+"LG-120__001","")
	expect(entry.get("with",[]).size()==25,"%s: the hip lugs and neck collar are drawn on the beam"%owner)
	var faces := triangles(entry)
	expect(faces.size()>30000,"%s: the beam shows its model (%d triangles)"%[owner,faces.size()])
	braces_seat(faces,owner,"fork","moving_y",2)
	var task: Dictionary = Layout.layout().crane.tasks["right_spar" if right else "spar"]
	rack_seats(faces,owner,task,ORIGIN)
	magnet_seats(faces,owner,task,ORIGIN)
	var far: Vector3 = AssemblyRuntime.vec(task.magnetic_points.load_far)+ORIGIN
	expect(enters(faces,AABB(far+Vector3(-.01,-.01,-.01),Vector3(.02,.02,.02))) and not enters(faces,AABB(far-Vector3(.06,.06,.5),Vector3(.12,.12,.495))),"%s: the far magnet comes down onto the neck freely"%owner)
	for x in [-.25,.25]:
		for z in [-.2,.2]:
			expect(not enters(faces,AABB(Vector3(x-.0085,5.90,z-.0085),Vector3(.017,.18,.017))),"%s: the flange bolt at %.2f, %.2f passes the flange"%[owner,x,z])
			expect(not enters(faces,AABB(Vector3(x-.035,5.962,z-.035),Vector3(.07,.12,.07))),"%s: its socket has room"%owner)
	cylinders(faces,owner,right)

## Each docked hip cylinder's pieces, in the pose its slot gives them, against
## the beam: none cuts it.
func cylinders(faces: Array, owner: String, right: bool) -> void:
	var data := Models.registry()
	var to_leg := Transform3D(Basis.IDENTITY,Vector3(-HIP_X if right else HIP_X,BALL,0))
	for n in range(1,4):
		var pose: Transform3D = loaded[("R-" if right else "")+"PV-200__%03d"%n].transform
		pose = to_leg*pose
		var hits: Array = []
		for uid in data.instances:
			var part: Dictionary = data.instances[uid]
			if part.source!="hip-cylinder" or part.frame!="source":continue
			var node := Models.model_node(data,part.source,part.node)
			var count := cuts(faces,pose*node.transform,node.mesh)
			if count>0:hits.append("%s (%d)"%[part.node,count])
		var tilt: float = rad_to_deg(acos(absf(pose.basis.z.normalized().z)))
		expect(tilt<=30,"%s: hip cylinder %d's eyes face the pins within their swivel (%.0f degrees)"%[owner,n,tilt])
		expect(hits.is_empty(),"%s: hip cylinder %d clears the beam %s"%[owner,n,str(hits)])

## How many of `mesh`'s edges pass through `faces`, and theirs through it.
func cuts(faces: Array, pose: Transform3D, mesh: Mesh) -> int:
	var points: PackedVector3Array = pose*mesh.get_faces()
	var box := AABB(points[0],Vector3.ZERO)
	for point in points:box = box.expand(point)
	var near: Array = faces.filter(func(tri):return tri[0].intersects(box))
	var count := 0
	for i in range(0,points.size(),3):
		var lo := points[i].min(points[i+1]).min(points[i+2]);var hi := points[i].max(points[i+1]).max(points[i+2])
		var bounds := AABB(lo,hi-lo)
		for tri in near:
			if not tri[0].intersects(bounds):continue
			for k in 3:
				if Geometry3D.segment_intersects_triangle(points[i+k],points[i+(k+1)%3],tri[1],tri[2],tri[3])!=null or Geometry3D.segment_intersects_triangle(tri[1+k],tri[1+(k+1)%3],points[i],points[i+1],points[i+2])!=null:
					count += 1
	return count
