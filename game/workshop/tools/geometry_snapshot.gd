extends "res://tests/kit/harness.gd"
## Geometry snapshot for the tier-2 review (tools/geometry_review.py, which
## runs this and checks the JSON it writes). One headless batch per stage:
## the workshop is restored from the runner's staged save of the stage start,
## then
## - every collision body and shape is written in world space, with a stable
##   id, its owner (robot, loose part, equipment, scenery), its player name
##   and the platform kit's `carried_by`;
## - the walkable floor: a 0.25 m grid of places the player's capsule stands
##   (the controller's own radius, height and floor angle), joined where the
##   capsule can walk between them, flood-filled from the hangar spawn;
## - every control's aim point, judged by the game's own reach and sight test
##   (targeting.can_see) from the walkable stands;
## - the stage is completed by the shared stage runner with this script as its
##   observer: before each connection of the wanted pages is filled, its seat
##   is judged in that state, the leg rig's walkways where its page asks for
##   them; a place on a deck that has moved is judged where the deck is now, and
##   a page that raises a walkway is judged from up there. Reach and sight from the walkable stands; for a
##   part carried in the hands, the part is taken in hand, walked to stands all
##   round the seat, aimed at it, and the game's own target, ghost and click
##   checks run (targeting.update_target, components.access: the real
##   SolidHandling approach), so a green ghost the click refuses shows up;
## - each kit control's handle swept through its range (rig_controls.gd), and
##   the clamp arms a toggle poses, against the solids around them;
## - rig_support_chain_test's own checks, run on this workshop.
## Nothing here is player evidence: positions are staged, not walked.
## Arguments after "--": --geo-fixture=PATH --geo-stage=ID --geo-out=PATH
## [--geo-pages=F01|foot:3|Pedestal on the crossbeam] [--geo-checks=placement,reach,walk,mechanism,structure].
const Stages = preload("res://scripts/build_stages.gd")
const VERSION = 1
## Walk grid spacing and the height rays start from.
const CELL := 0.25
## Above the upper landings (20.6 m) with headroom, below the roof.
const Y_TOP := 23.0
## Where a column's centre has no room, these sideways offsets are tried, so a
## stair barely wider than the player still shows (and joins) its places.
const NUDGES: Array[float] = [-.04,.04,-.08,.08,-.12,.12]
## Places within reach of an aim point tried for each placement (bearing x ring).
const BEARINGS := 8
const RINGS: Array[float] = [1.2,2.0]
## Grip frames the held part gets to settle after the player aims (the F01
## test's wait); settling stops early once the part no longer moves.
const SETTLE_TICKS := 30
## Stands kept per passing aim point once this many pass.
const ENOUGH := 4

var game: Node
## The stage runner, while it completes the stage.
var runner: RefCounted
var args: Dictionary = {}
var wanted_pages: Array = []
var checks_wanted: Array = []
var space: PhysicsDirectSpaceState3D
var started := 0
var timings: Dictionary = {}
var Names: GDScript = null
## Player body, read from the game's own controller.
var radius := 0.26
var height := 1.7
var capsule_y := 0.86
var eye := 1.63
var crouch_eye := 0.93
var floor_angle := deg_to_rad(45.0)
var step := 0.0
var reach := 2.35
var capsule_query := PhysicsShapeQueryParameters3D.new()
var capsule_shape := CapsuleShape3D.new()
# Bodies
var bodies: Array = []
var body_index: Dictionary = {}
# Walk grid: one entry per standable place.
var cx := PackedFloat32Array()
var cy := PackedFloat32Array()
var cz := PackedFloat32Array()
var cny := PackedFloat32Array()
var cbody := PackedInt32Array()
var cnudged := PackedByteArray()
var creach := PackedByteArray()
var column_cells: Dictionary = {}
## Body index -> its places, its node, and where it stood when the grid was made.
var body_cells: Dictionary = {}
var body_nodes: Array = []
var body_starts: Array = []
## Body index -> how far it has moved since, for the bodies that have.
var moved: Dictionary = {}
## The walkway the page in hand has raised for its parts ("GalleryL"), or "".
var page_deck := ""
var grid_origin := Vector2.ZERO
var grid_dims := Vector2i.ZERO
var spawn := Vector3.ZERO
var spawn_cell := -1
## The orientation room's spec when the walk starts shut in it, else {}.
var annex := {}
## Work decks the game declares, and personnel lifts joining their landings.
var decks: Array = []
var rides: Array = []
# Results
var seats: Array = []
var controls: Array = []
var used_controls: Array = []
var mechanisms: Array = []
var structure: Dictionary = {}
var page_of: Dictionary = {}
var page_key: Dictionary = {}
var seen_pages: Array = []

func _initialize() -> void:call_deferred("run")

func run() -> void:
	started = Time.get_ticks_msec()
	for arg in OS.get_cmdline_user_args():
		var text := str(arg)
		# Prefixed: the workshop reads --stage= itself (and would stage from scratch).
		if text.begins_with("--geo-") and text.contains("="):args[text.substr(6).get_slice("=",0)] = text.get_slice("=",1)
	var stage: String = args.get("stage","")
	wanted_pages = Array(str(args.get("pages","")).split("|",false))
	checks_wanted = Array(str(args.get("checks","placement,reach,walk,mechanism,structure")).split(",",false))
	if ResourceLoader.exists("res://scripts/player_names.gd"):Names = load("res://scripts/player_names.gd")
	game = await boot_save(str(args.get("fixture","")),stage) if not str(args.get("fixture","")).is_empty() else null
	if game == null:
		push_error("GEOMETRY_SNAPSHOT no staged save for "+stage+" at "+str(args.get("fixture","")))
		quit(2);return
	await frames(2)
	_mark("boot")
	space = game.get_world_3d().direct_space_state
	_read_player()
	_collect_bodies()
	_mark("bodies")
	_build_walk()
	_mark("walk")
	if "reach" in checks_wanted:
		for entry in game.equipment.controls():controls.append(_control_record(entry,"stage start"))
	_mark("controls")
	if "mechanism" in checks_wanted:await _sweep_mechanisms()
	_mark("mechanisms")
	# rig_support_chain_test describes the rigs at home, in the foot stage.
	if "structure" in checks_wanted and stage == "foot":_structure()
	_mark("structure")
	# The walk check needs the pages' aim points too (which decks they use).
	# The last stage has nothing left to complete.
	if checks_wanted.any(func(c):return c in ["placement","reach","walk"]) and stage != Stages.ALL.back():
		var stages = Stages.new(game)
		_index_pages()
		stages.observer = self
		runner = stages
		var error: String = stages.complete(stage)
		stages.observer = null
		# Reported once, as the review's stage finding (not an engine error).
		if not error.is_empty():print("GEOMETRY_SNAPSHOT stage "+stage+" did not complete: "+error)
		timings["stage_error"] = error
	_mark("seats")
	_write(stage)
	print("GEOMETRY_SNAPSHOT done: %d bodies, %d stands (%d walkable), %d seats, %d controls, %.1f s"%[bodies.size(),cx.size(),_count_reachable(),seats.size(),controls.size()+used_controls.size(),(Time.get_ticks_msec()-started)/1000.0])
	game.free()
	quit(0)

func _mark(label: String) -> void:
	timings[label] = Time.get_ticks_msec()-started

func _read_player() -> void:
	var player: CharacterBody3D = game.player
	var collision: CollisionShape3D = game.player_collision
	if collision != null and collision.shape is CapsuleShape3D:
		radius = collision.shape.radius;height = collision.shape.height;capsule_y = collision.position.y
	eye = game.camera.position.y
	floor_angle = player.floor_max_angle
	reach = float(game.REACH)
	# The tallest edge the capsule's round foot rides up: its contact normal
	# there is the steepest floor the controller still walks on.
	step = radius*(1.0-cos(floor_angle))
	capsule_shape.radius = radius;capsule_shape.height = height
	capsule_query.shape = capsule_shape;capsule_query.collision_mask = game.WORLD_MASK
	capsule_query.exclude = _excluded()
	spawn = Vector3(game.SPAWN[0],game.SPAWN[1],game.SPAWN[2])
	annex = _annex()
	if not annex.is_empty():spawn = Vector3(annex.start[0],annex.start[1],annex.start[2])

func _excluded() -> Array[RID]:
	var out: Array[RID] = [game.player.get_rid()]
	for body in game.bodies.values():
		if body.held:out.append(body.get_rid())
	if is_instance_valid(game.components.held_body):out.append(game.components.held_body.get_rid())
	return out

