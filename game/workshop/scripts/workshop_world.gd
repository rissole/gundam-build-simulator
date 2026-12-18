extends RefCounted
## Builds the hangar, preparation stations and parent fixtures.
## Pad-era placement of the first foot, its preparation stations and the heel-pad
## table; the workshop facade re-exports the ones other scripts read through `game`.
const FOOT_CENTER = Vector3(0,0.8,-0.7)
const PREP_POSITION = Vector3(-2.3,1.35,-1.2)
const FOOT_POSITION = Vector3(2.3,2.0,-1.8)
const PREP_BASIS = Basis(Vector3.RIGHT,-PI/2)
const FOOT_BASIS = Basis(Vector3.BACK,PI) * Basis(Vector3.RIGHT,-PI/2)
const PAD_HOME = Vector3(-1.0,1.09,3.25)
## Foot, pitch-actuator and pad families that keep their own collision proxies.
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
	var dark = game.material(Color("233940"),0.3)
	var metal = game.material(Color("49626a"),0.35)
	var warm = game.material(Color("e8b46b"),0.1)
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
	_hangar_wayfinding()
	_make_preparation_area(dark,metal,warm)

func _hangar_wayfinding() -> void:
	# Wall-mounted zone lettering establishes scale and orientation without
	# another layer of objects in the working aisles. The north sign sits beside
	# the hangar door, above the cable tray.
	var ink = Color("b9c5c7")
	game.sign_text(game,"01   /   PARTS + PREPARATION",Vector3(-3,3.8,-8.82),72,ink,.006)
	var rear = game.sign_text(game,"02   /   FINAL ASSEMBLY",Vector3(-5.8,6.0,38.82),90,ink,.006)
	rear.rotation.y = PI

func _make_preparation_area(dark: Material, metal: Material, warm: Material) -> void:
	# Pad rests on a separate preparation table; the player chooses when to carry it.
	game.box(game,Vector3(-0.1,0.92,PAD_HOME.z),Vector3(3.4,0.12,1.25),dark,true)
	for x in [PAD_HOME.x-0.6,PAD_HOME.x+0.6]:
		for z in [PAD_HOME.z-0.5,PAD_HOME.z+0.5]: game.box(game,Vector3(x,0.43,z),Vector3(0.09,0.86,0.09),metal,true)
	game.sign_text(game,"FA-302 / HEEL PAD",Vector3(PAD_HOME.x,0.92,PAD_HOME.z+0.64),19,Color("dfe9e5"),0.006)
	# A nearby stock tray gives organisation a physical purpose.
	game.box(game,Vector3(-0.4,0.86,0.6),Vector3(1.1,0.10,0.7),dark,true)
	for x in [-0.85,0.05]: game.box(game,Vector3(x,0.40,0.6),Vector3(0.07,0.8,0.55),metal,true)
	# Rims stand on the tray base; the front/rear rails fit between side rails.
	for x in [-0.94,0.14]: game.box(game,Vector3(x,0.965,0.6),Vector3(0.03,0.11,0.71),warm,true)
	for z in [0.26,0.94]: game.box(game,Vector3(-0.4,0.965,z),Vector3(1.05,0.11,0.03),warm,true)
	_station_frame(PREP_POSITION,Vector3(1.05,1.1,0.9),"02 / PREPARATION A",dark,warm)
	game.prep = Node3D.new()
	game.prep.position = PREP_POSITION
	game.prep.basis = PREP_BASIS
	game.add_child(game.prep)
	game.stations["prep"] = game.prep
	game.prep.set_meta("work_volume",Vector3(1.05,1.1,0.9))
	for station in [["prep2",Vector3(-4.6,1.35,-1.2),"04 / PREPARATION B"],["prep3",Vector3(-6.4,1.5,-1.2),"05 / PREPARATION C"]]:
		_station_frame(station[1],Vector3(1.05,1.1,0.9),station[2],dark,warm)
		var other = Node3D.new()
		game.add_child(other)
		other.position = station[1]
		other.basis = PREP_BASIS
		game.stations[station[0]] = other
		other.set_meta("work_volume",Vector3(1.05,1.1,0.9))
	# Spatial scale cues and a safe open route to the receiving station.
	for x in [-0.8,5.0]: game.box(game,Vector3(x,0.008,-1.8),Vector3(0.045,0.01,4.3),warm)

