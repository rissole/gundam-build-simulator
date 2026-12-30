extends "res://scripts/arm_hand_bench.gd"
## Each hinge is in the straight design frame. Compose from foot to tip.
const HEIGHTS = [.14,-.14,.42,-.42]
var fingers := []
var wire_pose := {}

static func hinge(at: Vector3, axis: Vector3, degrees: float) -> Transform3D:
	var b := Basis(axis,deg_to_rad(degrees))
	return Transform3D(b,at-b*at)

func links(side: int, bends: Vector3) -> Array:
	var length := .52 if side<2 else .4888
	var joint := Vector3(.06,-6.6,-.14)
	var frame := dock.translated_local(Vector3.FORWARD*(HEIGHTS[side]-.14))
	var frames := [frame]
	for i in 3:
		frame *= hinge(joint+Vector3.DOWN*[0,length,length+.40][i],Vector3.FORWARD,bends[i])
		frames.append(frame)
	return frames

func kits() -> void:
	for side in 4:
		var first := rows.size()
		if side%2==0:read_parts("finger-long.json" if side==0 else "finger-short.json")
		else:
			# The opposite row uses the same meshes, with the following
			# consecutive lot of ledger seats for each part number.
			var counts := {}
			for old in fingers[side-1]:
				var family := str(old.uid).get_slice("__",0)
				counts[family] = counts.get(family,0)+1
			for old in fingers[side-1]:
				var r: Dictionary = old.duplicate()
				var family := str(old.uid).get_slice("__",0)
				r.uid = family+"__AR%03d"%(int(str(old.uid).right(3))+counts[family])
				r.mesh = old.mesh.duplicate()
				r.mesh.name = r.uid
				add_child(r.mesh)
				r.page = r.page.replace("+","-")
				rows.append(r)
		var kit := rows.slice(first)
		fingers.append(kit)
		for i in kit.size():
			var r: Dictionary = kit[i]
			r.index = first+i
			r.side = side
			r.box = r.mesh.get_aabb()
			r.order = -1
			r.slot = 0

func flex(lead: Dictionary, frames: Array, guides: Array) -> void:
	if wire_pose.get(lead.index)==frames:return
	wire_pose[lead.index] = frames
	var cable := Shape.new()
	var last: Vector3
	for i in guides.size():
		var p: Vector3 = frames[0].affine_inverse()*frames[guides[i][0]]*guides[i][1]
		if i>0:cable.rod(last,p,.006,"ochre")
		last = p
	var mesh := cable.commit(self,"Lead")
	lead.mesh.mesh = mesh.mesh
	mesh.free()

func finger_pose(side: int, frames: Array) -> void:
	var kit: Array = fingers[side]
	for r in kit:
		if r.mesh.visible and (not r.has("order") or r.order<step):r.mesh.global_transform = frames[r.link]
	if kit[79].mesh.visible and kit[79].order<step:
		var length := .52 if side<2 else .4888
		var guides := [[0,Vector3(.084,-6.40,-.185)]]
		for i in 3:
			var pivot: Vector3 = Vector3(.084,-6.6,-.185)+Vector3.DOWN*[0,length,length+.40][i]
			guides.append([i,pivot+Vector3.UP*.045])
			guides.append([i+1,pivot+Vector3.DOWN*.045])
			guides.append([i+1,pivot+Vector3.DOWN*.148])
		flex(kit[79],frames,guides)

# Arrange successive pieces edge to edge on the supply shelf. All pieces
# in a driver run stay individually visible until the driver reaches them.
func stock(r: Dictionary) -> Transform3D:
	if r.order<0 or ops[r.order].has("tool"):return seated(r)
	var members: Array = ops[r.order].members
	var span := 0.0
	var start := 0.0
	var b := Basis.IDENTITY
	for n in members:
		var box: AABB = rows[n].box
		var rot := Basis.IDENTITY
		if box.size.x>box.size.z:rot = Basis(Vector3.UP,PI/2)
		var width: float = (Transform3D(rot,Vector3.ZERO)*box).size.x
		if n==r.index:
			b = rot
			start = span+width*.5
		span += width+.012
	var p := Vector3(19.21,.99+r.box.size.y*.5,-2.64)
	if (r.has("side") and r.index%110<105) or (not r.has("side") and r.index<93):
		p = Vector3(20.34,.85+r.box.size.y*.5,1.75)
	p.x += start-(span-.012)*.5
	return Transform3D(b,p-b*r.box.get_center())

func direction() -> Vector2:
	if verb() in ["Open","Return"]:return Vector2.LEFT
	if verb() in ["Curl","Close","Sweep"]:return Vector2.RIGHT
	if verb()=="Push":return Vector2.UP
	return super.direction()

func motion(r: Dictionary, u: float) -> Transform3D:
	if verb()=="Turn":
		var axis := Vector3.RIGHT
		if book()=="arm_grip":axis = [Vector3.DOWN,Vector3.FORWARD,Vector3.LEFT][r.index/4]
		return seated(r)*hinge(r.at,axis,90*(u-1)).translated(r.offset*(1-u))
	return super.motion(r,u)

func stock_spin(r: Dictionary, frame: Transform3D, u: float, axis: Vector3) -> void:
	var ratio := 44.0/18 if r.uid.begins_with("AR-546") else -1.0
	r.mesh.global_transform = frame*hinge(r.at,axis,360*u*ratio)
