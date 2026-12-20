extends "res://tests/kit/harness.gd"
## Visual model registry: shipped data, kit binding, blockout fallback and
## merge-group batching of a real model. Isolated fixture; no workshop boot.
const Models = preload("res://scripts/visual_models.gd")
const Finish = preload("res://scripts/robot_kit_finish.gd")
const Groups = preload("res://scripts/assembly_render_group.gd")
const PLATES = ["LG-200","LG-210-L","LG-215-L","LG-220-L","LG-225-L"]

func _initialize() -> void:call_deferred("run")

func kit_bound(mesh: Mesh) -> bool:
	for surface in mesh.get_surface_count():
		var material: Material = mesh.surface_get_material(surface)
		if not material is ShaderMaterial or material.shader != Finish.SHADER:return false
		if material != Finish.material(material.resource_name):return false
	return mesh.get_surface_count() > 0

func names(mesh: Mesh) -> Array:
	var result: Array = []
	for surface in mesh.get_surface_count():result.append(mesh.surface_get_material(surface).resource_name)
	return result

## Mesh nodes in a GLB's own glTF JSON chunk, independent of Godot's import.
func glb_mesh_nodes(path: String) -> int:
	var bytes := FileAccess.get_file_as_bytes(path)
	var gltf = JSON.parse_string(bytes.slice(20,20+bytes.decode_u32(12)).get_string_from_utf8())
	return gltf.nodes.filter(func(node):return node.has("mesh")).size()

func definitions() -> Dictionary:
	var result: Dictionary = {}
	for path in ["res://assets/robot-definitions.json","res://assets/leg-prototype-definitions.json"]:
		result.merge(JSON.parse_string(FileAccess.get_file_as_string(path)).assemblies)
	return result

