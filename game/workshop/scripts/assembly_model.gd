class_name AssemblyModel
extends RefCounted
## Input-independent ownership, compatibility, prerequisites and build history.
signal changed
const Names = preload("res://scripts/player_names.gd")
var definitions: Dictionary = {}
var items: Dictionary = {}
var assemblies: Dictionary = {}
const POCKET_SLOTS = 10
const STACK_LIMIT = 20
const FINISH_ENGINE = "Finish the calf engine on Workbench 2."
const LAND_ENGINE = "Land the calf engine with the crane."
var pockets: Array[String] = []
var selected_pocket: int = 0
var expected_ids: Array = []
# Scenario-authorized equipment; deliberately excluded from mutable save state.
var support_definitions: Dictionary = {}

func configure(data: Dictionary, scenario: Dictionary) -> Array[String]:
	var errors = validate_definitions(data)
	if not errors.is_empty(): return errors
	if scenario.get("version",0) != 1 or not scenario.has("builds") or not scenario.has("parts") or (not scenario.has("parent") and not scenario.has("parents")):
		return ["Unsupported or incomplete scenario."]
	var ids: Array = []
	var roots: Array = []
	var physical: Dictionary = {}
	for part in scenario.parts:
		if physical.has(part.instance_id):errors.append("Duplicate source identity: "+part.instance_id)
		physical[part.instance_id] = part
		if String(part.get("source_id",part.instance_id)).is_empty():errors.append("Missing mesh source: "+part.instance_id)
		if not data.parts.has(part.kind):errors.append("Unknown part type: "+part.kind)
		elif part.get("part_id",data.parts[part.kind].family) != data.parts[part.kind].family:errors.append("Part family mismatch: "+part.instance_id)
	var records: Array = scenario.builds.duplicate()
	for parent in scenario_parents(scenario):records.append(parent)
	for build in records:
		if ids.has(build.id):errors.append("Duplicate assembly identity: "+build.id)
		if physical.has(build.id):errors.append("Assembly and physical item identities overlap: "+build.id)
		ids.append(build.id)
		if not data.assemblies.has(build.definition):errors.append("Unknown build definition: "+build.definition);continue
		var definition: Dictionary = data.assemblies[build.definition]
		var root: String = definition.get("root_slot","")
		if root.is_empty():
			if scenario.builds.has(build):errors.append("Movable builds need a physical root: "+build.id)
			continue
		if not definition.slots.has(root):errors.append("Missing root slot: "+build.definition);continue
		var base: String = build.get("base","")
		if not physical.has(base):errors.append("Missing root part: "+base);continue
		if roots.has(base):errors.append("Duplicate root ownership: "+base)
		roots.append(base)
		if physical[base].kind != definition.slots[root].get("accepts",""):errors.append("Wrong root part: "+base)
	var supports: Variant = scenario.get("supports",{})
	if not supports is Dictionary:return ["Equipment supports must be a dictionary."]
	for support_id in supports:
		if not support_id is String or support_id.is_empty() or not supports[support_id] is Dictionary:
			errors.append("Invalid equipment support definition.");continue
		var support: Dictionary = supports[support_id]
		for category in ["assemblies","parts","assembly_ids","item_ids"]:
			if not support.get(category,[]) is Array:
				errors.append("Support compatibility must be an array: "+support_id);continue
			for value in support.get(category,[]):
				if not value is String or not (data.assemblies if category == "assemblies" else data.parts if category == "parts" else ids if category == "assembly_ids" else physical).has(value):errors.append("Unknown support compatibility: "+support_id)
	if not errors.is_empty():return errors
	# Check initial locations before touching an existing live model.
	var occupied: Array = []
	for build in records:
		var location: String = build.get("location","fixture" if scenario_parents(scenario).has(build) else "loose")
		if location.begins_with("support:"):
			var support_id = location.trim_prefix("support:")
			if not supports.has(support_id) or not supports[support_id].get("assemblies",[]).has(build.definition) or (supports[support_id].has("assembly_ids") and not supports[support_id].assembly_ids.has(build.id)):errors.append("Incompatible initial build support: "+build.id)
			if occupied.has(location):errors.append("Equipment support is occupied: "+location)
			occupied.append(location)
		elif data.assemblies.has(build.definition) and data.assemblies[build.definition].get("carry_class","") == "equipment" and location != "fixture":errors.append("Equipment build requires a support: "+build.id)
	for part in scenario.parts:
		if roots.has(part.instance_id):continue
		var location: String = part.get("location","bin")
		if location.begins_with("support:"):
			var support_id = location.trim_prefix("support:")
			if not supports.has(support_id) or not supports[support_id].get("parts",[]).has(part.kind) or (supports[support_id].has("item_ids") and not supports[support_id].item_ids.has(part.instance_id)):errors.append("Incompatible initial part support: "+part.instance_id)
			if occupied.has(location):errors.append("Equipment support is occupied: "+location)
			occupied.append(location)
		# A kind that names its machine (`carry`) may wait on a shelf for it.
		elif data.parts.has(part.kind) and data.parts[part.kind].get("carry_class","") == "equipment" and not data.parts[part.kind].has("carry"):errors.append("Equipment part requires a support: "+part.instance_id)
	for definition in data.assemblies.values():
		for slot in definition.slots.values():
			for support_id in slot.get("source_supports",[]):
				if not supports.has(support_id):errors.append("Slot refers to an unknown support: "+str(support_id));continue
				var category = "assemblies" if slot.has("assembly") else "parts"
				var accepted: String = slot.get("assembly",slot.get("accepts",""))
				if not supports[support_id].get(category,[]).has(accepted):errors.append("Slot source support is incompatible: "+str(support_id))
	if not errors.is_empty():return errors
	definitions = data.duplicate(true)
	support_definitions = supports.duplicate(true)
	pockets.assign(["","","","","","","","","",""])
	selected_pocket = 0
	items.clear()
	assemblies.clear()
	expected_ids.clear()
	for part in scenario.parts:
		items[part.instance_id] = {"source_id":part.get("source_id",part.instance_id),"kind":part.kind,"location":part.get("location","bin"),"owner":"","slot":"","pocket":-1}
	reindex()
	for build in records:
		_add_assembly(build.id,build.definition)
		var root: String = definitions.assemblies[build.definition].get("root_slot","")
		if not root.is_empty():_set_part(build.base,build.id,root)
		assemblies[build.id].location = build.get("location","fixture" if scenario_parents(scenario).has(build) else "loose")
	# Factory assemblies occupy their real slots before any stock is offered.
	# Like the root piece these are initial contents, never player actions.
	for build in records:
		for sid in build.get("prepared",{}):
			var uid: String = build.prepared[sid]
			if not assemblies[build.id].slots.has(sid) or not assemblies[build.id].slots[sid].is_empty():
				return ["Invalid prepared slot: "+sid]
			if slot_definition(build.id,sid).has("assembly"):
				if not assemblies.has(uid) or not assemblies[uid].parent.is_empty() or top_level(build.id)==uid:
					return ["Invalid prepared child: "+uid]
				assemblies[build.id].slots[sid] = uid
				assemblies[uid].parent = build.id
				assemblies[uid].parent_slot = sid
				assemblies[uid].location = "parent"
			else:
				if not items.has(uid) or not items[uid].owner.is_empty():return ["Invalid prepared part: "+uid]
				_set_part(uid,build.id,sid)
	expected_ids = items.keys()
	errors.append_array(integrity_errors())
	return errors

