extends RefCounted
## Content materialization. Patches replace explicitly named fields, never save data.
const ORIENTATION = "res://assets/orientation-content.json"
## The frame-up left foot (author_foot_build.py): definitions and its stock, builds and rig data.
const FOOT_DEFINITIONS = "res://assets/foot-build-definitions.json"
const FOOT_CONTENT = "res://assets/foot-build-content.json"

static func scenario() -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string("res://assets/heel-pads.json"))

static func definition_data() -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string("res://assets/assembly-definitions.json"))

static func apply_definitions(data: Dictionary, overlay: Dictionary) -> void:
	for section in ["parts","assemblies"]:
		data[section].merge(overlay.get(section,{}),true)
	for id in overlay.get("assembly_patches",{}):
		var patch: Dictionary = overlay.assembly_patches[id]
		var definition: Dictionary = data.assemblies[id]
		_apply_fields(definition,patch)
		for sid in patch.get("slots",{}):
			assert(definition.slots.has(sid),"Patch names unknown slot: "+id+"/"+sid)
			_apply_fields(definition.slots[sid],patch.slots[sid])
	# Pages a later overlay retires, by title (the left leg's foot delivery).
	for id in overlay.get("manual_removals",{}):
		var titles: Array = overlay.manual_removals[id]
		data.assemblies[id].manual = data.assemblies[id].manual.filter(func(page):return not titles.has(page.get("title","")))

static func _apply_fields(destination: Dictionary, patch: Dictionary) -> void:
	for field in patch.get("remove",[]):destination.erase(field)
	for field in patch.get("set",{}):destination[field] = patch.set[field].duplicate(true) if patch.set[field] is Array or patch.set[field] is Dictionary else patch.set[field]

## Presentation adapters for the original recipe format. Kept outside the model
## so the accepted foot content and its save fingerprint remain byte-identical.
static func presentation(data: Dictionary) -> Dictionary:
	var result: Dictionary = {}
	var pad: Dictionary = data.assemblies.get("heel_pad",{})
	if pad.is_empty():return result
	var pad_slots: Dictionary = {}
	var markers: Array = []
	for sid in pad.slots:
		if sid == pad.root_slot:continue
		pad_slots[sid] = {"target_radius":0.15,"ghost_no_depth_test":false,"selected_caption":true,"milestone_feedback":true}
		markers.append({"slot":sid,"parent_completion":"bolt_"+sid.get_slice("_",1)})
	result.heel_pad = {"slots":pad_slots,"markers":markers,"mount_target_offset":[0,-0.085,0]}
	var parent_slots: Dictionary = {}
	var parent_hardware: Array = []
	for sid in data.assemblies.foot.slots:
		if not sid.contains("/"):continue
		var connection: String = sid.get_slice("/",1)
		if not connection.begins_with("washer_") and not connection.begins_with("bolt_"):continue
		var kind: String = data.assemblies.foot.slots[sid].accepts
		if not kind in parent_hardware:parent_hardware.append(kind)
		parent_slots[sid] = {"target_child":sid.get_slice("/",0),"target_slot":"sleeve_"+connection.get_slice("_",1),"target_radius":0.15,"ghost_no_depth_test":false,"selected_caption":true,"milestone_feedback":true}
	result.heel_pad["parent_hardware"] = parent_hardware
	result.foot = {"slots":parent_slots}
	return result

## Compose fresh workshop data without creating nodes, equipment or source meshes.
static func load_workshop() -> Dictionary:
	var config: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/pitch-workshop.json"))
	var data = definition_data()
	apply_definitions(data,JSON.parse_string(FileAccess.get_file_as_string(config.definitions)))
	var leg_content = JSON.parse_string(FileAccess.get_file_as_string("res://assets/leg-prototype-content.json"))
	apply_definitions(data,JSON.parse_string(FileAccess.get_file_as_string("res://assets/leg-prototype-definitions.json")))
	apply_definitions(data,JSON.parse_string(FileAccess.get_file_as_string("res://assets/robot-definitions.json")))
	apply_definitions(data,JSON.parse_string(FileAccess.get_file_as_string(FOOT_DEFINITIONS)))
	var extension: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/robot-content.json"))
	leg_content.sources.merge(extension.get("sources",{}),true)
	if extension.has("context_sources"):leg_content.context_sources = extension.context_sources
	leg_content.supports.merge(extension.supports,true)
	for field in ["parts","parents","equipment","robot"]:leg_content[field] = extension[field]
	for field in ["builds","mirror_sources","prepared_branches"]:
		if extension.has(field):leg_content[field] = extension[field]
	# The orientation room: the drive cog build and the door lock it fits.
	var room: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(ORIENTATION))
	apply_definitions(data,room)
	leg_content.sources.merge(JSON.parse_string(FileAccess.get_file_as_string(room.sources)),true)
	leg_content.sources.merge(room.frames,true)
	leg_content.parts.append_array(room.items)
	leg_content.parents.append_array(room.parents)
	config.parts.append_array(leg_content.parts)
	config.builds.append_array(leg_content.get("builds",[]))
	config.builds.append_array(room.builds)
	config.parents = leg_content.parents.duplicate(true)
	config.supports = leg_content.supports.duplicate(true)
	# The left foot is built from bare rails on the foot rig's jig. Its heel pads
	# are sleeved in place, so the old bench pad builds are gone.
	var foot: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(FOOT_CONTENT))
	config.builds = config.builds.filter(func(build):return not foot.remove_builds.has(build.id))
	config.builds.append_array(foot.builds)
	config.parts.append_array(foot.parts)
	config.supports.merge(foot.supports,true)
	config.supports.erase("foot_store")
	config.supports.crane_rigging.parts.append_array(foot.rigging_parts)
	config.supports.crane_rigging.item_ids.append_array(foot.rigging_items)
	config.foot_placement = foot.placement
	config.right_foot_context = foot.right_foot_context
	leg_content.left_only_families = foot.left_only_families
	config.parent.location = foot.foot_location
	for parent in config.parents:
		if parent.id == "foot":parent.location = foot.foot_location
	var homes: Dictionary = preload("res://scripts/hangar_layout.gd").layout().parent_homes
	for parent in config.parents:
		if homes.has(parent.id):parent.home = homes[parent.id]

	return {"data":data,"scenario":config,"content":leg_content}
