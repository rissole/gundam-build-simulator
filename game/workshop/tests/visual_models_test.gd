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
		if not material is ShaderMaterial or not material.shader in [Finish.SHADER,Finish.GLASS_SHADER]:return false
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

## The assembled definitions the workshop runs (overlays such as the hip's applied).
func definitions() -> Dictionary:
	return preload("res://scripts/workshop_content.gd").load_workshop().data.assemblies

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
	expect(Models.attachments(data,"left_leg").all(func(entry):return entry.source != "thigh-armour-left") and data.instances["LG-200__001"].source == "thigh-armour-left","the left leg's thigh armour is all fitted parts, none of it drawn at docking")
	# A drawn attachment to build, merge and sync below: pieces of both merge groups.
	var attached: Array = [{"id":"thigh-sample","source":"thigh-armour-left","assembly":"left_leg","milestone":"structural_ready","parent_assembly":"pelvis","frame":"source","slot":"spar",
		"nodes":["LG-200__001","S-24090__001","S-36140__001","W-36__001","H-24090__001","H-24090__002"]}]
	var right: Array = Models.attachments(data,"right_leg")
	var lefts: Array = Models.attachments(data,"left_leg")
	# Left armour fitted as real parts has left the left attachment only.
	var built: Dictionary = {}
	# With them go the parts already bolted to one (the engine cradle's heat shield).
	for overlay in ["leg-armour","knee-cylinders","leg-engine/engine-fit"]:
		for uid in JSON.parse_string(FileAccess.get_file_as_string("res://assets/%s.json"%overlay)).sources:
			if not data.instances.has(uid):continue  # the knee cylinder's works, until their models arrive
			for node in [data.instances[uid].node]+data.instances[uid].get("with",[]):built[node] = data.instances[uid].source
	# The second knee cylinder shows the first one's models.
	for model in ["knee-cylinder","calf-engine"]:
		for node in Models.source_nodes(data,model):built[node] = model
	var shown_nodes := func(entry: Dictionary) -> Array:
		# The whole channel is now mirrored. Match each split hose and
		# harness to the single item that owns its pieces on the left.
		if entry.has("nodes"):return entry.nodes.duplicate()
		var names := {}
		var records := Models.source_nodes(data,entry.source)
		for node in records:
			var id: String=node.get_basename() if records[node].extras.has("piece") and entry.source=="thigh-channel" else node
			names[id]=true
		return names.keys()
	# By model: the right leg shows all that the left shows or has as built parts.
	var by_source := func(entries: Array) -> Dictionary:
		var out: Dictionary = {}
		for entry in entries:out[entry.source] = out.get(entry.source,[])+shown_nodes.call(entry)
		return out
	var left_nodes: Dictionary = by_source.call(lefts)
	for node in built:
		# A set built whole on the left is attached on the right alone.
		if right.any(func(entry):return entry.source == built[node]):left_nodes[built[node]] = left_nodes.get(built[node],[])+[node]
	var right_nodes: Dictionary = by_source.call(right)
	for nodes in left_nodes.values()+right_nodes.values():nodes.sort()
	expect(right_nodes == left_nodes and lefts.all(func(left):return right.any(func(entry):return entry.id == left.id.replace("-left","-right") and entry.slot == left.slot)) and right.all(func(entry):return entry.get("mirror",false) and entry.milestone == lefts[0].milestone and entry.parent_assembly == lefts[0].parent_assembly),
		"the right leg shows each left-leg attachment mirrored on the same slot "+str(right.map(func(entry):return entry.id)))
	var bad: Dictionary = data.duplicate(true)
	bad.attachments = [bad.attachments[0]]
	bad.attachments[0].merge({"slot":"nope","milestone":"never","parent_assembly":"nobody","frame":"sideways"},true)
	expect(Models.errors(bad).has("Unknown attachment frame: "+str(data.attachments[0].id)) and Models.definition_errors(bad,definitions()).size() == 3,"validation names a bad attachment frame, slot, milestone and parent")

	# Kit finish: surface materials (mergeable), bound in place and shared.
	var plate: Dictionary = thigh["LG-200__001"]
	var finished: Array = thigh.values().map(func(node):return Models.finished_mesh(node.mesh))
	expect(finished.all(func(mesh):return kit_bound(mesh)),"every model surface binds the shared kit ShaderMaterial")
	expect(Models.finished_mesh(plate.mesh) == plate.mesh and plate.mesh.get_surface_count() > 1 and names(plate.mesh).all(func(kit):return Finish.FINISHES.has(kit)),"the imported mesh is bound in place, keeping every surface and its kit material name "+str(names(plate.mesh)))
	expect(plate.mesh.shadow_mesh != null,"finished mesh keeps the imported shadow mesh")

	# First build: individual pieces until the worker merge lands, then merged.
	var groups: Dictionary = {}
	var drawn: Array = attached[0].nodes.map(func(name):return thigh[name])
	for node in drawn:
		var group_name := str(node.extras.merge_group)
		if not groups.has(group_name):groups[group_name] = {}
		for surface in node.mesh.get_surface_count():
			var kit: String = node.mesh.surface_get_material(surface).resource_name
			groups[group_name][kit] = int(groups[group_name].get(kit,0))+node.mesh.surface_get_arrays(surface)[Mesh.ARRAY_VERTEX].size()
	var container := Models.build_attachment(data,attached[0])
	root.add_child(container)
	var meshes := func(node: Node) -> Array:return node.get_children().filter(func(child):return child is MeshInstance3D)
	expect(container.has_meta(Models.VISUAL_ONLY_META) and meshes.call(container).size() == drawn.size() and container.has_node("MergeWait"),"first build shows every instance while its merge runs")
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
	fixture.instances = {}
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
	data = data.duplicate();data.attachments = attached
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
	await look_demo_sources(Models.registry())
	foot_outside_registry(Models.registry())
	print("visual models fixture ",Time.get_ticks_msec()-started," ms")
	finish()

