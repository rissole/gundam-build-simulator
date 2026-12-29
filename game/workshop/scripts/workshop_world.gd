extends RefCounted
## Builds the hangar, workbenches and parent fixtures.
const FOOT_CENTER = Vector3(0,0.8,-0.7)
const FOOT_POSITION = Vector3(2.3,2.0,-1.8)
const PREP_BASIS = Basis(Vector3.RIGHT,-PI/2)
const Names = preload("res://scripts/player_names.gd")
const FOOT_BASIS = Basis(Vector3.BACK,PI) * Basis(Vector3.RIGHT,-PI/2)
## Foot, pitch-actuator and pad families that keep their own collision proxies
## (base families: FA-401-L matches FA-401).
const FOOT_COLLIDER_FAMILIES = ["FA-100","FA-101","FA-102","FA-103","FA-104","FA-105","FA-106","FA-200","FA-201","FA-300","FA-301","FA-302","FA-303","FA-304","FA-400","FA-401","FA-402","FA-403","FA-404"]

var game: Node

func _init(workshop: Node) -> void:
	game = workshop

func build() -> void:
	var environment = WorldEnvironment.new()
	environment.environment = Environment.new()
	var env = environment.environment
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color("d6d8d2")
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("e7ebe8")
	env.ambient_light_energy = 0.55
	env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	game.add_child(environment)
	var sun = DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-68,-25,0)
	sun.light_energy = 0.55
	sun.light_color = Color("fff8ec")
	sun.shadow_enabled = true
	sun.shadow_opacity = 0.45
	# Resolve small joints within this room instead of allocating shadow detail
	# across a distant outdoor scene.
	sun.directional_shadow_max_distance = 32.0
	game.add_child(sun)
	var fill = OmniLight3D.new()
	fill.position = Vector3(-2,4,3)
	fill.light_energy = 0.35
	fill.omni_range = 14
	fill.light_color = Color("edf2f4")
	game.add_child(fill)
	game.leg_layout = preload("res://scripts/hangar_layout.gd").new()
	game.add_child(game.leg_layout)
	game.leg_layout.setup(game)
	sun.directional_shadow_max_distance = 65.0
	# Two blended cascades retain room-wide shadows and close working detail
	# without submitting casters to four maps. Keep the 4096 atlas and 65 m
	# coverage; the far cascade trades fine distant detail for fewer draws.
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	sun.directional_shadow_split_1 = 0.12
	sun.directional_shadow_blend_splits = true
	fill.queue_free()
	preload("res://scripts/hangar_dressing.gd").new(game).build(env,sun)
	_make_preparation_area()

const BENCH = preload("res://assets/fabrication-bench.glb")

## The 175 drillings in author_fabrication_bench.py have a dark steel
## backing. Across the hall keep the exact perforations, backing and outer
## edge, omitting only the internal walls and chamfers of the 28 mm bores.
static func _bench_detail(mesh: ArrayMesh) -> void:
	if mesh.has_meta("far_profile"):return
	var distant := ArrayMesh.new()
	for surface in mesh.get_surface_count():
		var arrays := mesh.surface_get_arrays(surface)
		var paint := mesh.surface_get_material(surface)
		if paint.resource_name=="Ground steel":
			var points: PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
			var indices: PackedInt32Array=arrays[Mesh.ARRAY_INDEX]
			var keep := PackedInt32Array()
			var pattern := AABB(Vector3(-1.22,.739,-.32),Vector3(2.44,.062,.64))
			for i in range(0,indices.size(),3):
				var a := points[indices[i]]
				var b := points[indices[i+1]]
				var c := points[indices[i+2]]
				if pattern.has_point(a) and pattern.has_point(b) and pattern.has_point(c):
					if not is_equal_approx(a.y,b.y) or not is_equal_approx(a.y,c.y):continue
				keep.append(indices[i])
				keep.append(indices[i+1])
				keep.append(indices[i+2])
			arrays[Mesh.ARRAY_INDEX]=keep
		distant.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
		distant.surface_set_material(surface,paint)
	mesh.set_meta("far_profile",distant)
	mesh.set_meta("detail_range",16.0)

