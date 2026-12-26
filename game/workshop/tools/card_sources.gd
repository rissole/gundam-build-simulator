extends SceneTree
## Input to author_lettering.py. Use the same composed catalogue and the same
## generated part meshes as the game, without starting a workshop or a renderer.
func _initialize() -> void:
	var loaded := preload("res://scripts/workshop_content.gd").load_workshop()
	var content: Dictionary = loaded.content
	var sources := preload("res://scripts/foot_sources.gd").load_sources(loaded.scenario.foot_glbs)
	LegSourceGeometry.add_sources(sources,content)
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
