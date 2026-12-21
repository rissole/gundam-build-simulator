extends "res://tests/kit/harness.gd"
## The frame-up hip's authored data (assets/hip-workshop.json applied to the
## robot definitions): every hip object is installed exactly once by the hip
## manuals in scope; every component page has a ghost target for each slot;
## walking the hip chapters in order, each gated slot is fitted only after an
## earlier objective set its machine state, and nothing later undoes it; each
## merge group closes within one stage; moving parts stay out of merge groups.
## Data only: the drive diagnostic (hip_build_drive_test) runs the machines.
const Content = preload("res://scripts/workshop_content.gd")
const HipRig = preload("res://scripts/hip_rig.gd")
const STAGES = ["hip_frame","hip_waist","hip_armour","hip_cylinders_a","hip_cylinders_b"]
## Gantry-side hip armour pages (HL-19/20, HR-19/20) the overlay adds to each dock.
const DOCKS = ["left_leg_dock","right_leg_dock"]

func _initialize() -> void:call_deferred("run")

func run() -> void:
	var loaded = Content.load_workshop()
	var data: Dictionary = loaded.data
	var hip: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/hip-workshop.json"))
	var model = AssemblyModel.new()
	var errors = model.configure(data,loaded.scenario)
	expect(errors.is_empty(),"the robot content with the hip overlay configures: "+str(errors.slice(0,4)))
	var chapters: Dictionary = hip.chapters
	expect(chapters.keys().all(func(stage):return stage in STAGES or stage in DOCKS or stage=="pelvis_delivery") and (STAGES+DOCKS).all(func(stage):return chapters.has(stage)),"hip chapters exist for every hip stage: "+str(chapters.keys()))
	var pages := _pages(model,data,chapters)
	coverage(model,data,hip,pages)
	targets(model,data,pages)
	gates(model,hip,pages)
	merges(model,data,pages)
	var passed=checks.all(func(check):return check.passed)
	print("HIP_BUILD_CONTENT ","PASS " if passed else "FAIL ",checks.size()," checks")
	quit(0 if passed else 1)

## Chapter pages in play order: {stage, owner, definition, page}.
func _pages(model: AssemblyModel, data: Dictionary, chapters: Dictionary) -> Array:
	var result: Array = []
	for stage in STAGES+["pelvis_delivery"]+DOCKS:
		for step in chapters.get(stage,[]):
			var owner: String=step[0]
			var definition: String=model.assemblies[owner].definition
			var manual: Array=data.assemblies[definition].manual
			expect(int(step[1])<manual.size(),stage+" names a real page: "+owner+" "+str(step[1]))
			if int(step[1])<manual.size():result.append({"stage":stage,"owner":owner,"definition":definition,"page":manual[int(step[1])]})
	return result