## The foot is not in the registry: its FA-02 GLBs are its sources, read through
## assets/foot-fa02/sources.json (scripts/foot_sources.gd), so no registry
## instance names a foot source and no registry source reads a foot GLB.
func foot_outside_registry(data: Dictionary) -> void:
	var foot: Dictionary = preload("res://scripts/foot_sources.gd").data()
	var named: Array = data.instances.keys().filter(func(uid):return foot.sources.has(uid) or foot.sources.has(uid.trim_prefix("R-")))
	var glbs: Array = []
	for name in foot.glbs:glbs.append(String(name).get_file())
	var reading: Array = data.sources.keys().filter(func(id):return str(data.sources[id].get("path","")).get_file() in glbs or str(data.sources[id].get("path","")).contains("foot-"))
	expect(named.is_empty() and reading.is_empty(),"the foot's sources stay out of the visual model registry "+str(named.slice(0,4))+str(reading))

func vertices(mesh: Mesh) -> int:
	var total := 0
	for surface in mesh.get_surface_count():total += mesh.surface_get_arrays(surface)[Mesh.ARRAY_VERTEX].size()
	return total

## The look-demo models: every instance accounted for, split pieces, source
## offsets, the installed LOD and local-frame pins (author_visual_models.py).
func look_demo_sources(data: Dictionary) -> void:
	var mapped: Dictionary = {}
	for uid in data.instances:
		for node in [data.instances[uid].node]+data.instances[uid].get("with",[]):mapped[data.instances[uid].source+":"+node] = true
	var attached: Dictionary = {}
	for entry in data.attachments:
		for node in Models._selected(data,entry):attached[entry.source+":"+node.name.replace("_","")] = true
	var unaccounted: Array = []
	for id in data.sources:
		if not Models.installed_source(data,id).is_empty() or data.sources.values().any(func(source):return source.get("installed",{}).get("source","") == id):
			if id.ends_with("lod1"):continue
		var nodes := Models.source_nodes(data,id)
		var whole: Dictionary = {}
		for key in nodes:whole[key.get_slice(".",0)] = nodes[key]
		for key in whole:
			var listed: bool = data.get("unmapped",{}).get(id,{}).has(key) and not str(data.unmapped[id][key]).is_empty()
			var shown: bool = mapped.has(id+":"+key) or attached.has(id+":"+str(whole[key].name).replace("_",""))
			if listed == shown:unaccounted.append(id+":"+key)
	expect(unaccounted.is_empty(),"every model instance is mapped, attached or listed unmapped with a reason, exactly once "+str(unaccounted.slice(0,6)))
	var odd: Array = data.instances.keys().filter(func(uid):
		var entry: Dictionary = data.instances[uid]
		if not entry.get("mirror",false):return uid.begins_with("R-") and not entry.source.begins_with("hip-")
		var original: Dictionary = data.instances.get(uid.trim_prefix("R-"),{})
		return not uid.begins_with("R-") or original.is_empty() or original.get("mirror",false) or original.source != entry.source or original.node != entry.node or original.get("frame","source") != entry.get("frame","source"))
	expect(odd.is_empty() and data.parts.is_empty(),"model mapping is per source instance; an R- source mirrors its original's model, or maps directly in the hip "+str(odd.slice(0,6)))

	# Split parts: pieces inherit the instance's extras and are keyed <id>.<piece>.
	var cylinder := Models.source_nodes(data,"hip-cylinder")
	var rod: Dictionary = cylinder.get("PV-207__001.rod",{})
	var collar: Dictionary = cylinder.get("PV-207__001.collar",{})
	expect(not rod.is_empty() and not collar.is_empty() and not cylinder.has("PV-207__001_rod"),"split pieces are keyed <instance_id>.<piece>")
	expect(rod.get("extras",{}).get("instance_id","") == "PV-207__001" and rod.extras.get("part_id","") == "PV-207" and rod.extras.get("motion_group","") == "pv200_rod" and collar.extras.get("motion_group","") == "pv200_body","pieces inherit the instance's extras; their own keys win")
	var rail := Models.model_node(data,"hip-cylinder","PV-207__001")
	expect(not rail.is_empty() and vertices(rail.mesh) == vertices(rod.mesh)+vertices(collar.mesh) and rail.mesh.shadow_mesh != null,"the instance id resolves to all its pieces merged into one mesh")
	var blockout := BoxMesh.new()
	var visual := MeshInstance3D.new();visual.mesh = blockout
	expect(Models.apply_part(visual,"PV-207__001","PV-207",Transform3D(Basis.IDENTITY,Vector3(0.095,-0.6613,0)),data) and visual.mesh != blockout and visual.get_meta("visual_model","") == "hip-cylinder:PV-207__001","a split part maps onto its game item as one mesh")

	# Installed variant: the cartridge in the pelvis shows the authored LOD1.
	var barrel := MeshInstance3D.new();barrel.mesh = blockout
	Models.apply_part(barrel,"PV-201__001","PV-201",Transform3D.IDENTITY,data,false)
	var full: Mesh = barrel.mesh
	Models.apply_part(barrel,"PV-201__001","PV-201",Transform3D.IDENTITY,data,true)
	expect(barrel.get_meta(Models.INSTALLED_META,false) and barrel.get_meta("visual_model","").begins_with("hip-cylinder-lod1:") and vertices(barrel.mesh) < vertices(full),"an installed cartridge part shows the lighter LOD1 model")
	expect(Models.variant_assembly(data,"PV-201__001","PV-201") == "pelvis" and Models.variant_assembly(data,"LG-130__001","LG-130").is_empty(),"the variant applies inside the pelvis only, and only to cartridge parts")

	# Local-frame pins: the pelvis pins share the cartridge's pin model.
	var pin := MeshInstance3D.new();pin.mesh = blockout
	expect(Models.apply_part(pin,"PV-P60220__005","PV-P60220",Transform3D(Basis.IDENTITY,Vector3(5,5,5)),data) and pin.mesh.get_aabb().get_center().length() < 0.02 and pin.mesh.get_aabb().size.z > 0.2,"pelvis pins use the pin model about their own origin")

	# Source offset: robot-metre hip armour lands in pelvis-local space.
	var rear := Models.source_nodes(data,"hip-armour-rear")
	var cover: Dictionary = rear.get("PV-520__001",{})
	expect(not cover.is_empty() and absf((cover.transform*cover.mesh.get_aabb()).get_center().y-0.5) < 0.1,"hip armour is offset from robot metres into the pelvis source space")
	var band: Dictionary = rear.get("PV-550__001",{})
	expect(not band.is_empty() and absf((band.transform*band.mesh.get_aabb()).get_center().y-0.155) < 0.02,"the moving band is offset into the lean cradle's frame (frame_offsets)")
	expect(data.instances.values().filter(func(entry):return entry.source == "hip-armour-rear").size() == Models.source_nodes(data,"hip-armour-rear").size(),"every rear hip armour instance maps onto a hip build part")
	var knee := MeshInstance3D.new();knee.mesh = blockout
	expect(Models.apply_part(knee,"LG-130__001","LG-130",Transform3D(Basis.IDENTITY,Vector3(-0.21,5.1,0)),data) and absf(knee.mesh.get_aabb().get_center().length()) < 0.01,"a mapped knee bearing lands on its blockout's pose")
	for node in [visual,barrel,pin,knee]:node.free()
	hip_frame(data)
	var catalogue := {"data":{"parts":{}},"content":{"parts":[]}}
	for kind in ["default","explicit","vector"]:
		var part := {"family":"PV-310"}
		if kind != "default":part["catalogue_image"] = "res://assets/part-images/"+kind+(".svg" if kind=="vector" else ".png")
		catalogue.data.parts[kind] = part
		for uid in ["unregistered","PV-310__001"]:
			catalogue.content.parts.append({"kind":kind,"instance_id":uid})
	var pictures := preload("res://tools/card_sources.gd").registered_pictures(catalogue,data)
	for image in ["default.png","explicit.png","vector.svg"]:
		expect(pictures.get(image,{}).get("source","")=="PV-310__001","Registered yoke supplies "+image)
	await mirrored_models(data)

