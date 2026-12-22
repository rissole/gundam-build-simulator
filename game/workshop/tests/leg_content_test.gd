extends "res://tests/kit/harness.gd"
const Geometry = preload("res://scripts/leg_source_geometry.gd")
const Content = preload("res://scripts/workshop_content.gd")
var sources: Dictionary = {}
var model = AssemblyModel.new()
var data: Dictionary
var scenario: Dictionary
var cross_build_swaps: Dictionary = {}

class StockVisualWorkshop extends Node3D:
	var model: AssemblyModel
	var source: Dictionary
	var runtime: AssemblyRuntime
	func assembly_node(owner: String) -> Node3D:return runtime.node(owner)
	func source_uid(uid: String) -> String:return model.source_uid(uid)
	func slot_pose(owner: String, sid: String) -> Transform3D:return runtime.slot_pose(owner,sid)
	func refresh_assembly_collision(_owner: String) -> void:pass
	func _mesh(uid: String) -> MeshInstance3D:
		var visual = MeshInstance3D.new()
		visual.mesh = source[source_uid(uid)].mesh
		visual.set_meta("source_uid",source_uid(uid))
		return visual

func document(path: String) -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string("res://assets/" + path))

func _initialize() -> void:
	call_deferred("run")

func run() -> void:
	data = HeelAssemblyState.definition_data()
	for path in ["pitch-actuator-definitions.json", "leg-prototype-definitions.json"]:
		var overlay = document(path)
		Content.apply_definitions(data,overlay)
	var content = document("leg-prototype-content.json")
	scenario = document("pitch-workshop.json")
	scenario.parent.location = "support:foot_carrier"
	scenario.parts.append_array(content.parts)
	scenario.parents = content.parents
	scenario.supports = content.supports
	var errors = model.configure(data, scenario)
	expect(errors.is_empty(), "Leg extension configures with original foot stock: " + str(errors))
	if not errors.is_empty():
		quit(1)
		return
	expect(model.items.size() == 175, "135 original + 40 new physical identities; no logical assembly inventory")
	expect(model.assemblies.size() == 6, "Two pads, actuator, foot, left leg and pelvis have distinct state")
	for definition_id in ["left_leg", "pelvis"]:
		var recipe: Dictionary = data.assemblies[definition_id]
		var counts: Dictionary = {}
		for page in recipe.manual:
			if page.view != "components": continue
			for sid in page.slots: counts[sid] = counts.get(sid, 0) + 1
		expect(counts.size() == recipe.slots.size() and counts.values().all(func(n): return n == 1), definition_id + " manual covers each unique installation once")
	expect(data.assemblies.left_leg.slots.bearing_1.accepts == data.assemblies.left_leg.slots.bearing_2.accepts, "Identical knee bearings share compatibility")
	expect(data.assemblies.pelvis.slots.ring_1.accepts == data.assemblies.pelvis.slots.ring_2.accepts, "Rotated ring halves share compatibility")
	expect(data.assemblies.pelvis.slots["ring/washer_1"].accepts == data.assemblies.left_leg.slots["fork/washer_1"].accepts, "Identical fork and ring washers share stock")
	for key in content.sources:
		expect(not model.items.has(key) or not content.context_sources.has(key), "Context is outside inventory: " + key)
	for owner in ["pad_1", "pad_2", "pitch"]:
		expect(model.move_assembly(owner, "station:" + owner).is_empty(), "Preparation station accepts " + owner)
		complete(owner)
	complete("foot")
	expect(model.milestone("foot", "complete"), "Existing complete foot is prerequisite for leg docking")
	expect(not model.install("left_leg", "foot", "foot").ok, "Foot cannot bypass carrier with ordinary mount")
	expect(model.install_supported("left_leg", "foot", "foot", "foot_carrier").ok, "Complete foot docks as the same nested physical branch")
	complete("left_leg")
	expect(model.milestone("left_leg", "structural_ready"), "Manual order produces structural readiness")
	expect(not model.milestone("left_leg", "operational"), "Prototype does not claim powered operational readiness")
	expect(model.assemblies.foot.parent == "left_leg" and model.assemblies.pitch.parent == "foot", "Deep child ownership is retained")
	expect(model.assemblies.left_leg.location == "support:leg_holder", "Complete leg remains on its construction rail")
	expect(model.install_supported("pelvis", "left_leg", "left_leg", "leg_holder").ok, "Rail seats ball in pelvis before ring retention")
	expect(not model.milestone("pelvis", "left_leg_secured"), "Seated ball is distinct from retained leg")
	complete("pelvis")
	expect(model.milestone("pelvis", "left_leg_secured"), "Both ring halves and all bolts retain the leg")
	for key in ["foot/washer", "left_leg/washer", "pelvis/washer", "pitch/w-12", "left_leg/w-12", "pitch/h-12050", "left_leg/h-12050"]:
		expect(cross_build_swaps.has(key), "Cross-build compatible copies fit, undo and reinstall: " + key)
	expect(model.items.values().all(func(item): return item.location == "installed"), "Every one of 175 physical identities is installed exactly once")
	expect(model.integrity_errors().is_empty(), "Completed ownership tree has no inventory or support leaks")
	# Reverse real parent history; hardware can return to pockets, large halves
	# return through ordinary component ownership. Finally the rail receives the same complete leg.
	while model.assemblies.pelvis.history.size() > 1:
		var sid: String = model.assemblies.pelvis.history.back().slot
		var result = model.undo("pelvis")
		expect(result.ok, "Parent retention reverses: " + sid)
	expect(not model.undo("pelvis").ok, "Bare ball removal still requires rail support")
	expect(model.undo_supported("pelvis", "leg_holder").ok, "Rail recovers the same complete leg")
	expect(model.milestone("left_leg", "structural_ready") and model.assemblies.foot.parent == "left_leg", "Removal preserves nested structural work")
	expect(model.install_supported("pelvis", "left_leg", "left_leg", "leg_holder").ok, "Same leg identity reseats")
	complete("pelvis")
	expect(model.integrity_errors().is_empty(), "Undo and reinstallation preserve all physical identities")
	Geometry.add_sources(sources, content)
	geometry_checks()
	visual_identity_checks()
	var passed = checks.all(func(check): return check.passed)
	DirAccess.make_dir_recursive_absolute("res://verification")
	write_evidence("res://verification/leg-content-audit.json",{"passed": passed, "checks": checks})
	print("LEG_CONTENT_AUDIT ", "PASS" if passed else "FAIL", " ", checks.size(), " checks")
	quit(0 if passed else 1)

