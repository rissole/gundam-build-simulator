extends RefCounted
## Checklist text, live ticking and load-time checks for manual objectives.
const PlayerNames = preload("res://scripts/player_names.gd")
const OPS = ["fit","seat","operate","connect","detach"]
const MACHINE_OPS = ["operate","connect","detach"]

## Presentation only: completion, control cues and slot coverage always use the
## complete typed objectives. Repeated procedures hide only their machine work;
## independent hardware and other equipment instructions remain explicit. An
## objective authored `hide_when_met` (a state that is usually already right,
## such as the hip clamp open before the dock) hides while `ticked` says it is
## met. Callers pass `ticked` only for the step in progress, so previews and
## finished steps keep every row.
static func display_indices(page: Dictionary, procedure: Dictionary, ticked: Array = []) -> Array[int]:
	var result: Array[int]=[]
	var objectives: Array=page.get("objectives",[])
	for index in objectives.size():
		var objective: Dictionary=objectives[index]
		var machine: String=objective.get("machine",objective.get("via",{}).get("machine",""))
		if procedure.get("repeat",false) and machine in procedure.get("machines",[]):continue
		if bool(objective.get("hide_when_met",false)) and index < ticked.size() and bool(ticked[index]):continue
		result.append(index)
	return result

## Repeated hand operations keep individual part proofs and one live count in both views.
static func grouped_rows(game, owner: String, rows: Array, indices: Array, ticks: Array, current: int) -> Dictionary:
	var shown := {}
	var groups := {}
	var moves: Dictionary = game.model.definitions.assemblies[game.model.assemblies[owner].definition].get("hand_moves",{})
	for i in indices:
		var move: Dictionary = moves.get(rows[i].get("command",""),{})
		if not move.has("group"):continue
		var first: int = groups.get_or_add(move.group,i)
		if first==i:shown[i] = {"met":0,"total":0,"current":false,"text":move.label+"s"}
		else:shown[i] = {}
		shown[first].total += 1
		# The checklist's sequential ticks stop at the first unfinished
		# operation. An already latched later tongue still counts.
		if (i<ticks.size() and ticks[i]) or proves(game,_bind(rows[i].completed_by,owner)):shown[first].met += 1
		if i==current:shown[first].current = true
	return shown

static func machine_text(machine, objective: Dictionary, action: String) -> String:
	var subject: String = machine.manual_subject(objective)
	var hint: String = machine.manual_hint(objective)
	return (subject+": " if not subject.is_empty() else "")+machine.command_label(action,str(objective.get("task","")))+(" — "+hint if not hint.is_empty() else "")

## Notes show authored assembly details for the current objective, in both
## manual views.
static func note(page: Dictionary, current: int) -> String:
	var authored = page.get("note",{})
	if authored is Dictionary and int(authored.get("at",-1))==current:return str(authored.get("text",""))
	return ""

static func text(game, owner: String, objective: Dictionary) -> String:
	var op := str(objective.get("op",""))
	if op == "fit":
		var kinds: Array = []
		var slots: Array = objective.get("slots",[])
		# A build carried to its slot (a hip cylinder), not a part.
		if slots.size() == 1 and game.model.slot_definition(owner,str(slots[0])).has("assembly"):return "Fit the "+str(_seat_label(game,owner,{"slot":slots[0]}).label)
		for sid in slots:
			kinds.append(str(game.model.slot_definition(owner,str(sid)).get("accepts","")))
		return fit_text(game.model.definitions.parts,kinds,str(objective.get("where","")))
	if op == "seat":
		var named: Dictionary = _seat_label(game,owner,objective)
		var label := str(named.label)
		var from_slot := bool(named.slot)
		if objective.has("via"):
			var via: Dictionary = objective.via if objective.via is Dictionary else {}
			var machine = game.equipment.get_equipment(str(via.get("machine","")))
			if machine == null:return ""
			var via_objective := {"op":"operate","command":via.command,"task":objective.get("task","")}
			return machine_text(machine,via_objective,via.command)+(" to seat the " if from_slot else " to seat ")+label
		if from_slot:return "Seat the "+label
		if game.model.slot_definition(owner,str(objective.get("slot",""))).has("assembly"):return "Seat the prepared "+label
		return "Seat "+label
	if op == "operate" or op == "connect" or op == "detach":
		var machine = game.equipment.get_equipment(str(objective.get("machine","")))
		if machine == null:return ""
		var command := str(objective.get("command",""))
		if op == "detach" and not str(objective.get("point","")).is_empty():command = "detach:"+str(objective.point)
		elif op != "operate":command = op
		return machine_text(machine,objective,command)
	return ""

