extends "res://tests/kit/harness.gd"
## Robot workshop authored graph and physical ownership contract. Equipment
## controls, contact and real support gates are verified by the section tests.
const Content = preload("res://scripts/workshop_content.gd")
var manifests: Dictionary = {}

func document(path: String) -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string("res://assets/" + path))

func _initialize() -> void:
	call_deferred("run")

func robot_content() -> Dictionary:
	var loaded = Content.load_workshop()
	var data: Dictionary = loaded.data
	var content: Dictionary = loaded.content
	var scenario: Dictionary = loaded.scenario
	var model = AssemblyModel.new()
	var errors = model.configure(data, scenario)
	expect(errors.is_empty(), "Robot content configures all real supports: " + str(errors))
	# Each part type has its own name and drawer, so it needs its own part number.
	var kinds_by_family: Dictionary = {}
	for kind in data.parts:
		var family: String = data.parts[kind].family
		if kinds_by_family.has(family):kinds_by_family[family].append(kind)
		else:kinds_by_family[family] = [kind]
	var shared: Array = kinds_by_family.keys().filter(func(family): return kinds_by_family[family].size() > 1).map(func(family): return family + " " + str(kinds_by_family[family]))
	expect(shared.is_empty(), "Each part number names exactly one part type: " + str(shared))
	# Part numbers carry no full words (tools/part_numbers.py).
	var number := RegEx.create_from_string("^[A-Z]+(-[A-Z])?-[A-Z]?[0-9]+(-[A-Z])?$")
	var worded: Array = kinds_by_family.keys().filter(func(family): return number.search(family) == null)
	expect(worded.is_empty(), "Part numbers contain no words: " + str(worded))
	# The frame-up left foot's handed parts (FA-…-L) mirror into the supplied right
	# foot, which is visible context rather than stock, so they have no -R drawer.
	# The left leg's armour is built from parts; the right leg still shows its own
	# as one attachment, so its -R plates are not stock yet.
	var left_only: Array = loaded.content.get("left_only_families", [])+(armour().parts.values()+wiring().parts.values()+knee().parts.values()).map(func(part): return part.family)
	var unpaired: Array = kinds_by_family.keys().filter(func(family): return family not in left_only and ((family.ends_with("-L") and not kinds_by_family.has(family.trim_suffix("-L") + "-R")) or (family.ends_with("-R") and not kinds_by_family.has(family.trim_suffix("-R") + "-L"))))
	expect(unpaired.is_empty(), "Handed part numbers come in -L/-R pairs: " + str(unpaired))
	return {"model": model, "data": data, "content": content, "scenario": scenario}

func stage_slot(model: AssemblyModel, owner: String, sid: String) -> bool:
	if owner=="right_foot" and model.slot_definition(owner,sid).has("assembly"):
		if not model.assemblies[owner].slots[sid].is_empty():return true
		var child: String={"heel_1":"right_pad_1","heel_2":"right_pad_2","pitch":"right_pitch"}[sid]
		return model.move_assembly(child,"held").is_empty() and model.install(owner,sid,child).ok
	return _stage_slot(model,owner,sid)

