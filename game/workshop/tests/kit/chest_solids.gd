extends RefCounted
## The built chest's pieces near a place as they are modelled, bores and all. In play a piece's collision is a plain
## hull, which fills its holes. `region` is in the frame's own space.
const LAYER=1<<19

static func add(game: Node, parent: Node, frame: Transform3D, region: AABB, owner:="chest_base") -> int:
	var count:=0
	var at: Transform3D=game.runtime.node(owner).global_transform
	var slots: Dictionary=game.runtime.definition(owner).slots
	for sid in slots:
		var fitted: String=str(game.model.assemblies[owner].slots.get(sid,""))
		if fitted.is_empty():continue
		if slots[sid].has("assembly"):
			count+=add(game,parent,frame,region,fitted);continue
		var uid: String=slots[sid].pose_source
		var mesh: Mesh=game.source[uid].mesh
		var pose: Transform3D=at*game.runtime.local_slot_pose(owner,sid)
		if not (frame.affine_inverse()*pose*mesh.get_aabb()).intersects(region):continue
		var body:=StaticBody3D.new();body.name=owner+" "+sid;body.collision_layer=LAYER;body.collision_mask=0
		# The physics engine takes no triangles as fine as a 7 mm click ball's: such a piece is its box, never less than itself.
		var size: Vector3=mesh.get_aabb().size
		var col:=CollisionShape3D.new()
		if maxf(size.x,maxf(size.y,size.z))<.01:
			col.shape=BoxShape3D.new();col.shape.size=size;col.position=mesh.get_aabb().get_center()
		else:col.shape=mesh.create_trimesh_shape()
		body.add_child(col)
		parent.add_child(body);body.global_transform=pose;count+=1
	return count