## `kinds` lists accepted part kinds in slot order, including repeats.
static func fit_text(parts: Dictionary, kinds: Array, where: String = "") -> String:
	var order: Array[String] = []
	var counts: Dictionary = {}
	for kind in kinds:
		var key := str(kind)
		if not counts.has(key):
			order.append(key)
			counts[key] = 0
		counts[key] += 1
	var result := ""
	if order.size() == 1:
		var kind := order[0]
		var n := int(counts[kind])
		result = ("Fit "+str(parts[kind].title)) if n == 1 else ("Fit %d × %s"%[n,parts[kind].family])
	# A washer and its screw. Two parts carried in the hands are only fitted.
	elif order.size() == 2 and counts[order[0]] == counts[order[1]] and str(parts[order[1]].get("carry_class","")) == "pocket":
		var n := int(counts[order[0]])
		var a := str(parts[order[0]].family)
		var b := str(parts[order[1]].family)
		result = ("Fasten %s + %s"%[a,b]) if n == 1 else ("Fasten %d × %s + %s"%[n,a,b])
	else:
		var bits: PackedStringArray = []
		for kind in order:
			var n := int(counts[kind])
			bits.append(str(parts[kind].family) if n == 1 else "%d × %s"%[n,parts[kind].family])
		result = "Fit "+", ".join(bits)
	if not where.is_empty():result += " · "+where
	return result

