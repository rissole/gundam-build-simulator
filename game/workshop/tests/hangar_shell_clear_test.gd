extends "res://tests/kit/harness.gd"
## The hall's wall steel (hangar_shell.gd: columns, bracing, duct, pipes, door)
## stands clear of the equipment, the walkways and every crane trip.
## 1. No equipment solid, and nothing drawn, is inside it.
## 2. No crane load, sling or hook meets it on any trip, nor does the platform a trip is
##    ridden on, with its rider: the game's own sweep and shapes, a pose every STEP.
## 3. Neither lift meets it with a rider, over its whole travel, nor does the leg rig
##    and its leg: along the lanes, rolled out, stood up, heads and galleries out.
## 4. Every deck beside it keeps headroom.
## Carts and platforms the player pushes stop at its solids.
## Here in the foot stage; hangar_shell_stages_test does the same in every stage.
const STRIP := 1.2 # Nothing of the wall steel stands further out, metres.
## The building itself: what the steel dresses or is bolted to.
const BUILDING := ["floor","wall_","roof","truss","crane_column","crane_base","crane_runway"]
const HEADROOM := 1.9
const STEP := .1 # Metres between two poses of a crane trip, turning counted at the load's edge.
const STEEL := 1 << 19 # A layer of its own, so a trip's sweep meets the wall steel and nothing else.
const Sweep = preload("res://scripts/motion_sweep.gd")
var game: Node
var steel: StaticBody3D

func _initialize() -> void:run.call_deferred()

func stages() -> Array:return ["foot"]

func run() -> void:
	for stage in stages():
		game = await boot_workshop(stage)
		steel = game.get_node("HangarDressing/HangarSteel");steel.collision_layer |= STEEL
		await frames(4)
		if stage=="foot":_finish()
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
	var met: Dictionary = {};var outside: Dictionary = {};var flown := 0;var ridden := 0;var poses := 0
	for key in crane.tasks:
		crane._select_route(key)
		if crane.load_body == null:continue
		flown += 1
		var geometry = crane.load_geometry()
		var adapter = crane._adapter()
		var solids: Array = geometry.shapes.duplicate()
		if adapter != null:solids.append_array(adapter.transport_shapes())
		var groups: Array = [{"shapes":solids,"error":"the load"}]
		if adapter != null:groups.append({"shapes_at":func(frame: Transform3D,_p: float) -> Array:return adapter.rig_solids(frame,0),"error":"the sling"})
		elif crane.config.spec.has("spreader_points"):groups.append({"shapes_at":func(frame: Transform3D,_p: float) -> Array:return crane.rig_solids(frame),"error":"the sling"})
		if crane.ride != null and crane.ride.ridden(key):
			ridden += 1
			var data: Dictionary = crane.ride.spec.routes[key]
			var hung := func(frame: Transform3D) -> Transform3D:return crane.ride._deck_transform(crane._load_beam(frame),data)
			var hall := AABB(Vector3(-13.85,-1,-8.85),Vector3(39.7,30,47.7)).grow(-crane.ride.DECK_HALF)
			if range(crane.route.size()).any(func(at):
				var deck: Vector3 = hung.call(crane.load_pose(at))*crane.ride._deck_local(data)
				return not hall.has_point(Vector3(deck.x,12,deck.z))):outside[key] = true
			else:groups.append({"shapes":platform(crane.ride,data),"frame":hung,"error":"the platform"})
		for leg in crane.route.size()-1:
			var from: Transform3D = crane.load_pose(leg);var to: Transform3D = crane.load_pose(leg+1)
			var samples := Sweep.steps(from,to,float(crane.config.spec.get("sweep_radius",4)),STEP);poses += samples
			var hit := Sweep.sweep(root.get_world_3d().direct_space_state,groups,samples,func(weight: float) -> Transform3D:return from.interpolate_with(to,weight),STEEL,[] as Array[RID])
			if not hit.is_empty():met["%s: %s at %s"%[key,hit.error,str(from.interpolate_with(to,float(hit.index)/samples).origin.snappedf(.1))]] = true
	crane._select_route(keep);crane._refresh()
	expect(outside.is_empty(),"%s: no ridden trip hangs its deck in a wall %s"%[stage,str(outside.keys())])
	expect(flown > 0 and ridden > 0 and met.is_empty(),"%s: none of %d crane trips, %d of them ridden, meets the wall steel at %d poses %s"%[stage,flown,ridden,poses,str(met.keys().slice(0,8))])

## The platform as one trip hangs it, and a rider standing in the middle of its deck.
func platform(ride: Node3D, data: Dictionary) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	var deck: Vector3 = ride._deck_local(data)
	for shape in ride.body.get_children():
		if shape is CollisionShape3D:out.append({"shape":shape.shape,"transform":Transform3D(shape.transform.basis,ride._shape_at(shape,deck))})
	var person := CapsuleShape3D.new();person.radius = .3;person.height = 1.75
	out.append({"shape":person,"transform":Transform3D(Basis.IDENTITY,deck+Vector3.UP*(.05+person.height/2))})
	return out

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