## The hip frame: socket and keel nodes land in their assembly frames, and the
## right socket maps onto its own authored right-hand node.
func hip_frame(data: Dictionary) -> void:
	var frame := Models.source_nodes(data,"hip-frame")
	var centre := func(id: String) -> Vector3:return (frame[id].transform*frame[id].mesh.get_aabb()).get_center()
	expect(absf(centre.call("PV-110-L__001").x+0.104) < 0.02 and absf(centre.call("PV-110-R__001").x-0.104) < 0.02 and centre.call("PV-111__002").length() < 0.1,"socket nodes are offset into each socket's frame (frame_offsets)")
	expect(centre.call("PV-105__001").length() < 0.15 and absf(centre.call("PV-100__001").y-0.5) < 0.05,"the keel lands in the keel frame and the crossbeam in the pelvis")
	var socket: Dictionary = data.instances.get("R-PV-110-L__001",{})
	expect(socket.get("node","") == "PV-110-R__001" and not socket.get("mirror",false),"the right socket shows the authored PV-110-R, not a mirrored left")

## Where the right leg's attachments land (component_interaction
## _attachment_anchor: slot pose × pose source⁻¹, inside the leg mounted on the
## pelvis): every slot pose and the pelvis mount use the R- mirror of the left
## leg's pose source, which the workshop builds as its reflection, so a mirrored
## attachment lands at the left one's mirror. Data only: a booted docked right
## leg needs a staged fixture no routine case has.
func right_leg_placement(data: Dictionary) -> void:
	var loaded: Dictionary = preload("res://scripts/workshop_content.gd").load_workshop()
	var assemblies: Dictionary = loaded.data.assemblies
	var mirrors: Dictionary = loaded.content.get("mirror_sources",{})
	var mirrored := func(left: String, right: String) -> bool:return not left.is_empty() and right == "R-"+left and mirrors.get(right,"") == left
	var slots: Array = Models.attachments(data,"right_leg").map(func(entry):return entry.slot)
	var odd: Array = slots.filter(func(slot):return not mirrored.call(str(assemblies.left_leg.slots[slot].get("pose_source","")),str(assemblies.right_leg.slots[slot].get("pose_source",""))))
	var mount: bool = mirrored.call(str(assemblies.pelvis.slots.left_leg.get("pose_source","")),str(assemblies.pelvis.slots.right_leg.get("pose_source","")))
	expect(not slots.is_empty() and odd.is_empty() and mount,"the right leg's attachment slots and its pelvis mount pose from the left's mirrored sources "+str(odd))

