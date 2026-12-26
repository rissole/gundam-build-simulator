extends RefCounted
## Layout limits (design/game/workshop-organisation-strategy.md, rule 5):
## clutter measured as counts that can only go down, on the running game's
## collision shapes, so runtime-built rigs, shelving and the gantry count too.
##
## Method (fixed 2026-12-22; record any change with a new baseline):
## - Obstacles are the plan rectangles of every enabled collision shape of a
##   physics body (not areas, not the player, not a body on no collision
##   layer: equipment switched off that way stops nobody) in the walk band, WALK_LO to
##   WALK_HI above the floor, clipped to the hangar's interior: the main hall
##   and each deep aisle behind the parts hall. Rectangles are exact shape
##   bounds: no raster, so no resolution to argue about. The wall is all that
##   is outside, so the old wall still counts between and beside the deep
##   aisles.
## - An island is a group of obstacles joined where they are under CLOSED
##   apart; one body's shapes are always one island.
## - A narrow gap is a pair of neighbouring islands (or an island and the
##   wall) CLOSED to WALKWAY apart: too narrow to walk through, yet not closed
##   (foot_bay_audit's rule). Neighbouring: no third island (or the wall) lies
##   nearer to both, so a row of parts counts the gaps between neighbours only.
## - The limit rises by the islands a machine named under "machines" is allowed,
##   as far as that machine stands in the hall and makes them all by itself.
## workshop_smoke_test measures its fresh boot, where every piece of
## equipment stands at home; tools/layout_limits_report.gd measures any stage.
const X0 := -13.85
const X1 := 25.85
const Z0 := -8.85
const Z1 := 38.85
const WALK_LO := .05
const WALK_HI := 1.8
const CLOSED := .05
const WALKWAY := .75
const CELL := 1.0
const BASELINE_PATH := "res://tests/layout_limits.json"

## Walk-band rectangles: [{rect: [x0, x1, z0, z1], body: int, name: String}].
static func obstacles(game: Node) -> Array:
	var out: Array = []
	var owners: Dictionary = {}
	var floors: Array = rooms()
	if game.get("equipment") != null:
		for eq in game.equipment.all():owners[eq] = str(eq.equipment_id)
	var stack: Array = [game]
	while not stack.is_empty():
		var node: Node = stack.pop_back()
		for child in node.get_children():stack.append(child)
		if not node is CollisionShape3D or node.shape == null or node.disabled:continue
		var body := node.get_parent() as CollisionObject3D
		if body == null or body is Area3D or body is CharacterBody3D or body.collision_layer == 0:continue
		var box := _aabb(node)
		if not (box.end.y > WALK_LO and box.position.y < WALK_HI):continue
		if box.size.x > 30 or box.size.z > 30:continue
		for room in floors:
			var x0: float = maxf(box.position.x,room[0]);var x1: float = minf(box.end.x,room[1])
			var z0: float = maxf(box.position.z,room[2]);var z1: float = minf(box.end.z,room[3])
			if x1-x0 <= 1e-4 or z1-z0 <= 1e-4:continue
			out.append({"rect":[x0,x1,z0,z1],"body":body.get_instance_id(),"name":_name(game,body,owners)})
	return out

## The hangar's floor as rectangles: the main hall, then the deep aisles.
static func rooms() -> Array:
	var out: Array = [[X0,X1,Z0,Z1]]
	for room in preload("res://scripts/hangar_layout.gd").layout().workshop.parts_hall.deep:out.append([room.x0,room.x1,room.z0,room.z1])
	return out

## What lies outside the rooms, as rectangles.
static func walls_of(floors: Array) -> Array:
	var far := 100.0
	var out: Array = [[X0-far,X0,-far,Z1+far],[X1,X1+far,-far,Z1+far],[X0,X1,Z1,Z1+far]]
	var deep: Array = floors.slice(1);deep.sort()
	var x := X0
	for room in deep:
		out.append([x,room[0],-far,Z0]);out.append([room[0],room[1],-far,room[2]]);x = room[1]
	out.append([x,X1,-far,Z0])
	return out

static func _aabb(shape_node: CollisionShape3D) -> AABB:
	var shape: Shape3D = shape_node.shape
	var local: AABB
	if shape is BoxShape3D:local = AABB(-shape.size/2,shape.size)
	else:
		var mesh: Mesh = shape.get_debug_mesh()
		if mesh == null:return AABB()
		local = mesh.get_aabb()
	return shape_node.global_transform*local

## The body's equipment id when it has one, then its nearest named ancestors,
## then its script; an unnamed body is named by its node path, each generated
## name ("@Class@123") cut to its class so the name holds from run to run.
static func _name(game: Node, body: Node, owners: Dictionary) -> String:
	var names: Array[String] = []
	var node: Node = body
	var script := ""
	while node != null and node != game:
		if owners.has(node):return owners[node]+("/"+"/".join(names.slice(0,1)) if not names.is_empty() else "")
		if names.size() < 2 and not str(node.name).begins_with("@"):names.push_front(str(node.name))
		if script.is_empty() and node.get_script() != null:script = node.get_script().resource_path.get_file()
		node = node.get_parent()
	if not names.is_empty():return "/".join(names)
	if not script.is_empty():return script
	var path: Array[String] = []
	for part in str(game.get_path_to(body)).split("/"):path.append(part.get_slice("@",1) if part.begins_with("@") else part)
	return "/".join(path)