# ------------------------------------------------------------------ bodies
func _collect_bodies() -> void:
	for node in game.find_children("*","CollisionObject3D",true,false):
		if node is Area3D or node == game.player:continue
		var body: CollisionObject3D = node
		var shapes: Array = []
		for child in body.get_children():
			if child is CollisionShape3D and not child.disabled and child.shape != null:shapes.append(_shape_record(child.shape,child.global_transform))
		if shapes.is_empty():continue
		body_index[body.get_instance_id()] = bodies.size()
		body_nodes.append(body);body_starts.append(body.global_transform)
		var owner := _owner(body)
		var record := {"id":_stable_id(body),"kind":body.get_class(),"layer":body.collision_layer,"mask":body.collision_mask,
			"owner":owner,"name":_name(body),"shapes":shapes}
		if body.has_meta("carried_by"):record["carried_by"] = str(body.get_meta("carried_by"))
		if body.has_meta("platform_kit_collision"):record["platform_kit"] = true
		if body.has_meta("blockout_id"):record["blockout_id"] = str(body.get_meta("blockout_id"))
		bodies.append(record)

## Node path below the workshop, with engine-made names reduced to their class
## and a sibling count, so ids hold across runs of the same build.
func _stable_id(node: Node) -> String:
	var parts: Array = []
	var at: Node = node
	while at != null and at != game:
		var title := str(at.name)
		if title.begins_with("@"):
			var same := 0
			for sibling in at.get_parent().get_children():
				if sibling == at:break
				if sibling.get_class() == at.get_class() and str(sibling.name).begins_with("@"):same += 1
			title = "%s#%d"%[at.get_class(),same]
		parts.push_front(title)
		at = at.get_parent()
	return "/".join(parts)

func _owner(body: Node) -> Dictionary:
	if body.has_meta("assembly_id"):return {"type":"robot","id":str(game.model.top_level(str(body.get_meta("assembly_id"))))}
	if body is WorkshopPart:return {"type":"loose","id":str(body.kind)}
	var at: Node = body
	while at != null and at != game:
		var id: Variant = at.get("equipment_id")
		if id is String and not id.is_empty():return {"type":"equipment","id":id}
		at = at.get_parent()
	if body.has_meta("blockout_id"):return {"type":"scenery","id":str(body.get_meta("blockout_id"))}
	return {"type":"scenery","id":str(body.name)}

func _name(collider: Object) -> String:
	if Names == null or not collider is Node:return ""
	return str(Names.obstacle(game.model,collider))

func _shape_record(shape: Shape3D, xf: Transform3D) -> Dictionary:
	var out := {"type":shape.get_class().trim_suffix("Shape3D").to_lower(),"xf":_xf(xf)}
	if shape is BoxShape3D:out["size"] = _v(shape.size)
	elif shape is SphereShape3D:out["radius"] = shape.radius
	elif shape is CapsuleShape3D or shape is CylinderShape3D:out["radius"] = shape.radius;out["height"] = shape.height
	elif shape is ConvexPolygonShape3D:out["points"] = Array(shape.points).map(func(p):return _v(p))
	else:
		var box: AABB = shape.get_debug_mesh().get_aabb()
		out["aabb"] = [_v(box.position),_v(box.size)]
	return out

static func _v(p: Vector3) -> Array:return [snappedf(p.x,.0001),snappedf(p.y,.0001),snappedf(p.z,.0001)]
static func _xf(t: Transform3D) -> Array:
	var b := t.basis
	return [snappedf(b.x.x,.00001),snappedf(b.y.x,.00001),snappedf(b.z.x,.00001),snappedf(t.origin.x,.0001),
		snappedf(b.x.y,.00001),snappedf(b.y.y,.00001),snappedf(b.z.y,.00001),snappedf(t.origin.y,.0001),
		snappedf(b.x.z,.00001),snappedf(b.y.z,.00001),snappedf(b.z.z,.00001),snappedf(t.origin.z,.0001)]

func _body_of(collider: Object) -> int:
	return int(body_index.get(collider.get_instance_id(),-1)) if collider != null else -1

# ------------------------------------------------------------------ walk grid
## While the player is shut in the orientation room, the hangar put away, its
## floor is all there is to walk.
func _annex() -> Dictionary:
	var room: Node = game.equipment.get_equipment("orientation")
	return room.spec if room != null and room.hidden_part() == "hangar" else {}

## [x low, x high, z low, z high] of the only room there is to walk, or [].
func _room() -> Array:
	return [] if annex.is_empty() else [annex.annex.x0,annex.annex.x1,annex.annex.z0,annex.annex.z1]

## The hangar floor's extent; every walkable place lies above it.
func _floor_bounds() -> AABB:
	if not annex.is_empty():
		var at: Dictionary = annex.annex
		return AABB(Vector3(at.x0,at.floor-1,at.z0),Vector3(at.x1-at.x0,1,at.z1-at.z0))
	var out := AABB()
	# The hall's floor lies in four pieces round the chest lift's pit.
	for id in ["floor","floor_west","floor_front","floor_rear"]:
		var floor_body: Node = game.find_child(id+"Solid",true,false)
		if not floor_body is CollisionObject3D:continue
		for child in floor_body.get_children():
			if child is CollisionShape3D:
				var box: AABB = child.global_transform*child.shape.get_debug_mesh().get_aabb()
				out = box if out.size == Vector3.ZERO else out.merge(box)
	if out.size == Vector3.ZERO:out = AABB(Vector3(-20,-.3,-10),Vector3(50,1,50))
	return out

## Whether the standing capsule fits with its foot on `at` (surface normal `ny`).
func capsule_clear(at: Vector3, ny: float) -> bool:
	var lift: float = radius/maxf(ny,.5)-radius+.01
	capsule_query.transform = Transform3D(Basis.IDENTITY,at+Vector3(0,capsule_y+lift,0))
	return space.intersect_shape(capsule_query,1).is_empty()

func _build_walk() -> void:
	var bounds := _floor_bounds()
	var floor_top: float = bounds.end.y
	grid_origin = Vector2(bounds.position.x,bounds.position.z)
	grid_dims = Vector2i(int(bounds.size.x/CELL),int(bounds.size.z/CELL))
	var ray := PhysicsRayQueryParameters3D.create(Vector3.ZERO,Vector3.ZERO,game.WORLD_MASK)
	ray.exclude = _excluded()
	var probe := PhysicsRayQueryParameters3D.create(Vector3.ZERO,Vector3.ZERO,game.WORLD_MASK)
	probe.exclude = ray.exclude
	var min_ny := cos(floor_angle)
	for ix in grid_dims.x:
		for iz in grid_dims.y:
			var x: float = grid_origin.x+(ix+.5)*CELL;var z: float = grid_origin.y+(iz+.5)*CELL
			ray.from = Vector3(x,Y_TOP,z);ray.to = Vector3(x,floor_top-.3,z)
			var levels: Array = []
			for k in 12:
				var hit: Dictionary = space.intersect_ray(ray)
				if hit.is_empty():break
				var p: Vector3 = hit.position
				if hit.normal.y >= min_ny-.0001:
					var place: Array = [p,hit.normal.y,hit.collider,0] if capsule_clear(p,hit.normal.y) else _nudged(p,min_ny,probe)
					if not place.is_empty():
						var at: Vector3 = place[0]
						levels.push_front(cx.size())
						cx.append(at.x);cy.append(at.y);cz.append(at.z);cny.append(place[1]);cbody.append(_body_of(place[2]));cnudged.append(place[3])
				ray.from = p+Vector3(0,-.02,0)
			if not levels.is_empty():column_cells[Vector2i(ix,iz)] = levels
	for i in cbody.size():
		if not body_cells.has(cbody[i]):body_cells[cbody[i]] = PackedInt32Array()
		body_cells[cbody[i]].append(i)
	creach.resize(cx.size())
	creach.fill(0)
	_flood()
	_decks()

## A place within the column beside `p` where the capsule fits on the same
## surface: [foot, normal y, collider, 1], or [] when none does.
func _nudged(p: Vector3, min_ny: float, probe: PhysicsRayQueryParameters3D) -> Array:
	for axis in [Vector3.RIGHT,Vector3.BACK]:
		for d in NUDGES:
			var at: Vector3 = p+axis*d
			probe.from = at+Vector3(0,.3,0);probe.to = at+Vector3(0,-.3,0)
			var hit: Dictionary = space.intersect_ray(probe)
			if hit.is_empty() or hit.normal.y < min_ny-.0001 or absf(hit.position.y-p.y) > .2:continue
			if capsule_clear(hit.position,hit.normal.y):return [hit.position,hit.normal.y,hit.collider,1]
	return []

func _cell_column(p: Vector3) -> Vector2i:
	return Vector2i(int(floor((p.x-grid_origin.x)/CELL)),int(floor((p.z-grid_origin.y)/CELL)))