func faces_agree(mesh: Mesh) -> float:
	var agree := 0
	var total := 0
	for surface in mesh.get_surface_count():
		var arrays: Array = mesh.surface_get_arrays(surface)
		var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var normals: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
		var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
		for i in range(0,indices.size(),3):
			# Godot's front faces wind clockwise.
			var face := (points[indices[i+2]]-points[indices[i]]).cross(points[indices[i+1]]-points[indices[i]])
			if face.length_squared() < 1e-14:continue
			total += 1
			if face.dot(normals[indices[i]]+normals[indices[i+1]]+normals[indices[i+2]]) > 0:agree += 1
	return float(agree)/maxf(1,total)

## Each LOD's indices reversed in the reflection, and its faces still agree
## with the normals as often as the original's do.
func lod_winding(original: Mesh, reflected: Mesh) -> bool:
	var a := ImporterMesh.from_mesh(original)
	var b := ImporterMesh.from_mesh(reflected)
	var checked := 0
	for surface in a.get_surface_count():
		if a.get_surface_lod_count(surface) != b.get_surface_lod_count(surface):return false
		var points: PackedVector3Array = a.get_surface_arrays(surface)[Mesh.ARRAY_VERTEX]
		var normals: PackedVector3Array = a.get_surface_arrays(surface)[Mesh.ARRAY_NORMAL]
		var flipped: PackedVector3Array = b.get_surface_arrays(surface)[Mesh.ARRAY_VERTEX]
		var flipped_normals: PackedVector3Array = b.get_surface_arrays(surface)[Mesh.ARRAY_NORMAL]
		for level in a.get_surface_lod_count(surface):
			var forward: PackedInt32Array = a.get_surface_lod_indices(surface,level)
			var backward: PackedInt32Array = b.get_surface_lod_indices(surface,level).duplicate()
			backward.reverse()
			if forward != backward:return false
			if absf(_agree(points,normals,forward)-_agree(flipped,flipped_normals,b.get_surface_lod_indices(surface,level))) > 0.001:return false
			checked += 1
	return checked > 0