static func gap(a: Array, b: Array) -> float:
	var dx: float = maxf(maxf(b[0]-a[1],a[0]-b[1]),0.0)
	var dz: float = maxf(maxf(b[2]-a[3],a[2]-b[3]),0.0)
	return sqrt(dx*dx+dz*dz)

static func _wall(a: Array, walls: Array) -> float:
	return walls.reduce(func(best,wall):return minf(best,gap(a,wall)),INF)

## {islands, gaps: [{a, b, d, at}], counts} for the given obstacles.
static func measure(rects: Array) -> Dictionary:
	var n: int = rects.size()
	var parent: PackedInt32Array = PackedInt32Array()
	parent.resize(n)
	for i in n:parent[i] = i
	var grid: Dictionary = {}
	for i in n:
		var r: Array = rects[i].rect
		for gx in range(floori((r[0]-WALKWAY)/CELL),floori((r[1]+WALKWAY)/CELL)+1):
			for gz in range(floori((r[2]-WALKWAY)/CELL),floori((r[3]+WALKWAY)/CELL)+1):
				var key := Vector2i(gx,gz)
				if not grid.has(key):grid[key] = PackedInt32Array()
				grid[key].append(i)
	var seen: Dictionary = {}
	var near: Array = []
	for ids in grid.values():
		for a in ids.size():
			for b in range(a+1,ids.size()):
				var i: int = mini(ids[a],ids[b]);var j: int = maxi(ids[a],ids[b])
				var key: int = i*n+j
				if seen.has(key):continue
				seen[key] = true
				var d: float = gap(rects[i].rect,rects[j].rect)
				if d < CLOSED:_join(parent,i,j)
				elif d < WALKWAY:near.append([d,i,j])
	var by_body: Dictionary = {}
	for i in n:
		var body: int = rects[i].body
		if by_body.has(body):_join(parent,i,by_body[body])
		else:by_body[body] = i
	var members: Dictionary = {}
	for i in n:
		var root: int = _find(parent,i)
		if not members.has(root):members[root] = []
		members[root].append(i)
	# Island pairs under WALKWAY apart, nearest rectangles kept.
	var pairs: Dictionary = {}
	var near_d: Dictionary = {}
	for entry in near:
		var a: int = _find(parent,entry[1]);var b: int = _find(parent,entry[2])
		if a == b:continue
		var key := Vector2i(mini(a,b),maxi(a,b))
		if not pairs.has(key) or entry[0] < pairs[key][0]:pairs[key] = entry
		for p in [[a,b],[b,a]]:
			if not near_d.has(p[0]):near_d[p[0]] = {}
			near_d[p[0]][p[1]] = minf(near_d[p[0]].get(p[1],INF),entry[0])
	var outside: Array = walls_of(rooms())
	var walls: Dictionary = {}
	for root in members:
		var best: Array = [INF,-1]
		for i in members[root]:
			var d: float = _wall(rects[i].rect,outside)
			if d < best[0]:best = [d,i]
		if best[0] < WALKWAY:walls[root] = best
	var gaps: Array = []
	for key in pairs:
		var entry: Array = pairs[key]
		if _neighbours(key.x,key.y,entry[0],near_d,walls):gaps.append(_gap_record(rects,entry[0],entry[1],entry[2]))
	for root in walls:
		var best: Array = walls[root]
		if best[0] < CLOSED:continue
		var hidden := false
		for c in near_d.get(root,{}):
			if near_d[root][c] < best[0] and walls.has(c) and walls[c][0] < best[0]:hidden = true;break
		if not hidden:gaps.append(_gap_record(rects,best[0],best[1],-1))
	gaps.sort_custom(func(p,q):return p.at[1] < q.at[1] if p.at[1] != q.at[1] else p.at[0] < q.at[0])
	# Islands made of one machine alone, by its equipment id.
	var own: Dictionary = {}
	for ids in members.values():
		var owner: String = str(rects[ids[0]].name).get_slice("/",0)
		if ids.all(func(i):return str(rects[i].name).get_slice("/",0) == owner):own[owner] = int(own.get(owner,0))+1
	return {"islands":members.size(),"gaps":gaps,"own":own}

## Islands the machines in the hall may add to the limit: {id: count}.
static func allowed(game: Node, limits: Dictionary, own: Dictionary) -> Dictionary:
	var out: Dictionary = {}
	for id in limits.get("machines",{}):
		if game.equipment.get_equipment(id) != null:out[id] = mini(int(limits.machines[id]),int(own.get(id,0)))
	return out

## How many islands they add in this measurement: a set limit of a test rises by this.
static func machine_islands(game: Node, result: Dictionary) -> int:
	return allowed(game,baseline(),result.own).values().reduce(func(sum,count):return sum+count,0)

