extends "res://tests/kit/harness.gd"
## The hall's wall steel (hangar_shell.gd: columns, bracing, duct, pipes, door)
## stands clear of the equipment, the walkways and every crane trip.
## 1. No equipment solid, and nothing drawn, is inside it.
## 2. No crane load, sling or hook meets it on any trip, sampled along the route.
## 3. Neither lift meets it with a rider, over its whole travel, nor does the leg rig
##    and its leg: along the lanes, rolled out, stood up, heads and galleries out.
## 4. Every deck beside it keeps headroom.
## Carts and platforms the player pushes stop at its solids.
## Here in the foot stage; hangar_shell_stages_test does the same in every stage.
const STRIP := 1.2 # Nothing of the wall steel stands further out, metres.
## The building itself: what the steel dresses or is bolted to.
const BUILDING := ["floor","wall_","roof","truss","crane_column","crane_base","crane_runway"]
const HEADROOM := 1.9
const Sweep = preload("res://scripts/motion_sweep.gd")
var game: Node
var steel: StaticBody3D

func _initialize() -> void:run.call_deferred()

func stages() -> Array:return ["foot"]

func run() -> void:
	for stage in stages():
		game = await boot_workshop(stage)
		steel = game.get_node("HangarDressing/HangarSteel")
		await frames(4)
		var building := building_nodes()
		solids(stage,building);drawn(stage,building);trips(stage);machines(stage);headroom(stage,building)
		game.free();await frames(2)
	var passed: bool = checks.all(func(check):return check.passed)
	print("HANGAR_SHELL_CLEAR ","PASS " if passed else "FAIL ",checks.size()," checks")
	quit(0 if passed else 1)

func building_nodes() -> Array:
	var pieces: Dictionary = game.leg_layout.blockout.pieces
	var out: Array = [steel]
	for id in pieces:
		if BUILDING.any(func(prefix):return str(id).begins_with(prefix)):
			for part in ["body","visual"]:if pieces[id].has(part):out.append(pieces[id][part])
	return out

func shapes() -> Array:return steel.get_children()

func path_of(node: Node) -> String:return str(game.get_path_to(node))

func query(shape: Shape3D, at: Transform3D, mask: int = 0xffffffff) -> Array:
	var ask := PhysicsShapeQueryParameters3D.new()
	ask.shape = shape;ask.transform = at;ask.collision_mask = mask
	return root.get_world_3d().direct_space_state.intersect_shape(ask,64).map(func(hit):return hit.collider)

func solids(stage: String, building: Array) -> void:
	var met: Dictionary = {}
	for shape in shapes():
		var box := BoxShape3D.new();box.size = shape.shape.size-Vector3.ONE*.02
		for hit in query(box,shape.global_transform):
			if hit not in building:met["%s by %s"%[path_of(hit),str(shape.global_position.snappedf(.1))]] = true
	expect(met.is_empty(),"%s: no equipment solid is inside the wall steel %s"%[stage,str(met.keys().slice(0,8))])

## What is drawn often reaches past its solid. Its triangles' own boxes decide.
func drawn(stage: String, building: Array) -> void:
	var boxes: Array = shapes().map(func(shape):return AABB(shape.global_position-shape.shape.size/2,shape.shape.size).grow(-.02))
	var met: Array = [];var seen := 0
	for node in game.find_children("*","MeshInstance3D",true,false):
		if not node.is_visible_in_tree() or node.mesh == null or node in building or game.get_node("HangarDressing").is_ancestor_of(node):continue
		var world: AABB = node.global_transform*node.get_aabb()
		if world.position.x > -13.85+STRIP and world.end.x < 25.85-STRIP and world.position.z > -8.85+STRIP and world.end.z < 38.85-STRIP:continue
		seen += 1
		var near: Array = boxes.filter(func(box):return box.intersects(world))
		if near.is_empty():continue
		var faces: PackedVector3Array = node.mesh.get_faces()
		for i in range(0,faces.size(),3):
			var tri := AABB(node.global_transform*faces[i],Vector3.ZERO).expand(node.global_transform*faces[i+1]).expand(node.global_transform*faces[i+2])
			if near.any(func(box):return box.intersects(tri)):met.append("%s at %s"%[path_of(node),str(tri.get_center().snappedf(.1))]);break
	expect(seen > 0 and met.is_empty(),"%s: of %d things drawn along the walls, none is inside the wall steel %s"%[stage,seen,str(met.slice(0,8))])

## Physics is only asked near a wall.
func meets(shape: Shape3D, at: Transform3D) -> bool:
	var box: AABB = at*(AABB(-shape.size/2,shape.size) if shape is BoxShape3D else shape.get_debug_mesh().get_aabb())
	if box.position.x > -13.85+STRIP and box.end.x < 25.85-STRIP and box.position.z > -8.85+STRIP and box.end.z < 38.85-STRIP:return false
	return steel in query(shape,at,1)