func _agree(points: PackedVector3Array, normals: PackedVector3Array, indices: PackedInt32Array) -> float:
	var agree := 0
	var total := 0
	for i in range(0,indices.size(),3):
		var face := (points[indices[i+2]]-points[indices[i]]).cross(points[indices[i+1]]-points[indices[i]])
		if face.length_squared() < 1e-14:continue
		total += 1
		if face.dot(normals[indices[i]]+normals[indices[i+1]]+normals[indices[i+2]]) > 0:agree += 1
	return float(agree)/maxf(1,total)

func lod_counts(mesh: Mesh) -> Array:
	var imported := ImporterMesh.from_mesh(mesh)
	return range(imported.get_surface_count()).map(func(i):return imported.get_surface_lod_count(i))

## R- sources and right-leg attachments show the left-hand model reflected.
func mirrored_models(data: Dictionary) -> void:
	var flip := Transform3D(Basis.FLIP_X,Vector3.ZERO)
	var blockout := BoxMesh.new()
	# A knee bearing on each leg: the right one's source pose is the left's conjugated.
	var pose := Transform3D(Basis.from_euler(Vector3(0.2,0.4,0.1)),Vector3(-0.21,5.1,0.03))
	var left := MeshInstance3D.new();left.mesh = blockout
	var right := MeshInstance3D.new();right.mesh = blockout
	expect(Models.apply_part(left,"LG-130__001","LG-130",pose,data) and Models.apply_part(right,"R-LG-130__001","LG-130",flip*pose*flip,data),"an R- knee bearing swaps in a model")
	expect(right.get_meta(Models.MIRROR_META,false) and not left.get_meta(Models.MIRROR_META,true) and right.get_meta("visual_model","") == left.get_meta("visual_model",""),"the R- part shows its original's model node, mirrored")
	var expected: AABB = flip*left.mesh.get_aabb()
	expect(right.mesh.get_aabb().position.is_equal_approx(expected.position) and right.mesh.get_aabb().size.is_equal_approx(expected.size),"the mirrored mesh is the left mesh reflected in the part's own frame")
	var node: Dictionary = Models.model_node(data,"knee-left","LG-130__001")
	var record: Dictionary = Models.mirrored(node)
	expect(record.transform.basis.determinant() > 0.999 and record.transform.is_equal_approx(flip*node.transform*flip) and record.mesh == node.mesh and record.get("mirror",false),"the mirrored record keeps a rotation (conjugated pose) and leaves the reflection to finished_mesh")
	var reflected: Mesh = Models.finished_mesh(node.mesh,Transform3D.IDENTITY,true)
	expect(Models.finished_mesh(node.mesh,Transform3D.IDENTITY,true) == reflected and reflected != node.mesh,"one reflected mesh per model mesh at the identity offset")
	var before := faces_agree(node.mesh)
	expect(before > 0.9 and absf(faces_agree(reflected)-before) < 0.001 and absf(faces_agree(right.mesh)-faces_agree(left.mesh)) < 0.001,"winding is reversed with the reflection, so faces still point along their normals (back-face culling unchanged) %.3f" % before)
	var arrays: Array = node.mesh.surface_get_arrays(0)
	var mirrored_arrays: Array = reflected.surface_get_arrays(0)
	var normal: Vector3 = arrays[Mesh.ARRAY_NORMAL][0]
	# Normals are stored octahedral-encoded, so they read back to about 1e-3.
	expect((mirrored_arrays[Mesh.ARRAY_NORMAL][0] as Vector3).distance_to(Vector3(-normal.x,normal.y,normal.z)) < 0.01 and (mirrored_arrays[Mesh.ARRAY_VERTEX][0] as Vector3).distance_to(flip*(arrays[Mesh.ARRAY_VERTEX][0] as Vector3)) < 1e-5,"vertices and normals are reflected in X")
	expect(lod_counts(reflected) == lod_counts(node.mesh) and lod_counts(node.mesh).any(func(count):return count > 0) and lod_counts(right.mesh).all(func(count):return count > 0),"imported LODs survive the reflection and the re-based copy builds its own "+str(lod_counts(node.mesh)))
	expect(lod_winding(node.mesh,reflected),"every LOD level's triangles are reversed too, so distant LODs cull like LOD0")
	expect(kit_bound(right.mesh),"the mirrored part is kit finished")

	# Installed variant: an R- pelvis pin shows the cartridge LOD1, mirrored.
	var pin := MeshInstance3D.new();pin.mesh = blockout
	Models.apply_part(pin,"R-PV-P60220__001","PV-P60220",Transform3D.IDENTITY,data,false)
	var full: Mesh = pin.mesh
	Models.apply_part(pin,"R-PV-P60220__001","PV-P60220",Transform3D.IDENTITY,data,true)
	var lod_node := Models.model_node(data,"hip-cylinder-lod1","PV-P60220__001")
	expect(Models.variant_assembly(data,"R-PV-P60220__001","PV-P60220") == "pelvis" and pin.get_meta(Models.MIRROR_META,false) and pin.get_meta(Models.INSTALLED_META,false) == not lod_node.is_empty(),"an R- pin in the pelvis takes the installed variant, mirrored")
	if not lod_node.is_empty():
		expect(pin.get_meta("visual_model","").begins_with("hip-cylinder-lod1:") and vertices(pin.mesh) <= vertices(full) and pin.mesh.get_aabb().is_equal_approx(flip*lod_node.mesh.get_aabb()),"the mirrored installed pin is the LOD1 pin reflected")

	# A mirrored attachment: reflected pieces, then its own merged meshes.
	# The left one whole: its parts fitted by hand have left it, the right leg's haven't.
	var shin_l: Dictionary = Models.attachments(data,"left_leg").filter(func(entry):return entry.id == "calf-armour-left")[0].duplicate()
	shin_l.erase("nodes")
	var shin_r: Dictionary = Models.attachments(data,"right_leg").filter(func(entry):return entry.id == "calf-armour-right")[0]
	var built := [Models.build_attachment(data,shin_l),Models.build_attachment(data,shin_r)]
	for container in built:root.add_child(container)
	var pieces: Array = built[1].get_children().filter(func(child):return child is MeshInstance3D)
	expect(not pieces.is_empty() and pieces.all(func(piece):return piece.get_meta(Models.MIRROR_META,false) and piece.transform.basis.determinant() > 0.999),"mirrored attachment pieces are reflected meshes on rotation-only transforms")
	var deadline := Time.get_ticks_msec()+20000
	while built.any(func(container):return container.has_node("MergeWait")) and Time.get_ticks_msec() < deadline:await process_frame
	await process_frame
	var merged := built.map(func(container):return container.get_children().filter(func(child):return child is MeshInstance3D))
	var bounds := func(meshes: Array) -> AABB:
		var box: AABB = meshes[0].mesh.get_aabb()
		for piece in meshes:box = box.merge(piece.mesh.get_aabb())
		return box
	var mirrored_box: AABB = flip*bounds.call(merged[0])
	expect(merged[1].size() == merged[0].size() and merged[1].all(func(piece):return not merged[0].any(func(other):return other.mesh == piece.mesh)),"the right leg's merged meshes are its own, not the left's cached merge")
	expect(bounds.call(merged[1]).position.is_equal_approx(mirrored_box.position) and bounds.call(merged[1]).size.is_equal_approx(mirrored_box.size),"the right leg's merged attachment is the left's reflected")
	expect(shin_r.get("nodes",[]).all(func(id):return not Models._meshes.has(Models._mesh_key(Models.source_nodes(data,"knee-left")[id].mesh,Transform3D.IDENTITY,true))),"the reflected stand-in pieces leave the mesh cache once the merge lands")
	for container in built:container.free()
	right_leg_placement(data)
	var bad: Dictionary = data.duplicate(true)
	bad.instances = {"LG-130__001":{"source":"knee-left","node":"LG-130__001","frame":"source","mirror":true}}
	expect(Models.errors(bad).has("Mirrored model needs an R- source: LG-130__001"),"validation refuses a mirrored entry on a left-hand source")
	for item in [left,right,pin]:item.free()
	loose_ends(data)