## `states` holds each machine's manual_state() once asked for: pages read together
## (one refresh, in which nothing moves) share it.
static func evaluate(game, owner: String, page: Dictionary, states: Dictionary = {}) -> Dictionary:
	var objectives: Array = page.get("objectives",[]) if page.get("objectives") is Array else []
	var ticked: Array[bool] = []
	var counts: Array[String] = []
	# The rows a machine works, in order, and what completes each, by row.
	var sequence: Array[int] = []
	var proofs: Dictionary = {}
	var physical_complete := true
	for i in objectives.size():
		ticked.append(false)
		counts.append("")
		if not objectives[i] is Dictionary:continue
		var objective: Dictionary = objectives[i]
		var op := str(objective.get("op",""))
		var independent := bool(objective.get("independent",false))
		if objective.get("completed_by") is Dictionary:proofs[i] = _bind(objective.completed_by,owner)
		# An operate objective may name the slots its control fills (captive bolts).
		if op == "fit" or (op == "operate" and objective.get("slots") is Array):
			var slots: Array = objective.get("slots",[]) if objective.get("slots") is Array else []
			var filled := 0
			for sid in slots:
				if _filled(game,owner,str(sid)):filled += 1
			# A wound layer's part goes on with the first turn; it is done at the last.
			ticked[i] = filled == slots.size() and (str(objective.get("machine","")) != "coil_winder" or proves(game,proofs.get(i,{}),states))
			if slots.size() > 1:counts[i] = "%d/%d"%[filled,slots.size()]
			if not slots.is_empty() and not ticked[i]:physical_complete = false
			if op == "operate" and not independent:sequence.append(i)
		elif op == "seat":
			var slot := str(objective.get("slot",""))
			ticked[i] = _filled(game,owner,slot)
			if not slot.is_empty() and not ticked[i]:physical_complete = false
			if objective.has("via") and not independent:sequence.append(i)
		elif MACHINE_OPS.has(op):
			if not independent:sequence.append(i)
			var machine = game.equipment.get_equipment(str(objective.get("machine","")))
			if machine != null:
				var bound := objective
				if proofs.has(i) and not is_same(proofs[i],objective.completed_by):
					bound = objective.duplicate()
					bound.completed_by = proofs[i]
				var count: Vector2i = machine.manual_count(bound)
				if count.y >= 0:counts[i] = "%d/%d"%[count.x,count.y]
				# An independent objective ticks on its own effect, in any order
				# (the movement rows: walk, jump, crouch, zoom).
				if independent:
					var effect: Dictionary = machine.manual_effect(objective)
					ticked[i] = not effect.is_empty() and _state_matches(effect,_state_of(machine,states))
	var latest := -1
	if physical_complete and proves(game,_bind(page.get("completed_by",{}),owner),states):
		# Use the same resolved ticks in the sidebar and both objective panels.
		ticked.fill(true)
		for index in sequence:
			if _objective_slots(objectives[index]).is_empty():counts[index] = ""
		latest = sequence.size()-1
	else:
		latest = _latest(game,page,sequence,proofs,states)
		for k in latest+1:
			var objective: Dictionary = objectives[sequence[k]]
			# A matching rig stop never substitutes for the physical installation.
			if str(objective.get("op","")) != "seat" and not objective.get("slots") is Array:ticked[sequence[k]] = true
	var fits_complete := true
	var started := false
	var current := -1
	for i in objectives.size():
		# A state that is usually already right says nothing of the page.
		if ticked[i]:started = started or not (objectives[i] is Dictionary and bool(objectives[i].get("hide_when_met",false)))
		elif current < 0:current = i
		if objectives[i] is Dictionary:
			var op := str(objectives[i].get("op",""))
			# Finish a tool holding a fitted part before fetching another.
			if op=="operate" and not ticked[i] and objectives[i].has("prioritize_when") and proves(game,_bind(objectives[i].prioritize_when,owner),states):
				current = i
			if (op == "fit" or op == "seat" or (op == "operate" and objectives[i].get("slots") is Array)) and not ticked[i]:fits_complete = false
	return {"ticked":ticked,"counts":counts,"current":current,"fits_complete":fits_complete,"machine_complete":sequence.is_empty() or latest == sequence.size()-1,"started":started}

## Machine objectives tick through the latest cumulative state that still matches:
## its place in `sequence`, or -1. `proofs` is what completes each row.
static func _latest(game, page: Dictionary, sequence: Array[int], proofs: Dictionary, states: Dictionary) -> int:
	# A machine's scope applies from its first objective, so earlier work on
	# other machines (fitting rig inserts) ticks before the crane task starts.
	var scope: Dictionary = page.get("machine_scope",{})
	# What is expected of each machine, and which of them stand otherwise.
	var cumulative: Dictionary = {}
	var apart: Dictionary = {}
	var latest := -1
	if page.has("requires_state") and not proves(game,page.requires_state,states):return latest
	for k in sequence.size():
		var objective: Dictionary = page.objectives[sequence[k]]
		# Guards add up: past one that fails, or a machine that is not in the hall, no row is the latest.
		if objective.has("requires_state") and not proves(game,objective.requires_state,states):break
		var machine_id := str(objective.get("machine",""))
		var effect_objective := objective
		if str(objective.get("op","")) == "seat":
			var via: Dictionary = objective.via if objective.get("via") is Dictionary else {}
			machine_id = str(via.get("machine",""))
			effect_objective = {"op":"operate","command":str(via.get("command",""))}
		var machine = game.equipment.get_equipment(machine_id)
		if machine == null:break
		var expected: Dictionary = cumulative.get_or_add(machine_id,{})
		# A later physical state can retire a temporary requirement (for example
		# latched backpack hinges no longer need crane tension). It retires the scope
		# too: a crane that has let go may be on its next trip while the hands go on here.
		if not proves(game,proofs.get(sequence[k],{}),states):
			expected.merge(machine.manual_effect(effect_objective),true)
			expected.merge(scope.get(machine_id,{}))
		else:
			for key in scope.get(machine_id,{}):expected.erase(key)
		if _state_matches(expected,_state_of(machine,states)):apart.erase(machine_id)
		else:apart[machine_id] = true
		if apart.is_empty():latest = k
	return latest

