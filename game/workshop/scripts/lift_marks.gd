extends RefCounted
## Where a waiting lift's pickup marks lie: flat on the load as it is drawn, at each lifting point
## or as near it as the plate has something to lie on. The points are the magnets' own, and a load
## taken by an eye, a flange or the inside of a ring has them clear of it.
const Group = preload("res://scripts/assembly_render_group.gd")
## Half the plate's side, and how far its middle lies over what is under it.
const HALF := .085
const LIE := .008
## Round the point the search goes this far out, in these steps and directions. Most lifts are
## taken by their own top, so what lies close by is looked at first.
const CLOSE := .1
const REACH := .42
const STEP := .03
const SIDES := 16
## How flat the load has to be there (its normal's rise), and how even under the plate.
const FLAT := .94
const EVEN := .012
## What a place that lets the plate stick out into the air counts further off.
const LOOSE := .08

var crane: Node
## Task -> {"key", "marks": point id -> the plate's pose in the load's frame}
var _known := {}

func _init(service_crane: Node) -> void:crane = service_crane

## Point id -> the plate's pose in the world, for the load where the crane lifts it. A point with
## no load near it has none: no plate hangs in the air.
func poses() -> Dictionary:
	var load_pose: Transform3D = crane.source_pose
	var result := {}
	var marks := _marks(load_pose)
	for id in marks:result[id] = load_pose*marks[id]
	return result

func _marks(load_pose: Transform3D) -> Dictionary:
	var key := [crane.load_body.get_instance_id(),crane.load_body.get_meta("visual_revision",0)]
	if _known.get(crane.task,{}).get("key") != key:
		var points := {}
		for id in crane.POINT_IDS:points[id] = crane.handle_offset(id)
		_known[crane.task] = {"key":key,"marks":lay(points,drawn(),load_pose)}
	return _known[crane.task].marks

## Every drawn piece that goes up with the load, as [mesh, its pose in the load's frame].
func drawn() -> Array:
	var bodies: Array = [crane.load_body]
	if crane.assembly_payload:
		for owner in crane.game.runtime.descendants(crane.uid):bodies.append(crane.game.runtime.node(owner))
	var home: Transform3D = crane.load_body.global_transform.affine_inverse()
	var result := [];var seen := {}
	for body in bodies:
		for piece: MeshInstance3D in body.find_children("*","MeshInstance3D",true,false):
			if piece.mesh == null or not piece.visible or seen.has(piece) or piece.has_meta(Group.PROXY_META) or piece.has_meta("pickup_outline"):continue
			seen[piece] = true
			result.append([piece.mesh,home*piece.global_transform])
	var adapter: CraneParticipant = crane._adapter()
	if adapter != null:result.append_array(adapter.lifted_visuals())
	return result

## Where the plates for `points` lie on `pieces`, all in the load's frame, with the load at `load_pose`.
static func lay(points: Dictionary, pieces: Array, load_pose: Transform3D) -> Dictionary:
	var result := {}
	var solids := {}
	for id in points:
		for reach in [CLOSE,REACH]:
			var near := AABB(points[id],Vector3.ZERO).grow(reach+HALF)
			var about := []
			for piece in pieces:
				if piece[0] == null or not near.intersects(piece[1]*piece[0].get_aabb()):continue
				if not solids.has(piece[0]):solids[piece[0]] = piece[0].generate_triangle_mesh()
				var at: Transform3D = load_pose*piece[1]
				about.append([solids[piece[0]],at,at.affine_inverse()])
			var plate: Variant = _lay(load_pose*points[id],about,reach)
			if plate == null:continue
			result[id] = load_pose.affine_inverse()*plate
			break
	return result

static func _lay(point: Vector3, pieces: Array, reach: float) -> Variant:
	var best := {};var least := reach+.001
	for ring in ceili(reach/STEP)+1:
		var out := ring*STEP
		if out >= least:break
		for side in (1 if ring == 0 else SIDES):
			var hit := _under(point+Vector3.RIGHT.rotated(Vector3.UP,TAU*side/SIDES)*out,point.y,pieces)
			if hit.is_empty():continue
			var far: float = hit.at.distance_to(point)
			if far >= least:continue
			if far > EVEN and not _even(hit,point.y,pieces):far += LOOSE
			if far < least:best = hit;least = far
	if best.is_empty():return null
	return Transform3D(Basis(Quaternion(Vector3.UP,best.normal)),best.at+best.normal*LIE)

## The top of the load over or under `at`, whichever is nearer the lifting point's own height `level`.
static func _under(at: Vector3, level: float, pieces: Array) -> Dictionary:
	var found := {}
	for from in [REACH,.02]:
		var top := {}
		for piece in pieces:
			var hit: Dictionary = piece[0].intersect_ray(piece[2]*Vector3(at.x,level+from,at.z),(piece[2].basis*Vector3.DOWN).normalized())
			if hit.is_empty():continue
			var on: Vector3 = piece[1]*hit.position
			if top.is_empty() or on.y > top.at.y:top = {"at":on,"normal":(piece[1].basis*hit.normal).normalized()}
		if top.is_empty() or top.normal.y < FLAT or absf(top.at.y-level) > REACH:continue
		if found.is_empty() or absf(top.at.y-level) < absf(found.at.y-level):found = top
	return found

## Whether the load is there under the whole plate.
static func _even(hit: Dictionary, level: float, pieces: Array) -> bool:
	var lie := Basis(Quaternion(Vector3.UP,hit.normal))
	for corner in [Vector3(1,0,1),Vector3(1,0,-1),Vector3(-1,0,1),Vector3(-1,0,-1)]:
		var at: Vector3 = hit.at+lie*corner*HALF
		var under := _under(at,level,pieces)
		if under.is_empty() or absf(under.at.y-at.y) > EVEN:return false
	return true