## The bench with its east end `reach` further out. The mesh is parted between four columns of its
## drillings, where only straight plates and bars run through, so nothing is bent.
const BENCH_PARTS := [.55,.65,.72]
static func _longer_bench(mesh: ArrayMesh, reach: float) -> ArrayMesh:
	var longer := ArrayMesh.new()
	for surface in mesh.get_surface_count():
		var arrays := mesh.surface_get_arrays(surface)
		var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		for i in points.size():
			var x := points[i].x
			for cut: float in BENCH_PARTS:
				if x > cut:points[i].x += reach/BENCH_PARTS.size()
		arrays[Mesh.ARRAY_VERTEX] = points
		longer.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
		longer.surface_set_material(surface,mesh.surface_get_material(surface))
	return longer

func _bench_solid(body: StaticBody3D, at: Vector3, size: Vector3, angle := 0.0) -> void:
	var col := CollisionShape3D.new()
	var shape := BoxShape3D.new()
	shape.size = size
	col.shape = shape
	col.position = at
	col.rotation.z = angle
	body.add_child(col)

## Every fabrication bench: the hangar's two and the orientation room's one.
static func benches() -> Array:
	var workshop: Dictionary = preload("res://scripts/hangar_layout.gd").layout().workshop
	return workshop.parts_hall.benches+[workshop.orientation.bench]

func _make_preparation_area() -> void:
	for bench in benches():
		var frame := Node3D.new()
		frame.name = bench.id
		game.add_child(frame)
		var reach: float = bench.get("reach",0.0)
		var x: float = (bench.x0+bench.x1-reach)/2
		var z: float = (bench.z0+bench.z1)/2
		var width: float = bench.x1-bench.x0
		var depth: float = bench.z1-bench.z0
		var floor_y: float = bench.get("floor",0.0)
		var top: float = bench.top-floor_y
		var body := StaticBody3D.new()
		body.name = "FabricationBench"
		body.collision_layer = PhysicsLayers.WORLD
		frame.add_child(body)
		body.position = Vector3(x,floor_y,z)
		var model := BENCH.instantiate()
		body.add_child(model)
		for node: MeshInstance3D in model.find_children("*","MeshInstance3D"):
			_bench_detail(node.mesh)
			if reach > 0:
				var longer := _longer_bench(node.mesh,reach)
				longer.set_meta("far_profile",_longer_bench(node.mesh.get_meta("far_profile"),reach))
				longer.set_meta("detail_range",node.mesh.get_meta("detail_range"))
				node.mesh = longer
		# Continuous support across the drill pattern. Leave the space under
		# the drawer open, including for dropped parts and sightlines.
		_bench_solid(body,Vector3(reach/2,top-.035,0),Vector3(width,.07,depth))
		_bench_solid(body,Vector3(0,.644,.105),Vector3(1.02,.17,.59))
		_bench_solid(body,Vector3(reach/2,.192,0),Vector3(2.08+reach,.088,.082))
		for side in [-1,1]:
			var out: float = reach if side > 0 else 0.0
			_bench_solid(body,Vector3(side*1.119+out,.365,.025),Vector3(.266,.73,.74))
			_bench_solid(body,Vector3(reach/2,.694,side*.25),Vector3(1.972+reach,.072,.082))
			for edge in [-.25,.25]:
				var brace := Vector3(side*.898+out,.56,edge)
				_bench_solid(body,brace,Vector3(.092,.397,.106),side*PI/4)
		for spec in bench.stations:
			var station := Node3D.new()
			station.name = spec.id
			station.position = Vector3(spec.x,spec.y,spec.z)
			station.basis = PREP_BASIS
			station.set_meta("work_volume",Vector3.ONE*(2*spec.radius))
			station.set_meta("work_radius",spec.radius)
			frame.add_child(station)
			game.stations[spec.id] = station
			station.set_meta("bench_span",false)
		if bench.has("span"):_make_span(frame,bench)

## A bench's long hold (author_workshop_blockout.bench): work too long for one
## stand (a `bench_span` build, the hip cylinder) hangs between both stands,
## centred on the bench, and nowhere else. It and the bench's stands exclude
## each other: each refuses while the other holds work.
func _make_span(frame: Node3D, bench: Dictionary) -> void:
	var spec: Dictionary = bench.span
	var station := Node3D.new()
	station.name = spec.id
	station.position = Vector3(spec.x,spec.y,spec.z)
	station.basis = PREP_BASIS
	station.set_meta("work_volume",Vector3.ONE*(2*spec.radius))
	station.set_meta("work_radius",spec.radius)
	station.set_meta("bench_span",true)
	station.set_meta("work_length",bench.x1-bench.x0-bench.get("reach",0.0))
	station.set_meta("work_axis",PREP_BASIS.inverse()*Vector3.RIGHT)
	var stands: Array = []
	for stand in bench.stations:stands.append([stand.id,stand.letter])
	station.set_meta("station_error",_span_error.bind(spec.id,stands))
	frame.add_child(station)
	game.stations[spec.id] = station
	for stand in stands:game.stations[stand[0]].set_meta("station_error",_stand_error.bind(spec.id))