func _primer() -> void:
	var mat: StandardMaterial3D=game.stock_primer()
	var slate := Color(preload("res://scripts/platform_kit.gd").ROLES.frame[0])
	var grey := mat.albedo_color
	expect(grey.s<.05 and grey.get_luminance()>slate.get_luminance() and grey.get_luminance()<slate.get_luminance()+.09,
		"Neutral stock just above slate")
	expect(mat.roughness>=.9 and mat.metallic==0 and mat.metallic_specular<.2 and not mat.emission_enabled,"Matt stock primer")
	# The shelf shows one example per kind. Exercise both PV-302 copies
	# through the pickup mesh factory as well as checking the shelf.
	var stock := []
	var wrong := []
	var shelf_sources: Array = game.type_sources.values()
	for uid in game.PRIMED_HIP_PARTS:
		var part: MeshInstance3D=game._mesh(uid)
		var placeholder: bool = part.mesh == game.source[uid].mesh
		if placeholder != (part.material_override == mat):
			wrong.append(uid)
		part.free()
		if uid in shelf_sources:stock.append(uid)
	for owner in game.runtime.nodes:
		if owner.begins_with("head_") or owner.ends_with("_pauldron"):
			stock.append_array(game.runtime.definition(owner).get("context_sources",[]))
	var seen := {}
	for node in game.find_children("*","MeshInstance3D",true,false):
		var uid: String=node.get_meta("source_uid","")
		if uid not in stock:
			if node.material_override==mat:wrong.append(node.name)
			continue
		if node.mesh == game.source[uid].mesh:
			if node.material_override != mat:wrong.append(uid)
			seen[uid] = true
		else:
			if node.material_override == mat:wrong.append(uid)
			if node.has_meta("visual_model"):seen[uid] = true
	var missing := stock.filter(func(id):return not seen.has(id))
	expect(wrong.is_empty() and missing.is_empty(),"Primer on all stand-ins only: %s missing %s" % [wrong,missing])


func _finish() -> void:
	_primer()
	const Hall = preload("res://scripts/hangar_dressing.gd")
	var hall := game.get_node("HangarDressing")
	var paint: Color = hall.get_node("CladdingE0").material_override.get_shader_parameter("paint")
	expect(paint.is_equal_approx(Color(Hall.WALL_PAINT[Hall.WALL_FINISH])),"Selected steel on the hall cladding")
	for key in Hall.WALL_PAINT:
		var swatch := Color(Hall.WALL_PAINT[key])
		expect(swatch.s<=.45 and swatch.v<.45 and swatch.b>swatch.g and swatch.g>swatch.r,"Dark blue-grey wall swatch "+key)
	var curtain: MultiMeshInstance3D = hall.get_node("ShelldoorCurtain")
	var cheeks: MultiMesh = hall.get_node("ShellframeCheeks").multimesh
	expect(cheeks.instance_count==120 and cheeks.mesh.get_faces().size()==36,"Paired tapered plates at all sixty top joints")
	for side in ["E","W"]:
		var returns := 0
		for pose in hall.get_node("Shellgirt"+side).get_meta("poses"):
			if pose.origin.y>17 and pose.origin.y<22 and absf(pose.origin.x)>13:returns+=1
		expect(returns==8,"Window returns "+side)
	for side in Hall.WALLS:
		var cables: MultiMeshInstance3D=hall.get_node("Shellseal"+side)
		expect(cables.multimesh.instance_count==(4 if side in ["W","N"] else 2),"Paired cables stop at openings on "+side)
	var rear := 0
	for record in game.gantry_dressing.records:
		if record.id in ["rope_exit_floor","rope_exit_front_rail_1","rope_exit_rear_rail_0"] and record.visual.layers==Hall.REAR_WALK:rear+=1
	expect(rear==3,"Rear deck and rails share local lamp mask")
	var excluded := 0
	for spot in hall.find_children("*","SpotLight3D",true,false):
		if spot.light_cull_mask & Hall.REAR_WALK:continue
		excluded+=1
		expect(spot.position.z==30 and spot.position.x in [10.0,16.0] and spot.light_cull_mask & curtain.layers and spot.light_cull_mask & 1,"Only the hip lamps skip the walk and still light the hall")
	expect(excluded==2,"Both final assembly lamps skip the walk")
	var profile := curtain.multimesh.mesh.get_aabb()
	var hood: MultiMeshInstance3D = hall.get_node("ShellframeHood")
	var seal: MultiMeshInstance3D = hall.get_node("Shellseal")
	var chain: MultiMeshInstance3D = hall.get_node("ShellsealChain")
	var envelope := AABB(Vector3(2.25,0,38.27),Vector3(21.5,21.9,.58))
	var door := shapes().filter(func(n):return n.shape.size.is_equal_approx(envelope.size) and n.global_position.is_equal_approx(envelope.get_center()))
	expect(door.size()==1 and not hall.has_node("Shelldoor"),"Same door solid, no sliding leaves")
	expect(curtain.multimesh.instance_count==51 and profile.size.is_equal_approx(Vector3(21.5,.4,.06)) and curtain.multimesh.mesh.get_faces().size()==54,"One repeated curved full-width interlocking slat")
	var outside := []
	for node in [curtain,hood,seal,chain,hall.get_node("ShellframeD"),hall.get_node("ShellpurlinD"),hall.get_node("ShellconduitDoor"),hall.get_node("ShellframeDrive"),hall.get_node("ShellpurlinMotor")]:
		var batch: MultiMesh = node.multimesh
		for i in batch.instance_count:
			var at: Transform3D = node.get_meta("poses")[i]
			if not envelope.grow(.0001).encloses(at*batch.mesh.get_aabb()):outside.append(node.name)
			if node==curtain and not at.origin.is_equal_approx(Vector3(13,.4+i*.4,38.71)):outside.append(i)
	expect(outside.is_empty(),"Slats meet both neighbours and all drive hardware fits the original solid "+str(outside.slice(0,4)))