## The cell under `p`: in its column (or a neighbour), the level nearest below.
func cell_at(p: Vector3, tolerance: float = .35) -> int:
	var base := _cell_column(p)
	var best := -1;var best_d := INF
	for dx in [0,-1,1]:
		for dz in [0,-1,1]:
			for i in column_cells.get(base+Vector2i(dx,dz),[]):
				var dy: float = p.y-cy[i]
				if dy < -.2 or dy > tolerance:continue
				var d: float = Vector2(cx[i]-p.x,cz[i]-p.z).length()+absf(dy)*.5
				if d < best_d:best_d = d;best = i
	return best

## Breadth-first from the spawn's cell over moves the capsule can walk: level
## or up by no more than its step plus the slope it stands on, and down any
## drop, each with the capsule cast clear between the two places.
func _flood() -> void:
	spawn_cell = cell_at(spawn,.5)
	if spawn_cell < 0:return
	creach[spawn_cell] = 1
	var queue: Array[int] = [spawn_cell]
	_spread_walk(queue)
	# Personnel lifts: a car the player can walk onto carries them to every
	# stop; the landings beside its shaft there are walked from.
	var lifts: Array = game.equipment.all().filter(func(e):return e.get("stops") is Array and e.get("deck") is CollisionObject3D)
	var changed := true
	while changed:
		changed = false
		for lift in lifts:
			var deck: CollisionObject3D = lift.deck
			var index := _body_of(deck)
			var boarded := false
			for i in cx.size():
				if creach[i] and cbody[i] == index:boarded = true;break
			var known: Array = rides.filter(func(r):return r.machine == str(lift.equipment_id))
			if known.is_empty():rides.append({"machine":str(lift.equipment_id),"boarded":boarded,"stops":Array(lift.stops)})
			else:known[0].boarded = boarded
			if not boarded:continue
			var size: Vector2 = lift.deck_size
			var base: Transform3D = lift.global_transform
			var seeds: Array[int] = []
			for stop in lift.stops:
				var top: float = base.origin.y+float(stop)
				for i in cx.size():
					if creach[i] or absf(cy[i]-top) > .12:continue
					var local: Vector3 = base.affine_inverse()*Vector3(cx[i],cy[i],cz[i])
					if absf(local.x) <= size.x/2+1.0 and absf(local.z) <= size.y/2+1.0:
						creach[i] = 1;seeds.append(i)
			if not seeds.is_empty():
				_spread_walk(seeds);changed = true

func _spread_walk(queue: Array[int]) -> void:
	var cast := PhysicsShapeQueryParameters3D.new();cast.shape = capsule_shape;cast.collision_mask = game.WORLD_MASK;cast.exclude = _excluded()
	var head := 0
	var flat_ny := cos(deg_to_rad(1.0))
	while head < queue.size():
		var a: int = queue[head];head += 1
		var column := _cell_column(Vector3(cx[a],0,cz[a]))
		var tan_a: float = sqrt(maxf(0.0,1.0-cny[a]*cny[a]))/cny[a]
		for offset in [Vector2i(1,0),Vector2i(-1,0),Vector2i(0,1),Vector2i(0,-1)]:
			for b in column_cells.get(column+offset,[]):
				if creach[b]:continue
				var dy: float = cy[b]-cy[a]
				var tan_b: float = sqrt(maxf(0.0,1.0-cny[b]*cny[b]))/cny[b]
				if dy > step+CELL*maxf(tan_a,tan_b)+.001:continue
				var open := false
				if absf(dy) < .005 and cny[a] > flat_ny and cny[b] > flat_ny and not cnudged[a] and not cnudged[b]:
					open = true
				else:
					var lift: float = step+radius/maxf(cny[a],.5)-radius+.01
					var from := Vector3(cx[a],cy[a]+capsule_y+lift,cz[a])
					var to := Vector3(cx[b],(cy[b] if dy > -step else cy[a])+capsule_y+lift,cz[b])
					cast.transform = Transform3D(Basis.IDENTITY,from);cast.motion = to-from
					var fractions: PackedFloat32Array = space.cast_motion(cast)
					open = fractions.size() > 0 and fractions[0] >= .999
				if open:
					creach[b] = 1
					queue.append(b)

## Work decks the game declares: platform kit deck slabs ("<id>_Deck"), the
## blockout's walkways and landings, and equipment that lists gallery decks in
## its data (the hip rig before the platform kit). Footprint and walking top.
func _decks() -> void:
	var words := ["deck","walkway","landing","gallery","balcony","mezzanine","catwalk"]
	for record in bodies:
		var id: String = str(record.get("blockout_id",record.id)).to_lower()
		var leaf: String = id.get_slice("/",id.get_slice_count("/")-1)
		if record.owner.type in ["robot","loose"] or record.shapes.size() != 1 or record.shapes[0].type != "box":continue
		# Put away (no collision layer): not a deck while it is.
		if not int(record.layer) & game.WORLD_MASK:continue
		if not words.any(func(w):return leaf.contains(w)):continue
		var shape: Dictionary = record.shapes[0]
		var xf: Array = shape.xf;var size: Array = shape.size
		var basis := Basis(Vector3(xf[0],xf[4],xf[8]),Vector3(xf[1],xf[5],xf[9]),Vector3(xf[2],xf[6],xf[10]))
		if absf(basis.y.normalized().y) < .999:continue
		var box := AABB(Vector3(-size[0],-size[1],-size[2])/2,Vector3(size[0],size[1],size[2]))
		var world := Transform3D(basis,Vector3(xf[3],xf[7],xf[11]))*box
		if world.size.x*world.size.z < .5 or world.end.y < .3:continue
		decks.append({"id":record.id,"source":"named","footprint":[world.position.x,world.end.x,world.position.z,world.end.z],"top":world.end.y})
	for equipment in game.equipment.all():
		var spec: Variant = equipment.get("spec")
		if not spec is Dictionary or not spec.get("gallery") is Dictionary:continue
		for k in spec.gallery.get("decks",[]).size():
			var deck: Dictionary = spec.gallery.decks[k]
			var centre: Vector3 = equipment.global_transform*Vector3(deck.center[0],deck.center[1],deck.center[2])
			var half := Vector3(deck.size[0],deck.size[1],deck.size[2])/2
			var footprint := [centre.x-half.x,centre.x+half.x,centre.z-half.z,centre.z+half.z]
			if decks.any(func(d):return absf(d.top-(centre.y+half.y)) < .02 and absf(d.footprint[0]-footprint[0]) < .05 and absf(d.footprint[2]-footprint[2]) < .05):continue
			decks.append({"id":"%s/gallery.decks[%d]"%[equipment.equipment_id,k],"source":"equipment data","footprint":footprint,"top":centre.y+half.y})

func _count_reachable() -> int:
	var n := 0
	for flag in creach:n += flag
	return n

## Which bodies with places on them have moved since the grid was made, and how far.
func _note_moved() -> void:
	moved.clear()
	for index in body_cells:
		if index < 0 or not is_instance_valid(body_nodes[index]) or not body_nodes[index].is_inside_tree():continue
		var now: Transform3D = body_nodes[index].global_transform
		if not now.is_equal_approx(body_starts[index]):moved[index] = now*body_starts[index].affine_inverse()

## Where a place is now: one on a walkway or table that has moved rides on it.
func foot_now(i: int) -> Vector3:
	var foot := Vector3(cx[i],cy[i],cz[i])
	return moved[cbody[i]]*foot if moved.has(cbody[i]) else foot

## Walkable cells whose standing eye is within reach of `point`, nearest first.
func stands_near(point: Vector3, extra: float = 0.0) -> Array:
	var out: Array = []
	var base := _cell_column(point)
	var span := int(ceil((reach+extra)/CELL))+1
	var near: Array = []
	for dx in range(-span,span+1):
		for dz in range(-span,span+1):
			for i in column_cells.get(base+Vector2i(dx,dz),[]):
				if not moved.has(cbody[i]):near.append(i)
	# A body that has tipped is no floor any more.
	for index in moved:
		if moved[index].basis.y.y > .999:near.append_array(body_cells[index])
	for i in near:
		if not creach[i]:continue
		var foot := foot_now(i)
		var d: float = (foot+Vector3(0,crouch_eye,0)).distance_to(point)
		var d2: float = (foot+Vector3(0,eye,0)).distance_to(point)
		if minf(d,d2) <= reach+extra:out.append([minf(d,d2),i])
	out.sort_custom(func(p,q):return p[0] < q[0])
	return out.map(func(p):return p[1])