func run() -> void:
	var started := Time.get_ticks_msec()
	var data := Models.registry()
	var problems := Models.errors(data)+Models.definition_errors(data,definitions())
	expect(data.get("version",0) == 1 and problems.is_empty(),"shipped registry loads; models, slots, milestones and parents resolve "+str(problems))
	var thigh := Models.source_nodes(data,"thigh-armour-left")
	var instances := glb_mesh_nodes(data.sources["thigh-armour-left"].path)
	expect(instances > 0 and thigh.size() == instances,"thigh GLB indexes one record per physical instance (%d)" % instances)
	expect(PLATES.all(func(part):return thigh.values().any(func(node):return node.extras.get("part_id","") == part)),"the five thigh plates are found by part number")
	expect(thigh.values().all(func(node):return not str(node.extras.get("merge_group","")).is_empty()),"every thigh instance carries its merge group")
	var attached: Array = Models.attachments(data,"left_leg")
	expect(attached.size() == 1 and attached[0].slot == "spar" and attached[0].parent_assembly == "pelvis","left leg shows the thigh armour on the spar only once mounted on the pelvis")
	expect(Models.attachments(data,"right_leg").is_empty(),"the right leg has no attachment until its mirrored model exists")
	var bad: Dictionary = data.duplicate(true)
	bad.attachments[0].merge({"slot":"nope","milestone":"never","parent_assembly":"nobody","frame":"sideways"},true)
	expect(Models.errors(bad).has("Unknown attachment frame: thigh-armour-left") and Models.definition_errors(bad,definitions()).size() == 3,"validation names a bad attachment frame, slot, milestone and parent")

	# Kit finish: surface materials (mergeable), bound in place and shared.
	var plate: Dictionary = thigh["LG-200__001"]
	var finished: Array = thigh.values().map(func(node):return Models.finished_mesh(node.mesh))
	expect(finished.all(func(mesh):return kit_bound(mesh)),"every model surface binds the shared kit ShaderMaterial")
	expect(Models.finished_mesh(plate.mesh) == plate.mesh and plate.mesh.get_surface_count() == 5 and names(plate.mesh) == ["K.Ivory","K.Gap","K.Frame","K.Steel","K.Red"],"the imported mesh is bound in place, keeping every surface and its kit material name")
	expect(plate.mesh.shadow_mesh != null,"finished mesh keeps the imported shadow mesh")

	# First build: individual pieces until the worker merge lands, then merged.
	var groups: Dictionary = {}
	for node in thigh.values():
		var group_name := str(node.extras.merge_group)
		if not groups.has(group_name):groups[group_name] = {}
		for surface in node.mesh.get_surface_count():
			var kit: String = node.mesh.surface_get_material(surface).resource_name
			groups[group_name][kit] = int(groups[group_name].get(kit,0))+node.mesh.surface_get_arrays(surface)[Mesh.ARRAY_VERTEX].size()
	var container := Models.build_attachment(data,attached[0])
	root.add_child(container)
	var meshes := func(node: Node) -> Array:return node.get_children().filter(func(child):return child is MeshInstance3D)
	expect(container.has_meta(Models.VISUAL_ONLY_META) and meshes.call(container).size() == instances and container.has_node("MergeWait"),"first build shows every instance while its merge runs")
	expect(meshes.call(container).all(func(piece):return range(piece.get_surface_override_material_count()).all(func(i):return piece.get_surface_override_material(i) == null)),"kit materials are surface materials, not overrides")
	var deadline := Time.get_ticks_msec()+20000
	while container.has_node("MergeWait") and Time.get_ticks_msec() < deadline:await process_frame
	await process_frame
	var merged: Array = meshes.call(container)
	expect(not container.has_node("MergeWait") and merged.size() == groups.size() and groups.size() == 2,"pieces give way to one merged mesh per authored merge group")
	for piece in merged:
		var group_name: String = piece.get_meta(Models.MERGE_META,"")
		var mesh: Mesh = piece.mesh
		var counts: Dictionary = {}
		var masks := true
		for surface in mesh.get_surface_count():
			var arrays: Array = mesh.surface_get_arrays(surface)
			counts[mesh.surface_get_material(surface).resource_name] = arrays[Mesh.ARRAY_VERTEX].size()
			masks = masks and arrays[Mesh.ARRAY_COLOR].size() == arrays[Mesh.ARRAY_VERTEX].size() and arrays[Mesh.ARRAY_TEX_UV].size() == arrays[Mesh.ARRAY_VERTEX].size()
		expect(groups.has(group_name) and mesh.get_surface_count() == groups[group_name].size() and kit_bound(mesh),group_name+" keeps one kit ShaderMaterial surface per material "+str(names(mesh)))
		expect(counts == groups.get(group_name),group_name+" keeps every vertex of every member per material")
		expect(masks and mesh.shadow_mesh != null,group_name+" keeps COLOR_0 wear masks, UV0 detail projection and a shadow mesh")
	var again := Models.build_attachment(data,attached[0])
	expect(not again.has_node("MergeWait") and meshes.call(again).size() == merged.size() and meshes.call(again).all(func(piece):return merged.any(func(first):return first.mesh == piece.mesh)),"showing it again reuses the cached merged meshes, no originals or rebuild")
	again.free();container.free()

	# Part replacement and blockout fallback.
	var fixture: Dictionary = data.duplicate(true)
	fixture.parts = {
		"LG-120-L":{"source":"thigh-armour-left","node":"LG-200__001","frame":"source"},
		"LG-999":{"source":"thigh-armour-left","node":"LG-999__404"},
	}
	expect(Models.errors(fixture) == ["Missing model node for LG-999: LG-999__404"],"validation names a missing model node")
	var blockout := BoxMesh.new()
	var visual := MeshInstance3D.new();visual.mesh = blockout
	expect(not Models.apply_part(visual,"LG-140__001","LG-140",Transform3D.IDENTITY,fixture) and visual.mesh == blockout and not visual.has_meta("visual_model"),"an unregistered part keeps its blockout")
	expect(not Models.apply_part(visual,"LG-999__001","LG-999",Transform3D.IDENTITY,fixture) and visual.mesh == blockout,"a registered part whose model is missing keeps its blockout")
	expect(not Models.apply_part(visual,"LG-120__001","LG-120-L",Transform3D.IDENTITY,{}) and visual.mesh == blockout,"an absent registry keeps every blockout")
	var spar_pose := Transform3D(Basis.IDENTITY,Vector3(0,5.94,0))
	expect(Models.apply_part(visual,"LG-120__001","LG-120-L",spar_pose,fixture),"a registered part number swaps in its model")
	var moved: AABB = visual.mesh.get_aabb()
	var expected: AABB = plate.mesh.get_aabb()
	expect(moved.position.is_equal_approx(expected.position-spar_pose.origin) and moved.size.is_equal_approx(expected.size),"source frame re-bases the model onto the part's source pose")
	expect(kit_bound(visual.mesh) and visual.get_meta(Models.MERGE_META,"") == "thigh_armour_shell","replaced part is kit finished and keeps its merge group")
	var replaced: Mesh = visual.mesh
	fixture.instances = {"LG-120__001":{"source":"thigh-armour-left","node":"LG-210-L__001","frame":"local"}}
	var exact := MeshInstance3D.new();exact.mesh = blockout
	Models.apply_part(exact,"LG-120__001","LG-120-L",spar_pose,fixture)
	expect(exact.mesh == thigh["LG-210-L__001"].mesh and exact.mesh != replaced,"an instance entry wins over the part number and local frame reuses the shared mesh")
	visual.free();exact.free()

	# Native merging pairs surfaces by index; different layouts must not swap paint.
	var box: Array = BoxMesh.new().surface_get_arrays(0)
	var ball: Array = SphereMesh.new().surface_get_arrays(0)
	var painted := ImporterMesh.new()
	painted.add_surface(Mesh.PRIMITIVE_TRIANGLES,box,[],{},Finish.material("K.Ivory"))
	painted.add_surface(Mesh.PRIMITIVE_TRIANGLES,ball,[],{},Finish.material("K.Red"))
	var red := ImporterMesh.new()
	red.add_surface(Mesh.PRIMITIVE_TRIANGLES,ball,[],{},Finish.material("K.Red"))
	var mixed: Array[ImporterMesh] = [red,painted]
	var poses: Array[Transform3D] = [Transform3D.IDENTITY,Transform3D(Basis.IDENTITY,Vector3.RIGHT)]
	var combined := Groups.merge_by_material(mixed,poses)
	var layout: Dictionary = {}
	for surface in combined.get_surface_count():layout[combined.get_surface_material(surface).resource_name] = combined.get_surface_arrays(surface)[Mesh.ARRAY_VERTEX].size()
	expect(layout == {"K.Red":2*ball[Mesh.ARRAY_VERTEX].size(),"K.Ivory":box[Mesh.ARRAY_VERTEX].size()},"batches merge per material even when surface layouts differ")
	var tinted: Array = box.duplicate()
	var colours := PackedColorArray();colours.resize(box[Mesh.ARRAY_VERTEX].size())
	tinted[Mesh.ARRAY_COLOR] = colours
	var plain := ImporterMesh.new();plain.add_surface(Mesh.PRIMITIVE_TRIANGLES,box,[],{},Finish.material("K.Ivory"))
	var masked := ImporterMesh.new();masked.add_surface(Mesh.PRIMITIVE_TRIANGLES,tinted,[],{},Finish.material("K.Ivory"))
	var formats: Array[ImporterMesh] = [plain,masked]
	var split := Groups.merge_by_material(formats,poses)
	var consistent := range(split.get_surface_count()).all(func(i):
		var arrays: Array = split.get_surface_arrays(i)
		return arrays[Mesh.ARRAY_COLOR] == null or arrays[Mesh.ARRAY_COLOR].size() == arrays[Mesh.ARRAY_VERTEX].size())
	expect(split.get_surface_count() == 2 and consistent,"one material with different vertex formats stays in separate, consistent surfaces")

	# Attachment sync on a body.
	var body := Node3D.new();root.add_child(body)
	var hidden := func(_entry: Dictionary) -> bool:return false
	var shown := func(_entry: Dictionary) -> bool:return true
	var anchor := func(_entry: Dictionary) -> Transform3D:return Transform3D(Basis.IDENTITY,-spar_pose.origin)
	expect(not Models.sync_attachments(body,"left_leg",hidden,anchor,data) and body.get_child_count() == 0,"an unmet condition adds nothing")
	expect(Models.sync_attachments(body,"left_leg",shown,anchor,data) and body.get_child_count() == 1,"a met condition adds the attachment")
	expect(not Models.sync_attachments(body,"left_leg",shown,anchor,data),"a second sync keeps the existing attachment")
	var model: Node3D = body.get_child(0)
	expect(model.transform.is_equal_approx(anchor.call({})) and meshes.call(model).size() == 2,"attachment sits at its anchor as the cached merged meshes")
	expect(Models.sync_attachments(body,"left_leg",hidden,anchor,data),"an unmet condition removes the attachment")
	await process_frame
	expect(body.get_child_count() == 0,"removed attachment frees its models")
	body.free()
	print("visual models fixture ",Time.get_ticks_msec()-started," ms")
	finish()

func finish() -> void:
	print("VISUAL_MODELS ","PASS " if checks.all(func(c):return c.passed) else "FAIL ",checks.size()," checks")
	quit(0 if checks.all(func(c):return c.passed) else 1)