func complete(owner: String) -> void:
	var recipe: Dictionary = data.assemblies[model.assemblies[owner].definition]
	for page in recipe.manual:
		if page.get("view", "") in ["overview", "prepared"]: continue
		for sid in page.slots:
			if not model.assemblies[owner].slots[sid].is_empty(): continue
			var definition = model.slot_definition(owner, sid)
			var uid = ""
			var support = ""
			if definition.has("assembly"):
				for candidate in model.assemblies:
					if model.assemblies[candidate].definition == definition.assembly and model.assemblies[candidate].parent.is_empty():
						uid = candidate
						break
				model.move_assembly(uid, "held")
			else:
				# Reverse selection intentionally swaps identical copies and sources.
				for candidate in model.items:
					if model.items[candidate].kind == definition.accepts and model.items[candidate].owner.is_empty() and model.items[candidate].location != "installed": uid = candidate
				if uid.is_empty():
					expect(false, "Available stock for " + owner + "/" + sid)
					continue
				var carry: String = data.parts[definition.accepts].carry_class
				if carry == "equipment":
					support = String(model.items[uid].location).trim_prefix("support:")
					var receiving: String = definition.get("source_supports",[support])[0]
					if support != receiving:
						expect(model.transfer_supported_item(uid,support,receiving).is_empty(),"Transfer supported component to "+receiving)
						support = receiving
				elif carry == "pocket":
					if model.items[uid].location != "pocket": model.transfer(definition.accepts, "bin", "pocket", uid)
				else:
					model.carry_item(uid)
			# Wrong size must fail at a ready washer seat without consuming stock.
			if definition.get("accepts", "") == "washer":
				var wrong: String = model.find_item("w-12", "bin")
				if not wrong.is_empty():
					model.transfer("w-12", "bin", "pocket", wrong)
					expect(not model.install(owner, sid, wrong).ok and model.items[wrong].location == "pocket", "Wrong-size washer rejected at ready seat without consumption: " + owner + "/" + sid)
					model.transfer("w-12", "pocket", "bin", wrong)
			var result = model.install_supported(owner, sid, uid, support) if not support.is_empty() else model.install(owner, sid, uid)
			expect(result.ok, "Manual installs " + owner + "/" + sid + ": " + str(result.get("error", "")))
			var kind: String = definition.get("accepts", "")
			if result.ok and kind in ["washer", "w-12", "h-12050"] and uid != definition.pose_source:
				var before: int = model.count_at(kind, "pocket")
				expect(model.assemblies[owner].slots[sid] == uid and model.slot_definition(owner,sid).pose_source == definition.pose_source, "Cross-build fit separates consumed identity from source pose: " + owner + "/" + sid)
				var undo: Dictionary = model.undo(owner)
				expect(undo.ok and undo.step.uid == uid and model.items[uid].location == "pocket" and model.count_at(kind,"pocket") == before + 1, "Undo returns the exact cross-build copy once: " + owner + "/" + sid)
				expect(model.install(owner,sid,uid).ok and model.count_at(kind,"pocket") == before, "Reinstall restores stock without duplication: " + owner + "/" + sid)
				cross_build_swaps[owner + "/" + kind] = true