func _stage_slot(model: AssemblyModel, owner: String, sid: String) -> bool:
	if not model.assemblies[owner].slots[sid].is_empty(): return true
	var spec: Dictionary = model.slot_definition(owner, sid)
	if spec.get("assembly","") == "leg_engine":
		var engine := "leg_engine_1" if sid=="upper_engine" else "leg_engine_2"
		if sid=="upper_engine":
			if not model.move_assembly(engine,"station:bench_2_span").is_empty():return false
			expect(model.station_to_support(engine,"bench_2_span","crane_rigging")==AssemblyModel.FINISH_ENGINE and model.assemblies[engine].location=="station:bench_2_span","The crane cannot lift an incomplete engine off Workbench 2")
			if not fill(model,engine,model.assemblies[engine].slots.keys()):return false
			if not model.station_to_support(engine,"bench_2_span","crane_rigging").is_empty():return false
		elif not model.transfer_supported_assembly(engine,"engine_stand","crane_rigging").is_empty():return false
		return model.install_supported(owner,sid,engine,"crane_rigging").ok
	if str(spec.get("assembly","")).begins_with("leg_engine_"):
		var piece: String = spec.assembly+"_1"
		if not model.move_assembly(piece,"station:prep").is_empty():return false
		if not fill(model,piece,model.assemblies[piece].slots.keys()):return false
		return model.move_assembly(piece,"held").is_empty() and model.install(owner,sid,piece).ok
	if spec.has("assembly") and spec.assembly in ["hip_cylinder","knee_cylinder"]:
		# Any cartridge in any slot: the first free one, built on a workbench.
		for child in ["cyl_1","cyl_2","cyl_3","cyl_4","cyl_5","cyl_6","knee_1","knee_2"]:
			if model.assemblies[child].definition != spec.assembly or not model.assemblies[child].parent.is_empty():continue
			if not model.milestone(child,"ready"):
				model.move_assembly(child,"station:bench_1_span")
				for child_sid in model.assemblies[child].slots:_stage_slot(model,child,child_sid)
			model.move_assembly(child,"held")
			return model.install(owner,sid,child).ok
		return false
	if spec.has("assembly"):
		var child: String = sid if model.assemblies.has(sid) else ""
		if child.is_empty(): return false
		if spec.get("support_required", false):
			# The foot rides the sole support; the ring and forefoot ride the jig's prop and carriage.
			var support: String = "foot_carrier" if sid == "foot" else spec.source_supports[0]
			if sid != "foot": model.assemblies[child].location = "support:" + support
			return model.install_supported(owner, sid, child, support).ok
		model.move_assembly(child, "held")
		return model.install(owner, sid, child).ok
	var uid: String = spec.get("pose_source", "")
	if not model.items.has(uid) or not model.items[uid].owner.is_empty():
		uid = ""
		for candidate in model.items:
			if model.items[candidate].kind == spec.accepts and model.items[candidate].owner.is_empty():
				uid = candidate
				break
	if uid.is_empty(): return false
	if spec.get("support_required", false):
		var from: String = model.items[uid].location.trim_prefix("support:")
		var target: String = spec.source_supports[0]
		if from != target:
			if not model.transfer_supported_item(uid, from, target).is_empty(): return false
		return model.install_supported(owner, sid, uid, target).ok
	if model.definitions.parts[spec.accepts].carry_class == "pocket":
		if model.items[uid].location != "pocket": model.transfer(spec.accepts, "bin", "pocket", uid)
	else: model.carry_item(uid)
	return model.install(owner, sid, uid).ok

func fill(model: AssemblyModel, owner: String, slot_ids: Array) -> bool:
	for pass_index in range(slot_ids.size()):
		var progress = false
		for sid in slot_ids:
			if not model.assemblies[owner].slots[sid].is_empty(): continue
			var spec = model.slot_definition(owner, sid)
			if not spec.requires.all(func(id): return not model.assemblies[owner].slots[id].is_empty()): continue
			if stage_slot(model, owner, sid): progress = true
		if not progress: break
	return slot_ids.all(func(sid): return not model.assemblies[owner].slots[sid].is_empty())

## Installed identities, without the orientation hub and the hip's frame-up
## roots, which their builds own from the start.
func owned(model: AssemblyModel) -> int:
	var roots: Dictionary = {}
	for owner in model.assemblies:
		var definition: String = model.assemblies[owner].definition
		var root: String = model.definitions.assemblies[definition].get("root_slot","")
		if not root.is_empty() and (definition == "pelvis" or definition.begins_with("hip_") or definition == "knee_cylinder"):roots[model.assemblies[owner].slots[root]] = true
	return model.items.keys().filter(func(uid): return not model.items[uid].owner.is_empty() and model.items[uid].kind != "or-100" and not roots.has(uid)).size()

func prepared_foot(t: Dictionary) -> void:
	var model: AssemblyModel = t.model
	for foot in ["foot","right_foot"]:
		for owner in ["ring","forefoot","adapter","pitch","roll_drive","toe_drive","junction_box"] if foot=="foot" else t.content.prepared_branches[foot]:
			if owner in ["ring","forefoot"]:model.assemblies[owner].location = "support:" + {"ring":"foot_prop","forefoot":"foot_carriage"}[owner]
			else:model.move_assembly(owner, "station:" + owner)
			expect(fill(model, owner, model.definitions.assemblies[model.assemblies[owner].definition].slots.keys()), "Prepare existing child " + owner)
		var filled: bool = fill(model, foot, model.definitions.assemblies[model.assemblies[foot].definition].slots.keys())
		var empty: Array = model.assemblies[foot].slots.keys().filter(func(sid): return model.assemblies[foot].slots[sid].is_empty())
		expect(filled, foot+" includes all its child assemblies "+str(empty.slice(0,6)))
	# The orientation room's hub and the hip's frame-up roots (crossbeam,
	# sockets, keel, yoke, cradle, six barrels) are their builds' roots, owned from the start.
	var installed = owned(model)
	expect(installed == 871+199+core_builds().builds.size()+chest_build().parents.size(), "Prepared boundary installs the left foot's 736 identities, the right foot's 135, the prepared engine beyond its four roots and the core builds' and the chest base's first pieces: "+str(installed))
	expect(model.assemblies.foot.location == "support:foot_jig" and model.assemblies.right_foot.location == "support:right_foot_store", "Prepared feet remain on their separate source supports")
	for owner in ["left_leg", "right_leg", "pelvis", "chest"]:
		var root: String = model.definitions.assemblies[model.assemblies[owner].definition].get("root_slot","")
		expect(model.assemblies[owner].slots.keys().all(func(sid): return sid == root or model.assemblies[owner].slots[sid] == ""), "Prepared boundary leaves every " + owner + " connection empty")

