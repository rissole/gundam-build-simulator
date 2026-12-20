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

func run() -> void:
	var started := Time.get_ticks_msec()
	var data := Models.registry()
	var problems := Models.errors(data)
	expect(data.get("version",0) == 1 and problems.is_empty(),"shipped registry loads and every model resolves "+str(problems))
	var thigh := Models.source_nodes(data,"thigh-armour-left")
	expect(thigh.size() == 99,"thigh GLB indexes one record per physical instance")
	expect(PLATES.all(func(part):return thigh.values().any(func(node):return node.extras.get("part_id","") == part)),"the five thigh plates are found by part number")
	expect(thigh.values().all(func(node):return not str(node.extras.get("merge_group","")).is_empty()),"every thigh instance carries its merge group")
	var attached: Array = Models.attachments(data,"left_leg")
	expect(attached.size() == 1 and attached[0].slot == "spar" and attached[0].milestone == "structural_ready","left leg carries the thigh armour on the spar once structurally ready")
	expect(Models.attachments(data,"right_leg").is_empty(),"the right leg has no attachment until its mirrored model exists")

	# Kit finish: surface materials (mergeable), shared, import left untouched.
	var container := Models.build_attachment(data,attached[0])
	var pieces: Array = container.get_children()
	expect(pieces.size() == 99 and container.has_meta(Models.VISUAL_ONLY_META),"attachment builds every instance as a visual-only group")
	expect(pieces.all(func(piece):return kit_bound(piece.mesh)),"every model surface binds the shared kit ShaderMaterial")
	expect(pieces.all(func(piece):return piece.get_surface_override_material_count() == 0 or range(piece.get_surface_override_material_count()).all(func(i):return piece.get_surface_override_material(i) == null)),"kit materials are surface materials, not overrides")
	var plate: Dictionary = thigh["LG-200__001"]
	var front: MeshInstance3D = container.get_node("LG-200__001")
	expect(front.mesh == plate.mesh and front.mesh.get_surface_count() == 5 and names(front.mesh) == ["K.Ivory","K.Gap","K.Frame","K.Steel","K.Red"],"the imported mesh is bound in place, keeping every surface and its kit material name")
	expect(front.mesh.shadow_mesh != null,"finished mesh keeps the imported shadow mesh")
	var again := Models.build_attachment(data,attached[0])
	expect((again.get_node("LG-200__001") as MeshInstance3D).mesh == front.mesh,"instances of one model share one finished mesh")
	again.free()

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
	expect(exact.mesh == (container.get_node("LG-210-L__001") as MeshInstance3D).mesh and exact.mesh != replaced,"an instance entry wins over the part number and local frame reuses the shared mesh")
	visual.free();exact.free();container.free()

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

	# Attachment sync and merge-group batching on a body.
	var body := Node3D.new();root.add_child(body)
	var hidden := func(_entry: Dictionary) -> bool:return false
	var shown := func(_entry: Dictionary) -> bool:return true
	var anchor := func(_entry: Dictionary) -> Transform3D:return Transform3D(Basis.IDENTITY,-spar_pose.origin)
	expect(not Models.sync_attachments(body,"left_leg",hidden,anchor,data) and body.get_child_count() == 0,"an unmet condition adds nothing")
	expect(Models.sync_attachments(body,"left_leg",shown,anchor,data) and body.get_child_count() == 1,"a met condition adds the attachment")
	expect(not Models.sync_attachments(body,"left_leg",shown,anchor,data),"a second sync keeps the existing attachment")
	var model: Node3D = body.get_child(0)
	expect(model.transform.is_equal_approx(anchor.call({})) and model.has_meta("assembly_render_group"),"attachment sits at its anchor with its own render group")
	var group: Node = model.get_meta("assembly_render_group")
	var deadline := Time.get_ticks_msec()+20000
	while group.busy() and Time.get_ticks_msec() < deadline:await create_timer(0.01).timeout
	expect(not group.busy(),"merge work completes")
	var wanted: Dictionary = {}
	for piece in model.get_children():
		if not piece is MeshInstance3D or piece.has_meta(Groups.PROXY_META):continue
		var group_name: String = piece.get_meta(Models.MERGE_META)
		if not wanted.has(group_name):wanted[group_name] = {}
		for surface in piece.mesh.get_surface_count():
			var kit: String = piece.mesh.surface_get_material(surface).resource_name
			wanted[group_name][kit] = int(wanted[group_name].get(kit,0))+piece.mesh.surface_get_arrays(surface)[Mesh.ARRAY_VERTEX].size()
	expect(wanted.keys().size() == 2 and group.groups.size() == wanted.size(),"one batch per authored merge group, not per spatial cell "+str(group.groups.keys()))
	for key in group.groups:
		var proxy: MeshInstance3D = group.groups[key].proxy
		var merge_name: String = String(key).trim_prefix("merge=").split(":")[0]
		expect(is_instance_valid(proxy) and wanted.has(merge_name),"batch "+merge_name+" built")
		if not is_instance_valid(proxy) or not wanted.has(merge_name):continue
		var mesh: Mesh = proxy.mesh
		var counts: Dictionary = {}
		var masks := true
		for surface in mesh.get_surface_count():
			var arrays: Array = mesh.surface_get_arrays(surface)
			counts[mesh.surface_get_material(surface).resource_name] = arrays[Mesh.ARRAY_VERTEX].size()
			masks = masks and arrays[Mesh.ARRAY_COLOR].size() == arrays[Mesh.ARRAY_VERTEX].size() and arrays[Mesh.ARRAY_TEX_UV].size() == arrays[Mesh.ARRAY_VERTEX].size()
		expect(mesh.get_surface_count() == wanted[merge_name].size() and kit_bound(mesh),merge_name+" keeps one kit ShaderMaterial surface per material "+str(names(mesh)))
		expect(counts == wanted[merge_name],merge_name+" keeps every vertex of every member per material "+str(counts)+" "+str(wanted[merge_name]))
		expect(masks,merge_name+" keeps COLOR_0 wear masks and UV0 detail projection")
	expect(model.get_children().all(func(piece):return not piece is MeshInstance3D or piece.has_meta(Groups.PROXY_META) or piece.layers == 0),"merged originals stop rendering individually")
	expect(Models.sync_attachments(body,"left_leg",hidden,anchor,data),"an unmet condition removes the attachment")
	await process_frame
	expect(body.get_child_count() == 0,"removed attachment frees its models and batches")
	body.free()
	print("visual models fixture ",Time.get_ticks_msec()-started," ms")
	finish()

func finish() -> void:
	print("VISUAL_MODELS ","PASS " if checks.all(func(c):return c.passed) else "FAIL ",checks.size()," checks")
	quit(0 if checks.all(func(c):return c.passed) else 1)