func machines(stage: String) -> void:
	var met: Dictionary = {}
	for id in ["left_lift","right_lift"]:
		var lift = game.equipment.get_equipment(id)
		var car := BoxShape3D.new();var top: float = lift.stops.max()+HEADROOM
		car.size = Vector3(lift.deck_size.x,top,lift.deck_size.y)
		if meets(car,lift.global_transform*Transform3D(Basis.IDENTITY,Vector3.UP*(top/2+.1))):met[id] = true
	var rail = game.equipment.get_equipment("leg_rail");var spec: Dictionary = rail.spec
	var lanes: Dictionary = spec.lanes;var here: Dictionary = rail._state()
	var states: Array = []
	for i in 11:
		var t := i/10.0
		for pose in [{"index_x":lerpf(lanes.left,lanes.parking,t)},
				{"index_x":lanes.parking,"headstock":t,"tail_carriage":t,"gallery_l":2*t,"gallery_r":2*t}]:
			pose.merge({"travel_z":spec.home_z,"tilt_deg":0.0});states.append(pose)
		for lane in [lanes.left,lanes.right]:
			states.append({"index_x":lane,"travel_z":lerpf(spec.home_z,spec.bay_z,t),"tilt_deg":0.0})
			states.append({"index_x":lane,"travel_z":spec.bay_z,"tilt_deg":90*t})
			states.append({"index_x":lane,"travel_z":spec.home_z,"tilt_deg":0.0,"headstock":t,"tail_carriage":t,"gallery_l":2*t,"gallery_r":2*t})
	var leg: Node3D = game.runtime.node(rail.active_assembly);var held: Array[Dictionary] = []
	if game.model.assemblies[rail.active_assembly].location == "support:"+rail.support:Sweep.collect_shapes(leg,leg.global_transform.affine_inverse(),held)
	for change in states:
		var state: Dictionary = here.duplicate(true);state.merge(change,true)
		var pose: Dictionary = rail.snapshot_pose(state);var where := " at x %.1f z %.1f tilt %.0f"%[state.index_x,state.travel_z,state.tilt_deg]
		for record in rail.layout.cradle.geometry(pose):
			if record.hidden:continue
			var box := BoxShape3D.new();box.size = record.size
			if meets(box,Transform3D(record.pose.basis.orthonormalized(),record.pose.origin)):met[str(record.id)+where] = true
		for entry in held:
			if meets(entry.shape,pose.frame*entry.transform):met["the leg"+where] = true
	expect(met.is_empty(),"%s: the lifts and the leg rig clear the wall steel over their travel %s"%[stage,str(met.keys().slice(0,8))])

func trips(stage: String) -> void:
	var crane = game.equipment.get_equipment("service_crane")
	var keep: String = crane.task
	var met: Dictionary = {};var flown := 0
	for key in crane.tasks:
		crane._select_route(key)
		if crane.load_body == null:continue
		flown += 1
		var geometry = crane.load_geometry()
		var load_shapes: Array = geometry.shapes if geometry.proxy.is_empty() else geometry.proxy
		var last: float = crane.route.size()-1
		for i in int(last*8)+1:
			var frame: Transform3D = crane.load_pose(minf(i/8.0,last))
			var moving: Array = load_shapes.map(func(entry):return [entry.shape,frame*entry.transform])
			var adapter = crane._adapter()
			var sling: Array = adapter.rig_solids(frame,0) if adapter != null else (crane.rig_solids(frame) if crane.config.spec.has("spreader_points") else [])
			moving.append_array(sling.map(func(entry):return [entry.shape,entry.world]))
			for entry in moving:
				if meets(entry[0],entry[1]):met["%s at %s"%[key,str(frame.origin.snappedf(.1))]] = true
	crane._select_route(keep);crane._refresh()
	expect(flown > 0 and met.is_empty(),"%s: none of %d crane trips meets the wall steel %s"%[stage,flown,str(met.keys().slice(0,8))])

## Standing room on every deck beside the steel: nothing of it hangs in the
## HEADROOM above a floor a player can stand on. Shelf tops are not floors.
func headroom(stage: String, building: Array) -> void:
	var low: Dictionary = {}
	var space := root.get_world_3d().direct_space_state
	for shape in shapes():
		var size: Vector3 = shape.shape.size;var under: float = shape.global_position.y-size.y/2
		if under < 2.5:continue
		for x in [-.4,0.0,.4]:
			for z in [-.4,0.0,.4]:
				var from: Vector3 = shape.global_position+Vector3(x*size.x,0,z*size.z);from.y = under-.02
				var hit: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(from,from+Vector3.DOWN*HEADROOM,1))
				if not hit.is_empty() and hit.normal.y > .7 and hit.collider not in building and not path_of(hit.collider).begins_with("PartsHall"):low["%s at %s"%[path_of(hit.collider),str(hit.position.snappedf(.1))]] = true
	expect(low.is_empty(),"%s: decks beside the wall steel keep %.1f m of headroom %s"%[stage,HEADROOM,str(low.keys().slice(0,8))])