static func scenario_parents(scenario: Dictionary) -> Array:
	var result: Array = scenario.get("parents",[]).duplicate()
	if scenario.has("parent"):result.push_front(scenario.parent)
	return result

func source_uid(uid: String) -> String:
	return items[uid].source_id if items.has(uid) else uid

func top_level(assembly: String) -> String:
	var visited: Array = []
	while assemblies.has(assembly) and not assemblies[assembly].parent.is_empty():
		if visited.has(assembly):return ""
		visited.append(assembly)
		assembly = assemblies[assembly].parent
	return assembly

func assembly_access_error(assembly: String, slot: String = "") -> String:
	if not assemblies.has(assembly):return "Unknown build."
	var a: Dictionary = assemblies[assembly]
	var d: Dictionary = definitions.assemblies[a.definition]
	var policy: String = slot_definition(assembly,slot).get("access_policy",d.get("access_policy","independent"))
	if not a.parent.is_empty() and policy != "mounted":return "Take the %s off before changing its parts." % Names.inline(Names.assembly(self,assembly))
	var root: String = top_level(assembly)
	if root.is_empty():return "Invalid assembly ownership."
	var root_location: String = assemblies[root].location
	if root_location in ["held","loose","parent"]:return "Put the %s on the %s first." % [Names.inline(Names.assembly(self,root)),Names.inline(Names.work_place(self,root))]
	var locations: Array = d.get("work_locations",[])
	var location: String = "station" if root_location.begins_with("station:") else "support" if root_location.begins_with("support:") else root_location
	if not locations.is_empty() and not locations.has(location) and not locations.has(root_location):return "Put the %s on the %s first." % [Names.inline(Names.assembly(self,root)),Names.inline(Names.work_place(self,root))]
	return ""

func _add_assembly(id: String, definition: String) -> void:
	var slots: Dictionary = {}
	for slot in definitions.assemblies[definition].slots: slots[slot] = ""
	assemblies[id] = {"definition":definition,"slots":slots,"location":"loose","parent":"","parent_slot":"","history":[]}

static func validate_definitions(data: Dictionary) -> Array[String]:
	var errors: Array[String] = []
	if data.get("version",0) != 1 or not data.has("parts") or not data.has("assemblies"):
		return ["Unsupported or incomplete assembly definition document."]
	for id in data.assemblies:
		var definition: Dictionary = data.assemblies[id]
		var slots: Dictionary = definition.get("slots",{})
		if slots.is_empty() and definition.get("context_sources",[]).is_empty():errors.append("Assembly has no slots or prepared context: "+id)
		if definition.has("root_slot"):
			var root: String = definition.root_slot
			if not slots.has(root) or slots[root].has("assembly") or not slots[root].get("requires",[]).is_empty():errors.append("Root must be an independent physical part: "+id)
		for sid in slots:
			var s: Dictionary = slots[sid]
			var equipment = data.assemblies.get(s.get("assembly",""),{}).get("carry_class","") == "equipment" if s.has("assembly") else data.parts.get(s.get("accepts",""),{}).get("carry_class","") == "equipment"
			if equipment and sid != definition.get("root_slot","") and not s.get("support_required",false):errors.append("Equipment connection requires a support: "+sid)
			if s.get("support_required",false) or s.has("source_supports"):
				if s.get("support_required",false) != true or not s.get("source_supports") is Array or s.get("source_supports",[]).is_empty():errors.append("Supported slots require named source supports: "+sid)
			if s.has("assembly"):
				if not data.assemblies.has(s.assembly): errors.append("Unknown child definition: "+sid)
				elif not data.assemblies[s.assembly].get("milestones",{}).has(s.get("milestone","")): errors.append("Unknown child milestone: "+sid)
				elif s.has("child_anchor_slot") and not data.assemblies[s.assembly].slots.has(s.child_anchor_slot):errors.append("Unknown child anchor: "+sid)
			elif not data.parts.has(s.get("accepts","")): errors.append("Unknown accepted part: "+sid)
			for required in s.get("requires",[]):
				if not slots.has(required): errors.append("Unknown prerequisite: "+required)
			# Render and state-gate data; ManualObjectives.errors checks gate conditions.
			if s.has("render") and s.render != "separate":errors.append("Unknown render mode: "+sid)
			if s.has("merge_group") and (not s.merge_group is String or s.merge_group.is_empty() or s.has("assembly")):errors.append("Merge groups name part slots: "+sid)
			if s.has("requires_state") and (not s.requires_state is Dictionary or s.requires_state.is_empty()):errors.append("Invalid state gate: "+sid)
			if s.has("fitting_only") and not (s.fitting_only is bool and s.has("requires_state")):errors.append("Fitting-only slots need a state gate: "+sid)
		for group in definition.get("milestones",{}).values():
			for sid in group:
				if not slots.has(sid): errors.append("Unknown milestone slot: "+sid)
		for supplied in definition.get("supplied_milestones",[]):
			if definition.get("context_sources",[]).is_empty() or not definition.get("milestones",{}).has(supplied) or not definition.milestones[supplied].is_empty():errors.append("Supplied milestone requires prepared context and no playable slots: "+id)
		for step in definition.get("manual",[]):
			for sid in step.get("slots",[]):
				if not slots.has(sid): errors.append("Unknown manual slot: "+sid)
		# Resolve prerequisites pass by pass until a pass adds nothing.
		var resolved: Dictionary = {}
		var progress := true
		while progress and resolved.size() < slots.size():
			progress = false
			for sid in slots:
				if resolved.has(sid):continue
				var ready := true
				for required in slots[sid].get("requires",[]):
					if not resolved.has(required):ready = false;break
				if ready:resolved[sid] = true;progress = true
		if resolved.size() != slots.size(): errors.append("Cyclic or unreachable prerequisites: "+id)
	# Child definitions must also form an acyclic ownership hierarchy.
	var resolved_defs: Dictionary = {}
	var growing := true
	while growing and resolved_defs.size() < data.assemblies.size():
		growing = false
		for id in data.assemblies:
			if resolved_defs.has(id): continue
			var ready = true
			for slot in data.assemblies[id].get("slots",{}).values():
				if slot.has("assembly") and not resolved_defs.has(slot.assembly): ready = false;break
			if ready: resolved_defs[id] = true;growing = true
	if resolved_defs.size() != data.assemblies.size(): errors.append("Cyclic assembly definitions.")
	return errors