static func _state_of(machine, states: Dictionary) -> Dictionary:
	if not states.has(machine.equipment_id):states[machine.equipment_id] = machine.manual_state()
	return states[machine.equipment_id]

## Rows that say nothing of the player's work: right before the page began.
static func already_right(page: Dictionary, state: Dictionary) -> Array:
	var objectives: Array = page.get("objectives",[])
	return range(objectives.size()).filter(func(i):return bool(objectives[i].get("hide_when_met",false)) and state.get("ticked",[]).size() > i and state.ticked[i])

## Whether a page has parts to fit, and not only machines to work.
static func takes_parts(page: Dictionary) -> bool:
	var objectives: Array = page.get("objectives",[])
	return objectives.is_empty() or objectives.any(func(objective):return str(objective.get("op","")) != "operate" or objective.get("slots") is Array)

## How far a page is, 0 to 1. Every action weighs the same: each piece or turn a
## row counts, and each row without a count. `given` rows are left out.
static func fraction(game, owner: String, page: Dictionary, state: Dictionary, given: Array = []) -> float:
	var total := 0
	var done := 0
	var ticked: Array = state.get("ticked",[])
	for i in ticked.size():
		if i in given:continue
		var count: PackedStringArray = str(state.counts[i]).split("/")
		var pieces: int = maxi(1,int(count[1])) if count.size() == 2 else 1
		total += pieces
		if ticked[i]:done += pieces
		elif count.size() == 2:done += mini(pieces,int(count[0]))
	# A page without rows is its slots.
	if ticked.is_empty():
		for sid in page.get("slots",[]):
			total += 1
			if _filled(game,owner,str(sid)):done += 1
	return float(done)/total if total > 0 else 0.0

## `evals` may carry evaluate() results already computed for `steps`.
static func done_states(game, steps: Array, evals: Array = []) -> Array[bool]:
	if evals.size() != steps.size():
		evals = []
		for step in steps:evals.append(evaluate(game,str(step.owner),step.page))
	var done: Array[bool] = []
	done.resize(steps.size())
	for i in steps.size():
		var page: Dictionary = steps[i].page
		if page.has("objectives"):done[i] = int(evals[i].current) == -1 and not page.objectives.is_empty()
		else:
			var slots: Array = page.get("slots",[]) if page.get("slots") is Array else []
			if slots.is_empty():done[i] = false
			else:
				var filled := true
				for sid in slots:
					if not _filled(game,str(steps[i].owner),str(sid)):filled = false
				done[i] = filled
	return done

## Declarative physical evidence, never page order or remembered UI progress.
## `states` substitutes a machine's manual_state() by id, or a slot's filled
## state by "slot:<owner>/<slot>", to ask whether a condition would still hold
## after a control or an undo.
static func proves(game, condition: Dictionary, states: Dictionary = {}) -> bool:
	if condition.is_empty():return false
	if condition.has("all"):
		return not condition.all.is_empty() and condition.all.all(func(item):return proves(game,item,states))
	if condition.has("any"):
		return condition.any.any(func(item):return proves(game,item,states))
	# A shared definition's page (six identical cartridges) names its own
	# assembly as "@self": mounted somewhere retires its jig steps.
	if condition.has("mounted"):
		var id := str(condition.mounted)
		return game.model.assemblies.has(id) and not str(game.model.assemblies[id].parent).is_empty()
	if condition.has("unmounted"):return game.model.assemblies.has(str(condition.unmounted)) and str(game.model.assemblies[str(condition.unmounted)].parent).is_empty()
	if condition.has("slot"):
		var named := "slot:%s/%s"%[str(condition.owner),str(condition.slot)]
		if states.has(named):return bool(states[named])
		return game.model.assemblies.has(str(condition.owner)) and _filled(game,str(condition.owner),str(condition.slot))
	var id := str(condition.get("machine",""))
	var machine = game.equipment.get_equipment(id)
	if machine == null:return false
	if condition.has("state"):return _state_matches(condition.state,states[id] if states.has(id) else machine.manual_state())
	return machine.manual_proves(condition)