# ------------------------------------------------------------------ reach and sight
## The game's own rule (targeting.access / components.access): the eye within
## REACH of the aim point and the point in sight (targeting.can_see with the
## target's receivers, body-hit allowance and sight depth), standing or
## crouched, from walkable stands. `keep_all` keeps every passing stand.
func reach_record(point: Vector3, allowed: Array, body_hit: bool, depth: float, keep_all: bool = false) -> Dictionary:
	var tested := 0;var passing := 0;var best := INF
	var stands: Array = [];var blockers: Dictionary = {}
	var excluded := _excluded()
	for i in stands_near(point):
		var foot := foot_now(i)
		if not capsule_clear(foot,cny[i]):continue
		for eye_h in [eye,crouch_eye]:
			var at: Vector3 = foot+Vector3(0,eye_h,0)
			var d: float = at.distance_to(point)
			best = minf(best,d)
			if d > reach:continue
			tested += 1
			if game.targeting.can_see(point,allowed,body_hit,depth,at):
				passing += 1
				if keep_all or stands.size() < ENOUGH:stands.append([snappedf(foot.x,.001),snappedf(foot.y,.001),snappedf(foot.z,.001),eye_h,i])
			elif blockers.size() < 12 or passing == 0:
				var q := PhysicsRayQueryParameters3D.create(at,point,game.WORLD_MASK);q.exclude = excluded
				var hit: Dictionary = space.intersect_ray(q)
				var key: String = "none" if hit.is_empty() else (bodies[_body_of(hit.collider)].id if _body_of(hit.collider) >= 0 else str(hit.collider))
				blockers[key] = int(blockers.get(key,0))+1
		if not keep_all and passing >= ENOUGH:break
	var top: Array = blockers.keys()
	top.sort_custom(func(p,q):return blockers[p] > blockers[q])
	var out := {"tested":tested,"passing":passing,"nearest":snappedf(best,.001) if best < INF else -1.0,"stands":stands,
		"blockers":top.slice(0,4).map(func(k):return [k,blockers[k]])}
	if passing == 0:out["platform"] = _platform_reach(point,allowed,body_hit,depth)
	if passing == 0 and out.platform.is_empty():out["ropes"] = _rope_reach(point,allowed,body_hit,depth)
	return out

## The gantry ropes a player hanging on them reaches and sees `point` from, by the
## game's own prediction (rope_access.gd serves(): straight down, or swung against
## what is in front). It is the one that lights those ropes for the manual's work.
func _rope_reach(point: Vector3, allowed: Array, body_hit: bool, depth: float) -> Array:
	var rope: Node = game.equipment.get_equipment("rope_access")
	if rope == null:return []
	return rope.stations.keys().filter(func(id):
		rope._prediction_budget = 1
		return rope.serves(id,{"point":point,"allowed":allowed,"body_hit":body_hit,"depth":depth}))

## Places on the mobile platform's deck that reach and see `point`, for an
## aim point no walkable stand serves (hip_reach_audit_test's rule): its base
## fits on walkable floor with the deck edge at the spot (either way round),
## its deck and rails fit above the base, and a person fits on the deck. It
## does not drive the platform there.
func _platform_reach(point: Vector3, allowed: Array, body_hit: bool, depth: float) -> Array:
	var platform: Node = game.equipment.get_equipment("mobile_platform")
	var data: Variant = platform.get("spec") if platform != null else null
	if not data is Dictionary:return []
	var base_size := Vector2(data.size[0],data.size[1]);var deck_size := Vector2(data.deck_size[0],data.deck_size[1])
	var low: float = data.heights[0];var high: float = data.heights[1]
	var box := BoxShape3D.new()
	var q := PhysicsShapeQueryParameters3D.new();q.collision_mask = game.WORLD_MASK;q.exclude = _excluded();q.shape = box
	var shift: float = (base_size.y-deck_size.y)/2
	var found: Array = []
	for ix in range(-8,9):
		for iz in range(-8,9):
			var x: float = point.x+ix*.3;var z: float = point.z+iz*.3
			var floor_cell := cell_at(Vector3(x,.1,z),.2)
			if floor_cell < 0 or not creach[floor_cell] or cy[floor_cell] > .05:continue
			for h in [low,lerpf(low,high,.25),lerpf(low,high,.5),lerpf(low,high,.75),high]:
				var ok := false
				for placement in [[Vector2(base_size.x,base_size.y),Vector2(deck_size.x,deck_size.y),Vector3(0,0,shift)],[Vector2(base_size.x,base_size.y),Vector2(deck_size.x,deck_size.y),Vector3(0,0,-shift)],
						[Vector2(base_size.y,base_size.x),Vector2(deck_size.y,deck_size.x),Vector3(shift,0,0)],[Vector2(base_size.y,base_size.x),Vector2(deck_size.y,deck_size.x),Vector3(-shift,0,0)]]:
					box.size = Vector3(placement[0].x,h,placement[0].y)
					q.transform = Transform3D(Basis.IDENTITY,Vector3(x,h/2+.03,z)+placement[2])
					if not space.intersect_shape(q,1).is_empty():continue
					box.size = Vector3(placement[1].x,1.1,placement[1].y)
					q.transform = Transform3D(Basis.IDENTITY,Vector3(x,h+.6,z)+placement[2])
					if space.intersect_shape(q,1).is_empty():ok = true;break
				if not ok or not capsule_clear(Vector3(x,h,z),1.0):continue
				for eye_h in [eye,crouch_eye]:
					var at := Vector3(x,h+eye_h,z)
					if at.distance_to(point) <= reach and game.targeting.can_see(point,allowed,body_hit,depth,at):
						found.append([snappedf(x,.001),snappedf(h,.001),snappedf(z,.001),eye_h])
						if found.size() >= ENOUGH:return found
	return found

func _control_record(entry: Dictionary, when: String) -> Dictionary:
	var point: Vector3 = entry.get("point",entry.node.global_position)
	var controller: Object = entry.get("controller")
	var record := {"machine":str(controller.get("equipment_id")) if controller != null else "","action":str(entry.get("action","")),
		"label":str(entry.get("label","")),"point":_v(point),"when":when,"allow_body_hit":bool(entry.get("allow_body_hit",false))}
	record["reach"] = reach_record(point,entry.get("allowed",[]),entry.get("allow_body_hit",false),.065)
	# A control its machine refuses now (rolled out of reach, interlocked) is
	# judged when the stage uses it, not here.
	if controller != null:
		record["refusal"] = str(EquipmentRegistry.control_refusal(game,controller,str(entry.get("action","")),entry.get("performs",{})))
	var kit: Object = entry.get("kit")
	if kit != null and kit.has_method("stand"):
		var kit_id := str(entry.get("kit_id",""))
		var foot: Vector3 = kit.stand(kit_id)
		if not foot.is_finite():
			# The machine found nowhere a person can work it (Vector3.INF).
			record["stand"] = []
			record["stand_walkable"] = false
			record["stand_why"] = "its machine found no place to stand"
			return record
		record["stand"] = _v(foot)
		var rides: bool = kit.get("specs") is Dictionary and bool(kit.specs.get(kit_id,{}).get("stand_on_mount",false))
		if rides:
			var judged := _riding_stand(foot,point,entry.get("allowed",[]),bool(entry.get("allow_body_hit",false)))
			record["stand_walkable"] = judged.walkable
			record["stand_sees"] = judged.sees
			record["stand_why"] = judged.why
		else:
			var cell := cell_at(foot+Vector3(0,.1,0),.4)
			record["stand_walkable"] = cell >= 0 and creach[cell] == 1
	return record

## A stand on a deck that rides its machine (a walkway lever on its walkway,
## which rides the transfer table): the walk grid is the stage start's, so
## the surface under the stand now must be a body the grid reached then (the
## same deck, moved with its machine), a person must fit there, and the
## control must be in reach and sight from a standing or crouching eye there.
func _riding_stand(foot: Vector3, point: Vector3, allowed: Array, body_hit: bool) -> Dictionary:
	var probe := PhysicsRayQueryParameters3D.create(foot+Vector3(0,.6,0),foot-Vector3(0,.6,0))
	probe.exclude = _excluded()
	var hit := space.intersect_ray(probe)
	if hit.is_empty() or float(hit.normal.y) < cos(floor_angle):return {"walkable":false,"sees":false,"why":"no walkable surface under it"}
	var index := _body_of(hit.collider)
	var reached := false
	for i in creach.size():
		if creach[i] and cbody[i] == index:
			reached = true
			break
	var at: Vector3 = hit.position
	var why := ""
	if not reached:why = "it stands on %s, which no walk from the spawn reaches"%_name(hit.collider)
	elif not capsule_clear(at,float(hit.normal.y)):
		var blocking: Array = space.intersect_shape(capsule_query,1)
		why = "a person does not fit there (%s in the way)"%(_name(blocking[0].collider) if not blocking.is_empty() else "something")
	var sees := false
	for eye_h in [eye,crouch_eye]:
		var from := at+Vector3(0,eye_h,0)
		if from.distance_to(point) <= reach and game.targeting.can_see(point,allowed,body_hit,.065,from):
			sees = true
			break
	return {"walkable":why.is_empty(),"sees":sees,"why":why}