func slot_definition(assembly: String, slot: String) -> Dictionary:
	if not assemblies.has(assembly): return {}
	return definitions.assemblies[assemblies[assembly].definition].slots.get(slot,{})

func milestone(assembly: String, name: String) -> bool:
	if not assemblies.has(assembly): return false
	var a: Dictionary = assemblies[assembly]
	var required: Array = definitions.assemblies[a.definition].get("milestones",{}).get(name,[])
	if required.is_empty():return definitions.assemblies[a.definition].get("supplied_milestones",[]).has(name)
	return required.all(func(s):return not a.slots[s].is_empty())

func count_at(kind: String, location: String) -> int:return uids_of(kind,location).size()

func pocket_count() -> int:
	return uids_at("pocket").size()

func find_item(kind: String, location: String) -> String:
	# Authored order, as the full scan gave: the index keeps insertion order per location.
	var found := ""
	var first := INF
	for uid in uids_of(kind,location):
		if _order.get(uid,0) < first:found = uid;first = _order.get(uid,0)
	return found

# ---------------------------------------------------------------- location index
## location → {uid: true} for items. Per-frame lookups (held item, shelf and
## support occupants, pockets) read it instead of scanning ~1,100 identities.
## Every model write goes through _set_location; restore and configure rebuild
## it. A stale entry (a caller wrote item.location directly) is detected on
## read and rebuilds the index; added identities are detected by count.
var _where: Dictionary = {}
## The same by kind, location → kind → {uid: true}: a look along the shelves asks for one
## kind after another, never for the thousands beside it.
var _kinds: Dictionary = {}
var _where_count := -1
var _order: Dictionary = {}

func _set_location(uid: String, to: String) -> void:
	var item: Dictionary = items[uid]
	if _where_count == items.size():
		var from: String = item.location
		if _where.has(from):
			_where[from].erase(uid)
			_kinds[from].get(item.kind,{}).erase(uid)
		_index(uid,item.kind,to)
	item.location = to

func _index(uid: String, kind: String, location: String) -> void:
	if not _where.has(location):_where[location] = {};_kinds[location] = {}
	_where[location][uid] = true
	_kinds[location].get_or_add(kind,{})[uid] = true

## Test and fixture staging: moves an item without the model's rules, keeping
## the location index current. Gameplay goes through the rule-checked methods.
func set_item_location(uid: String, to: String) -> void:
	if _where_count != items.size():reindex()
	_set_location(uid,to)

## Rebuilds the index; callers that edit item locations directly call this.
func reindex() -> void:
	_where.clear();_kinds.clear();_order.clear()
	var n := 0
	for uid in items:
		_index(uid,str(items[uid].get("kind","")),str(items[uid].get("location","")))
		_order[uid] = n;n += 1
	_where_count = items.size()

## Item identities at `location`.
func uids_at(location: String) -> Array:
	if _where_count != items.size():reindex()
	var found: Dictionary = _where.get(location,{})
	for uid in found:
		if not items.has(uid) or items[uid].get("location","") != location:
			reindex();found = _where.get(location,{});break
	return found.keys()

## The items of one kind at `location`, with uids_at's index check for them alone.
func uids_of(kind: String, location: String) -> Array:
	if _where_count != items.size():reindex()
	var found: Dictionary = _kinds.get(location,{}).get(kind,{})
	for uid in found:
		if not items.has(uid) or items[uid].get("location","") != location:
			reindex();found = _kinds.get(location,{}).get(kind,{});break
	return found.keys()

func selected_kind() -> String:
	return pockets[selected_pocket]

func select_pocket(index: int) -> void:
	if index < 0 or index >= POCKET_SLOTS:return
	selected_pocket = index
	changed.emit()

func pocket_size(index: int) -> int:
	var count = 0
	for uid in uids_at("pocket"):
		if items[uid].pocket == index:count += 1
	return count

func pocket_for(kind: String) -> int:
	return pockets.find(kind) if not kind.is_empty() else -1

func _available_pocket(kind: String) -> int:
	var existing = pocket_for(kind)
	if existing >= 0:return existing if pocket_size(existing) < STACK_LIMIT else -1
	return pockets.find("")

func _return_pocket(index: int) -> int:
	var returned = 0
	for uid in uids_at("pocket"):
		var item: Dictionary = items[uid]
		if item.pocket == index:
			_set_location(uid,"bin")
			item.pocket = -1
			returned += 1
	pockets[index] = ""
	return returned

func clear_pocket(index: int = -1) -> int:
	if index == -1:index = selected_pocket
	if index < 0 or index >= POCKET_SLOTS:return 0
	var returned = _return_pocket(index)
	changed.emit()
	return returned

func stock_pocket(kind: String) -> Dictionary:
	if not definitions.parts.has(kind) or definitions.parts[kind].carry_class != "pocket":return {"ok":false,"error":"Carry the %s from its shelf." % _part_name(kind)}
	var index = pocket_for(kind)
	if index >= 0 and pocket_size(index) == STACK_LIMIT:
		selected_pocket = index
		changed.emit()
		return {"ok":true,"index":index,"taken":0,"returned":0}
	# Empty stock must never evict an unrelated stack.
	if find_item(kind,"bin").is_empty():return {"ok":false,"error":"The %s drawer is empty: check your pockets." % _part_name(kind)}
	if index < 0:index = pockets.find("")
	var returned = 0
	if index < 0:
		index = selected_pocket
		returned = _return_pocket(index)
	pockets[index] = kind
	selected_pocket = index
	var taken = 0
	var space = STACK_LIMIT-pocket_size(index)
	var stock: Array = uids_of(kind,"bin")
	stock.sort_custom(func(a,b):return _order.get(a,0) < _order.get(b,0))
	for uid in stock:
		var item: Dictionary = items[uid]
		_set_location(uid,"pocket")
		item.pocket = index
		taken += 1
		if taken == space:break
	changed.emit()
	return {"ok":true,"index":index,"taken":taken,"returned":returned}