## The long hold refuses while it or either of its bench's stands holds work,
## naming what is in the way (player_names.gd).
func _span_error(build: String, span: String, stands: Array) -> String:
	var error := _stand_error(build,span)
	if not error.is_empty():return error
	for stand in stands:
		var held := _work_on(stand[0],build)
		if not held.is_empty():return "Clear stand %s"%stand[1]
	return ""

## A stand refuses while long work spans its bench.
func _stand_error(build: String, span: String) -> String:
	var held := _work_on(span,build)
	if held.is_empty():return ""
	return "Bench is taken"

## The build other than `build` hanging on `station`, or "".
func _work_on(station: String, build: String) -> String:
	for id in game.model.assemblies:
		if id != build and str(game.model.assemblies[id].location) == "station:"+station:return id
	return ""

## The foot's sources are the FA-02 GLBs read through their part frames
## (foot_sources.gd). Stock pieces become their own bodies; any other source
## stays a visual in the foot body, with a collider if its family takes one.
func load_foot() -> void:
	game.foot = AnimatableBody3D.new()
	game.foot.name = "FootStation"
	game.foot.collision_layer = PhysicsLayers.ASSEMBLIES
	game.foot.collision_mask = 0
	game.foot.sync_to_physics = false
	game.add_child(game.foot)
	game.foot.position = FOOT_POSITION
	game.foot.basis = FOOT_BASIS
	var sources: Dictionary = preload("res://scripts/foot_sources.gd").load_sources(game.config.foot_glbs)
	var visual := Node3D.new()
	visual.name = "FootSources"
	game.foot.add_child(visual)
	visual.position = -FOOT_CENTER
	# Stock items by source node, indexed once (not one scan of every item per node).
	var items_by_source: Dictionary = {}
	for item_uid in game.model.items:
		var source_id: String = game.model.items[item_uid].source_id
		if not items_by_source.has(source_id):items_by_source[source_id] = []
		items_by_source[source_id].append(item_uid)
	var uids: Array = sources.keys()
	uids.sort()
	for uid in uids:
		var entry: Dictionary = sources[uid]
		game.source[uid] = entry
		var family: String = entry.family
		if items_by_source.has(uid):
			for item_uid in items_by_source[uid]:
				if family != "FA-302":game.type_sources[game.model.items[item_uid].kind] = uid
			continue
		var node := MeshInstance3D.new()
		node.name = uid
		node.mesh = entry.mesh
		node.transform = entry.transform
		visual.add_child(node)
		if FOOT_COLLIDER_FAMILIES.has(family.trim_suffix("-L")):
			var collision_mode: String = game.config.get("context_collision",{}).get(uid,"bounds")
			var col = CollisionShape3D.new()
			col.transform = entry.transform
			if collision_mode == "mesh":
				# Explicit fixed receiving frames need their actual openings. Concave
				# source triangles are confined to context fixtures, never carried bodies.
				var shape = entry.mesh.create_trimesh_shape()
				shape.backface_collision = true
				col.shape = shape
			else:
				var aabb: AABB = entry.mesh.get_aabb()
				var shape = BoxShape3D.new()
				shape.size = aabb.size.max(Vector3(0.02,0.02,0.02))
				col.shape = shape
				col.position += col.basis*aabb.get_center()
			col.position -= FOOT_CENTER
			col.set_meta("source_uid",uid)
			col.set_meta("context_collision",collision_mode)
			game.foot.add_child(col)
	assert(game.source.size() >= sources.size() and uids.size() == preload("res://scripts/foot_sources.gd").data().sources.size(),"Foot source must retain the full inventory.")