# ------------------------------------------------------------------ stage observer
func _index_pages() -> void:
	for owner in game.model.assemblies:
		var manual: Array = game.runtime.definition(owner).get("manual",[])
		for index in manual.size():
			var page: Dictionary = manual[index]
			# Foot pages carry a step id (F01); hip pages only a title. The
			# manual chapters (and run_review.py) name a page "<owner>:<index>".
			var id := str(page.get("step",page.get("title","")))
			for sid in page.get("slots",[]):
				page_of[owner+"|"+str(sid)] = id
				page_key[owner+"|"+str(sid)] = "%s:%d"%[owner,index]

## A page is named by its step (F01), its title, or "<owner>:<index>".
func _wanted(owner: String, sid: String) -> bool:
	if wanted_pages.is_empty():return true
	var names := [str(page_of.get(owner+"|"+sid,"")).to_lower(),str(page_key.get(owner+"|"+sid,"")).to_lower()]
	return wanted_pages.any(func(p):return str(p).to_lower() in names)

func before_control(controller: Node, action: String) -> void:
	_sync_bodies()
	# The runner's action may name the mechanism ("rise+"); the player's control
	# can be a per-lane key or a kit handle (control_action maps it).
	if controller.has_method("control_action"):action = str(controller.control_action(action))
	for entry in controller.controls():
		if str(entry.get("action","")) != action:continue
		if "reach" in checks_wanted:used_controls.append(_control_record(entry,"before use"))
		else:used_controls.append({"machine":str(controller.get("equipment_id")),"action":action,"label":str(entry.get("label","")),
			"point":_v(entry.get("point",entry.node.global_position)),"when":"before use"})

## The stage runner's fill: page by page in manual order, each page's
## carried parts one at a time and then its hardware, every connection judged
## in the state just before it goes in (tests/kit/aim_visibility.gd's order).
func fill(owner: String, permitted: Array) -> void:
	var definition: Dictionary = game.runtime.definition(owner)
	var allowed: Array = permitted if not permitted.is_empty() else definition.slots.keys()
	if definition.has("triggers") and definition.get("workbench_stands",false):
		var drive: Node = game.equipment.get_equipment(definition.drive)
		for page in definition.manual:
			for objective in page.objectives:
				if objective.op=="fit":
					for sid in objective.slots:
						if sid not in allowed or not game.model.assemblies[owner].slots[sid].is_empty():continue
						_judge(owner,sid)
						if Staging.fill(game,owner,[sid],1)!=1:
							push_error("GEOMETRY_SNAPSHOT cannot fit "+owner+" "+sid)
							return
				elif objective.command==drive.pending() and objective.command!="shelve":
					before_control(drive,objective.command+":"+owner)
					drive.work(owner,objective.command)
		return
	if definition.has("pump"):
		_fill_pump(owner,definition.manual,allowed)
		return
	for page in definition.get("manual",[]):
		var slots: Array = page.get("slots",[]).filter(func(sid):return sid in allowed)
		var on: Dictionary = game.model.assemblies[owner].slots
		slots = slots.filter(func(sid):return str(on[sid]).is_empty())
		# Nothing of it goes on yet (a later trip's page).
		if not slots.any(func(sid):return game.model.slot_definition(owner,sid).get("requires",[]).all(func(id):return not str(on[id]).is_empty())):continue
		_walkways(page,true)
		# A single clamp releases only after the matching fastener. Judge
		# those pairs in manual order. Other pocket items still form a batch.
		var immediate: Array = []
		for bolts in page.get("fasten_first",{}).values():
			if bolts is Array:immediate.append_array(bolts)
			else:immediate.append(bolts)
		var hardware: Array = []
		for sid in slots:
			if _pocket(owner,sid) and sid not in immediate:
				hardware.append(sid)
				continue
			_judge(owner,sid)
			var installed := Staging.fill(game,owner,[sid],1)
			if sid in immediate and installed!=1:
				push_error("GEOMETRY_SNAPSHOT cannot fasten "+owner+" "+sid)
				return
		for sid in hardware:_judge(owner,sid)
		if not hardware.is_empty():Staging.fill(game,owner,hardware)
		_walkways(page,false)
	var skipped: Dictionary = {}
	while true:
		var next := ""
		for sid in allowed:
			if skipped.has(sid) or not str(game.model.assemblies[owner].slots[sid]).is_empty():continue
			var spec: Dictionary = game.model.slot_definition(owner,sid)
			if spec.has("assembly") or not spec.get("requires",[]).all(func(id):return not str(game.model.assemblies[owner].slots[id]).is_empty()):continue
			next = sid;break
		if next.is_empty():return
		_judge(owner,next)
		if Staging.fill(game,owner,[next],1) == 0:skipped[next] = true

## A pump has a test page with no slots, an elbow that must swing between
## two fits, and a turnover before the nozzle. Follow the actual objectives,
## including pocket pieces between carried parts (the impeller spacer).
## Check each control before moving it and each seat before supplying it.
func _fill_pump(owner: String, pages: Array, allowed: Array) -> void:
	var drive: Node = game.equipment.get_equipment("pump_drive")
	var state: Dictionary = drive.pumps[owner]
	for page in pages:
		for objective in page.objectives:
			if objective.op == "fit":
				for sid in objective.slots:
					if sid not in allowed or not game.model.assemblies[owner].slots[sid].is_empty():continue
					_judge(owner,sid)
					if Staging.fill(game,owner,[sid],1) != 1:
						push_error("GEOMETRY_SNAPSHOT cannot fit "+owner+" "+sid)
						return
				continue
			var command: String = objective.command
			if state.made.has(command):continue
			var entries: Array = drive._entries(owner,command)
			if entries.size() != 1:
				push_error("GEOMETRY_SNAPSHOT missing pump control "+owner+" "+command)
				return
			before_control(entries[0].controller,entries[0].action)
			match command:
				"spin","lock":
					drive.turn(owner,command,1.0)
				"invert":
					drive._invert(owner)
			if not state.made.has(command):
				push_error("GEOMETRY_SNAPSHOT cannot complete "+owner+" "+command)
				return
			# The next seat is measured in the same physics tick.
			game.refresh_assembly_collision(owner)

## The leg rig's walkways, moved where the page asks: before its first part, or after its
## last. The rig refuses here whatever it refuses the player.
func _walkways(page: Dictionary, before: bool) -> void:
	var fitted := false
	for objective in page.get("objectives",[]):
		if str(objective.op) == "fit":fitted = true
		var command := str(objective.get("command",""))
		if str(objective.get("machine","")) != "leg_rail" or not command.begins_with("gallery_") or fitted == before:continue
		var error: String = runner.gallery_to(game.equipment.get_equipment("leg_rail"),command.get_slice(":",0),["stow","low","high"].find(command.get_slice(":",1)))
		if not error.is_empty():print("GEOMETRY_SNAPSHOT "+str(page.get("title",""))+": "+error)
		page_deck = ("GalleryL" if command.begins_with("gallery_l") else "GalleryR") if command.ends_with(":high") else ""

func _pocket(owner: String, sid: String) -> bool:
	var kind := str(game.model.slot_definition(owner,sid).get("accepts",""))
	return game.model.definitions.parts.has(kind) and str(game.model.definitions.parts[kind].get("carry_class","")) == "pocket"

## A moved node reaches the physics server only when the scene tree flushes
## its transform notifications (next frame); the stage runner moves machines
## and installs parts within one frame. Push every pending pose now, so the
## queries below see the workshop as it stands.
func _sync_bodies() -> void:
	for node in game.find_children("*","CollisionObject3D",true,false):node.force_update_transform()
	_note_moved()

## One seat in its fill-time state, if it can be filled now.
func _judge(owner: String, sid: String) -> void:
	if not _wanted(owner,sid):return
	# The whole stage is filled in one frame and the manual follows a frame later; a refusal may ask what is lit.
	game.manual_progress.refresh()
	_sync_bodies()
	var slots: Dictionary = game.model.assemblies[owner].slots
	if not str(slots[sid]).is_empty():return
	var spec: Dictionary = game.model.slot_definition(owner,sid)
	if spec.has("assembly") or not spec.has("accepts"):return
	if not spec.get("requires",[]).all(func(id):return not str(slots[id]).is_empty()):return
	if not EquipmentRegistry.gate_error(game,owner,sid).is_empty():return
	var child_target := str(spec.get("target_child",game.components.slot_presentation(owner,sid).get("target_child","")))
	if not child_target.is_empty() and str(slots.get(child_target,"")).is_empty():return
	var page := str(page_of.get(owner+"|"+sid,""))
	if not page in seen_pages:seen_pages.append(page)
	# The winder fits it: no hand carries it there or reaches for it.
	if spec.get("wound",false):return
	# Nor what only the crane sets down: its rider works it from the platform.
	if spec.get("source_supports",[]) == ["crane_rigging"]:return
	# A harness is one slot with two distinct click targets. Sample either
	# plug first, each against its own sight lines and reach.
	for socket in spec.get("cable_ends",[""]):
		_judge_target(owner,sid,page,spec,socket)