func _remove_from_pocket(uid: String) -> void:
	var index: int = items[uid].get("pocket",-1)
	items[uid].pocket = -1
	if index >= 0 and not uids_at("pocket").any(func(other):return items[other].pocket == index):pockets[index] = ""

func transfer(kind: String, from: String, to: String, uid: String = "") -> String:
	# Single-piece operation for model clients; desktop drawers use stock_pocket.
	if from not in ["bin","pocket"] or to not in ["bin","pocket"] or from == to:return ""
	if uid.is_empty():uid = find_item(kind,from)
	if not items.has(uid) or items[uid].kind != kind or items[uid].location != from:return ""
	if definitions.parts[kind].carry_class != "pocket":return ""
	if to == "pocket":
		var index = _available_pocket(kind)
		if index < 0:return ""
		pockets[index] = kind
		items[uid].pocket = index
		selected_pocket = index
	else:_remove_from_pocket(uid)
	_set_location(uid,to)
	changed.emit()
	return uid

func held_item() -> String:
	var held: Array = uids_at("held")
	return held[0] if not held.is_empty() else ""

## Made on one machine only, a build is just its first piece until a second is on.
func bare_piece(id: String) -> bool:
	return definitions.assemblies.get(assemblies[id].definition,{}).has("only_station") and assemblies[id].history.is_empty() and assemblies[id].slots.values().filter(func(uid):return not uid.is_empty()).size()==1

func hands_occupied() -> bool:
	return not held_item().is_empty() or assemblies.values().any(func(a):return a.location == "held")

func carry_item(uid: String) -> String:
	if not items.has(uid) or items[uid].location not in ["bin","loose"]:return "Choose an available component."
	if definitions.parts[items[uid].kind].carry_class == "pocket":return "Collect the %s into your pockets." % _part_name(items[uid].kind)
	if definitions.parts[items[uid].kind].carry_class == "equipment":return _machine_move("Lift",items[uid].kind)
	if hands_occupied():return set_down_first()
	_set_location(uid,"held")
	changed.emit()
	return ""

func release_item(destination: String = "loose") -> String:
	var uid = held_item()
	if uid.is_empty() or destination not in ["bin","loose"]:return ""
	_set_location(uid,destination)
	changed.emit()
	return uid

func move_assembly(id: String, location: String) -> String:
	if not assemblies.has(id):return "Unknown build."
	if location not in ["held","loose"] and not location.begins_with("station:"):return "Invalid assembly destination."
	var definition: Dictionary = definitions.assemblies[assemblies[id].definition]
	if definition.get("crane_when_ready",false) and milestone(id,"ready"):
		return "Move the %s with the crane." % Names.inline(Names.assembly(self,id))
	if location.begins_with("station:") and definition.get("crane_when_ready",false) and definition.has("only_station") and location != "station:"+definition.only_station:
		return "Set the %s on Workbench 2." % Names.inline(Names.assembly(self,id))
	if assemblies[id].location == "fixture":return "Fit parts to the %s in place." % Names.inline(Names.assembly(self,id))
	if assemblies[id].location.begins_with("support:") or definitions.assemblies[assemblies[id].definition].get("carry_class","") == "equipment":
		var on: String = assemblies[id].location.trim_prefix("support:") if assemblies[id].location.begins_with("support:") else ""
		return "Move the %s with the %s." % [Names.inline(Names.assembly(self,id)),Names.inline(Names.handler(self,"",assemblies[id].definition,[] if on.is_empty() else [on]))]
	if not assemblies[id].parent.is_empty():return "Undo the %s in the %s manual first." % [Names.inline(Names.assembly(self,id)),Names.inline(Names.assembly(self,top_level(id)))]
	if location == "held":
		if not held_item().is_empty():return set_down_first()
		for other in assemblies:
			if other != id and assemblies[other].location == "held":return set_down_first()
	if location.begins_with("station:"):
		for other in assemblies:
			if other != id and assemblies[other].location == location:return "Move the %s off that stand first." % Names.inline(Names.assembly(self,other))
	assemblies[id].location = location
	changed.emit()
	return ""

func support_occupant(support_id: String) -> String:
	var location := "support:"+support_id
	for id in assemblies:
		if assemblies[id].location == location:return id
	var found: Array = uids_at(location)
	return found[0] if not found.is_empty() else ""

## support_occupant() for several supports in one pass over the model.
func support_occupants(support_ids: Array) -> Array[String]:
	var wanted: Dictionary = {}
	var result: Array[String] = []
	for index in support_ids.size():
		wanted["support:"+support_ids[index]] = index
		result.append("")
	for id in assemblies:
		var index: int = wanted.get(assemblies[id].location,-1)
		if index >= 0 and result[index].is_empty():result[index] = id
	for location in wanted:
		var index: int = wanted[location]
		if not result[index].is_empty():continue
		var found: Array = uids_at(location)
		if not found.is_empty():result[index] = found[0]
	return result

## The machine or place a support stands for, with its article ("the toe carriage").
func _support_name(support_id: String) -> String:
	var name: String = Names.support(support_id)
	return "the "+Names.inline(name) if not name.is_empty() else "its support"

## "Move the ‹occupant› off the ‹support› first." for an occupied support.
func occupied_error(support_id: String) -> String:
	var occupant: String = support_occupant(support_id)
	var what: String = Names.inline(Names.assembly(self,occupant)) if assemblies.has(occupant) else (_part_name(items[occupant].kind) if items.has(occupant) else "load")
	return "Move the %s off %s first." % [what,_support_name(support_id)]

func support_error(uid: String, support_id: String) -> String:
	if not support_definitions.has(support_id):return "Unknown equipment support."
	var support: Dictionary = support_definitions[support_id]
	if assemblies.has(uid):
		if not support.get("assemblies",[]).has(assemblies[uid].definition) or (support.has("assembly_ids") and not support.assembly_ids.has(uid)):return "Put the %s on the %s instead." % [Names.inline(Names.assembly(self,uid)),Names.inline(Names.work_place(self,uid))]
	elif items.has(uid):
		if not support.get("parts",[]).has(items[uid].kind) or (support.has("item_ids") and not support.item_ids.has(uid)):return "Move the %s with the %s instead." % [_part_name(items[uid].kind),Names.inline(Names.handler(self,items[uid].kind))]
	else:return "Unknown supported component."
	return ""

