extends SceneTree
## Input to author_lettering.py. Use the same composed catalogue and the same
## generated part meshes as the game, without starting a workshop or a renderer.
func _initialize() -> void:
	var loaded := preload("res://scripts/workshop_content.gd").load_workshop()
	var content: Dictionary = loaded.content
	var sources := preload("res://scripts/foot_sources.gd").load_sources(loaded.scenario.foot_glbs)
	LegSourceGeometry.add_sources(sources,content)
	var args := OS.get_cmdline_user_args()
	if "--models" in args:
		export_models(loaded, sources, args[0])
		return
	var kinds := {}
	for item in content.parts:
		# A shared fastener may also occur in a core or engine GLB. Keep a
		# loaded leg source when the later instance lives outside this atlas.
		var uid: String = item.get("source_id",item.instance_id)
		if sources.has(kinds.get(item.kind,"")) and not sources.has(uid):continue
		kinds[item.kind] = uid
	var path := OS.get_cmdline_user_args()[0]
	var geometry := FileAccess.open(path+".bin",FileAccess.WRITE)
	var catalogue := {}
	for kind in loaded.data.parts:
		var part: Dictionary = loaded.data.parts[kind]
		var entry := {"name":part.get("short_title",part.title.split(" · ")[-1])}
		var image: String = part.get("catalogue_image","res://assets/part-images/"+kind+".png")
		if image.ends_with(".png") and FileAccess.file_exists(image):
			entry.image = image.trim_prefix("res://assets/")
		elif image.ends_with(".svg") and FileAccess.get_file_as_string(image).contains("data:image/png;base64,"):
			entry.image = image.trim_prefix("res://assets/")
		elif kinds.has(kind):
			var uid: String = kinds[kind]
			if content.mirror_sources.has(uid):
				preload("res://scripts/mirrored_sources.gd").ensure(sources,uid,content.mirror_sources[uid])
			if sources.has(uid):
				var faces: PackedVector3Array = sources[uid].mesh.get_faces()
				entry.offset = geometry.get_position()
				entry.count = faces.size()/3
				geometry.store_buffer(faces.to_byte_array())
		catalogue[part.family] = entry
	FileAccess.open(path+".json",FileAccess.WRITE).store_string(JSON.stringify(catalogue))
	quit()

static func registered_pictures(loaded: Dictionary, registry: Dictionary) -> Dictionary:
	const Models = preload("res://scripts/visual_models.gd")
	var pictures := {}
	for item in loaded.content.parts:
		var part: Dictionary = loaded.data.parts[item.kind]
		var image: String = part.get("catalogue_image","res://assets/part-images/"+item.kind+".png")
		if pictures.has(image.get_file()):continue
		var uid: String = item.get("source_id",item.instance_id)
		if Models.part_entry(registry,uid,part.family).is_empty():continue
		pictures[image.get_file()] = {"kind":item.kind,"family":part.family,"source":uid}
	return pictures

## Resolve one loose model per schematic kind. Use the same source poses,
## grouped nodes, cuts and mirrors as the workshop, including PNG kinds.
func export_models(loaded: Dictionary, sources: Dictionary, path: String) -> void:
	const Models = preload("res://scripts/visual_models.gd")
	const Finish = preload("res://scripts/robot_kit_finish.gd")
	var registry := Models.registry()
	var output := FileAccess.open(path+".bin",FileAccess.WRITE)
	var pictures := registered_pictures(loaded,registry)
	var palette := {}
	for key in Finish.FINISHES:palette[key] = Finish.FINISHES[key][0]
	var visual := MeshInstance3D.new()
	for name in pictures:
		var record: Dictionary = pictures[name]
		var uid: String = record.source
		if loaded.content.mirror_sources.has(uid):
			preload("res://scripts/mirrored_sources.gd").ensure(sources,uid,loaded.content.mirror_sources[uid])
		if not Models.apply_part(visual,uid,record.family,sources[uid].transform,registry):
			push_error("Cannot draw "+uid)
			quit(1)
			return
		var surfaces := []
		var offset := output.get_position()
		for i in visual.mesh.get_surface_count():
			var arrays := visual.mesh.surface_get_arrays(i)
			var vertices: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
			var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
			var material := visual.mesh.surface_get_material(i)
			surfaces.append([material.resource_name,vertices.size(),indices.size()])
			output.store_buffer(vertices.to_byte_array())
			output.store_buffer(indices.to_byte_array())
		record.offset = offset
		record.surfaces = surfaces
	visual.free()
	FileAccess.open(path+".json",FileAccess.WRITE).store_string(JSON.stringify({"palette":palette,"pictures":pictures}))
	quit()