## A completion condition with "@self" replaced by the evaluated owner.
## Walks the condition; one without "@self" is returned as it is, uncopied.
static func _bind(condition: Dictionary, owner: String) -> Dictionary:
	if condition.is_empty() or not _names_self(condition):return condition
	var bound: Dictionary = {}
	for key in condition:
		var value = condition[key]
		if value is Array:bound[key] = value.map(func(item):return _bind(item,owner) if item is Dictionary else item)
		elif value is Dictionary:bound[key] = _bind(value,owner)
		else:bound[key] = owner if value is String and value == "@self" else value
	return bound

static func _names_self(condition: Dictionary) -> bool:
	if condition.get("mounted") == "@self" or condition.get("owner") == "@self":return true
	for key in ["all","any"]:
		if condition.get(key) is Array:
			for item in condition[key]:
				if item is Dictionary and _names_self(item):return true
	return false

## "<owner>/<slot>" for each slot a condition names.
static func slots(condition: Dictionary) -> Array[String]:
	var result: Array[String] = []
	for key in ["all","any"]:
		if condition.get(key) is Array:
			for item in condition[key]:
				if item is Dictionary:
					for named in slots(item):
						if not result.has(named):result.append(named)
			return result
	if condition.has("slot"):result.append(str(condition.get("owner",""))+"/"+str(condition.slot))
	return result

## Whether every machine leaf of a condition compares manual states (holdable),
## rather than machine-specific evidence such as crane transport phases.
static func state_only(condition: Dictionary) -> bool:
	for key in ["all","any"]:
		if condition.get(key) is Array:
			return condition[key].all(func(item):return item is Dictionary and state_only(item))
	return not condition.has("machine") or condition.has("state")

## Machine ids a condition reads.
static func machines(condition: Dictionary) -> Array[String]:
	var result: Array[String] = []
	for key in ["all","any"]:
		if condition.get(key) is Array:
			for item in condition[key]:
				if item is Dictionary:
					for id in machines(item):
						if not result.has(id):result.append(id)
			return result
	if condition.has("machine"):result.append(str(condition.machine))
	return result

static func errors(definitions: Dictionary, machines: Dictionary) -> Array[String]:
	var found: Array[String] = []
	var assemblies: Dictionary = definitions.get("assemblies",{})
	for def_id in assemblies:
		var definition: Dictionary = assemblies[def_id]
		if not definition is Dictionary:continue
		var slots: Dictionary = definition.get("slots",{}) if definition.get("slots") is Dictionary else {}
		var manual: Array = definition.get("manual",[]) if definition.get("manual") is Array else []
		var used: Dictionary = {}
		for index in manual.size():
			var page = manual[index]
			if not page is Dictionary or not page.has("objectives"):continue
			_check_page(str(def_id),index,page,slots,machines,used,found)
			var prefix := "%s page %d: "%[def_id,index+1]
			for field in ["completed_by","requires_state"]:
				if page.has(field):_check_proof(page[field],definitions,machines,prefix,found,str(def_id))
			for objective in page.get("objectives",[]):
				if not objective is Dictionary:continue
				for field in ["completed_by","requires_state","prioritize_when"]:
					if objective.has(field):_check_proof(objective[field],definitions,machines,prefix,found,str(def_id))
				# A guard on another crane trip can never pass during this one.
				var guard = objective.get("requires_state")
				if guard is Dictionary and guard.get("machine") == "service_crane" and guard.has("task"):
					var scoped = page.get("machine_scope",{}).get("service_crane",{}) if page.get("machine_scope") is Dictionary else {}
					if not scoped is Dictionary or scoped.get("task") != guard.task:found.append(prefix+"crane guard names task %s outside the page's crane scope"%str(guard.task))
			if page.has("machine_scope"):
				if not page.machine_scope is Dictionary:found.append(prefix+"invalid machine scope")
				else:
					for id in page.machine_scope:
						if not machines.has(id) or not page.machine_scope[id] is Dictionary or page.machine_scope[id].is_empty():found.append(prefix+"invalid machine scope for "+str(id))
		# Slot state gates (EquipmentRegistry.slot_state_error) share the grammar.
		for sid in slots:
			var slot = slots[sid]
			if not slot is Dictionary or not (slot.has("requires_state") or slot.has("state_refusal")):continue
			var gate_prefix := "%s slot %s: "%[def_id,sid]
			_check_proof(slot.get("requires_state",{}),definitions,machines,gate_prefix,found)
			if slot.get("requires_state") is Dictionary and not state_only(slot.requires_state):found.append(gate_prefix+"state gates compare machine states only")
			var refusal = slot.get("state_refusal","")
			if not refusal is String or refusal.strip_edges().is_empty():found.append(gate_prefix+"state gate needs a state_refusal")
			elif refusal.split(" ",false).size() > 6:found.append(gate_prefix+"state_refusal is longer than six words")
	return found