func coverage(t: Dictionary) -> void:
	var layout = document("workshop-layout.json")
	for task in layout.crane.tasks.values():
		if task.get("payload","")=="assembly":
			expect(t.model.assemblies.has(task.load_uid) and (t.data.assemblies[t.model.assemblies[task.load_uid].definition].get("only_station","")==task.source_support or t.model.support_error(task.load_uid,task.source_support).is_empty()) and t.model.support_error(task.load_uid,task.support).is_empty(), "Assembly load has its own identity and compatible source/crane supports: "+task.load_uid)
			continue
		if not t.content.equipment.parts.has(task.load_uid):
			# The ankle cradle is frame-up foot stock on its own bay pad.
			var stock: Array = t.scenario.parts.filter(func(part): return part.instance_id == task.load_uid)
			expect(stock.size() == 1 and stock[0].location == "support:" + task.source_support, "Foot stock crane load starts on its source support: " + task.load_uid)
			continue
		var info: Dictionary = t.content.equipment.parts[task.load_uid]
		expect(info.stock_position == task.source_pose.position and info.support == task.source_support and info.delivery_support == task.support, "Source inventory position and support follow authoritative crane task " + task.slot)
	var total = 0
	var pages: Array = []
	for owner in t.content.robot.playable_slots:
		var counts: Dictionary = {}
		for step in t.data.assemblies[owner].manual:
			if step.view != "components":
				expect(step.slots.is_empty(), owner + " status/recovery page requests no supplies")
				continue
			var supplies: Dictionary = {}
			for sid in step.slots:
				counts[sid] = counts.get(sid, 0) + 1
				var spec: Dictionary = t.data.assemblies[owner].slots[sid]
				var kind: String = spec.get("accepts", spec.get("assembly", ""))
				supplies[kind] = supplies.get(kind, 0) + 1
			pages.append({"owner": owner, "title": step.title, "slots": step.slots, "supplies": supplies})
		var root: String = t.data.assemblies[owner].get("root_slot","")
		expect(counts.size() == t.data.assemblies[owner].slots.size()-(0 if root.is_empty() else 1) and not counts.has(root) and counts.values().all(func(n): return n == 1), owner + " manual owns each installation slot exactly once")
		total += counts.size()
	expect(total == 555+wiring().items.size()+armour().items.size()+knee_slots().size()+engine_slots().size(), "Both legs, pelvis and chest manuals cover exactly the 555 audited installation connections and the left leg's armour, wiring, knee cylinders and both engines (the hip's rig build adds 274, its gantry-side armour 20)")
	manifests.robot = {"pages": pages, "stock_count": t.model.items.size(), "staged_slots": t.content.robot.staged_slots}

func reject_variant(model: AssemblyModel, owner: String, sid: String, uid: String) -> void:
	var record: Dictionary = model.items[uid]
	if record.location == "bin": model.transfer(record.kind, "bin", "pocket", uid)
	var before = snapshot(model)
	expect(not model.install(owner, sid, uid).ok and snapshot(model) == before, "Wrong variant rejected atomically at ready " + sid)