func store_carried_item(uid: String, support_id: String) -> String:
	if not items.has(uid) or items[uid].location != "held":return "Carry a component before storing it."
	if definitions.parts[items[uid].kind].carry_class == "pocket":return "Collect the %s into your pockets." % _part_name(items[uid].kind)
	if definitions.parts[items[uid].kind].carry_class not in ["hand","two_hand"]:return _machine_move("Lift",items[uid].kind)
	var error = support_error(uid,support_id)
	if not error.is_empty():return error
	if not support_occupant(support_id).is_empty():return "Take the %s off that shelf position first." % _part_name(items[support_occupant(support_id)].kind if items.has(support_occupant(support_id)) else "")
	_set_location(uid,"support:"+support_id)
	changed.emit()
	return ""

func carry_supported_item(uid: String, support_id: String) -> String:
	if not items.has(uid) or items[uid].location != "support:"+support_id:return "Look for the %s on another shelf." % (_part_name(items[uid].kind) if items.has(uid) else "part")
	if definitions.parts[items[uid].kind].carry_class not in ["hand","two_hand"]:return _machine_move("Lift",items[uid].kind)
	if hands_occupied():return set_down_first()
	_set_location(uid,"held")
	changed.emit()
	return ""

## Where what a support holds is. One with a `place` holds several, and that is their
## location: the parts trolley's top deck.
func place_of(support_id: String) -> String:
	return str(support_definitions.get(support_id,{}).get("place","support:"+support_id))

## Between a shelf and the parts trolley's deck, for a part too heavy for the hands.
func slide_part(uid: String, from: String, to: String) -> String:
	if not items.has(uid) or items[uid].location != from:return "Look for the part on its shelf."
	_set_location(uid,to)
	changed.emit()
	return ""

## The parts trolley (parts_trolley.gd): a plain place, like the bin.
func load_trolley(uid: String) -> String:
	if not items.has(uid) or items[uid].location != "held":return "Pick up a part first."
	if definitions.parts[items[uid].kind].carry_class not in ["hand","two_hand"]:return _machine_move("Lift",items[uid].kind)
	_set_location(uid,"trolley")
	changed.emit()
	return ""

func unload_trolley(uid: String) -> String:
	if not items.has(uid) or items[uid].location != "trolley":return "Look for the part on its shelf."
	if hands_occupied():return set_down_first()
	_set_location(uid,"held")
	changed.emit()
	return ""

## Why a build is kept out of the workshop: "passed_over" by a stage that starts after it;
## "" for one that is there.
func kept_out(id: String) -> String:
	var at: String = str(assemblies.get(id,{}).get("location",""))
	return str(support_definitions.get(at.trim_prefix("support:"),{}).get("kept_out","")) if at.begins_with("support:") else ""

func transfer_supported_assembly(id: String, from_support: String, to_support: String) -> String:
	if not assemblies.has(id):return "Unknown build."
	if not assemblies[id].parent.is_empty() or assemblies[id].location != "support:"+from_support:return "Put the %s on %s first." % [Names.inline(Names.assembly(self,id)),_support_name(from_support)]
	return _transfer_supported(id,from_support,to_support,true)

## A rig station that holds its build (the foot jig's prop and toe carriage)
## takes a build set on it onto the support of the same machine.
func station_to_support(id: String, station: String, support_id: String) -> String:
	if not assemblies.has(id) or assemblies[id].location != "station:"+station:return "Set the %s on its station first." % Names.inline(Names.assembly(self,id))
	if support_id=="crane_rigging" and definitions.assemblies[assemblies[id].definition].get("crane_when_ready",false) and not milestone(id,"ready"):return FINISH_ENGINE
	var error = support_error(id,support_id)
	if not error.is_empty():return error
	if not support_occupant(support_id).is_empty():return occupied_error(support_id)
	assemblies[id].location = "support:"+support_id
	changed.emit()
	return ""

## The way back: a build undone down to its first piece lies on its station again,
## where a hand can take it.
func support_to_station(id: String, support_id: String, station: String) -> String:
	if not assemblies.has(id) or assemblies[id].location != "support:"+support_id:return "Put the %s on %s first." % [Names.inline(Names.assembly(self,id)),_support_name(support_id)]
	var definition: Dictionary = definitions.assemblies[assemblies[id].definition]
	var crane_return: bool = definition.get("crane_when_ready",false) and station == definition.only_station and support_id == "crane_rigging" and milestone(id,"ready")
	if not assemblies[id].history.is_empty() and not crane_return:return "Undo the %s down to its first piece first." % Names.inline(Names.assembly(self,id))
	for other in assemblies:
		if assemblies[other].location == "station:"+station:return "Move the %s off that stand first." % Names.inline(Names.assembly(self,other))
	assemblies[id].location = "station:"+station
	changed.emit()
	return ""

func transfer_supported_item(uid: String, from_support: String, to_support: String) -> String:
	if not items.has(uid) or items[uid].location != "support:"+from_support:return "Put the %s on %s first." % [_part_name(items[uid].kind) if items.has(uid) else "part",_support_name(from_support)]
	return _transfer_supported(uid,from_support,to_support,false)

func _transfer_supported(uid: String, from_support: String, to_support: String, assembly: bool) -> String:
	for support_id in [from_support,to_support]:
		var error = support_error(uid,support_id)
		if not error.is_empty():return error
	if from_support == to_support:return "Choose a different equipment support."
	if not support_occupant(to_support).is_empty():return occupied_error(to_support)
	if assembly:assemblies[uid].location = "support:"+to_support
	else:_set_location(uid,"support:"+to_support)
	changed.emit()
	return ""

func _part_name(kind: String) -> String:
	return Names.inline(Names.part(self,kind)) if not kind.is_empty() else "part"

## Whether a machine in the workshop can take this kind of part off its shelf.
func machine_takes(kind: String) -> bool:
	return support_definitions.values().any(func(support):return support.get("parts",[]).has(kind) and not support.get("out_of_reach",[]).has(kind))

## "Lift the ‹part› with the crane." for parts hands cannot carry.
func _machine_move(verb: String, kind: String) -> String:
	# What the floor hoist can't reach on its shelf comes to it on the trolley.
	if verb == "Lift" and (definitions.parts[kind].get("carry","") == "trolley" or support_definitions.get("parts_trolley",{}).get("parts",[]).has(kind)):return "Roll the parts trolley up to the %s." % _part_name(kind)
	return "%s the %s with the %s." % [verb,_part_name(kind),Names.inline(Names.handler(self,kind))]