## The ends the player joins by hand (line_couplings.gd): each comes out of its model as whole closed
## shells, every triangle drawn once, and pulled back it is still round its own pipe, hose or cable.
func loose_ends(data: Dictionary) -> void:
	var ends: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/leg-armour.json")).couplings
	var left_over := {};var started := Time.get_ticks_usec()
	for id in ends:
		var spec: Dictionary = ends[id];var end: Dictionary = Models.model_node(data,spec.model,spec.node);var body: Dictionary = Models.model_node(data,spec.model,spec.part+".body")
		if not left_over.has(spec.part):left_over[spec.part] = Models.model_node(data,spec.model,spec.part).mesh.get_faces().size()-body.mesh.get_faces().size()
		var faces: PackedVector3Array = end.mesh.get_faces();left_over[spec.part] -= faces.size()
		var edges := {}
		for n in range(0,faces.size(),3):
			for k in 3:
				var a := faces[n+k].snapped(Vector3.ONE*.00005);var b := faces[n+(k+1)%3].snapped(Vector3.ONE*.00005)
				if a!=b:edges[[minf(a.x,b.x),maxf(a.x,b.x),a+b]] = int(edges.get([minf(a.x,b.x),maxf(a.x,b.x),a+b],0))+1
		expect(faces.size()>=90 and edges.values().all(func(n):return n%2==0),"%s comes out whole and closed: %d triangles, %d open edges"%[id,faces.size()/3,edges.values().filter(func(n):return n%2==1).size()])
		var axis := Vector3(spec.axis[0],spec.axis[1],spec.axis[2]);var box: AABB = end.transform*end.mesh.get_aabb()
		# In centimetres: rounding loses short lines against triangles this small.
		var tree := TriangleMesh.new();tree.create_from_faces(Transform3D(Basis.from_scale(Vector3.ONE*100),Vector3.ZERO)*body.transform*body.mesh.get_faces())
		var across := axis.cross(Vector3.UP if absf(axis.y)<.5 else Vector3.RIGHT)
		var back := Vector3(spec.back[0],spec.back[1],spec.back[2])
		var round := func(share: float, n: int) -> bool:
			var at: Vector3 = (box.get_center()+back*share+axis*box.size.dot(axis.abs())*n/9.0)*100
			return [across,axis.cross(across)].any(func(way):return not tree.intersect_segment(at+way*1.3,at-way*1.3).is_empty() or not tree.intersect_segment(at-way*1.3,at+way*1.3).is_empty())
		expect(range(-4,5).any(func(n):return round.call(0.0,n)) and range(-4,1).all(func(n):return round.call(1.0,n)),"%s has its own pipe, hose or cable through it, home and pulled back"%id)
	expect(left_over.values().all(func(n):return n==0),"every triangle of a run is in its body or one of its ends: "+str(left_over))
	loose_ends_clear(data,ends)
	print("LOOSE_ENDS %d ends in %.0f ms"%[ends.size(),(Time.get_ticks_usec()-started)/1000.0])