func complete_leg(t: Dictionary, harness_first: bool) -> void:
	var model: AssemblyModel = t.model
	expect(model.transfer_supported_assembly("foot","foot_jig","foot_carrier").is_empty(), "The same built foot hands over from the jig to the sole support")
	expect(stage_slot(model, "left_leg", "foot"), "Guided foot mounts only from real carrier")
	var spec: Dictionary = model.slot_definition("left_leg", "shin")
	expect(spec.source_supports == ["crane_rigging"], "Shin installation uses crane rather than direct rack")
	var before = snapshot(model)
	expect(not model.install_supported("left_leg", "shin", "LG-100__001", "leg_shin_rack").ok and snapshot(model) == before, "Direct shin-rack seating is rejected")
	expect(stage_slot(model, "left_leg", "shin"), "Crane seats shin")
	var remaining: Array = t.content.robot.playable_slots.left_leg.duplicate()
	remaining.erase("main_input")
	if harness_first:
		var ankle = remaining.filter(func(sid): return sid.begins_with("ankle/"))
		expect(fill(model, "left_leg", ankle), "Ankle hardware fitted")
		expect(fill(model, "left_leg", wires(true)), "Shin socket fitted")
		expect(stage_slot(model, "left_leg", "main_input"), "Harness may precede independent knee branch")
	# A fork washer consumes a physical copy canonically associated with pelvis.
	var fork_ready: Array = remaining.filter(func(sid): return not sid.begins_with("fork/") and sid != "spar")
	expect(fill(model, "left_leg", fork_ready), "Knee branch builds independently of harness page order")
	expect(stage_slot(model, "left_leg", "spar"), "Crane seats Upper-leg beam")
	reject_variant(model, "left_leg", "fork/washer_1", "PV-H24140__001")
	model.transfer("washer", "bin", "pocket", "LG-W24__008")
	expect(model.install("left_leg", "fork/washer_1", "LG-W24__008").ok, "Pooled pelvis-numbered washer fits fork")
	expect(model.slot_definition("left_leg", "fork/washer_1").pose_source == "LG-W24__001" and model.assemblies.left_leg.slots["fork/washer_1"] == "LG-W24__008", "Consumed washer UID differs from canonical geometry source")
	reject_variant(model, "left_leg", "fork/bolt_1", "PV-H24140__001")
	expect(fill(model, "left_leg", remaining), "All remaining fork hardware fits")
	if not harness_first:
		expect(not model.milestone("left_leg", "structural_ready"), "Complete knee and beam do not conceal missing harness")
		expect(fill(model, "left_leg", wires(true)), "Shin socket fitted")
		expect(stage_slot(model, "left_leg", "main_input"), "Harness also fits after complete knee branch")
	expect(fill(model, "left_leg", wires(false)), "The shin harness and its clamps fit")
	expect(not model.milestone("left_leg", "structural_ready"), "The bolted structure alone is not ready without its armour")
	expect(fill(model, "left_leg", armour().assembly_patches.left_leg.add_slots.keys()+knee_slots()+engine_slots()), "The leg's armour, knee cylinders and engines fit, by hand and by crane")
	expect(model.milestone("left_leg", "structural_ready"), "All leg connections establish structural readiness")
	for task in ["shin", "fork", "spar"]:
		expect(model.milestone("left_leg", task + "_secured"), task + " explicit secured milestone is complete")
		for sid in t.content.robot.security_slots[task]:
			expect(model.slot_definition("left_leg", sid).undo_requires_support == "crane_rigging", "Recovery declares real crane assistance: " + sid)

func complete_retention(t: Dictionary) -> void:
	var model: AssemblyModel = t.model
	expect(model.install_supported("pelvis", "left_leg", "left_leg", "leg_holder").ok, "Rail seats completed child through parent connection")
	for pair in [["ring_1", "PV-120__002", [3,4]], ["ring_2", "PV-120__001", [1,2]]]:
		var sid: String = pair[0]
		var uid: String = pair[1]
		expect(model.carry_item(uid).is_empty(), "Collect interchangeable half " + uid)
		expect(model.store_carried_item(uid, "left_shelf_0").is_empty(), "Store two-hand half on finite shelf")
		expect(model.carry_supported_item(uid, "left_shelf_0").is_empty(), "Reacquire same half from shelf")
		expect(model.install("pelvis", sid, uid).ok, "Opposite physical half fits " + sid)
		expect(model.slot_definition("pelvis", sid).pose_source != uid, "Half identity is independent from destination pose")
		for n in pair[2]:
			for prefix in ["washer_", "bolt_"]:
				var fastener: String = "ring/" + prefix + str(n)
				expect(not model.milestone("pelvis", "left_ring_secured"), "Every individual retention fastener is mandatory before " + fastener)
				expect(stage_slot(model, "pelvis", fastener), "Own half permits pair without cross-half dependency: " + fastener)
	expect(model.milestone("pelvis", "left_ring_secured") and not model.milestone("pelvis", "left_leg_secured"), "Both halves and every pair secure the ring; stop cage and cylinders remain necessary")
	expect(fill(model,"pelvis",t.data.assemblies.pelvis.milestones.left_leg_secured), "Remaining left hip cage and pinned cylinders fit")
	expect(model.milestone("pelvis", "left_leg_secured"), "Complete left hip retention establishes structural security")
	# The three hip cylinders are now cartridges built on the workbenches: 27 parts in place of three PV-200s.
	expect(owned(model)==954+added().size()-2+398+core_builds().builds.size()+chest_build().parents.size(), "Both prepared feet (871) and completed left leg/hip own 954 physical identities and the left leg's armour, wiring, both engines (four roots apiece counted separately), knee cylinders (their rods aside) and the core builds' and the chest base's first pieces; wider stock remains available: "+str(owned(model)))
	expect(model.integrity_errors().is_empty(), "Complete mounted child graph preserves physical ownership")
	for sid in t.data.assemblies.pelvis.milestones.left_leg_secured:
		if sid != "left_leg": expect(model.slot_definition("pelvis", sid).undo_requires_support == "leg_holder", "Retention recovery declares reacquired rail support: " + sid)

