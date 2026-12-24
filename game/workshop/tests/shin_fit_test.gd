extends "res://tests/kit/harness.gd"
## The shin model (robot-look/shin-left.glb, mirrored for the right leg) against
## what holds it, read from the layout without booting the workshop: the ankle
## and knee braces stowed, sliding and engaged, the leg holder's noses, the
## storage racks and the crane's near magnet. Each seats flat on a face of the
## model and nothing stands inside it.
const Models = preload("res://scripts/visual_models.gd")
const Braces = preload("res://scripts/passive_joint_restraints.gd")
const Layout = preload("res://scripts/hangar_layout.gd")
const ORIGIN := Vector3(0,1.395,0)
const SINK := .001
## A box edge or a bore may take this much of a contact.
const SEATED := .8

func _initialize() -> void:run.call_deferred()

func run() -> void:
	for owner in ["left_leg","right_leg"]:against(owner)
	var passed: bool = checks.all(func(check):return check.passed)
	print("SHIN_FIT ","PASS " if passed else "FAIL ",checks.size()," checks")
	quit(0 if passed else 1)

func against(owner: String) -> void:
	var right: bool = owner=="right_leg"
	var sign_x: float = -1.0 if right else 1.0
	var entry: Dictionary = Models.part_entry(Models.registry(),("R-" if right else "")+"LG-100__001","")
	var faces := triangles(entry)
	expect(faces.size()>10000,"%s: the shin shows its model (%d triangles)"%[owner,faces.size()])
	var layout: Dictionary = Layout.layout()
	var braces: Node = Braces.new()
	for spec in layout.restraints:
		if spec.attachment!="shin":continue
		var fixture := {"spec":spec,"owner":owner}
		var inside: Array = []
		for progress in [0.0,.25,.5,.75,.95,1.0]:
			for piece in spec.pieces:
				var at: Dictionary = braces._piece_pose(fixture,piece,progress)
				if enters(faces,AABB(at.point-at.size/2,at.size)):inside.append("%s at %.2f"%[piece.id,progress])
		expect(inside.is_empty(),"%s: the %s braces stay out of the shin, stowed, sliding and home %s"%[owner,spec.key,str(inside)])
		for piece in spec.pieces:
			if piece.id!="LocatedContactPad" or not is_equal_approx(piece.position[1],spec.fixed_y):continue
			var at: Dictionary = braces._piece_pose(fixture,piece,1.0)
			var face: float = at.point.x-signf(at.point.x)*at.size.x/2
			seat(faces,0,face,at.point,at.size,"%s: the %s brace's pad at x %.3f"%[owner,spec.key,face])
	braces.free()
	var holder: Dictionary = layout.workshop.rail.holder
	for hand in [-1.0,1.0]:
		var nose: Dictionary = holder.noses[0]
		var lo := Vector3(minf(hand*holder.nose_x[0],hand*holder.nose_x[1]),nose.y[0],nose.z[0])
		var size := Vector3(holder.nose_x[1]-holder.nose_x[0],nose.y[1]-nose.y[0],nose.z[1]-nose.z[0])
		expect(not enters(faces,AABB(lo,size)),"%s: the holder's nose stops at the shin's pad"%owner)
		seat(faces,0,hand*holder.nose_x[0],lo+size/2,size,"%s: the holder's nose at x %.2f"%[owner,hand*holder.nose_x[0]])
	var task: Dictionary = layout.crane.tasks["right_shin" if right else "shin"]
	for contact in task.rack_contacts:
		var at: Vector3 = AssemblyRuntime.vec(contact)+ORIGIN
		# hangar_layout.gd _source_racks: a post 0.20 wide, 0.22 along the leg.
		seat(faces,2,at.z,at,Vector3(.20,.22,0),"%s: the storage rack's post at height %.2f"%[owner,at.y])
		expect(not enters(faces,AABB(at-Vector3(.10,.11,0),Vector3(.20,.22,.5))),"%s: that post stays under the shin"%owner)
	var near: Vector3 = AssemblyRuntime.vec(task.magnetic_points.load_near)+ORIGIN
	seat(faces,2,near.z,near,Vector3(.12,.12,0),"%s: the crane's near magnet"%owner)
	expect(not enters(faces,AABB(near-Vector3(.06,.06,.5),Vector3(.12,.12,.5))),"%s: the near magnet comes down onto it freely"%owner)
	# Flange: the bolts' holes, and room round each for its socket.
	for x in [-.2,.2]:
		for z in [-.15,.15]:
			expect(not enters(faces,AABB(Vector3(x-.012,1.37,z-.012),Vector3(.024,.6,.024))),"%s: the ankle bolt at %.2f, %.2f passes the flange"%[owner,x,z])
			expect(not enters(faces,AABB(Vector3(x-.04,1.412,z-.06),Vector3(.08,.638,.12))),"%s: its socket has room"%owner)
	# The foot's hose plug enters the electrical socket from the front.
	var plug := Vector3(sign_x*.343,1.41,0)
	expect(not enters(faces,AABB(plug+Vector3(-.011,-.011,-.10),Vector3(.022,.022,.13))) and enters(faces,AABB(plug+Vector3(-.03,-.03,.005),Vector3(.06,.06,.02))),"%s: the electrical socket is open to the hose plug"%owner)