func register_parent_fixtures() -> void:
	var index = 0
	for record in AssemblyModel.scenario_parents(game.config):
		var body: AnimatableBody3D = game.foot if index == 0 else AnimatableBody3D.new()
		if index > 0:
			body.collision_layer = PhysicsLayers.ASSEMBLIES
			body.collision_mask = 0
			body.sync_to_physics = false
			game.add_child(body)
			body.position = FOOT_POSITION+Vector3.RIGHT*index*4.0
		if record.has("home"):body.position = AssemblyRuntime.vec(record.home)
		# The left foot is built on the foot rig's jig, at the sole support's handover pose.
		if record.id=="foot":body.transform=foot_jig_home()
		if record.has("rotation_degrees"):body.basis = Basis.from_euler(AssemblyRuntime.vec(record.rotation_degrees)*PI/180.0)
		var d: Dictionary = game.model.definitions.assemblies[record.definition]
		var source_frame = null
		if record.has("frame_offset"):source_frame = Transform3D(Basis.IDENTITY,AssemblyRuntime.vec(record.frame_offset))
		elif not d.has("root_slot") and index == 0:source_frame = Transform3D(Basis.IDENTITY,-FOOT_CENTER)
		game.runtime.register_node(record.id,body,source_frame)
		if record.has("mirror_context_of"):_mirror_foot_context(body,game.runtime.node(record.mirror_context_of),record.frame_offset)
		if d.has("root_slot"):
			var uid: String = game.model.assemblies[record.id].slots[d.root_slot]
			var visual = game._mesh(d.slots[d.root_slot].get("pose_source",game.source_uid(uid)))
			visual.transform = game.runtime.local_slot_pose(record.id,d.root_slot)
			visual.set_meta("component_uid",uid)
			visual.set_meta("slot_id",d.root_slot)
			body.add_child(visual)
			game.refresh_assembly_collision(record.id)
		index += 1

## The prepared right foot shows the foot's context mirrored (the list is
## authored with the frame-up left foot, which now owns every one of those parts).
## Its solids are the left parts' authored collision (fitted boxes, as on the
## left foot) reflected in X like their meshes; a part without any keeps its
## mirrored bounds box, and a `context_collision` "mesh" part (FA-103, FA-200)
## its exact mesh. The bounds box of the 08a FA-201 had buried the right leg's
## ankle washers and parked plug (FA-02 Phase 2 review).
func _mirror_foot_context(body: Node3D, _original: Node3D, offset: Array) -> void:
	var Mirror=preload("res://scripts/mirrored_sources.gd")
	var context=Node3D.new();context.name="MirroredPreparedFootContext";body.add_child(context)
	var frame=Transform3D(Basis.IDENTITY,AssemblyRuntime.vec(offset))
	var kinds: Dictionary={}
	for item_uid in game.model.items:kinds[game.model.items[item_uid].source_id]=game.model.items[item_uid].kind
	for source_id in game.config.get("right_foot_context",[]):
		var alias="R-"+source_id
		Mirror.ensure(game.source,alias,source_id)
		var visual=game._mesh(alias);context.add_child(visual);visual.transform=frame*game.source[alias].transform
		var family: String=source_id.get_slice("__",0).trim_suffix("-L")
		if not FOOT_COLLIDER_FAMILIES.has(family):continue
		var source: Dictionary=game.source[alias]
		var mode: String=game.config.get("context_collision",{}).get(source_id,"bounds")
		var profile: Array=game.model.definitions.parts.get(kinds.get(source_id,""),{}).get("collision_shapes",[])
		var solids: Array=[]
		if mode=="mesh":
			var shape=source.mesh.create_trimesh_shape();shape.backface_collision=true
			solids.append({"shape":shape,"transform":Transform3D.IDENTITY})
		elif profile.is_empty():
			var bounds: AABB=source.mesh.get_aabb();var box=BoxShape3D.new();box.size=bounds.size.max(Vector3.ONE*.02)
			solids.append({"shape":box,"transform":Transform3D(Basis.IDENTITY,bounds.get_center())})
		else:
			for entry in SolidHandling.authored_shapes(profile,AABB()):solids.append(_reflected_solid(entry))
		for solid in solids:
			var collision=CollisionShape3D.new();collision.shape=solid.shape
			collision.transform=frame*source.transform*solid.transform
			collision.set_meta("source_uid",alias);collision.set_meta("context_collision",mode);body.add_child(collision)

## An authored solid of a left part, in its reflected (R-) source's frame: the
## pose conjugated by the X reflection. Boxes, spheres, and Y-axis cylinders
## and capsules are their own reflections; a convex hull's points are reflected.
static func _reflected_solid(entry: Dictionary) -> Dictionary:
	var flip:=Basis.FLIP_X;var at: Transform3D=entry.transform
	var shape: Shape3D=entry.shape
	if shape is ConvexPolygonShape3D:
		var points:=PackedVector3Array()
		for point in shape.points:points.append(flip*point)
		shape.points=points
	return {"shape":shape,"transform":Transform3D(flip*at.basis*flip,flip*at.origin)}