## Undone, and half way back, no end stands in a part, hose or cable it doesn't touch when home; and a
## nut or collar has its own hose no further out through its side than when home, to half a millimetre.
func loose_ends_clear(data: Dictionary, ends: Dictionary) -> void:
	var others := {}
	for source in ["thigh-channel","service-block","knee-cylinder","knee-crossover"]:
		var bodies: Dictionary = data.sources[source].get("cuts",{});var parts := {}
		# A part may be there only as its pieces.
		for id in Models.source_nodes(data,source):parts[id.get_basename()] = true
		for id in parts:
			var record: Dictionary = Models.model_node(data,source,id+".body" if bodies.has(id) else id)
			var shells := closed_shells(record.transform*record.mesh.get_faces())
			for n in shells.size():others["%s %s shell %d"%[source,id,n]] = shells[n]
	var count := others.size()
	for id in ends:
		var record: Dictionary = Models.model_node(data,ends[id].model,ends[id].node);others[id] = record.transform*record.mesh.get_faces()
	expect(count>40,"%d closed shells to keep clear of"%count)
	var boxes := {}
	for name in others:boxes[name] = box_round(others[name])
	for id in ends:
		var spec: Dictionary = ends[id];var back := Vector3(spec.back[0],spec.back[1],spec.back[2]);var home: PackedVector3Array = others[id]
		var swept: AABB = boxes[id].merge(AABB(boxes[id].position+back,boxes[id].size));var hit: Array = [];var own: Array = []
		for name in others:
			if name==id or not swept.intersects(boxes[name]):continue
			if crossed(home,Vector3.ZERO,others[name]):own.append(name)
			elif crossed(home,back,others[name]) or crossed(home,back/2,others[name]):hit.append(name)
		expect(hit.is_empty(),"%s undone is clear of its neighbours: %s"%[id,str(hit)])
		if not spec.kind in ["nut","ring"]:continue
		expect(own.size()==1,"%s has one hose or cable of its own: %s"%[id,str(own)])
		if own.is_empty():continue
		var axis := Vector3(spec.axis[0],spec.axis[1],spec.axis[2])
		var hose: PackedVector3Array = others[own[0]]
		if spec.group in ["feed_nuts","crossover_collars"]:hose = through_bore(home,axis,hose)
		var out := [beyond(home,Vector3.ZERO,axis,hose),beyond(home,back,axis,hose)]
		expect(out[1]<=maxf(out[0],0.0)+.0005,"%s undone is still round its own hose: %.1f mm out through its side, %.1f mm when home"%[id,out[1]*1000,out[0]*1000])