func recover(t: Dictionary) -> void:
	var model: AssemblyModel = t.model
	while model.assemblies.pelvis.history.size() > 1:
		var step: Dictionary = model.assemblies.pelvis.history.back()
		var sid: String = step.slot
		if sid in ["ring_1", "ring_2"]:
			var uid: String = model.assemblies.pelvis.slots[sid]
			expect(model.undo_to_hands("pelvis").ok and model.held_item() == uid, "Half recovery preserves actual interchangeable UID " + uid)
			expect(model.store_carried_item(uid, "left_shelf_0").is_empty(), "Recovered half returns through lift shelf")
			expect(model.carry_supported_item(uid, "left_shelf_0").is_empty(), "Recovered half can be unloaded at ground level")
			model.release_item("loose")
		else:
			expect(model.undo("pelvis").ok, "Reverse retention hardware " + sid)
	expect(model.undo_supported("pelvis", "leg_holder").ok and model.assemblies.left_leg.location == "support:leg_holder", "Empty retention permits supported seat recovery to real rail")
	expect(model.integrity_errors().is_empty(), "Supported parent recovery preserves ownership")
	while not model.assemblies.left_leg.history.is_empty():
		var previous_count: int = model.assemblies.left_leg.history.size()
		var step: Dictionary = model.assemblies.left_leg.history.back()
		var spec: Dictionary = model.slot_definition("left_leg",step.slot)
		var uid: String = step.uid
		if spec.get("support_required",false):
			var support: String = spec.source_supports[0]
			expect(model.undo_supported("left_leg",support).ok,"Reverse supported connection " + step.slot)
			if uid=="leg_engine_2":
				expect(model.transfer_supported_assembly(uid,support,"engine_stand").is_empty(),"The second engine returns to its stand")
			elif uid=="leg_engine_1":
				expect(model.support_to_station(uid,support,"bench_2_span").is_empty(),"The built engine returns to Workbench 2")
			elif model.items.has(uid):
				var rack: String = t.content.equipment.parts[uid].support
				expect(model.transfer_supported_item(uid,support,rack).is_empty(),"Recovered original component returns to its rack " + uid)
		elif spec.has("assembly"):
			expect(model.undo("left_leg","loose").ok and model.assemblies[uid].parent.is_empty() and model.milestone(uid,"ready"),"A knee cylinder comes off its brackets still built "+uid)
		elif model.definitions.parts[spec.accepts].carry_class in ["hand","two_hand"]:
			expect(spec.get("undo_to","") == "hands","Hand component declares removal at its actual connection " + step.slot)
			expect(model.undo_to_hands("left_leg").ok and model.held_item() == uid,"Structural recovery returns the exact consumed hand identity " + uid)
			model.release_item("loose")
		else:
			expect(model.undo("left_leg").ok,"Reverse structural hardware " + step.slot)
		if model.assemblies.left_leg.history.size() == previous_count:
			expect(false,"Structural recovery must make progress at " + step.slot)
			break
	expect(model.assemblies.foot.location == "support:foot_carrier" and model.assemblies.foot.parent.is_empty(),"Full reverse returns the same prepared foot to its carrier")
	# The recovered cartridges stay built (27 parts in three cylinder assemblies).
	# So do both knee cylinders, 48 parts on each rod.
	expect(owned(model) == 898+96+398+core_builds().builds.size()+chest_build().parents.size(),"Local left-leg recovery preserves both feet's 871 identities, three built cartridges, both engines, both knee cylinders and the core builds' and the chest base's first pieces: "+str(owned(model)))
	expect(model.integrity_errors().is_empty(),"Full structural reverse preserves physical inventory ownership")