static func _neighbours(a: int, b: int, d: float, near_d: Dictionary, walls: Dictionary) -> bool:
	for c in near_d.get(a,{}):
		if c != b and near_d[a][c] < d and near_d.get(b,{}).get(c,INF) < d:return false
	if walls.has(a) and walls.has(b) and walls[a][0] < d and walls[b][0] < d:return false
	return true

static func _gap_record(rects: Array, d: float, i: int, j: int) -> Dictionary:
	var a: Array = rects[i].rect
	if j < 0:return {"d":snappedf(d,.01),"a":rects[i].name,"b":"wall","at":[snappedf((a[0]+a[1])/2,.1),snappedf((a[2]+a[3])/2,.1)]}
	var b: Array = rects[j].rect
	var x: float = (maxf(a[0],b[0])+minf(a[1],b[1]))/2;var z: float = (maxf(a[2],b[2])+minf(a[3],b[3]))/2
	return {"d":snappedf(d,.01),"a":rects[i].name,"b":rects[j].name,"at":[snappedf(x,.1),snappedf(z,.1)]}

static func _find(parent: PackedInt32Array, i: int) -> int:
	while parent[i] != i:
		parent[i] = parent[parent[i]]
		i = parent[i]
	return i

static func _join(parent: PackedInt32Array, i: int, j: int) -> void:
	parent[_find(parent,i)] = _find(parent,j)

static func baseline() -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string(BASELINE_PATH))

## A gap's identity: its two sides' names (in order) and where it is, to the
## half metre, so a gap that moves or changes sides is a new gap.
static func gap_key(a: String, b: String, at: Array) -> String:
	var names := [a,b];names.sort()
	return "%s | %s @ %.1f, %.1f"%[names[0],names[1],snappedf(float(at[0]),.5),snappedf(float(at[1]),.5)]

static func _line(g: Dictionary) -> String:
	return "%.2f m %s | %s at %s"%[g.d,g.a,g.b,str(g.at)]

## A baseline line back to its key ("0.63 m a | b at [x, z]").
static func _line_key(line: String) -> String:
	var rest := line.substr(line.find(" m ")+3)
	var at := rest.rfind(" at [")
	var names := rest.substr(0,at).split(" | ")
	var xz := rest.substr(at+5).trim_suffix("]").split(", ")
	return gap_key(names[0],names[1] if names.size() > 1 else "",[float(xz[0]),float(xz[1])])

## The fresh boot against the baseline: [ok, message]. Equal counts pass; more
## fail, and fewer fail too until the baseline is lowered, so the counts only
## go down. Any narrow gap not listed in the baseline fails, even when the
## count holds (a gap swapped for another). WRITE_LAYOUT_LIMITS=1 rewrites the
## baseline after a deliberate change, and refuses to raise a count.
static func check(game: Node) -> Array:
	var result: Dictionary = measure(obstacles(game))
	var counts := {"islands":result.islands,"narrow_gaps":result.gaps.size()}
	var limits: Dictionary = baseline()
	var machines: Dictionary = allowed(game,limits,result.own)
	var extra: int = machines.values().reduce(func(sum,count):return sum+count,0)
	if OS.get_environment("WRITE_LAYOUT_LIMITS") == "1":
		var raised: Array = ["islands","narrow_gaps"].filter(func(k):return counts[k]-(extra if k == "islands" else 0) > int(limits[k]))
		if not raised.is_empty():
			return [false,"layout limits: WRITE_LAYOUT_LIMITS refused: %s would rise (%d islands, %d narrow gaps)"%[", ".join(raised),counts.islands,counts.narrow_gaps]]
		var file := FileAccess.open(BASELINE_PATH,FileAccess.WRITE)
		file.store_string(JSON.stringify({"about":"Fresh-boot islands and narrow gaps (tests/kit/layout_limits.gd); lower only.","islands":counts.islands-extra,"narrow_gaps":counts.narrow_gaps,
			"machines":limits.get("machines",{}),"machines_why":limits.get("machines_why",""),"gaps":result.gaps.map(_line)},"\t")+"\n")
		file.close()
		limits = baseline()
	var notes: Array[String] = []
	for key in ["islands","narrow_gaps"]:
		var limit: int = int(limits[key])+(extra if key == "islands" else 0)
		if counts[key] > limit:notes.append("%s %d over the limit %d"%[key,counts[key],limit])
		elif counts[key] < limit:notes.append("%s %d under the limit %d: lower tests/layout_limits.json (WRITE_LAYOUT_LIMITS=1)"%[key,counts[key],limit])
	var listed: Dictionary = {}
	for line in limits.get("gaps",[]):listed[_line_key(str(line))] = true
	var new: Array = result.gaps.filter(func(g):return not listed.has(gap_key(g.a,g.b,g.at))).map(_line)
	if not new.is_empty():notes.append("new gaps: "+"; ".join(new))
	var message := "layout limits: %d islands, %d narrow gaps"%[counts.islands,counts.narrow_gaps]
	for id in machines:message += ", %d of them allowed to the %s"%[machines[id],str(id).replace("_"," ")]
	if not notes.is_empty():message += "; "+"; ".join(notes)
	return [notes.is_empty(),message]
