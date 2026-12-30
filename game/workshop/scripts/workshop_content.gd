extends RefCounted
## Content materialization. Patches replace explicitly named fields, never save data.
const ORIENTATION = "res://assets/orientation-content.json"
const CoreParts = preload("res://scripts/core_parts.gd")
## The frame-up left foot (author_foot_build.py): definitions and its stock, builds and rig data.
const FOOT_DEFINITIONS = "res://assets/foot-build-definitions.json"
const FOOT_CONTENT = "res://assets/foot-build-content.json"
## The frame-up hip build (rig side): an overlay on the robot content, generated
## by tools/author_hip_build.py from design/torso/hip-build-steps.csv.
const HIP = "res://assets/hip-workshop.json"
## The left shin's wiring, then the leg's armour, as real parts
## (tools/author_leg_wiring.py, tools/author_leg_armour.py).
const LEG_WIRING = "res://assets/leg-wiring.json"
const LEG_ARMOUR = "res://assets/leg-armour.json"
const KNEE_CYLINDERS = "res://assets/knee-cylinders.json"
const CORE_BUILD = "res://assets/power-core/core-build.json"
const ENGINE_BUILD = "res://assets/leg-engine/engine-build.json"
const ENGINE_FIT = "res://assets/leg-engine/engine-fit.json"
const CHEST_BUILD = "res://assets/chest/chest-build.json"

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
		# Overlays that build a prepared module from parts add slots and pages.
		for sid in patch.get("add_slots",{}):
			assert(not definition.slots.has(sid),"Patch adds an existing slot: "+id+"/"+sid)
			definition.slots[sid] = patch.add_slots[sid].duplicate(true)
		for index in patch.get("manual_replace",{}):
			definition.manual[int(index)] = patch.manual_replace[index].duplicate(true)
		definition.manual.append_array(patch.get("manual_append",[]).duplicate(true))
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
	_apply_hip(data,leg_content)
	_apply_leg_wiring(data,leg_content)
	_apply_leg_armour(data,leg_content)
	_apply_knee_cylinders(data,leg_content)
	_apply_core(data,leg_content)
	_apply_core(data,leg_content,ENGINE_BUILD)
	_apply_engine_fit(data,leg_content)
	_apply_chest(data,leg_content)
	_apply_core(data,leg_content,"res://assets/head/eye-build.json")
	_apply_core(data,leg_content,"res://assets/arms/finger-build.json")
	_apply_core(data,leg_content,CoreParts.BAND)
	_apply_core(data,leg_content,CoreParts.PUMP)
	_apply_core(data,leg_content,CoreParts.CHAMBER)
	_apply_core(data,leg_content,CoreParts.THRUST)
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
	config.foot_glbs = foot.foot_glbs
	_apply_core_stock(data,config)
	config.right_foot_context = foot.right_foot_context
	leg_content.left_only_families = foot.left_only_families
	config.parent.location = foot.foot_location
	for parent in config.parents:
		if parent.id == "foot":parent.location = foot.foot_location
	var homes: Dictionary = preload("res://scripts/hangar_layout.gd").layout().parent_homes
	for parent in config.parents:
		if homes.has(parent.id):parent.home = homes[parent.id]

	return {"data":data,"scenario":config,"content":leg_content}

## Keep the live frame through the keepers. Remove only the parked copies
## of shared fasteners, leaving the other chapters' drawers intact.
static func withhold_head_arms(loaded: Dictionary) -> Dictionary:
	var head: Dictionary = loaded.data.assemblies.head_frame
	var parked := {}
	for page in head.manual.slice(22):
		for sid in page.slots:
			parked[sid] = true
			head.slots.erase(sid)
		for row in page.objectives:
			if row.op=="operate":head.strokes.erase(row.command)
	head.manual = head.manual.slice(0,22)
	head.milestones.ready = head.milestones.signals
	var families := {}
	var live := {}
	for item in loaded.scenario.parts:
		var family: String = loaded.data.parts[item.kind].family
		if parked.has(item.instance_id):families[family] = true
		else:live[family] = true
	for family in live:families.erase(family)
	loaded.scenario.parts = loaded.scenario.parts.filter(func(item):return not parked.has(item.instance_id))
	return families

## The power core's and the chest's loose parts, on their shelves (tools/core_storage.py,
## chest_storage.py). Last, so a kind or piece a build overlay already brought keeps that
## overlay's record. The chest's largest stand on the open floor (chest_racks.gd).
static func _apply_core_stock(data: Dictionary, config: Dictionary) -> void:
	var brought := {}
	for part in config.parts:brought[part.instance_id] = true
	for path in CoreParts.FILES:
		var stock: Dictionary = CoreParts.data(path)
		data.parts.merge(stock.parts.duplicate(true))
		config.parts.append_array(stock.items.filter(func(item):return not brought.has(item.instance_id)).duplicate(true))