func _station_frame(center: Vector3, dimensions: Vector3, title: String, dark: Material, warm: Material) -> void:
	var half = dimensions/2
	for x in [-half.x,half.x]:
		for z in [-half.z,half.z]:
			# Rear posts preserve an open view and access to the work volume.
			if z < 0: game.box(game,Vector3(center.x+x,center.y,center.z+z),Vector3(0.045,dimensions.y,0.045),dark,true)
			game.box(game,Vector3(center.x+x,maxf(0.03,center.y-half.y),center.z+z),Vector3(0.15,0.045,0.15),warm)
	for y in [-half.y,half.y]:
		game.box(game,center+Vector3(0,y,-half.z),Vector3(dimensions.x,0.035,0.035),dark)
		# Side rails butt against the rear posts rather than crossing the rear rail.
		for x in [-half.x,half.x]:game.box(game,center+Vector3(x,y,0.01125),Vector3(0.035,0.035,dimensions.z-0.0225),dark)
	# Bolt the board to the rear frame, above the usable preparation volume.
	for x in [-half.x,half.x]:
		game.box(game,center+Vector3(x,half.y+0.09875,-half.z),Vector3(0.035,0.1625,0.035),dark)
	game.sign_panel(game,title,center+Vector3(0,half.y+0.17,-half.z+0.04),Vector2(maxf(1.5,dimensions.x),0.30),64,0.0018)

func load_foot() -> void:
	game.foot = AnimatableBody3D.new()
	game.foot.name = "FootStation"
	game.foot.collision_layer = PhysicsLayers.ASSEMBLIES
	game.foot.collision_mask = 0
	game.foot.sync_to_physics = false
	game.add_child(game.foot)
	game.foot.position = FOOT_POSITION
	game.foot.basis = FOOT_BASIS
	var visual = load("res://assets/foot-fa01.glb").instantiate()
	game.foot.add_child(visual)
	visual.position = -FOOT_CENTER
	for node in visual.get_children():
		if not node is MeshInstance3D: continue
		var sections = String(node.name).split("__")
		if sections.size() < 2: continue
		var uid: String = sections[0]+"__"+sections[1]
		game.source[uid] = {"mesh": node.mesh, "transform": node.transform, "family": sections[0]}
		if game.model.items.values().any(func(item):return item.source_id == uid):
			for item_uid in game.model.items:
				if game.source_uid(item_uid) == uid and sections[0] != "FA-302":game.type_sources[game.model.items[item_uid].kind] = uid
			visual.remove_child(node)
			node.free()
			continue
		var family: String = sections[0]
		if game.config.get("context_storage_families",[]).has(family):
			var stored = Node3D.new()
			game.add_child(stored)
			stored.position = Vector3(7,2,7.0)
			node.reparent(stored,false)
			node.position -= FOOT_CENTER
			# Hide staged armor until supported storage exists; otherwise it floats
			# distractingly in the base workshop and shared milestone scenes.
			node.hide()
			continue
		if FOOT_COLLIDER_FAMILIES.has(family):
			var collision_mode: String = game.config.get("context_collision",{}).get(uid,"bounds")
			var col = CollisionShape3D.new()
			col.transform = node.transform
			if collision_mode == "mesh":
				# Explicit fixed receiving frames need their actual openings. Concave
				# source triangles are confined to context fixtures, never carried bodies.
				var shape = node.mesh.create_trimesh_shape()
				shape.backface_collision = true
				col.shape = shape
				col.position -= FOOT_CENTER
			else:
				var aabb: AABB = node.mesh.get_aabb()
				var shape = BoxShape3D.new()
				shape.size = aabb.size.max(Vector3(0.02,0.02,0.02))
				col.shape = shape
				col.position += aabb.get_center()-FOOT_CENTER
			col.set_meta("source_uid",uid)
			col.set_meta("context_collision",collision_mode)
			game.foot.add_child(col)
	assert(game.source.size() == 745,"Foot source must retain the full inventory.")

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
		if record.id=="foot":body.transform=preload("res://scripts/hangar_layout.gd").authored_pose(preload("res://scripts/hangar_layout.gd").layout().workshop.foot_storage.foot)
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