## [bounds, a, b, c] of each triangle in leg-local metres.
func triangles(entry: Dictionary) -> Array:
	var node := Models.model_node(Models.registry(),entry.source,entry.node,entry.get("with",[]))
	var mirror: bool = entry.get("mirror",false)
	var points: PackedVector3Array = node.transform*(node.mesh as Mesh).get_faces()
	if mirror:points = Transform3D(Basis.FLIP_X,Vector3.ZERO)*points
	var out: Array = []
	for i in range(0,points.size(),3):
		var lo := points[i].min(points[i+1]).min(points[i+2]);var hi := points[i].max(points[i+1]).max(points[i+2])
		out.append([AABB(lo,hi-lo),points[i],points[i+1],points[i+2]])
	return out

## A triangle's part within `box`.
static func clip(tri: Array, box: AABB) -> Array:
	var poly: Array = [tri[1],tri[2],tri[3]]
	for axis in 3:
		for side in [-1.0,1.0]:
			var limit: float = box.end[axis] if side>0 else -box.position[axis]
			var out: Array = []
			for i in poly.size():
				var p: Vector3 = poly[i];var q: Vector3 = poly[i-1]
				var p_in: bool = p[axis]*side<=limit;var q_in: bool = q[axis]*side<=limit
				if p_in!=q_in:out.append(q.lerp(p,(side*limit-q[axis])/(p[axis]-q[axis])))
				if p_in:out.append(p)
			poly = out
			if poly.is_empty():return []
	return poly

func enters(faces: Array, box: AABB) -> bool:
	box = box.grow(-SINK)
	return faces.any(func(tri):return box.intersects(tri[0]) and not clip(tri,box).is_empty())

## The share of a pad `size` round `at` that lies on faces at `level` along `axis`.
func seat(faces: Array, axis: int, level: float, at: Vector3, size: Vector3, title: String) -> void:
	at[axis] = level;size[axis] = .002
	var box := AABB(at-size/2,size);var area := 0.0
	for tri in faces:
		if tri[0].size[axis]>.0005 or not box.intersects(tri[0].grow(.0001)):continue
		var poly := clip(tri,box)
		for i in range(2,poly.size()):area += (poly[i-1]-poly[0]).cross(poly[i]-poly[0]).length()/2
	var share: float = area/(size[(axis+1)%3]*size[(axis+2)%3])
	expect(share>=SEATED,"%s seats flat (%.0f%% of it)"%[title,share*100])