## "@self" names the evaluated owner, an instance of `def_id`.
static func _check_proof(value, definitions: Dictionary, machines: Dictionary, prefix: String, found: Array[String], def_id: String = "") -> void:
	if not value is Dictionary or value.is_empty():
		found.append(prefix+"empty or invalid completion evidence")
		return
	for key in ["all","any"]:
		if not value.has(key):continue
		if value.size()!=1 or not value[key] is Array or value[key].is_empty():found.append(prefix+"invalid completion evidence group")
		else:
			for child in value[key]:_check_proof(child,definitions,machines,prefix,found,def_id)
		return
	if value.has("mounted"):
		if value.size()!=1 or value.mounted!="@self":found.append(prefix+"mounted evidence names @self")
		return
	if value.has("unmounted"):
		if value.size()!=1 or not definitions.get("builds",{}).has(str(value.unmounted)):found.append(prefix+"unmounted evidence names a build")
		return
	if value.has("slot"):
		var owner := str(value.get("owner",""))
		if owner == "@self":owner = def_id
		# `builds` (build -> definition) lets evidence name one of several copies.
		owner = str(definitions.get("builds",{}).get(owner,owner))
		var words := 1 if str(value.get("refusal","")) != "" else 0
		if value.size()!=2+words or not definitions.assemblies.has(owner) or not definitions.assemblies.get(owner,{}).get("slots",{}).has(str(value.slot)):found.append(prefix+"unknown completion slot "+owner+"/"+str(value.slot))
		return
	if not machines.has(str(value.get("machine",""))):found.append(prefix+"unknown completion machine")
	# The coil winder's evidence, on the page's own build.
	if str(value.get("machine","")) == "coil_winder":
		var wound: bool = value.get("winding") in ["inner","outer"] or value.get("locks") == "shut" or (def_id=="power_core" and value.get("locks")=="leads")
		if value.size()!=3 or value.get("owner")!="@self" or not wound:found.append(prefix+"invalid winder evidence")
	elif value.get("machine") in ["cup_tools","left_cup_tools"] and value.has("state"):
		if value.size()!=2 or value.state not in [{"landed":true},{"closed":true}]:found.append(prefix+"invalid cup gate")
	elif value.get("machine")=="hatch_drive" and value.has("state"):
		if value.size()!=2 or value.state!={"flipped":true}:found.append(prefix+"invalid hatch gate")
	elif str(value.get("machine",""))=="core_controls" and value.has("state"):
		var allowed := ["started","locked","tested","core_door_bench","core_hinge_block_bench"]
		if value.size()!=2 or not value.state is Dictionary or value.state.size()!=1 or not value.state.keys()[0] in allowed or not value.state.values()[0] is bool:found.append(prefix+"invalid core gate")
	elif str(value.get("machine","")) in ["engine_crank","band_handle","pump_drive","ring_catch","armour_drive","hatch_drive","cockpit_bench","intake_drive","hub_drive","cup_tools","socket_fork","left_hub_drive","left_cup_tools","left_socket_fork","mount_latch","seat_work","pedal_bench","cockpit_work","head_hoist","eye_drive","second_drive","range_drive","finger_drive","chamber_build","chamber_valve","chamber_frames","fuel_plug","axle_nut","engine_head","engine_frame","engine_bed","core_controls"]:
		# A definition that several builds share can't name one of them: that proof would never be true. A build
		# of its own can be named from any manual: the belly comes down in the hip's.
		var builds: Dictionary = definitions.get("builds",{})
		var own: Array = ["@self"]+builds.keys().filter(func(id):return builds.values().count(builds[id])==1)
		if value.size()!=3 or not value.get("owner") in own or str(value.get("turned","")).is_empty():found.append(prefix+"invalid bench motion evidence")
	elif value.has("state"):
		# A gate's condition may carry its own words (EquipmentRegistry.slot_state_error()).
		var extra := 1 if str(value.get("refusal","")) != "" else 0
		if value.size()!=2+extra or not value.state is Dictionary or value.state.is_empty():found.append(prefix+"invalid completion state")
	elif value.size()!=3 or value.get("machine")!="service_crane" or str(value.get("task","")).is_empty() or value.get("phase") not in ["arrived","delivered","released","parked","cleared"]:found.append(prefix+"invalid transport evidence")

