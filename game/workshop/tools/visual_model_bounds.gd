extends SceneTree
## Bounds dump for tools/author_visual_models.py (headless; no workshop boot).
## ./play.command --headless --script tools/visual_model_bounds.gd -- --in=SPEC.json --out=OUT.json
## SPEC: {"sources": {id: {"path": res://..., "offset": [x, y, z]}}}.
## OUT: every stock item (source uid, part number), the blockout bounds of every
## source in its assembly's source space (mirrored R- sources made as the
## workshop makes them, listed in `mirrors` alias → original), the assembly
## definitions whose slots pose each source (`frames`), the definitions'
## context sources (`context`; workshop_world.make_leg_context draws them, steel,
## unless the prepared right foot's mirrored context, `foot_context`, already
## holds them), and every model record's
## bounds in the same space (visual_models.gd indexing, split pieces included).
const Models = preload("res://scripts/visual_models.gd")

func _box(pose: Transform3D, local: AABB) -> Dictionary:
	var box: AABB = pose*local
	var centre := box.get_center()
	return {"c":[centre.x,centre.y,centre.z],"s":[box.size.x,box.size.y,box.size.z]}

func _initialize() -> void:
	var args := {}
	for arg in OS.get_cmdline_user_args():
		var parts := arg.trim_prefix("--").split("=",true,1)
		if parts.size() == 2:args[parts[0]] = parts[1]
	var spec: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(args.get("in","")))
	var loaded: Dictionary = preload("res://scripts/workshop_content.gd").load_workshop()
	var model := AssemblyModel.new()
	var errors := model.configure(loaded.data,loaded.scenario)
	var out := {"errors":errors,"items":{},"game":{},"models":{},"mirrors":{},"frames":{},"context":[],"foot_context":[]}
	for uid in model.items:
		var item = model.items[uid]
		out.items[uid] = {"source_id":item.source_id,"family":model.definitions.parts[item.kind].get("family","")}
	var source := {}
	var foot: Node = load("res://assets/foot-fa01.glb").instantiate()
	for node in foot.get_children():
		if not node is MeshInstance3D:continue
		var sections := String(node.name).split("__")
		if sections.size() < 2:continue
		source[sections[0]+"__"+sections[1]] = {"mesh":node.mesh,"transform":node.transform,"family":sections[0],"space":"foot"}
	foot.free()
	preload("res://scripts/workshop_content.gd").apply_source_poses(source,loaded.scenario.get("source_poses",{}))
	var leg := {}
	preload("res://scripts/leg_source_geometry.gd").add_sources(leg,loaded.content)
	for uid in leg:source[uid] = leg[uid]
	# The workshop's R- sources: authored aliases and the prepared right foot's context.
	var mirrors: Dictionary = loaded.content.get("mirror_sources",{}).duplicate()
	for uid in loaded.scenario.get("right_foot_context",[]):
		mirrors["R-"+uid] = uid
		out.foot_context.append("R-"+uid)
	preload("res://scripts/mirrored_sources.gd").add(source,mirrors)
	out.mirrors = mirrors
	for definition in loaded.data.assemblies:
		for uid in loaded.data.assemblies[definition].get("context_sources",[]):
			if not out.context.has(uid):out.context.append(uid)
		var slots: Dictionary = loaded.data.assemblies[definition].get("slots",{})
		for sid in slots:
			var uid := str(slots[sid].get("pose_source",""))
			if uid.is_empty():continue
			if not out.frames.has(uid):out.frames[uid] = []
			if not out.frames[uid].has(definition):out.frames[uid].append(definition)
	for uid in source:out.game[uid] = _box(source[uid].transform,source[uid].mesh.get_aabb())
	var data := {"version":1,"sources":spec.sources}
	for id in spec.sources:
		out.models[id] = {}
		var nodes := Models.source_nodes(data,id)
		for key in nodes:
			var record: Dictionary = nodes[key]
			var info: Dictionary = record.extras
			out.models[id][key] = _box(record.transform,record.mesh.get_aabb()).merged({"part_id":str(info.get("part_id","")),
				"owner":str(info.get("owner","")),"merge_group":str(info.get(Models.MERGE_META,"")),
				"motion_group":str(info.get("motion_group","")),"render_frame":str(info.get("render_frame","")),
				"instance_id":str(info.get("instance_id",key)),"assembly":str(info.get("assembly","")),
				"seat":info.get("seat",[]),"axis":info.get("axis",[])})
	var file := FileAccess.open(args.get("out",""),FileAccess.WRITE)
	file.store_string(JSON.stringify(out))
	file.close()
	quit()