## The hip is built from parts on the heavy module rig (hip-build-design.md):
## its child assemblies are parents on rig supports, the cartridges are builds.
static func _apply_hip(data: Dictionary, content: Dictionary) -> void:
	var hip: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(HIP))
	for kind in hip.retire_kinds:data.parts.erase(kind)
	apply_definitions(data,hip)
	content.sources.merge(hip.sources,true)
	content.mirror_sources.merge(hip.mirror_sources,true)
	content.parts = content.parts.filter(func(part):return part.instance_id not in hip.retire_items)
	content.parts.append_array(hip.items)
	for parent in content.parents:
		if parent.id == "pelvis":parent.merge(hip.pelvis_parent,true)
	content.parents.append_array(hip.parents)
	for support in content.supports.values():
		if support.has("parts"):support.parts = support.parts.filter(func(kind):return kind not in hip.retire_kinds)
	content.supports.merge(hip.supports,true)
	for field in ["assemblies","assembly_ids","parts","item_ids"]:
		var rigging: Dictionary = content.supports.crane_rigging
		rigging[field] = rigging.get(field,[])+hip.crane_rigging[field]
	content.builds = content.get("builds",[])+hip.builds
	content.equipment.hip_rig = hip.equipment
	content.equipment.parts.merge(hip.crane_parts,true)

## The left shin's socket, harness and clamps (tools/author_leg_wiring.py).
static func _apply_leg_wiring(data: Dictionary, content: Dictionary) -> void:
	var wiring: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(LEG_WIRING))
	apply_definitions(data,wiring)
	content.sources.merge(wiring.sources,true)
	content.parts.append_array(wiring.items)
	content.equipment["shin_latches"] = wiring.latches

## Both calf engines into the left leg, the second one finished (tools/author_engine_fit.py).
static func _apply_engine_fit(data: Dictionary, content: Dictionary) -> void:
	var fit: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(ENGINE_FIT))
	apply_definitions(data,fit)
	content.sources.merge(fit.sources,true)
	content.equipment.line_couplings.merge(fit.connections)
	content.parts.append_array(fit.items)
	for field in fit.crane_rigging:content.supports.crane_rigging[field].append_array(fit.crane_rigging[field])
	for build in content.builds:
		if build.id in fit.homes:build.merge(fit.homes[build.id],true)

## The power core's buildable coils, leads and earth cap, with their homes on
## the waiting rack (tools/author_core_build.py). Their models are CoreParts' own, so they
## are kept apart from the leg's generated sources.
static func _apply_core(data: Dictionary, content: Dictionary, file := CORE_BUILD) -> void:
	var core: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(file))
	apply_definitions(data,core)
	content.core_sources = content.get("core_sources",{}).merged(core.sources)
	content.supports.merge(core.supports)
	for field in core.get("crane_rigging",{}):
		content.supports.crane_rigging[field].append_array(core.crane_rigging[field])
	content.equipment.parts.merge(core.get("crane_parts",{}))
	content.parts.append_array(core.items)
	content.builds = content.get("builds",[])+core.builds
	# What is built where it stands from the start (the booster chambers on the low bed).
	content.parents.append_array(core.get("parents",[]))

## The chest's base, as far as it can be built on the chest lift
## (tools/author_chest_build.py). Drawn from CoreParts' models, as the core is.
static func _apply_chest(data: Dictionary, content: Dictionary) -> void:
	var chest: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(CHEST_BUILD))
	apply_definitions(data,chest)
	content.core_sources.merge(chest.sources)
	content.supports.merge(chest.supports)
	for field in chest.crane_rigging:
		content.supports.crane_rigging[field] = content.supports.crane_rigging.get(field,[])+chest.crane_rigging[field]
	content.equipment.parts.merge(chest.crane_parts,true)
	content.parts.append_array(chest.items)
	content.parents.append_array(chest.parents)
	content.builds = content.get("builds",[])+chest.builds

## Leg armour fitted by hand and by crane: its plates, their bolts, the crane
## plate's stand and the left leg's added slots and pages.
static func _apply_leg_armour(data: Dictionary, content: Dictionary) -> void:
	var armour: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(LEG_ARMOUR))
	apply_definitions(data,armour)
	content.sources.merge(armour.sources,true)
	content.equipment["line_couplings"] = armour.couplings
	content.parts.append_array(armour.items)
	content.supports.merge(armour.supports,true)
	for field in armour.crane_rigging:content.supports.crane_rigging[field].append_array(armour.crane_rigging[field])
	content.equipment.parts.merge(armour.crane_parts,true)

## The left knee's two cylinders, built from parts on the workbench
## (tools/author_knee_cylinders.py).
static func _apply_knee_cylinders(data: Dictionary, content: Dictionary) -> void:
	var knee: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(KNEE_CYLINDERS))
	apply_definitions(data,knee)
	content.sources.merge(knee.sources,true)
	content.parts.append_array(knee.items)
	content.builds = content.get("builds",[])+knee.builds