func _mirror_foot_context(body: Node3D, original: Node3D, offset: Array) -> void:
	var Mirror=preload("res://scripts/mirrored_sources.gd")
	var context=Node3D.new();context.name="MirroredPreparedFootContext";body.add_child(context)
	var frame=Transform3D(Basis.IDENTITY,AssemblyRuntime.vec(offset))
	# Only fixed visible context is copied. Consumed internal parts belong to
	# separate right-foot assemblies and are fitted through normal model staging.
	for group in original.get_children():
		if not group is Node3D or group is MeshInstance3D or group is CollisionShape3D:continue
		for mesh in group.get_children():
			if not mesh is MeshInstance3D or not mesh.visible:continue
			var fields=String(mesh.name).split("__")
			if fields.size()<2:continue
			var source_id=fields[0]+"__"+fields[1];var alias="R-"+source_id
			Mirror.ensure(game.source,alias,source_id)
			var visual=game._mesh(alias);context.add_child(visual);visual.transform=frame*game.source[alias].transform
	for shape in original.get_children():
		if not shape is CollisionShape3D or not shape.has_meta("context_collision"):continue
		var source_id: String=shape.get_meta("source_uid");var alias="R-"+source_id
		Mirror.ensure(game.source,alias,source_id)
		var source: Dictionary=game.source[alias]
		var collision=CollisionShape3D.new();collision.transform=frame*source.transform
		if shape.get_meta("context_collision")=="mesh":
			collision.shape=source.mesh.create_trimesh_shape();collision.shape.backface_collision=true
		else:
			var bounds: AABB=source.mesh.get_aabb();var box=BoxShape3D.new();box.size=bounds.size.max(Vector3.ONE*.02)
			collision.shape=box;collision.position+=collision.basis*bounds.get_center()
		collision.set_meta("source_uid",alias);collision.set_meta("context_collision",shape.get_meta("context_collision"));body.add_child(collision)

func make_leg_context() -> void:
	for owner in game.runtime.nodes:
		var definition=game.runtime.definition(owner)
		var sources: Array=definition.get("context_sources",[])
		if sources.is_empty():continue
		var body=game.runtime.node(owner)
		var context=Node3D.new();context.name="PreparedStructure";body.add_child(context)
		var steel=game.material(Color("617880"),.5)
		for uid in sources:
			var mesh=game._mesh(uid);context.add_child(mesh)
			mesh.transform=game.source[uid].transform;mesh.material_override=steel
			# Concave collision keeps exact circles; render tessellation varies by size.
			var exact=LegSourceGeometry.exact_mesh(game.leg_content,mesh.get_meta("source_uid"))
			var col=CollisionShape3D.new();col.shape=(mesh.mesh if exact==null else exact).create_trimesh_shape()
			col.shape.backface_collision=true;col.transform=mesh.transform
			col.set_meta("source_uid",uid)
			var descriptor: Dictionary=game.leg_content.sources.get(uid,{})
			if descriptor.has("motion_shapes"):col.set_meta("motion_shapes",SolidHandling.authored_shapes(descriptor.motion_shapes,AABB()))
			body.add_child(col)

func configure_foot_rendering() -> void:
	var RenderGroup = preload("res://scripts/assembly_render_group.gd")
	for owner in game.model.assemblies:
		var definition: Dictionary = game.runtime.definition(owner)
		var root_slot: String = definition.get("root_slot","")
		var source_id: String = definition.slots.get(root_slot,{}).get("pose_source","")
		if owner not in ["foot","right_foot"] and not source_id.trim_prefix("R-").begins_with("FA-"):continue
		var body: Node3D = game.runtime.node(owner)
		var separate: Array[MeshInstance3D] = []
		for child in body.get_children():
			# Keep the root independent for the existing completion glow. Each
			# child assembly owns its own group, so joints/mounts stay independent.
			if child is MeshInstance3D and child.get_meta("slot_id","") == root_slot:separate.append(child)
			if owner in ["foot","right_foot"] and child is Node3D and not child is MeshInstance3D and not child is CollisionObject3D:
				if child.get_children().any(func(node):return node is MeshInstance3D):RenderGroup.new().setup(child)
		RenderGroup.new().setup(body,separate)