## "Set down the ‹held part or build› first."
func set_down_first() -> String:
	var held: String = held_item()
	if not held.is_empty():return "Set down the %s first." % _part_name(items[held].kind)
	for id in assemblies:
		if assemblies[id].location == "held":return "Set down the %s first." % Names.inline(Names.assembly(self,id))
	return "Set down what you are carrying first."

## What a connection takes, by name, for refusals.
func _slot_name(s: Dictionary) -> String:
	if s.has("label"):return Names.short(str(s.label))
	if s.has("accepts"):return Names.part(self,s.accepts)
	return Names.short(str(definitions.assemblies.get(s.get("assembly",""),{}).get("title","assembly")))

## The connection to fill first for `slot`: the first empty one it waits on (a
## screw's washer), or `slot` itself once those are fitted.
func next_connection(assembly: String, slot: String) -> String:
	var at := slot
	# The guard only bounds a recipe that waited on itself.
	for step in 32:
		var waits_on := ""
		for required in slot_definition(assembly,at).get("requires",[]):
			if assemblies[assembly].slots[required].is_empty():
				waits_on = required
				break
		if waits_on.is_empty():return at
		at = waits_on
	return at

## "Fit the crossmember nut plate first." for a connection that waits on `s`.
func fit_first(s: Dictionary) -> String:
	if s.get("support_required",false):return _seat_with(s)
	var pocket: bool = definitions.parts.get(str(s.get("accepts","")),{}).get("carry_class","") == "pocket"
	return "Fit the %s first." % (Names.pocket_part(self,s.accepts) if pocket else Names.inline(_slot_name(s)))

## What to fit next towards a milestone: "Fit the inner thigh stay first.", or
## "" once it is reached.
func finish_first(assembly: String, name: String) -> String:
	if milestone(assembly,name):return ""
	var required: Array = definitions.assemblies[assemblies[assembly].definition].get("milestones",{}).get(name,[])
	for slot in required:
		if assemblies[assembly].slots[slot].is_empty():return fit_first(slot_definition(assembly,next_connection(assembly,slot)))
	return ""

## "Seat the ‹part› with the ‹machine›." for a connection hands cannot fill.
func _seat_with(s: Dictionary) -> String:
	if Names.captive(s.get("source_supports",[])):return "Fasten the captive screw on the panel."
	return "Seat the %s with the %s." % [Names.inline(_slot_name(s)),Names.inline(Names.handler(self,str(s.get("accepts","")),str(s.get("assembly","")),s.get("source_supports",[])))]

func placement_error(assembly: String, slot: String, uid: String, support_id: String = "") -> String:
	var s = slot_definition(assembly,slot)
	if s.is_empty():return "Unknown attachment slot."
	if support_id.is_empty():
		if s.get("support_required",false):return _seat_with(s)
	else:
		if not s.get("support_required",false) or not s.get("source_supports",[]).has(support_id):return "Seat the %s with the %s." % [Names.inline(_slot_name(s)),Names.inline(Names.handler(self,str(s.get("accepts","")),str(s.get("assembly","")),s.get("source_supports",[])))]
		var error = support_error(uid,support_id)
		if not error.is_empty():return error
	var a: Dictionary = assemblies[assembly]
	var access_error = assembly_access_error(assembly,slot)
	if not access_error.is_empty():return access_error
	if not a.slots[slot].is_empty():return "Already installed here. Choose an unfinished connection."
	for required in s.get("requires",[]):
		if a.slots[required].is_empty():
			return fit_first(slot_definition(assembly,next_connection(assembly,slot)))
	if s.has("assembly"):
		if not assemblies.has(uid) or assemblies[uid].definition != s.assembly:return "Bring the %s for this connection." % Names.inline(_slot_name(s))
		if uid == assembly or top_level(assembly) == uid:return "Mount the %s on a different build." % Names.inline(Names.assembly(self,uid))
		if not assemblies[uid].parent.is_empty():return "Remove the %s from the %s first." % [Names.inline(Names.assembly(self,uid)),Names.inline(Names.assembly(self,assemblies[uid].parent))]
		if assemblies[uid].location == "fixture":return "Build on the %s where it stands." % Names.inline(Names.assembly(self,uid))
		if support_id.is_empty():
			if definitions.assemblies[assemblies[uid].definition].get("carry_class","") == "equipment":return "Move the %s with the %s." % [Names.inline(Names.assembly(self,uid)),Names.inline(Names.handler(self,"",assemblies[uid].definition,s.get("source_supports",[])))]
			if assemblies[uid].location != "held":return "Pick up the %s first." % Names.inline(Names.assembly(self,uid))
		elif assemblies[uid].location != "support:"+support_id:return "Put the %s on %s first." % [Names.inline(Names.assembly(self,uid)),_support_name(support_id)]
		if not milestone(uid,s.milestone):return "Finish the %s first." % Names.inline(Names.assembly(self,uid))
	else:
		if not items.has(uid) or items[uid].kind != s.accepts:return "Compatible next component: "+definitions.parts[s.accepts].title
		if not support_id.is_empty():
			return "" if items[uid].location == place_of(support_id) else "Put the %s on %s first." % [_part_name(items[uid].kind),_support_name(support_id)]
		if definitions.parts[s.accepts].carry_class == "equipment":return "Move the %s with the %s." % [Names.inline(Names.part(self,s.accepts)),Names.inline(Names.handler(self,s.accepts,"",s.get("source_supports",[])))]
		var required_location = "pocket" if definitions.parts[s.accepts].carry_class == "pocket" else "held"
		if items[uid].location != required_location:return ("Collect " if required_location == "pocket" else "Carry ")+definitions.parts[s.accepts].title+" first."
	return ""

func install(assembly: String, slot: String, uid: String) -> Dictionary:
	return _install(assembly,slot,uid,"")

func install_supported(assembly: String, slot: String, uid: String, support_id: String) -> Dictionary:
	if support_id.is_empty():return {"ok":false,"error":"Choose a handling support."}
	return _install(assembly,slot,uid,support_id)

func _install(assembly: String, slot: String, uid: String, support_id: String) -> Dictionary:
	var error = placement_error(assembly,slot,uid,support_id)
	if not error.is_empty():return {"ok":false,"error":error}
	var child = slot_definition(assembly,slot).has("assembly")
	if child:
		assemblies[assembly].slots[slot] = uid
		assemblies[uid].parent = assembly
		assemblies[uid].parent_slot = slot
		assemblies[uid].location = "parent"
	else:_set_part(uid,assembly,slot)
	var step = {"action":"mount" if child else "install","assembly":assembly,"slot":slot,"uid":uid}
	assemblies[assembly].history.append(step)
	changed.emit()
	return {"ok":true,"uid":uid,"step":step}