## Each hip object goes in exactly once: the in-scope pages fit every non-root
## slot of the hip's own assemblies once (the six cartridges share one
## definition) and the rig-side pelvis slots once, and the slots consume, kind
## by kind, exactly the identities the overlay supplies.
func coverage(model: AssemblyModel, data: Dictionary, hip: Dictionary, pages: Array) -> void:
	var fitted: Dictionary = {}
	for entry in pages:
		for sid in entry.page.get("slots",[]):
			var key: String=entry.owner+"/"+sid
			fitted[key]=fitted.get(key,0)+1
	var expected: Array = []
	for owner in model.assemblies:
		var definition: String=model.assemblies[owner].definition
		if not hip.assemblies.has(definition):continue
		var root: String=data.assemblies[definition].get("root_slot","")
		for sid in data.assemblies[definition].slots:
			if sid!=root:expected.append(owner+"/"+sid)
	# The crossbeam (frame) is the pelvis root, counted below as a root part.
	for sid in hip.assembly_patches.pelvis.add_slots:
		if sid!=hip.assembly_patches.pelvis.set.root_slot:expected.append("pelvis/"+sid)
	var missing: Array=expected.filter(func(key):return fitted.get(key,0)!=1)
	expect(missing.is_empty(),"every hip slot in scope is fitted exactly once ("+str(expected.size())+"): "+str(missing.slice(0,6)))
	var stray: Array=fitted.keys().filter(func(key):return not key in expected and not key.begins_with("pelvis/"))
	expect(stray.is_empty(),"hip chapters fit only hip slots: "+str(stray.slice(0,6)))
	# Kind conservation: slot kinds plus root parts against the supplied identities.
	var need: Dictionary = {}
	for key in expected:
		var owner: String=key.get_slice("/",0)
		var spec: Dictionary=model.slot_definition(owner,key.trim_prefix(owner+"/"))
		if spec.has("accepts"):need[spec.accepts]=need.get(spec.accepts,0)+1
	for owner in model.assemblies:
		var definition: String=model.assemblies[owner].definition
		if hip.assemblies.has(definition) and data.assemblies[definition].has("root_slot"):
			var root_kind: String=data.assemblies[definition].slots[data.assemblies[definition].root_slot].accepts
			need[root_kind]=need.get(root_kind,0)+1
	need["pv-100"]=need.get("pv-100",0)+1
	var supplied: Dictionary = {}
	for item in hip.items:supplied[item.kind]=supplied.get(item.kind,0)+1
	var shared: Array=["washer","lg-w36","w-12","h-12040"]
	var mismatched: Array = []
	for kind in need:
		if kind in shared:continue
		if supplied.get(kind,0)!=need[kind]:mismatched.append(kind+" "+str(supplied.get(kind,0))+"/"+str(need[kind]))
	for kind in supplied:
		if not need.has(kind) and not kind in shared:mismatched.append(kind+" unused")
	expect(mismatched.is_empty(),"each hip part kind is supplied exactly as often as it is fitted: "+str(mismatched.slice(0,6)))
	var counted: int=0
	for kind in need:counted+=need[kind]
	expect(counted==hip.items.size(),"the hip slots consume all "+str(hip.items.size())+" supplied identities: "+str(counted))

## A ghost needs a pose: an authored source pose, a snap pose or a child frame.
func targets(model: AssemblyModel, data: Dictionary, pages: Array) -> void:
	var blind: Array = []
	var empty: Array = []
	for entry in pages:
		var page: Dictionary=entry.page
		if page.get("view","components")!="components":continue
		var acts: bool=page.get("objectives",[]).any(func(o):return o.get("op","")!="fit")
		if page.get("slots",[]).is_empty() and not acts:empty.append(entry.owner+" "+page.title)
		for sid in page.get("slots",[]):
			var spec: Dictionary=model.slot_definition(entry.owner,sid)
			if not (spec.has("pose_source") or spec.has("snap_position") or spec.has("assembly")):blind.append(entry.owner+"/"+sid)
	expect(empty.is_empty(),"every hip component page asks for something: "+str(empty.slice(0,4)))
	expect(blind.is_empty(),"every hip slot has a ghost target pose: "+str(blind.slice(0,6)))

## Walks the chapters in order with the rig, fixture and crane at their fresh
## states, applying each page's operate objectives through the machines' own
## manual effects (fit objectives first, as a page reads).
func gates(model: AssemblyModel, hip: Dictionary, pages: Array) -> void:
	var rig := HipRig.new();rig.spec=hip.equipment
	var state: Dictionary = {"hip_rig":{"slide":"in","jig_neutral":false,"jig_clamped":true,
		"socket_stand_l":"inverted","socket_stand_r":"inverted","services":false,"cassette_lower":false,"cassette_upper":false},
		"module_supports":{"yaw":false,"lean":false}}
	var refused: Array = []
	var undone: Array = []
	var gated: Array = []
	var held: Array = []
	fitted.clear()
	for entry in pages:
		var page: Dictionary=entry.page
		var objectives: Array=page.get("objectives",[])
		var before: Array=objectives.filter(func(o):return o.get("op","")=="operate" and objectives.find(o)<_first_fit(objectives))
		for objective in before:_apply(rig,state,objective,held,undone)
		for sid in page.get("slots",[]):
			var spec: Dictionary=model.slot_definition(entry.owner,sid)
			var condition=spec.get("requires_state")
			if condition is Dictionary and not condition.has("task"):
				gated.append(entry.owner+"/"+sid)
				if not _holds(state,condition):refused.append(entry.stage+" "+entry.owner+"/"+sid)
				elif not _names_slot(condition):held.append(condition)
			fitted[entry.owner+"/"+sid]=true
		for objective in objectives:
			if objective.get("op","")=="operate" and not objective in before:_apply(rig,state,objective,held,undone)
		for objective in page.get("after",[]):_apply(rig,state,objective,held,undone)
	rig.free()
	expect(gated.size()>=13+48+1,"the hip authors its slot gates: six index pins, the yoke and its ring bolts, the cradle, the lean cartridges and the band ("+str(gated.size())+")")
	expect(refused.is_empty(),"each gated slot is fitted after its state is set: "+str(refused.slice(0,6)))
	expect(undone.is_empty(),"no later objective undoes a state a fitted slot holds: "+str(undone.slice(0,6)))