func hits(uid: String, a: Vector3, b: Vector3) -> bool:
	var inverse: Transform3D = sources[uid].transform.affine_inverse()
	var begin = (inverse * a) * 1000.0
	var end = (inverse * b) * 1000.0
	var faces: PackedVector3Array = sources[uid].mesh.get_faces()
	for i in range(0, faces.size(), 3):
		if Geometry3D.segment_intersects_triangle(begin, end, faces[i] * 1000.0, faces[i + 1] * 1000.0, faces[i + 2] * 1000.0) != null: return true
	return false

func bounds_of(uid: String) -> AABB:
	# Mesh.get_faces uses Godot's quantized TriangleMesh cache; inspect actual render vertices.
	var faces: PackedVector3Array = sources[uid].mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
	var bounds = AABB(sources[uid].transform * faces[0], Vector3.ZERO)
	for vertex in faces: bounds = bounds.expand(sources[uid].transform * vertex)
	return bounds

func washer_fit(uid: String, axis: int, bearing: float, head: float, outside: float, bore: float) -> void:
	var bounds = bounds_of(uid)
	var low: float = minf(bearing,head)
	var high: float = maxf(bearing,head)
	expect(absf(bounds.position[axis]-low) < .000001 and absf(bounds.end[axis]-high) < .000001, "Washer bears on receiver and screw head: %s (%.8f..%.8f expected %.8f..%.8f)" % [uid,bounds.position[axis],bounds.end[axis],low,high])
	var radial: int = (axis+1)%3
	expect(absf(bounds.size[radial]-outside) < .000001, "Standard washer outside diameter: " + uid)
	var center = bounds.get_center()
	var a = center; a[axis] = low-.002
	var b = center; b[axis] = high+.002
	var edge = Vector3.ZERO; edge[radial] = bore/2-.0002
	expect(not hits(uid,a+edge,b+edge), "Standard washer clears the canonical bore: " + uid)
	edge[radial] = bore/2+.001
	expect(hits(uid,a+edge,b+edge), "Flat bearing annulus surrounds bore: " + uid)

func visual_identity_checks() -> void:
	var fixture = StockVisualWorkshop.new()
	fixture.model = model
	fixture.source = sources
	fixture.runtime = AssemblyRuntime.new(model,sources)
	root.add_child(fixture)
	for owner in model.assemblies:
		var body = Node3D.new();fixture.add_child(body)
		fixture.runtime.register_node(owner,body)
	var interaction = preload("res://scripts/component_interaction.gd").new(fixture)
	fixture.add_child(interaction)
	var compared = 0
	for owner in ["foot", "pitch", "left_leg", "pelvis"]:
		interaction.sync(owner)
		for visual in fixture.assembly_node(owner).get_children():
			if not visual is MeshInstance3D or not visual.has_meta("slot_id"):continue
			var sid: String = visual.get_meta("slot_id")
			var spec = model.slot_definition(owner,sid)
			if not spec.get("accepts", "") in ["washer", "w-12", "h-12050"]:continue
			var uid: String = model.assemblies[owner].slots[sid]
			if uid == spec.pose_source:continue
			expect(visual.mesh == sources[spec.pose_source].mesh and visual.get_meta("component_uid") == uid, "Installed cross-build visual pairs slot mesh with consumed identity: " + owner + "/" + sid)
			expect(visual.global_transform.is_equal_approx(fixture.runtime.slot_pose(owner,sid)), "Installed cross-build geometry preserves destination pose: " + owner + "/" + sid)
			compared += 1
	expect(compared > 20, "Cross-build imported/procedural source swaps exercise real installed projection")
	fixture.free()

