extends "res://tests/kit/harness.gd"
## The power core's parts data and models (assets/power-core/, scripts/core_parts.gd).
## Data and meshes only, no workshop boot: every piece draws its model with the
## kit's finishes; copies share one mesh; seats lie on the models; the whole core
## goes together through the assembly model, page by page, and comes apart again.
const Core = preload("res://scripts/core_parts.gd")
const Finish = preload("res://scripts/robot_kit_finish.gd")
const Content = preload("res://scripts/workshop_content.gd")
const SEAT = .0005

func _initialize() -> void:call_deferred("run")

func run() -> void:
	models()
	finishes()
	await builds()
	var passed=checks.all(func(check):return check.passed)
	print("CORE_PARTS ","PASS " if passed else "FAIL ",checks.size()," checks")
	quit(0 if passed else 1)

func models() -> void:
	var sources: Dictionary = Core.load_sources()
	var bare: Array = []
	var off: Array = []
	var odd: Array = []
	# The rest of the chest: ready for a shelf or a step, but nothing of it is among what the game loads.
	var rest: Dictionary = Core.data(Core.REST).sources
	expect(rest.size() == 3776 and rest.keys().all(func(uid):return not sources.has(uid)) and not Core._models.keys().any(func(glb):return glb.contains("/rest/")),"the rest of the chest isn't loaded with the game's pieces")
	for uid in rest:sources[uid] = {"mesh":Core.mesh(uid),"transform":Core.seat(uid),"family":rest[uid].family}
	for path in Core.FILES+[Core.REST]:
		var records: Dictionary = Core.data(path).sources
		var kinds: Dictionary = Core.data(path).parts
		for uid in records:
			var record: Dictionary = records[uid]
			var mesh: Mesh = sources[uid].mesh
			if mesh == null or mesh.get_surface_count() == 0:bare.append(uid);continue
			for surface in mesh.get_surface_count():
				var material: Material = mesh.surface_get_material(surface)
				if material == null or not Finish.FINISHES.has(material.resource_name) or material != Finish.material(material.resource_name):bare.append(uid)
			# What the hand holds is as large as its kind says. A mirrored mesh is its first one's size.
			if path in [Core.CHEST,Core.REST] and kinds.has(record.family.to_lower()):
				var size: Array = kinds[record.family.to_lower()].collision_shapes[0].size
				var gap: Vector3 = (mesh.get_aabb().size-Vector3(size[0],size[1],size[2])).abs()
				if maxf(gap.x,maxf(gap.y,gap.z)) > .002:odd.append(uid)
			# A copy the chest's file doesn't draw has its first one's node; its seat is the design's.
			# The engine's are matched to its models' own copies, but for the hardware and the halves turned round.
			if record.model in ["hardware","rest_hardware","turned","chest_hardware","thruster-unit"] or (path in [Core.CHEST,Core.REST] and record.node != uid):continue
			# The main screen's model stands on its bench, its seat is on the cockpit's door.
			if path == Core.REST and record.family >= "CH-681" and record.family <= "CH-688":continue
			# The coils' and leads' later copies stand a whole number of 0.32 m steps behind the file's.
			var pose: Transform3D = Core.model(record.model,path)[record.node].pose
			var gap: Vector3 = sources[uid].transform.origin-pose.origin
			if record.model == "coil":gap.z -= .32*roundf(gap.z/.32)
			if gap.length() > SEAT or not sources[uid].transform.basis.is_equal_approx(pose.basis):off.append(uid)
	expect(sources.size() == 770+699+3776+406 and bare.is_empty(),"every piece of the core, the chest and the calf engine draws a model in the kit's finishes: %d %s"%[sources.size(),str(bare.slice(0,4))])
	expect(odd.is_empty(),"every chest piece's mesh has its kind's size: %d %s"%[odd.size(),str(odd.slice(0,12))])
	expect(off.is_empty(),"every seat lies on its model within 0.5 mm: %d %s"%[off.size(),str(off.slice(0,12))])
	var seen := {}
	var split: Array = []
	for uid in sources:
		var path: String = Core.file(uid)
		var key: String = path+Core.data(path).sources[uid].model+"/"+Core.data(path).sources[uid].node
		if seen.has(key) and seen[key] != sources[uid].mesh:split.append(uid)
		seen[key] = sources[uid].mesh
	expect(split.is_empty() and seen.size() < sources.size(),"copies share one mesh")
	expect(Core.pieces("PC-307__001").size() == 12 and Core.pieces("PC-309__004").size() == 12,"each winding also comes as its twelve turns")

func finishes() -> void:
	var glass: ShaderMaterial = Finish.material("K.CoreGlass")
	expect(glass.shader == Finish.GLASS_SHADER and is_equal_approx(glass.get_shader_parameter("opacity"),.35),"clear glass is 35% opaque")
	expect(is_equal_approx(Finish.material("K.CoreGlow").get_shader_parameter("glow"),.6) and is_zero_approx(Finish.material("K.Ivory").get_shader_parameter("glow")),"only the glow finish gives light")
	expect(Finish.material("K.BlueGlass").shader == Finish.SHADER,"display glass isn't see-through: it fills the pilot's view")
	expect(Core.mesh("PC-416__001").surface_get_material(0).resource_name == "K.CoreGlass" and Core.mesh("PC-413__001").surface_get_material(0).resource_name == "K.CoreGlow","the heart's tube is glass round a glowing arc tube")