## Washers of the left leg's armour and wiring, in the shared M24 (or M12) stock.
func washers(kind := "washer") -> int:
	return added().filter(func(item): return item.kind == kind).size()

## The left leg's overlays: its shin wiring, its armour and its knee cylinders.
func added() -> Array:
	return wiring().items+armour().items+knee().items+document("leg-engine/engine-fit.json").items

func engine_slots() -> Array:
	return document("leg-engine/engine-fit.json").assembly_patches.left_leg.add_slots.keys()

func knee() -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string("res://assets/knee-cylinders.json"))

func knee_slots() -> Array:
	return knee().assembly_patches.left_leg.add_slots.keys()

## The power core's, the chest's and the calf engine's loose parts, on the hall's shelves.
func core_stock() -> Array:
	const Core = preload("res://scripts/core_parts.gd")
	var items: Array = []
	for path in Core.FILES:items.append_array(Core.data(path).items)
	return items

## The chest's base, as far as it can be built (tools/author_chest_build.py).
func chest_build() -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string("res://assets/chest/chest-build.json"))

## The core's coils, leads and earth cap, and the calf engines: their own stock, and a first piece in each build.
func core_builds() -> Dictionary:
	var made := {"items":[],"builds":[]}
	for path in ["power-core/core-build.json","leg-engine/engine-build.json"]:
		var file: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/"+path))
		made.items.append_array(file.items);made.builds.append_array(file.builds)
	return made

func wiring() -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string("res://assets/leg-wiring.json"))

func wires(socket: bool) -> Array:
	return wiring().assembly_patches.left_leg.add_slots.keys().filter(func(sid): return sid.begins_with("socket")==socket)

func armour() -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string("res://assets/leg-armour.json"))

func run() -> void:
	for harness_first in [false, true]:
		var t = robot_content()
		# Plus the orientation room's five: hub, gear ring, power cell and two screws.
		expect(t.model.items.size() == 1639+added().size()+core_stock().size() and t.content.parts.size() == 903+added().size()+core_builds().items.size()+chest_build().items.size(), "Workshop supplies 135 base foot identities, 601 frame-up foot identities, the audited 374 robot identities, the hip build's 524, 5 orientation identities, the left leg's armour and wiring and the power core's, the chest's and the calf engine's parts")
		expect(t.model.items.values().filter(func(record): return record.kind == "washer").size() == 244+washers()+core_stock().filter(func(item): return item.kind == "washer").size(), "The M24 washers share one stock type across feet, legs and hips")
		if not harness_first:
			coverage(t)
			for kind in ["washer", "w-12", "h-12050"]:
				# The hip's 32 captive washers wait on their armour panels, not in the drawer.
				var total: int = {"washer":204+washers(), "w-12":212+28+washers("w-12"), "h-12050":36}[kind]+core_stock().filter(func(item): return item.kind == kind and not str(item.instance_id).contains("__EB")).size()
				expect(t.model.count_at(kind, "bin") == total, "Canonical drawer retains every physical copy: " + kind)
				var pocket: Dictionary = t.model.stock_pocket(kind)
				expect(pocket.ok and pocket.taken == mini(total,AssemblyModel.STACK_LIMIT) and t.model.pocket_size(pocket.index) == mini(total,AssemblyModel.STACK_LIMIT), "One drawer supplies one shared pocket stack: " + kind)
				t.model.clear_pocket(pocket.index)
			for removed in ["lg-w24", "lg-w12", "lg-m12-50"]:
				expect(not t.data.parts.has(removed) and not t.model.items.values().any(func(item): return item.kind == removed), "No hidden duplicate stock pool: " + removed)
		prepared_foot(t)
		complete_leg(t, harness_first)
		complete_retention(t)
		recover(t)
	var passed = checks.all(func(check): return check.passed)
	write_evidence("res://verification/robot-content-audit.json", {"passed": passed, "checks": checks, "manuals": manifests, "asset_hashes": {"definitions": FileAccess.get_sha256("res://assets/robot-definitions.json"), "content": FileAccess.get_sha256("res://assets/robot-content.json")}})
	print("ROBOT_CONTENT_AUDIT ", "PASS" if passed else "FAIL", " ", checks.size(), " checks")
	quit(0 if passed else 1)