func box_round(points: PackedVector3Array) -> AABB:
	var box := AABB(points[0],Vector3.ZERO)
	for point in points:box = box.expand(point)
	return box

func closed_shells(faces: PackedVector3Array) -> Array:
	var places := {};var parent := PackedInt32Array();var corner := PackedInt32Array()
	for point in faces:
		var at := point.snapped(Vector3.ONE*.00005)
		if not places.has(at):places[at] = parent.size();parent.append(parent.size())
		corner.append(places[at])
	for n in range(0,corner.size(),3):
		for k in 2:
			var a := Models._root(parent,corner[n]);var b := Models._root(parent,corner[n+k+1])
			if a!=b:parent[a] = b
	var shells := {}
	for n in range(0,corner.size(),3):
		var root := Models._root(parent,corner[n])
		if not shells.has(root):shells[root] = []
		shells[root].append_array([faces[n],faces[n+1],faces[n+2]])
	return shells.values().map(func(points):return PackedVector3Array(points))

## Whether any triangle of `end`, moved `by`, crosses one of `other`: an edge of either through the other.
## In centimetres about the end, as rounding loses edges this short.
func crossed(end: PackedVector3Array, by: Vector3, other: PackedVector3Array) -> bool:
	var at := Transform3D(Basis.from_scale(Vector3.ONE*100),-end[0]*100);var mine: PackedVector3Array = at*(Transform3D(Basis.IDENTITY,by)*end);var box := box_round(mine);var near: Array = []
	var theirs: PackedVector3Array = at*other
	for n in range(0,theirs.size(),3):
		var tri := AABB(theirs[n],Vector3.ZERO).expand(theirs[n+1]).expand(theirs[n+2])
		if tri.intersects(box):near.append([n,tri])
	for m in range(0,mine.size(),3):
		var tri := AABB(mine[m],Vector3.ZERO).expand(mine[m+1]).expand(mine[m+2])
		for entry in near:
			if not tri.grow(.0001).intersects(entry[1].grow(.0001)):continue
			var n: int = entry[0]
			for k in 3:
				if Geometry3D.segment_intersects_triangle(mine[m+k],mine[m+(k+1)%3],theirs[n],theirs[n+1],theirs[n+2])!=null or Geometry3D.segment_intersects_triangle(theirs[n+k],theirs[n+(k+1)%3],mine[m],mine[m+1],mine[m+2])!=null:return true
	return false

## A crossover doubles back through the nut's axial planes over a metre
## away. Measure the connected run through this bore, excluding the return.
func through_bore(end: PackedVector3Array, axis: Vector3, hose: PackedVector3Array) -> PackedVector3Array:
	var box := box_round(end)
	var middle := box.get_center()
	var reach := box.size.dot(axis.abs())/2+.01
	var slab := PackedVector3Array()
	for n in range(0,hose.size(),3):
		var a := (hose[n]-middle).dot(axis)
		var b := (hose[n+1]-middle).dot(axis)
		var c := (hose[n+2]-middle).dot(axis)
		if maxf(a,maxf(b,c))>=-reach and minf(a,minf(b,c))<=reach:
			slab.append_array(hose.slice(n,n+3))
	var runs := closed_shells(slab).filter(func(shell):return crossed(end,Vector3.ZERO,shell))
	expect(runs.size()==1,"one hose run crosses this bore")
	return runs[0] if runs.size()==1 else hose

## How far `hose` stands out of a round `end` moved `by`, past its rim, between its two faces.
func beyond(end: PackedVector3Array, by: Vector3, axis: Vector3, hose: PackedVector3Array) -> float:
	var box := box_round(end);var middle := box.get_center()+by;var half := box.size.dot(axis.abs())/2
	var rim := 0.0;var out := 0.0
	for point in end:rim = maxf(rim,(point-box.get_center()).slide(axis).length())
	for n in range(0,hose.size(),3):
		for k in 3:
			var a := hose[n+k]-middle;var b := hose[n+(k+1)%3]-middle;var u := a.dot(axis);var v := b.dot(axis)
			if maxf(u,v)<-half or minf(u,v)>half:continue
			for s in ([0.0,1.0] if is_equal_approx(u,v) else [clampf((-half-u)/(v-u),0,1),clampf((half-u)/(v-u),0,1)]):out = maxf(out,a.lerp(b,s).slide(axis).length())
	return out-rim

func finish() -> void:
	print("VISUAL_MODELS ","PASS " if checks.all(func(c):return c.passed) else "FAIL ",checks.size()," checks")
	quit(0 if checks.all(func(c):return c.passed) else 1)
