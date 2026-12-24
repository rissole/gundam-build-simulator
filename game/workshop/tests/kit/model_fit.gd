extends "res://tests/kit/harness.gd"
## A leg beam's model (robot-look, mirrored for the right leg) against what
## holds it, triangle by triangle: pads seat flat on it and nothing stands in it.
const Models = preload("res://scripts/visual_models.gd")
const Braces = preload("res://scripts/passive_joint_restraints.gd")
const Layout = preload("res://scripts/hangar_layout.gd")
const SINK := .001
## A box edge or a bore may take this much of a contact.
const SEATED := .8

## The braces of the joint whose fixed half rides on `attachment`: they stay out
## of the beam at every stroke, and the pads at `level` ("fixed_y" or
## "moving_y") seat on its faces across `axis` once home.
func braces_seat(faces: Array, owner: String, attachment: String, level: String, axis: int, only: String = "") -> void:
	var braces: Node = Braces.new()
	for spec in Layout.layout().restraints:
		if spec.attachment!=attachment or not only.is_empty() and spec.key!=only:continue
		var fixture := {"spec":spec,"owner":owner}
		var inside: Array = []
		for piece in spec.pieces:
			var stroke: Array = range(41).map(func(step):
				var at: Dictionary = braces._piece_pose(fixture,piece,step/40.0)
				return AABB(at.point-at.size/2,at.size))
			var swept: AABB = stroke.reduce(func(a: AABB,b: AABB):return a.merge(b))
			var near: Array = faces.filter(func(tri):return swept.intersects(tri[0]))
			for step in stroke.size():
				if enters(near,stroke[step]):inside.append("%s at %.2f"%[piece.id,step/40.0])
		expect(inside.is_empty(),"%s: the %s braces stay out of the beam, stowed, sliding and home %s"%[owner,spec.key,str(inside)])
		for piece in spec.pieces:
			if piece.id!="LocatedContactPad" or Braces.HolderLook.rides_shoe(spec,piece)!=(level=="moving_y"):continue
			var at: Dictionary = braces._piece_pose(fixture,piece,1.0)
			var face: float = at.point[axis]-signf(at.point[axis])*at.size[axis]/2
			seat(faces,axis,face,at.point,at.size,"%s: the %s brace's pad at %s"%[owner,spec.key,str(at.point)])
	braces.free()

## The storage rack's posts, 0.20 wide and 0.22 (or `rack_post`) along the leg
## (hangar_layout.gd _source_racks), under a beam whose source stands at `origin`.
func rack_seats(faces: Array, owner: String, task: Dictionary, origin: Vector3) -> void:
	var along: float = task.get("rack_post",.22)
	for contact in task.rack_contacts:
		var at: Vector3 = AssemblyRuntime.vec(contact)+origin
		seat(faces,2,at.z,at,Vector3(.20,along,0),"%s: the storage rack's post at height %.2f"%[owner,at.y])
		expect(not enters(faces,AABB(at-Vector3(.10,along/2,0),Vector3(.20,along,.5))),"%s: that post stays under the beam"%owner)

func magnet_seats(faces: Array, owner: String, task: Dictionary, origin: Vector3) -> void:
	var near: Vector3 = AssemblyRuntime.vec(task.magnetic_points.load_near)+origin
	seat(faces,2,near.z,near,Vector3(.12,.12,0),"%s: the crane's near magnet"%owner)
	expect(not enters(faces,AABB(near-Vector3(.06,.06,.5),Vector3(.12,.12,.5))),"%s: the near magnet comes down onto it freely"%owner)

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