func _judge_target(owner: String, sid: String, page: String, spec: Dictionary, socket: String) -> void:
	var kind := str(spec.accepts)
	var definition: Dictionary = game.model.definitions.parts.get(kind,{})
	var carried: bool = str(definition.get("carry_class","")) != "pocket"
	var point: Vector3 = game.components.slot_point(owner,sid) if socket.is_empty() else game.components.cable.point(socket)
	var pose: Transform3D = game.components.slot_pose(owner,sid)
	var record := {"owner":owner,"sid":sid,"page":page,"page_key":str(page_key.get(owner+"|"+sid,"")),"kind":kind,"title":str(definition.get("title",kind)),
		"carry":"hands" if carried else "pocket","point":_v(point),"pose":_xf(pose),
		"carry_rotation_deg":definition.get("handling",{}).get("rotation_degrees",[0,0,0]),
		"shapes":definition.get("collision_shapes",[]),"service_access":game.components.service_access(owner,sid),
		"sight_depth":game.components.sight_depth(owner,sid)}
	if not socket.is_empty():record["socket"] = socket
	if "reach" in checks_wanted or "placement" in checks_wanted:
		var receivers: Array = game.components.receiving_bodies(owner,sid)
		record["reach"] = reach_record(point,receivers,game.components.service_access(owner,sid),game.components.sight_depth(owner,sid),carried and "placement" in checks_wanted)
		if carried and "placement" in checks_wanted:record["placement"] = _placement(owner,sid,spec,record.reach.stands,point,socket)
		var kept: Array = record.reach.stands
		record.reach.stands = kept.slice(0,ENOUGH)
	seats.append(record)

# ------------------------------------------------------------------ placement
## The part in hand at stands all round the seat, through the game's own
## target, ghost and click checks. Two natural held poses per stand: arrived
## walking (looking level towards the seat, then aiming) and stepped in while
## already aiming from 0.6 m back. The grip settles for SETTLE_TICKS frames
## as play does (apply_carry_intent: swept translation, then rotation).
func _placement(owner: String, sid: String, spec: Dictionary, passing: Array, point: Vector3, socket: String) -> Dictionary:
	var uid := _stock_uid(spec)
	if uid.is_empty():return {"skipped":"no hand-carried stock in a bin"}
	if spec.get("support_required",false):return {"skipped":"supported transfer"}
	# On a page that raises a walkway its player stands up there; places off it are tried
	# too, for what they show, but aren't the page's own.
	var own := passing.filter(func(stand):return page_deck.is_empty() or str(body_nodes[cbody[stand[4]]].name).begins_with(page_deck))
	# A walkway lies on one side of the seat: as many places as another part has all round.
	var nearer: Array = [] if page_deck.is_empty() else _closer(owner,sid,point,own)
	var picked := _spread(point,own+nearer,BEARINGS if page_deck.is_empty() else BEARINGS*4)
	var beside: Array = _spread(point,passing.filter(func(stand):return not stand in own)) if own.size() < passing.size() else []
	if picked.is_empty() and beside.is_empty():return {"samples":[],"candidates":0,"deck":page_deck}
	var keep_player: Transform3D = game.player.global_transform
	var keep_pitch: float = game.camera.rotation.x
	var error: String = game.model.carry_item(uid)
	if not error.is_empty():return {"skipped":"cannot take "+uid+": "+error}
	game.components.hold_at(uid,game.camera.global_transform)
	var body: WorkshopPart = game.components.held_body
	var samples: Array = []
	var t0 := Time.get_ticks_usec()
	var seat := _seat_report(owner,sid,body)
	for stand in picked:
		var foot := Vector3(stand[0],stand[1],stand[2])
		for arrival in ["walk","aim"]:samples.append(_sample(owner,sid,uid,body,foot,point,arrival,socket))
	for stand in beside:
		var sample := _sample(owner,sid,uid,body,Vector3(stand[0],stand[1],stand[2]),point,"walk",socket)
		sample["off_deck"] = true
		samples.append(sample)
	game.components.drop(true)
	# drop() queues the body's deletion; the stage runner sweeps machines next
	# in this same frame, where a queued body would still be in the way.
	if is_instance_valid(body):
		body.get_parent().remove_child(body)
		body.free()
	game.target = {}
	game.player.global_transform = keep_player
	game.camera.rotation.x = keep_pitch
	return {"samples":samples,"candidates":own.size()+nearer.size(),"deck":page_deck,"ms":(Time.get_ticks_usec()-t0)/1000.0,"seat":seat}

## The walk grid's places are CELL apart, and a person stands between them too. With none on the
## walkway in reach standing, the steps from its nearest ones towards the seat: on the same deck,
## a person fits, in reach and sight.
func _closer(owner: String, sid: String, point: Vector3, near: Array) -> Array:
	if near.any(func(stand):return is_equal_approx(float(stand[3]),eye)):return []
	var receivers: Array = game.components.receiving_bodies(owner,sid)
	var found: Array = []
	for stand in near:
		var foot := Vector3(stand[0],stand[1],stand[2])
		var step_in := Vector3(point.x-foot.x,0,point.z-foot.z).normalized()*.05
		for k in range(1,int(CELL/.05)+1):
			var at: Vector3 = foot+step_in*k
			var probe := PhysicsRayQueryParameters3D.create(at+Vector3.UP*.4,at+Vector3.DOWN*.1,game.WORLD_MASK,_excluded())
			var ground := space.intersect_ray(probe)
			if ground.is_empty() or absf(ground.position.y-foot.y) > .02 or not capsule_clear(at,1.0):break
			var from: Vector3 = at+Vector3(0,eye,0)
			if from.distance_to(point) > reach or not game.targeting.can_see(point,receivers,game.components.service_access(owner,sid),game.components.sight_depth(owner,sid),from):continue
			found.append([snappedf(at.x,.001),snappedf(at.y,.001),snappedf(at.z,.001),eye,stand[4]])
			break
	return found

## What a reviewer needs when a seat refuses from everywhere: what the part
## overlaps sitting in its seat (unpadded, so resting contact is absent), and
## how many of the lowered-in poses above it come down clear.
func _seat_report(owner: String, sid: String, body: WorkshopPart) -> Dictionary:
	var dest: Transform3D = game.components.slot_pose(owner,sid)
	var excluded: Array[RID] = [body.get_rid(),game.player.get_rid()]
	for exception in body.get_collision_exceptions():excluded.append(exception.get_rid())
	var receiving: Node = game.assembly_node(game.model.top_level(owner))
	excluded.append(receiving.get_rid())
	for member in game.runtime.descendants(game.model.top_level(owner),false):excluded.append(game.assembly_node(member).get_rid())
	var q := PhysicsShapeQueryParameters3D.new();q.collision_mask = game.WORLD_MASK;q.exclude = excluded;q.margin = 0.0
	var overlaps: Dictionary = {}
	for child in body.get_children():
		if not child is CollisionShape3D or child.disabled:continue
		q.shape = child.shape;q.transform = dest*child.transform
		for hit in space.intersect_shape(q,4):
			var rest: Dictionary = space.get_rest_info(q)
			overlaps[_name(hit.collider)+" ("+(bodies[_body_of(hit.collider)].id if _body_of(hit.collider) >= 0 else str(hit.collider))+")"] = snappedf(float(rest.get("point",Vector3.ZERO).distance_to(dest.origin)),.001) if not rest.is_empty() else 0.0
	var clear_drops := 0
	for height in [0.3,0.6,1.0]:
		if SolidHandling.sweep_contact(body,Transform3D(dest.basis,dest.origin+Vector3.UP*height),dest,excluded,game.WORLD_MASK,0.025,0.0).is_empty():clear_drops += 1
	return {"overlaps":overlaps.keys(),"clear_drops":clear_drops}

## The uid the stage runner would install (its own source when free), when it
## waits in a bin to be carried.
func _stock_uid(spec: Dictionary) -> String:
	var own: Dictionary = game.model.items.get(spec.get("pose_source",""),{})
	if own.get("kind","") == spec.accepts and str(own.get("owner","")).is_empty() and own.location == "bin":return str(spec.pose_source)
	for uid in game.model.items:
		var item: Dictionary = game.model.items[uid]
		if item.kind == spec.accepts and str(item.get("owner","")).is_empty() and item.location == "bin":return uid
	return ""