func builds() -> void:
	var core: Dictionary = Core.data()
	var game: Dictionary = Content.load_workshop()
	var data: Dictionary = {"version":1,"parts":core.parts.duplicate(),"assemblies":core.assemblies}
	expect(core.shared_kinds.all(func(kind):return game.data.parts.has(kind)),"the shared screws and washer are the game's own")
	# The coils, leads and cap are built (core-build.json); nothing else is yet.
	var playable: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/power-core/core-build.json"))
	# They stand on the hall's shelves (core_storage_test), so the game has each kind and piece, once, as the core's.
	expect(core.parts.keys().all(func(kind):return game.data.parts[kind].title == core.parts[kind].title) and core.assemblies.keys().all(func(id):return playable.assemblies.has(id) or not game.data.assemblies.has(id)),"no kind or definition clashes with the game's")
	var stock := {}
	for part in game.scenario.parts:stock[part.instance_id] = stock.get(part.instance_id,[])+[part.kind]
	expect(core.items.all(func(item):return stock.get(item.instance_id) == [item.kind] and not game.content.sources.has(item.instance_id)),"no piece clashes with the game's stock")
	for kind in core.shared_kinds:
		if game.data.parts.has(kind):data.parts[kind] = game.data.parts[kind]
	var whole: Dictionary = core.builds.filter(func(build):return build.definition == "power_core")[0]
	var model = AssemblyModel.new()
	var errors: Array = model.configure(data,{"version":1,"parts":core.items,"parents":[whole],"builds":core.builds.filter(func(build):return build != whole)})
	expect(errors.is_empty(),"the parts data configures: "+str(errors.slice(0,4)))
	if not errors.is_empty():return
	var by_id := {}
	var mounted := {}
	for build in core.builds:
		by_id[build.id] = build
		if build.has("parent"):mounted[build.parent+"/"+build.slot] = build.id
	var depth := func(build: Dictionary) -> int:
		var up := 0
		while build.has("parent"):
			build = by_id[build.parent]
			up += 1
		return up
	# Innermost first; inside each, the build pages in order.
	var order: Array = core.builds.duplicate()
	order.sort_custom(func(a,b):return depth.call(a) > depth.call(b))
	var refused: Array = []
	var fitted := 0
	for build in order:
		if build != whole:model.assemblies[build.id].location = "station:left"
		for page in core.assemblies[build.definition].pages:
			for slot in page.slots:
				var need: Dictionary = core.assemblies[build.definition].slots[slot]
				if not model.assemblies[build.id].slots[slot].is_empty():
					fitted += 1  # the root
					continue
				var uid: String
				if need.has("assembly"):
					uid = mounted[build.id+"/"+slot]
					model.assemblies[uid].location = "held"
				else:
					uid = build.seats[slot]
					model.set_item_location(uid,"pocket" if data.parts[need.accepts].carry_class == "pocket" else "held")
					fitted += 1
				var result: Dictionary = model.install(build.id,slot,uid)
				if not result.ok:refused.append(build.id+"/"+slot+": "+result.error)
	expect(refused.is_empty() and fitted == 770,"all 770 pieces go in, page by page: %d, %s" % [fitted,str(refused.slice(0,4))])
	expect(model.milestone(whole.id,"ready"),"the finished core is ready")
	await mounted_seats(core,model,order)
	var last: String = core.assemblies.power_core.pages.back().slots.back()
	var undone := 0
	while not model.assemblies[whole.id].history.is_empty() and model.undo(whole.id).ok:undone += 1
	expect(model.assemblies[whole.id].history.is_empty() and undone == core.assemblies.power_core.slots.size(),"the core comes apart again from %s back" % last)

## The finished core as the game would hang it together: every sub-assembly mounted
## by the workshop's own runtime, root piece to root piece, down to the last screw.
func mounted_seats(core: Dictionary, model: AssemblyModel, order: Array) -> void:
	var frames := {}
	for uid in core.sources:frames[uid] = {"transform":Core.seat(uid)}
	var runtime = AssemblyRuntime.new(model,frames)
	var bodies := Node3D.new()
	root.add_child(bodies)
	for build in order:
		var body := Node3D.new()
		bodies.add_child(body)
		runtime.register_node(build.id,body)
	await process_frame
	var outside: Array = order.duplicate()
	outside.reverse()
	for build in outside:
		if build.has("parent"):runtime.mount(build.parent,build.slot,build.id)
	var off: Array = []
	var seated := 0
	for build in outside:
		for slot in build.seats:
			var uid: String = build.seats[slot]
			var pose: Transform3D = runtime.slot_pose(build.id,slot)
			var own: Transform3D = Core.seat(uid)
			# A plain screw may stand at any angle round itself; every other piece may not.
			var tilt: float = pose.basis.y.angle_to(own.basis.y) if core.sources[uid].model == "hardware" else (pose.basis.inverse()*own.basis).get_rotation_quaternion().get_angle()
			seated += 1
			if pose.origin.distance_to(own.origin) > SEAT or tilt > .002:off.append("%s %.1f mm %.2f deg" % [uid,1000*pose.origin.distance_to(own.origin),rad_to_deg(tilt)])
	expect(seated == 770 and off.is_empty(),"mounted by the workshop's runtime, every piece stands on its own model: %d off, %s" % [off.size(),str(off.slice(0,4))])
	bodies.free()