func geometry_checks() -> void:
	var hip: Dictionary = document("robot-content.json")
	var cage: Dictionary = {}
	for n in range(3,7):cage["LG-W12__%03d"%n] = hip.sources["LG-W12__%03d"%n]
	Geometry.add_sources(sources,{"sources":cage})
	for n in range(3,7):washer_fit("LG-W12__%03d"%n,2,-.028,-.0305,.024,.013)
	for n in range(1,3):washer_fit("LG-W12__%03d"%n,0,.570,.5725,.024,.013)
	for n in range(1,5):washer_fit("LG-W24__%03d"%n,1,5.960,5.964,.044,.026)
	for n in range(5,9):washer_fit("LG-W24__%03d"%n,1,-.430,-.434,.044,.026)
	for uid in sources:
		expect(sources[uid].mesh.get_faces().size() > 0, "Independent nonempty mesh: " + uid)
	for x in [-.2, .2]:
		for z in [-.15, .15]:
			expect(not hits("LG-100__001", Vector3(x, 1.37, z), Vector3(x, 1.43, z)), "Shin flange has real M36 bore")
			expect(hits("LG-100__001", Vector3(x + .025, 1.37, z), Vector3(x + .025, 1.43, z)), "Shin bolt bore has supporting material")
	expect(not hits("LG-100__001", Vector3(0, 1.379, 0), Vector3(0, 1.405, 0)), "Adapter key enters real 182×102 recess")
	expect(hits("LG-100__001", Vector3(0, 1.405, 0), Vector3(0, 1.43, 0)), "Key recess has closed roof above the tongue")
	expect(not hits("LG-100__001", Vector3(-.31, 5.1, 0), Vector3(.31, 5.1, 0)), "Shin knee boss has an open bearing bore")
	expect(hits("LG-100__001", Vector3(-.31, 5.29, 0), Vector3(.31, 5.29, 0)), "Shin bearing bore is surrounded by load-bearing boss")
	for x in [-.43, .43]:
		expect(not hits("LG-110__001", Vector3(x - .09, 5.1, 0), Vector3(x + .09, 5.1, 0)), "Fork cheek has an open axle bore")
	for x in [-.25, .25]:
		for z in [-.2, .2]:
			for uid in ["LG-110__001", "LG-120__001"]:
				expect(not hits(uid, Vector3(x, 5.87, z), Vector3(x, 5.99, z)), "Matching accessible fork flange bore in " + uid)
			expect(hits("LG-110__001", Vector3(x + .0115, 5.875, z), Vector3(x + .0115, 5.925, z)), "Fork receiver retains tap-drill material for M24 threads")
			expect(not hits("LG-120__001", Vector3(x + .0115, 5.915, z), Vector3(x + .0115, 5.965, z)), "Spar flange clears M24 shank above tapped fork")
	for uid in ["LG-130__001", "LG-130__002"]:
		expect(not hits(uid, Vector3(-.30, 5.1, 0), Vector3(.30, 5.1, 0)), "Bearing has clear journal: " + uid)
	# FA-605-L's parked shin plug (FA-02 07c): along foot +Y at (343, 15..103, 1410)
	# mm, its face looking rearward (Godot +Z); the shin's socket sleeve takes it.
	var plug = Vector3(.343, 1.410, -.015)
	var plug_axis = Vector3(0, 0, 1)
	var side = plug_axis.cross(Vector3.UP).normalized()
	for offset in [Vector3.ZERO, side * .016, -side * .016]:
		expect(not hits("LG-100__001", plug + plug_axis * .016 + offset, plug + plug_axis * .049 + offset), "Shin electrical sleeve clears actual source plug collar")
	expect(hits("LG-100__001", plug + plug_axis * .016 + side * .022, plug + plug_axis * .049 + side * .022), "Electrical sleeve has surrounding receiver material")
	var main_recipe: Dictionary = data.assemblies.left_leg.slots.main_input
	expect(main_recipe.pose_source == "FA-605__001" and model.items.has("FA-605__001"), "Main harness is one original physical identity including both plugs")
	for view in data.assemblies.left_leg.manual.filter(func(p): return p.title == "Secure the ankle flange")[0].diagram_views:
		expect(view.offsets.size() == 8 and view.offsets.values().all(func(offset): return Geometry.vec(offset) == Vector3(0, .03, 0)), "Ankle diagrams apply the same 30mm hardware pose correction")
	for x in [-1.1 - .449, -1.1, -1.1 + .449]:
		expect(not hits("PV-110__001", Vector3(x, -.8, 0), Vector3(x, .02, 0)), "Socket mouth clears vertical ball insertion")
	expect(not hits("PV-110__001", Vector3(-1.1, 0, 0), Vector3(-1.1, .455, 0)), "Socket seat preserves six millimetre radial ball clearance")
	expect(hits("PV-110__001", Vector3(-1.1, .455, 0), Vector3(-1.1, .55, 0)), "Socket has a physical spherical bowl above the ball")
	for uid in ["PV-120__001", "PV-120__002"]:
		expect(not hits(uid, Vector3(-1.1, -.45, 0), Vector3(-1.1, -.33, 0)), "Ring half leaves a real open neck passage")
	for i in range(4):
		var angle = PI / 4 + i * PI / 2
		var x = -1.1 + .575 * cos(angle)
		var z = .575 * sin(angle)
		var uid = "PV-120__001" if z < 0 else "PV-120__002"
		expect(not hits(uid, Vector3(x, -.44, z), Vector3(x, -.34, z)), "Ring half has real M24 clearance bore")
		expect(not hits("PV-110__001", Vector3(x, -.36, z), Vector3(x, -.27, z)), "Socket flange has aligned receiver tap bore")
		expect(hits("PV-110__001", Vector3(x + .0115, -.36, z), Vector3(x + .0115, -.27, z)), "Socket receiver retains tap-drill material for M24 threads")
	expect(sources["PV-120__001"].mesh.get_faces() == sources["PV-120__002"].mesh.get_faces(), "Ring halves are geometrically identical manufactured copies")
	# The foot's sources, as the workshop loads them (FA-02 part frames).
	var foot_glbs: Array = document("foot-build-content.json").foot_glbs
	var foot: Dictionary = preload("res://scripts/foot_sources.gd").load_sources(foot_glbs)
	for uid in foot:sources[uid] = foot[uid]
	expect(hits("FA-605__001", Vector3(.30, 1.41, -.06), Vector3(.39, 1.41, -.06)), "FA-605-L's parked shin plug lies along +Y in its part frame")
	expect(not hits("FA-605__001", plug + plug_axis * .010 + Vector3(-.03, 0, 0), plug + plug_axis * .010 + Vector3(.03, 0, 0)), "Nothing of FA-605-L sits past its plug face")
	# FA-02 washers (W-12__001 is FA-02's W-12__3002): polygonal 44 / 24 mm rims
	# (43.2 / 23.5 mm across the box), 4 / 2.5 mm thick; their bores clear the
	# M24 / M12 shank and a flat annulus surrounds it.
	for spec in [["W-24__035", .044, .004, .012, .014], ["W-12__3002", .024, .0025, .006, .0075]]:
		var uid: String = spec[0]
		var mesh_bounds: AABB = sources[uid].transform * sources[uid].mesh.get_aabb()
		var rim: float = maxf(mesh_bounds.size.x, mesh_bounds.size.z)
		expect(absf(mesh_bounds.size.y - spec[2]) < .00001 and rim > spec[1] * .97 and rim <= spec[1] + .00001, "Actual FA-02 washer mesh matches shared catalogue dimensions: " + uid)
		var center = mesh_bounds.get_center()
		expect(not hits(uid, center + Vector3(spec[3], -.005, 0), center + Vector3(spec[3], .005, 0)), "Actual FA-02 washer clears its bolt's shank: " + uid)
		expect(hits(uid, center + Vector3(spec[4], -.005, 0), center + Vector3(spec[4], .005, 0)), "Actual FA-02 washer has flat bearing annulus: " + uid)
	for uid in ["H-36090__001", "H-36090__002", "H-36090__003", "H-36090__004", "W-36__021", "W-36__022", "W-36__023", "W-36__024"]:
		var definition = data.assemblies.left_leg.slots["ankle/" + uid]
		var position = Geometry.vec(definition.snap_position)
		expect(position.is_equal_approx(sources[uid].transform.origin + Vector3(0, .03, 0)), "Reused source origin is corrected only for shin plate thickness: " + uid)