## Up to BEARINGS x RINGS stands spread round the seat: in each bearing sector
## and distance ring, the passing stand nearest the ring.
func _spread(point: Vector3, passing: Array, bearings: int = BEARINGS) -> Array:
	var buckets: Dictionary = {}
	for stand in passing:
		if not is_equal_approx(float(stand[3]),eye):continue
		var flat := Vector2(stand[0]-point.x,stand[2]-point.z)
		var sector := int(floor(fposmod(flat.angle(),TAU)/TAU*bearings))
		var ring := 0;var gap := INF
		for k in RINGS.size():
			if absf(flat.length()-RINGS[k]) < gap:gap = absf(flat.length()-RINGS[k]);ring = k
		var key := sector*10+ring
		if not buckets.has(key) or gap < buckets[key][0]:buckets[key] = [gap,stand]
	var keys: Array = buckets.keys();keys.sort()
	return keys.map(func(k):return buckets[k][1])

func _aim(at: Vector3) -> void:
	var direction: Vector3 = at-game.camera.global_position
	game.player.rotation = Vector3(0,atan2(-direction.x,-direction.z),0)
	game.camera.rotation = Vector3(atan2(direction.y,Vector2(direction.x,direction.z).length()),0,0)

func _sample(owner: String, sid: String, uid: String, body: WorkshopPart, foot: Vector3, point: Vector3, arrival: String, socket: String) -> Dictionary:
	var out := {"stand":_v(foot),"arrival":arrival}
	var excluded: Array[RID] = [body.get_rid()]
	for exception in body.get_collision_exceptions():excluded.append(exception.get_rid())
	# The part arrives in front of the player as they walked up, looking level
	# towards the seat: at the stand ("walk"), or 0.6 m back and then stepped
	# in while already aiming at the seat ("aim"), pressing against whatever
	# is in the way on the last steps.
	var away := Vector3(foot.x-point.x,0,foot.z-point.z).normalized()
	var before: Vector3 = foot if arrival == "walk" else foot+away*.6
	game.player.global_position = before;game.player.velocity = Vector3.ZERO
	_aim(Vector3(point.x,before.y+eye,point.z))
	game.apply_carry_intent(body,0.0)
	var start := Transform3D(body.carry_basis,body.carry_target)
	if not _clear(body,start,excluded):
		out["accepted"] = false;out["skipped"] = "the part has no clear place in front of the player there";return out
	_teleport(body,start)
	if arrival == "aim":
		_aim(point)
		_settle(body,SETTLE_TICKS)
		for k in range(1,7):
			game.player.global_position = before.lerp(foot,k/6.0)
			_aim(point)
			_settle(body,4)
	game.player.global_position = foot
	_aim(point)
	_settle(body,SETTLE_TICKS)
	_forget_approach()
	game.automation.refresh_target()
	var targeted: bool = str(game.target.get("type","")) == "component" and str(game.target.get("owner","")) == owner and str(game.target.get("sid","")) == sid
	if not socket.is_empty():targeted = targeted and game.target.get("socket") == socket
	var ghost := "hidden"
	if game.ghost.visible and targeted:ghost = "ready" if game.ghost_material.albedo_color.is_equal_approx(game.SNAP_READY_COLOR) else "distant"
	if not targeted:
		game.target = {"type":"component","owner":owner,"sid":sid,"point":point,"radius":.1,"compatible":true}
		if not socket.is_empty():game.target.socket = socket
	_forget_approach()
	var refusal: String = game.components.access(true)
	if refusal.is_empty():refusal = game.components.placement_error(owner,sid,uid)
	out["targeted"] = targeted;out["ghost"] = ghost
	out["accepted"] = targeted and refusal.is_empty()
	out["refusal"] = refusal if not refusal.is_empty() or targeted else "the aim does not pick this seat"
	out["held"] = _v(body.global_position)
	return out

## The grip's own frames (apply_carry_intent: swept translation, then
## rotation) until the held part stops moving, at most `ticks`.
func _settle(body: WorkshopPart, ticks: int) -> void:
	for tick in ticks:
		var before: Transform3D = body.global_transform
		game.apply_carry_intent(body,1.0/60.0)
		if body.global_transform.is_equal_approx(before):return

## The placement check reuses a refused approach for a few frames while the
## held part barely moves; every sample here is a fresh look. (Set by name:
## older builds have no cache.)
func _forget_approach() -> void:
	var script: Script = load("res://scripts/solid_handling.gd")
	script.set("_approach_cache",{})

## Whether the body at `pose` overlaps nothing.
func _clear(body: CollisionObject3D, pose: Transform3D, excluded: Array[RID]) -> bool:
	var q := PhysicsShapeQueryParameters3D.new();q.collision_mask = game.WORLD_MASK;q.exclude = excluded;q.margin = 0.0
	for child in body.get_children():
		if not child is CollisionShape3D or child.disabled:continue
		q.shape = child.shape;q.transform = pose*child.transform
		if not space.intersect_shape(q,1).is_empty():return false
	return true

## Place the held part without a swept path, as a recovery teleport does.
func _teleport(body: WorkshopPart, at: Transform3D) -> void:
	var mode := body.freeze_mode
	body.freeze_mode = RigidBody3D.FREEZE_MODE_STATIC
	body.global_transform = at
	body.force_update_transform()
	PhysicsServer3D.body_set_state(body.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM,at)
	body.freeze_mode = mode

# ------------------------------------------------------------------ mechanisms
## Kit controls (rig_controls.gd): each handle swept through its range in its
## own mount, its moving meshes as boxes against every solid but its own post;
## a toggle's clamp arms (the machine's kit_pose) against the hangar and
## equipment, the workpiece excluded (clamps close on it by design).
## --geo-inject=handle (a self-test of this detector, never a review): a
## 0.12 m solid block is put where the first kit handle's grip passes at
## mid-travel, so that handle's sweep must report it.
func _sweep_mechanisms() -> void:
	var kits: Array = game.find_children("*","Node3D",true,false).filter(func(node):
		var script: Script = node.get_script()
		# A machine that comes with a rig's inserts works nothing while they are off.
		if script == null or not script.resource_path.ends_with("rig_controls.gd"):return false
		var fitted: Variant = node.machine.get("fitted")
		return not (fitted is bool and not fitted))
	if str(args.get("inject","")) == "handle":
		for kit in kits:
			if kit.specs.keys().any(func(id):return _inject_block(kit,str(id))):break

	for kit in kits:
		for id in kit.specs:_sweep_handle(kit,kit.get("machine"),str(id))

func _inject_block(kit: Node, id: String) -> bool:
	var spec: Dictionary = kit.specs[id];var record: Dictionary = kit.parts[id]
	if not str(spec.type) in ["jog","toggle","selector"]:return false
	var arm: Node3D = record.arm;var rest := arm.transform
	var angle: float = float(spec.get("throw",25.0))*.5 if str(spec.type) != "toggle" else lerpf(float(spec.get("open",0.0)),float(spec.get("closed",90.0)),.5)
	arm.transform = Transform3D(Basis(Vector3.BACK,-deg_to_rad(angle)),Vector3.ZERO)
	var at: Vector3 = record.grip.global_position
	arm.transform = rest
	var block := StaticBody3D.new();block.name = "InjectedBlock";block.collision_layer = PhysicsLayers.WORLD
	var shape := CollisionShape3D.new();shape.shape = BoxShape3D.new();shape.shape.size = Vector3.ONE*.12;block.add_child(shape)
	block.position = game.to_local(at);game.add_child(block)
	print("GEOMETRY_SNAPSHOT injected a block in the path of ",kit.machine.equipment_id," ",id," at ",at)
	return true