func _set_part(uid: String, assembly: String, slot: String) -> void:
	assemblies[assembly].slots[slot] = uid
	_remove_from_pocket(uid)
	_set_location(uid,"installed")
	items[uid].owner = assembly
	items[uid].slot = slot

func undo(assembly: String, child_destination: String = "loose") -> Dictionary:
	return _undo(assembly,child_destination,"")

## Reverses the last step of a slot authored with "undo_to":"hands", returning
## that same identity straight into the player's free hands.
func undo_to_hands(assembly: String) -> Dictionary:
	if not assemblies.has(assembly) or assemblies[assembly].history.is_empty():return {"ok":false,"error":"Fit a part before undoing."}
	var step: Dictionary = assemblies[assembly].history.back()
	if step.action != "install" or slot_definition(assembly,step.slot).get("undo_to","") != "hands":return {"ok":false,"error":"Undo this step from the build manual."}
	if definitions.parts[items[step.uid].kind].carry_class not in ["hand","two_hand"]:return {"ok":false,"error":_machine_move("Remove",items[step.uid].kind)}
	if hands_occupied():return {"ok":false,"error":set_down_first()}
	var result: Dictionary = _undo(assembly,"loose","")
	if not result.ok:return result
	_set_location(step.uid,"held")
	changed.emit()
	return result

func undo_supported(assembly: String, support_id: String) -> Dictionary:
	if support_id.is_empty():return {"ok":false,"error":"Choose a handling support."}
	return _undo(assembly,place_of(support_id),support_id)

func _undo(assembly: String, child_destination: String, support_id: String) -> Dictionary:
	if not assemblies.has(assembly):return {"ok":false,"error":"Select a build manual first."}
	var a: Dictionary = assemblies[assembly]
	if a.history.is_empty():return {"ok":false,"error":"Fit a part before undoing."}
	if a.location=="support:crane_rigging" and definitions.assemblies[a.definition].get("crane_when_ready",false):return {"ok":false,"error":LAND_ENGINE}
	var step: Dictionary = a.history.back()
	var slot = slot_definition(assembly,step.slot)
	# The same policy that let the step happen (slot, else definition) lets it reverse.
	var policy: String = slot.get("access_policy",definitions.assemblies[a.definition].get("access_policy","independent"))
	if not a.parent.is_empty() and policy!="mounted":return {"ok":false,"error":"Open the parent manual and undo installation before changing this child."}
	if slot.get("support_required",false):
		if support_id.is_empty() or not slot.get("source_supports",[]).has(support_id):
			# The machine that seated it takes it off: "Take off the hip keel with the keel slide."
			if Names.captive(slot.get("source_supports",[])):return {"ok":false,"error":"Carry on with the build: the %s can't come off." % Names.inline(_slot_name(slot))}
			return {"ok":false,"error":"Take off the %s with the %s." % [Names.inline(_slot_name(slot)),Names.inline(Names.handler(self,str(slot.get("accepts","")),str(slot.get("assembly","")),slot.get("source_supports",[])))]}
		var error = support_error(step.uid,support_id)
		if not error.is_empty():return {"ok":false,"error":error}
		if not support_occupant(support_id).is_empty():return {"ok":false,"error":occupied_error(support_id)}
	elif not support_id.is_empty():return {"ok":false,"error":"Undo this step by hand."}
	# On its parent, it keeps every piece its place there needs (integrity_errors).
	if not a.parent.is_empty() and step.slot in definitions.assemblies[a.definition].get("milestones",{}).get(slot_definition(a.parent,a.parent_slot).milestone,[]):
		return {"ok":false,"error":"Leave the %s on." % Names.inline(_slot_name(slot))}
	if step.action == "mount" and support_id.is_empty() and child_destination != "loose" and not child_destination.begins_with("station:"):
		return {"ok":false,"error":"Choose a free output station or loose destination."}
	if step.action == "mount" and child_destination.begins_with("station:"):
		for other in assemblies.values():
			if other.location == child_destination:return {"ok":false,"error":"Output station occupied. Clear it before undoing the mount."}
	a.history.pop_back()
	a.slots[step.slot] = ""
	if step.action == "mount":
		assemblies[step.uid].parent = ""
		assemblies[step.uid].parent_slot = ""
		assemblies[step.uid].location = child_destination
	else:
		var item: Dictionary = items[step.uid]
		if not support_id.is_empty():_set_location(step.uid,child_destination)
		elif definitions.parts[item.kind].carry_class == "pocket":
			var index = _available_pocket(item.kind)
			_set_location(step.uid,"bin" if index < 0 else "pocket")
			item.pocket = index
			if index >= 0:pockets[index] = item.kind
		# A wound layer is never loose in the hand: it goes back to stock whole.
		elif slot.get("undo_to","") == "bin":_set_location(step.uid,"bin")
		else:_set_location(step.uid,"loose")
		items[step.uid].owner = ""
		items[step.uid].slot = ""
	changed.emit()
	return {"ok":true,"step":step}

## JSON-safe mutable state for the workshop save; definitions stay authored.
func capture() -> Dictionary:
	return {"items":items.duplicate(true),"assemblies":assemblies.duplicate(true),"pockets":Array(pockets),"selected_pocket":selected_pocket}