## The jig holds the foot body where the sole support's handover pose carries it.
static func foot_jig_home() -> Transform3D:
	var spec: Dictionary=preload("res://scripts/hangar_layout.gd").layout().foot_carrier
	return preload("res://scripts/foot_carrier.gd").sole_load_pose(spec,0.0)

## Concave context collision by mesh. Source meshes are shared and never
## modified (LegSourceGeometry, MirroredSources), so their shapes are too.
static var _context_shapes: Dictionary = {}
static func context_shape(mesh: Mesh) -> ConcavePolygonShape3D:
	var cached: Array = _context_shapes.get(mesh.get_instance_id(),[])
	if not cached.is_empty() and cached[0] == mesh:return cached[1]
	var shape: ConcavePolygonShape3D = mesh.create_trimesh_shape()
	shape.backface_collision = true
	_context_shapes[mesh.get_instance_id()] = [mesh,shape]
	return shape

func make_leg_context() -> void:
	for owner in game.runtime.nodes:
		var definition=game.runtime.definition(owner)
		var sources: Array=definition.get("context_sources",[])
		if sources.is_empty():continue
		var body=game.runtime.node(owner)
		# A listed source the body already shows is not drawn twice: the prepared
		# right foot's mirrored context (_mirror_foot_context) holds its R-FA-300,
		# placed through the right foot's frame offset, which this loop doesn't use.
		var drawn := _drawn_sources(body)
		var context=Node3D.new();context.name="PreparedStructure";body.add_child(context)
		var steel=game.material(Color("617880"),.5)
		for uid in sources:
			if drawn.has(game.model.source_uid(uid)):continue
			var mesh=game._mesh(uid);context.add_child(mesh)
			mesh.transform=game.source[uid].transform
			if owner.begins_with("head_") or owner.ends_with("_pauldron"):
				if mesh.mesh==game.source[uid].mesh:
					mesh.material_override=game.stock_primer()
			else:mesh.material_override=steel
			# Concave collision keeps exact circles; render tessellation varies by size.
			# Always the blockout source, never a swapped-in detailed model (visual_models.gd).
			var exact=LegSourceGeometry.exact_mesh(game.leg_content,mesh.get_meta("source_uid"))
			var col=CollisionShape3D.new();col.shape=context_shape(game.source[mesh.get_meta("source_uid")].mesh if exact==null else exact)
			col.transform=mesh.transform
			col.set_meta("source_uid",uid)
			var descriptor: Dictionary=game.leg_content.sources.get(uid,{})
			if descriptor.has("motion_shapes"):col.set_meta("motion_shapes",SolidHandling.authored_shapes(descriptor.motion_shapes,AABB()))
			body.add_child(col)

## Source uids already drawn on an assembly body (not inside other assembly bodies).
static func _drawn_sources(body: Node) -> Dictionary:
	var found: Dictionary = {}
	for child in body.get_children():
		if child.has_meta("assembly_id"):continue
		if child is MeshInstance3D and child.has_meta("source_uid"):found[child.get_meta("source_uid")] = true
		found.merge(_drawn_sources(child))
	return found

## Render batching per assembly frame (assembly_render_group.gd): the foot
## builds, FA- parts and definitions authored `"render_groups": true`.
func configure_assembly_rendering() -> void:
	var RenderGroup = preload("res://scripts/assembly_render_group.gd")
	for owner in game.model.assemblies:
		var definition: Dictionary = game.runtime.definition(owner)
		var root_slot: String = definition.get("root_slot","")
		var source_id: String = definition.slots.get(root_slot,{}).get("pose_source","")
		if not RenderGroup.enabled_for(owner,definition,source_id):continue
		var body: Node3D = game.runtime.node(owner)
		var separate: Array[MeshInstance3D] = []
		for child in body.get_children():
			# Keep the root independent for the existing completion glow. Each
			# child assembly owns its own group, so joints/mounts stay independent.
			if child is MeshInstance3D and child.get_meta("slot_id","") == root_slot:separate.append(child)
			if owner in ["foot","right_foot"] and child is Node3D and not child is MeshInstance3D and not child is CollisionObject3D:
				if child.get_children().any(func(node):return node is MeshInstance3D):RenderGroup.new().setup(child)
		RenderGroup.new().setup(body,separate,RenderGroup.closures_for(definition))