func _sweep_handle(kit: Node, machine: Node, id: String) -> void:
	var spec: Dictionary = kit.specs[id];var record: Dictionary = kit.parts[id]
	# A handle away from where it is worked (a brace still on its member in the
	# crane racks, a handle on the Foot cradle's raised clamp beams) is swept
	# in the stages that fit it, not here.
	if machine != null and machine.has_method("kit_sweepable") and not bool(machine.kit_sweepable(id)):
		mechanisms.append({"machine":str(machine.get("equipment_id")),"id":id,"type":str(spec.type),"samples":0,"hits":[],"skipped":"away from its working place (on crane stock with its member, or on raised clamp beams)"})
		return
	var arm: Node3D = record.arm
	var kind := str(spec.type)
	if kit.own.has(id):
		_sweep_own(kit,machine,id)
		return
	var rest := arm.transform
	var poses: Array = []
	match kind:
		"jog":
			for k in 9:poses.append(Transform3D(Basis(Vector3.BACK,-deg_to_rad(lerpf(-float(spec.throw),float(spec.throw),k/8.0))),Vector3.ZERO))
		"selector":
			var angles: Array = spec.notches.map(func(n):return float(n.angle))
			for k in 9:poses.append(Transform3D(Basis(Vector3.BACK,-deg_to_rad(lerpf(angles.min(),angles.max(),k/8.0))),Vector3.ZERO))
		"toggle":
			for k in 9:poses.append(Transform3D(Basis(Vector3.BACK,-deg_to_rad(lerpf(float(spec.get("open",0.0)),float(spec.get("closed",90.0)),k/8.0))),Vector3.ZERO))
		"wheel":
			for k in 6:poses.append(Transform3D(Basis(Vector3.BACK,TAU*k/6.0),Vector3.ZERO))
		"grab":
			for k in 9:poses.append(Transform3D(Basis.IDENTITY,kit._path_point(id,k/8.0)))
	var excluded: Array[RID] = _excluded()
	if record.has("post") and is_instance_valid(record.post):excluded.append(record.post.get_rid())
	# A robot-side handle (a plug, a lock pin) seats into the build it rides by design.
	if machine != null and machine.has_method("kit_sweep_exclusions"):excluded.append_array(machine.kit_sweep_exclusions(id))
	var hits: Array = []
	var box := BoxShape3D.new()
	var q := PhysicsShapeQueryParameters3D.new();q.collision_mask = game.WORLD_MASK;q.exclude = excluded;q.shape = box
	var meshes: Array = arm.find_children("*","MeshInstance3D",true,false)
	for k in poses.size():
		arm.transform = poses[k]
		for mesh in meshes:
			if mesh.mesh == null or not mesh.is_visible_in_tree():continue
			var aabb: AABB = mesh.mesh.get_aabb()
			# A few millimetres in from every face: touching its own block is not a hit.
			box.size = (aabb.size-Vector3.ONE*.008).max(Vector3.ONE*.002)
			q.transform = mesh.global_transform*Transform3D(Basis.IDENTITY,aabb.get_center())
			for hit in space.intersect_shape(q,4):
				hits.append({"t":snappedf(float(k)/maxf(1,poses.size()-1),.01),"part":str(mesh.name),"collider":bodies[_body_of(hit.collider)].id if _body_of(hit.collider) >= 0 else str(hit.collider),"name":_name(hit.collider)})
	arm.transform = rest
	var entry := {"machine":str(machine.get("equipment_id")),"id":id,"type":kind,"samples":poses.size(),"hits":_unique(hits)}
	if kind == "toggle" and machine.has_method("kit_pose"):entry["axis_hits"] = _sweep_toggle_axis(kit,machine,id)
	mechanisms.append(entry)

## A handle whose type keeps its own script says what it sweeps, in its root's
## frame: [part, size, frame] per sample (rig_ring.gd, rig_chain.gd).
func _sweep_own(kit: Node, machine: Node, id: String) -> void:
	var record: Dictionary = kit.parts[id]
	var excluded: Array[RID] = _excluded()
	if record.has("post") and is_instance_valid(record.post):excluded.append(record.post.get_rid())
	# What a ring turns, turns with it.
	if kit.specs[id].type == "ring":
		for node in kit.specs[id].mount.find_children("*","CollisionObject3D",true,false):excluded.append(node.get_rid())
	if machine.has_method("kit_sweep_exclusions"):excluded.append_array(machine.kit_sweep_exclusions(id))
	var box := BoxShape3D.new()
	var q := PhysicsShapeQueryParameters3D.new();q.collision_mask = game.WORLD_MASK;q.exclude = excluded;q.shape = box
	var hits: Array = [];var samples: Array = kit.own[id].swept()
	for k in samples.size():
		for piece in samples[k]:
			box.size = piece[1];q.transform = record.root.global_transform*piece[2]
			for hit in space.intersect_shape(q,4):
				hits.append({"t":snappedf(float(k)/maxf(1,samples.size()-1),.01),"part":str(piece[0]),"collider":bodies[_body_of(hit.collider)].id if _body_of(hit.collider) >= 0 else str(hit.collider),"name":_name(hit.collider)})
	mechanisms.append({"machine":str(machine.get("equipment_id")),"id":id,"type":str(kit.specs[id].type),"samples":samples.size(),"hits":_unique(hits)})

## The bodies a toggle's kit_pose moves, posed open to closed.
func _sweep_toggle_axis(kit: Node, machine: Node, id: String) -> Array:
	var own: Array[CollisionObject3D] = []
	for node in machine.find_children("*","CollisionObject3D",true,false):own.append(node)
	var before: Dictionary = {}
	for node in own:before[node] = node.global_transform
	var rest_value: float = float(kit.param(id))
	machine.kit_pose(id,1.0-rest_value)
	var moving: Array = own.filter(func(node):return not node.global_transform.is_equal_approx(before[node]))
	var excluded: Array[RID] = _excluded()
	for node in own:excluded.append(node.get_rid())
	var hits: Array = []
	var q := PhysicsShapeQueryParameters3D.new();q.collision_mask = PhysicsLayers.WORLD;q.exclude = excluded
	for k in 9:
		machine.kit_pose(id,k/8.0)
		for node in moving:
			for child in node.get_children():
				if not child is CollisionShape3D or child.disabled:continue
				q.shape = child.shape;q.transform = child.global_transform;q.margin = -.004
				for hit in space.intersect_shape(q,4):
					hits.append({"t":k/8.0,"part":_stable_id(node),"collider":bodies[_body_of(hit.collider)].id if _body_of(hit.collider) >= 0 else str(hit.collider),"name":_name(hit.collider)})
	machine.kit_pose(id,rest_value)
	return _unique(hits)

static func _unique(hits: Array) -> Array:
	var seen: Dictionary = {};var out: Array = []
	for hit in hits:
		var key := str(hit.part)+"|"+str(hit.collider)
		if seen.has(key):
			seen[key].ts.append(hit.t);continue
		var entry: Dictionary = hit.duplicate();entry["ts"] = [hit.t];entry.erase("t")
		seen[key] = entry;out.append(entry)
	return out

# ------------------------------------------------------------------ structure
## rig_support_chain_test's own checks on this workshop (not a second
## implementation): its kit chains and floating-piece ratchet, at home.
func _structure() -> void:
	var path := "res://tests/rig_support_chain_test.gd"
	if not ResourceLoader.exists(path):
		structure = {"available":false,"reason":"rig_support_chain_test is not on this commit"};return
	var chain = load(path).new()
	chain.game = game
	var roots: Dictionary = chain._roots()
	for rig in roots:chain.kit_chains(rig,roots[rig],"at home")
	var floating: Dictionary = {}
	for rig in roots:floating[rig] = chain.float_check(rig,roots[rig])
	chain.ratchet(floating)
	structure = {"available":true,"checks":chain.checks.duplicate(true)}
	chain.game = null
	chain.free()

# ------------------------------------------------------------------ output
func _write(stage: String) -> void:
	var walk := {"cell":CELL,"origin":[grid_origin.x,grid_origin.y],"dims":[grid_dims.x,grid_dims.y],"spawn":_v(spawn),"spawn_cell":spawn_cell,
		"x":Array(cx).map(func(v):return snappedf(v,.001)),"y":Array(cy).map(func(v):return snappedf(v,.001)),"z":Array(cz).map(func(v):return snappedf(v,.001)),
		"ny":Array(cny).map(func(v):return snappedf(v,.0001)),"body":Array(cbody),"reachable":Array(creach),"decks":decks,"rides":rides,"room":_room()}
	var player := {"radius":radius,"height":height,"capsule_y":capsule_y,"eye":eye,"crouch_eye":crouch_eye,"reach":reach,
		"floor_max_angle_deg":rad_to_deg(floor_angle),"step":step,"floor_snap":game.player.floor_snap_length}
	var report := {"version":VERSION,"stage":stage,"pages":wanted_pages,"pages_seen":seen_pages,"checks":checks_wanted,
		"engine":Engine.get_version_info().string,"player":player,"bodies":bodies,"walk":walk,"seats":seats,
		"controls":controls,"used_controls":used_controls,"mechanisms":mechanisms,"structure":structure,"timings":timings,
		"stage_error":timings.get("stage_error","")}
	timings["total"] = Time.get_ticks_msec()-started
	var path := str(args.get("out","user://geometry-snapshot.json"))
	DirAccess.make_dir_recursive_absolute(path.get_base_dir())
	var file := FileAccess.open(path,FileAccess.WRITE)
	if file == null:push_error("GEOMETRY_SNAPSHOT cannot write "+path);return
	file.store_string(JSON.stringify(report))
	file.close()