func _first_fit(objectives: Array) -> int:
	for index in objectives.size():
		if objectives[index].get("op","")=="fit":return index
	return objectives.size()

func _apply(rig: Node, state: Dictionary, objective: Dictionary, held: Array, undone: Array) -> void:
	if objective.get("op","")!="operate":return
	var effect: Dictionary
	match str(objective.get("machine","")):
		"hip_rig":effect=rig.manual_effect(objective)
		"module_supports":
			var command: String=str(objective.get("command",""))
			effect={command.get_slice(":",1):true} if command.begins_with("lock:") else {}
		_:return
	var machine: String=objective.machine
	for key in effect:
		if not state.has(machine):state[machine]={}
		state[machine][key]=effect[key]
	for condition in held:
		if not _holds(state,condition):undone.append(str(objective.get("command",""))+" breaks "+str(condition))

## Slots fitted so far in the walk ("owner/slot"); cartridges are still on the jig.
var fitted: Dictionary = {}
func _names_slot(condition: Dictionary) -> bool:
	if condition.has("slot"):return true
	for key in ["all","any"]:
		if condition.get(key) is Array and condition[key].any(func(c):return _names_slot(c)):return true
	return false

func _holds(state: Dictionary, condition: Dictionary) -> bool:
	if condition.has("all"):return condition.all.all(func(c):return _holds(state,c))
	if condition.has("any"):return condition.any.any(func(c):return _holds(state,c))
	if condition.has("slot"):return fitted.has(str(condition.owner)+"/"+str(condition.slot))
	if condition.has("mounted"):return false
	var machine: Dictionary=state.get(str(condition.get("machine","")),{})
	for key in condition.get("state",{}):
		if not machine.has(key) or machine[key]!=condition.state[key]:return false
	return true

## A merge group closes when its last member is fitted: all its members are
## fitted within one stage, and no moving (separate) part joins one.
func merges(model: AssemblyModel, data: Dictionary, pages: Array) -> void:
	var stage_of: Dictionary = {}
	for entry in pages:
		for sid in entry.page.get("slots",[]):stage_of[entry.definition+"/"+sid]=entry.stage
	var split: Array = []
	var moving: Array = []
	var groups: int=0
	for definition in ["pelvis","hip_socket_l","hip_socket_r","hip_keel","hip_yaw","hip_lean","hip_cylinder"]:
		var slots: Dictionary=data.assemblies[definition].slots
		var closures: Dictionary=preload("res://scripts/assembly_render_group.gd").closures_for(data.assemblies[definition])
		for group in closures:
			var stages: Dictionary = {}
			for sid in closures[group]:
				if not stage_of.has(definition+"/"+sid):continue
				stages[stage_of[definition+"/"+sid]]=true
				if slots[sid].get("render","")=="separate":moving.append(definition+"/"+sid)
			if stages.is_empty():continue
			groups+=1
			if stages.size()>1:split.append(definition+":"+group+" "+str(stages.keys()))
	expect(groups>0,"the hip authors merge groups ("+str(groups)+")")
	expect(split.is_empty(),"every hip merge group closes within one stage: "+str(split.slice(0,4)))
	expect(moving.is_empty(),"moving parts stay out of merge groups: "+str(moving.slice(0,4)))