## Replaces mutable state only when `data` has this content's exact identities,
## item fields and slot names and passes integrity. Otherwise nothing changes.
## No migration: a snapshot from different content is simply rejected.
func restore(data: Variant) -> Array[String]:
	if not data is Dictionary or not data.get("items") is Dictionary or not data.get("assemblies") is Dictionary or not data.get("pockets") is Array:return ["Invalid model snapshot."]
	if data.items.size() != items.size() or not items.keys().all(func(uid):return data.items.has(uid)):return ["Item identities changed."]
	if data.assemblies.size() != assemblies.size() or not assemblies.keys().all(func(id):return data.assemblies.has(id)):return ["Assembly identities changed."]
	if data.pockets.size() != POCKET_SLOTS or not data.pockets.all(func(kind):return kind is String):return ["Invalid pockets."]
	var candidate = AssemblyModel.new()
	candidate.definitions = definitions
	candidate.support_definitions = support_definitions
	candidate.expected_ids = expected_ids
	# Rebuild in today's key order; integrity compares item order with expected_ids.
	for uid in items:
		var saved: Variant = data.items[uid]
		if not saved is Dictionary or saved.size() != items[uid].size() or not items[uid].keys().all(func(key):return saved.has(key)):return ["Item fields changed: "+uid]
		if saved.kind != items[uid].kind or saved.source_id != items[uid].source_id:return ["Item kind changed: "+uid]
		var item: Dictionary = {}
		for key in items[uid]:item[key] = saved[key]
		if not (item.pocket is int or item.pocket is float) or not item.location is String or not item.owner is String or not item.slot is String:return ["Invalid item fields: "+uid]
		item.pocket = int(item.pocket)
		candidate.items[uid] = item
	for id in assemblies:
		var saved: Variant = data.assemblies[id]
		if not saved is Dictionary or saved.size() != assemblies[id].size() or not assemblies[id].keys().all(func(key):return saved.has(key)):return ["Assembly fields changed: "+id]
		if saved.definition != assemblies[id].definition or not saved.slots is Dictionary or not saved.history is Array:return ["Assembly definition changed: "+id]
		if saved.slots.size() != assemblies[id].slots.size() or not assemblies[id].slots.keys().all(func(sid):return saved.slots.has(sid) and saved.slots[sid] is String):return ["Assembly slots changed: "+id]
		if not saved.location is String or not saved.parent is String or not saved.parent_slot is String or not saved.history.all(func(step):return step is Dictionary):return ["Invalid assembly fields: "+id]
		var slots: Dictionary = {}
		for sid in assemblies[id].slots:slots[sid] = saved.slots[sid]
		candidate.assemblies[id] = {"definition":saved.definition,"slots":slots,"location":saved.location,"parent":saved.parent,"parent_slot":saved.parent_slot,"history":saved.history.duplicate(true)}
	candidate.pockets.assign(data.pockets)
	candidate.selected_pocket = clampi(int(data.get("selected_pocket",0)),0,POCKET_SLOTS-1)
	var errors: Array[String] = candidate.integrity_errors()
	if not errors.is_empty():return errors
	# Mutate in place: other objects may hold these dictionaries.
	items.clear()
	for uid in candidate.items:items[uid] = candidate.items[uid]
	reindex()
	assemblies.clear()
	for id in candidate.assemblies:assemblies[id] = candidate.assemblies[id]
	pockets.assign(candidate.pockets)
	selected_pocket = candidate.selected_pocket
	changed.emit()
	return []

func integrity_errors() -> Array[String]:
	var errors: Array[String] = []
	if items.keys() != expected_ids and not expected_ids.is_empty():errors.append("Source identities changed.")
	if pockets.size() != POCKET_SLOTS:errors.append("Invalid pocket count.")
	var pocket_kinds: Array = []
	for index in range(pockets.size()):
		var kind: String = pockets[index]
		var count = pocket_size(index)
		if count > STACK_LIMIT:errors.append("Pocket stack exceeded.")
		if kind.is_empty():
			if count > 0:errors.append("Unlabelled pocket contents.")
			continue
		if pocket_kinds.has(kind):errors.append("Duplicate pocket type.")
		pocket_kinds.append(kind)
		if count == 0 or definitions.parts[kind].carry_class != "pocket":errors.append("Invalid pocket type or empty assigned stack.")
	for item in items.values():
		if item.location == "pocket":
			if item.pocket < 0 or item.pocket >= pockets.size() or pockets[item.pocket] != item.kind:errors.append("Pocket ownership mismatch.")
		elif item.get("pocket",-1) != -1:errors.append("Non-pocket item retains a pocket.")
	# Sets, not arrays: this runs (as a debug assert) on every model change.
	var occupied_supports: Dictionary = {}
	for uid in items:
		var item: Dictionary = items[uid]
		if item.location.begins_with("support:"):
			var error = support_error(uid,item.location.trim_prefix("support:"))
			if not error.is_empty():errors.append(error)
			if occupied_supports.has(item.location):errors.append("Equipment support is occupied.")
			occupied_supports[item.location] = true
		# Stock that names its machine (`carry`) waits for it on its shelf, or where the floor hoist set it down.
		elif definitions.parts[item.kind].carry_class == "equipment" and item.location != "installed" and not (item.location in ["bin","floor"] and definitions.parts[item.kind].has("carry")) and not (item.location == "trolley" and support_definitions.get("parts_trolley",{}).get("parts",[]).has(item.kind)):errors.append("Equipment component must remain supported.")
	for id in assemblies:
		var a: Dictionary = assemblies[id]
		if a.location.begins_with("support:"):
			var error = support_error(id,a.location.trim_prefix("support:"))
			if not error.is_empty():errors.append(error)
			if occupied_supports.has(a.location):errors.append("Equipment support is occupied.")
			occupied_supports[a.location] = true
		elif definitions.assemblies[a.definition].get("carry_class","") == "equipment" and a.location not in ["fixture","parent"]:errors.append("Equipment build must remain supported.")
	var seen: Dictionary = {}
	var children: Dictionary = {}
	var held = 0
	for item in items.values():
		if item.location == "held":held += 1
	var stations: Array = []
	for id in assemblies:
		var a: Dictionary = assemblies[id]
		if a.location == "held":held += 1
		if a.location.begins_with("station:"):
			if stations.has(a.location):errors.append("Two builds occupy a station.")
			stations.append(a.location)
		for sid in a.slots:
			var uid: String = a.slots[sid]
			if uid.is_empty():continue
			var d = slot_definition(id,sid)
			for required in d.get("requires",[]):
				if a.slots[required].is_empty():errors.append("Missing dependency: "+sid)
			if d.has("assembly"):
				if children.has(uid):errors.append("Duplicate child ownership.")
				children[uid] = true
				if not assemblies.has(uid):errors.append("Unknown child.");continue
				if assemblies[uid].parent != id or assemblies[uid].parent_slot != sid or assemblies[uid].location != "parent":errors.append("Child ownership mismatch.")
				if assemblies[uid].definition != d.assembly or not milestone(uid,d.milestone):errors.append("Invalid child assembly.")
			else:
				if seen.has(uid):errors.append("Duplicate physical identity: "+uid)
				seen[uid] = true
				if not items.has(uid):errors.append("Unknown item: "+uid);continue
				if items[uid].owner != id or items[uid].slot != sid or items[uid].location != "installed" or items[uid].kind != d.accepts:errors.append("Invalid slot occupant: "+uid)
	for uid in items:
		if items[uid].location == "installed" and not seen.has(uid):errors.append("Unowned installed piece: "+uid)
	for id in assemblies:
		if not assemblies[id].parent.is_empty() and not children.has(id):errors.append("Unowned child: "+id)
		if top_level(id).is_empty():errors.append("Cyclic runtime ownership: "+id)
	if held > 1:errors.append("Hand capacity exceeded.")
	return errors