static func _seat_label(game, owner: String, objective: Dictionary) -> Dictionary:
	var spec: Dictionary = game.model.slot_definition(owner,str(objective.get("slot","")))
	if spec.has("assembly"):
		var child: Dictionary = game.model.definitions.assemblies[str(spec.assembly)]
		var part_id := str(child.get("part_id",""))
		if not part_id.is_empty():return {"label":part_id,"slot":false}
		var slot_label := str(spec.get("label",""))
		if not slot_label.is_empty():return {"label":slot_label.substr(0,1).to_lower()+slot_label.substr(1),"slot":true}
		return {"label":str(child.get("title","")),"slot":false}
	if spec.has("accepts"):return {"label":PlayerNames.inline(PlayerNames.part(game.model,str(spec.accepts))),"slot":true}
	return {"label":"","slot":false}

static func _filled(game, owner: String, sid: String) -> bool:
	return not str(game.model.assemblies[owner].slots.get(sid,"")).is_empty()

static func _command_known(machines: Dictionary, machine_id: String, command: String) -> bool:
	return not machine_id.is_empty() and machines.has(machine_id) and command in machines[machine_id]

static func _check_page(def_id: String, index: int, page: Dictionary, slots: Dictionary, machines: Dictionary, used: Dictionary, found: Array[String]) -> void:
	var prefix := "%s page %d %s: "%[def_id,index+1,str(page.get("title",""))]
	if str(page.get("view","")) in ["overview","prepared"]:found.append(prefix+"summary pages carry no objectives")
	if str(page.get("goal","")).is_empty():found.append(prefix+"missing goal")
	var objectives: Array = page.get("objectives",[]) if page.get("objectives") is Array else []
	if not page.get("objectives") is Array:found.append(prefix+"objectives are not a list")
	var seen_page: Dictionary = {}
	var page_slots: Array = page.get("slots",[]) if page.get("slots") is Array else []
	for sid in page_slots:
		var key := str(sid)
		if seen_page.has(key):found.append(prefix+"slot listed twice: "+key)
		seen_page[key] = true
	var seen_obj: Dictionary = {}
	var positions: Dictionary = {}
	for i in objectives.size():
		if not objectives[i] is Dictionary:
			found.append(prefix+"objective %d is not an object"%i)
			continue
		var objective: Dictionary = objectives[i]
		var op := str(objective.get("op",""))
		if not OPS.has(op):
			found.append(prefix+"unknown op "+op)
			continue
		if op == "fit" and not (objective.get("slots") is Array and not objective.slots.is_empty()):found.append(prefix+"fit needs slots")
		elif op == "seat" and str(objective.get("slot","")).is_empty():found.append(prefix+"seat needs a slot")
		elif op == "operate" and (str(objective.get("machine","")).is_empty() or str(objective.get("command","")).is_empty()):found.append(prefix+"operate needs a machine and command")
		elif (op == "connect" or op == "detach") and str(objective.get("machine","")).is_empty():found.append(prefix+"%s needs a machine"%op)
		if op == "operate" and not str(objective.get("machine","")).is_empty() and not str(objective.get("command","")).is_empty():
			var machine_id := str(objective.machine)
			var command := str(objective.command)
			if not _command_known(machines,machine_id,command):found.append(prefix+"unknown command %s on %s"%[command,machine_id])
			elif command in ["pickup","go:receiver","go:source"] and str(objective.get("task","")).is_empty():found.append(prefix+command+" needs a task")
		elif (op == "connect" or op == "detach") and not str(objective.get("machine","")).is_empty():
			var machine_id := str(objective.machine)
			if not _command_known(machines,machine_id,op):found.append(prefix+"unknown command %s on %s"%[op,machine_id])
			# A detach may name one connector. Connect stays whole-rig.
			if op == "detach" and objective.has("point") and (not objective.point is String or str(objective.point).is_empty()):found.append(prefix+"detach point must name a connector")
		if op == "seat" and objective.has("via"):
			var via = objective.via
			var machine_id := ""
			var command := ""
			if via is Dictionary:
				machine_id = str(via.get("machine",""))
				command = str(via.get("command",""))
			if not _command_known(machines,machine_id,command):found.append(prefix+"unknown command %s on %s"%[command,machine_id])
		if op == "seat" and not str(objective.get("slot","")).is_empty() and not slots.has(str(objective.slot)):found.append(prefix+"seat slot is not in the definition")
		for sid in _objective_slots(objective):
			var key := str(sid)
			if seen_obj.has(key):found.append(prefix+"slot listed twice: "+key)
			seen_obj[key] = true
			if not positions.has(key):positions[key] = []
			positions[key].append(i)
	var same := seen_page.size() == seen_obj.size()
	if same:
		for sid in seen_page:
			if not seen_obj.has(sid):same = false
	if not same:found.append(prefix+"objective slots do not match the page")
	for sid in seen_obj:
		if used.has(sid):found.append(prefix+"slot %s is covered on another page"%sid)
		else:used[sid] = true
		var spec: Dictionary = slots.get(sid,{}) if slots.get(sid) is Dictionary else {}
		var requires: Array = spec.get("requires",[]) if spec.get("requires") is Array else []
		for required in requires:
			for at in positions.get(str(required),[]):
				if int(at) > int(positions[sid][0]):
					found.append(prefix+"%s is before its prerequisite %s"%[sid,str(required)])
					break
	if page.has("note") and not _note_ok(page.note,objectives.size()):found.append(prefix+"note is outside its objective or empty")

static func _state_matches(expected: Dictionary, state: Dictionary) -> bool:
	for key in expected:
		if state.get(key) != expected[key]:return false
	return true

static func _objective_slots(objective: Dictionary) -> Array:
	var op := str(objective.get("op",""))
	if op in ["fit","operate"] and objective.get("slots") is Array:return objective.slots
	if op == "seat" and not str(objective.get("slot","")).is_empty():return [str(objective.slot)]
	return []

static func _note_ok(note, count: int) -> bool:
	if not note is Dictionary:return false
	var at = note.get("at",null)
	if not (at is int or (at is float and float(int(at)) == at)):return false
	if int(at) < 0 or int(at) >= count:return false
	return not str(note.get("text","")).is_empty()
