extends "res://tests/kit/harness.gd"
## The frame-up left foot's manual data, walked on the model alone: following the
## four foot chapters page by page installs every one of the FA-02 design's
## objects exactly once (FA-605-L stays the left leg's), each page's slots have
## a source pose to target, operate pages name commands their machine knows,
## every merge group closes, and the rig-state gates are authored where the
## design needs them. No workshop scene, equipment or rendering.
const Content=preload("res://scripts/workshop_content.gd")
const FOOT_CHAPTERS=["left_foot_frame","left_foot_core","left_foot_drives","left_foot_sole"]
const OWNERS=["foot","ring","forefoot","adapter","junction_box","pitch","roll_drive","toe_drive"]
func _initialize() -> void:call_deferred("run")

func run() -> void:
	var loaded: Dictionary=Content.load_workshop()
	var model:=AssemblyModel.new()
	var errors: Array[String]=model.configure(loaded.data,loaded.scenario)
	expect(errors.is_empty(),"the workshop content configures "+str(errors.slice(0,3)))
	var foot_content: Dictionary=JSON.parse_string(FileAccess.get_file_as_string(Content.FOOT_CONTENT))
	var sources: Dictionary={}
	for part in loaded.scenario.parts:sources[part.instance_id]=part
	# Rig and bench subassemblies sit where the player builds them.
	for build in ["adapter","junction_box","pitch","roll_drive","toe_drive"]:model.assemblies[build].location="station:prep"
	model.assemblies.ring.location="support:foot_prop"
	model.assemblies.forefoot.location="support:foot_carriage"
	var chapters: Dictionary={}
	for chapter in JSON.parse_string(FileAccess.get_file_as_string("res://assets/manual-chapters.json")).chapters:chapters[chapter.id]=chapter
	var jig_commands: Array=preload("res://scripts/foot_jig.gd").MANUAL_COMMANDS
	var carrier_commands: Array=preload("res://scripts/foot_carrier.gd").MANUAL_COMMANDS
	var crane_commands: Array=preload("res://scripts/service_crane.gd").MANUAL_COMMANDS
	var refused: Array=[];var untargeted: Array=[];var unknown: Array=[];var pages=0
	for id in FOOT_CHAPTERS:
		expect(chapters.has(id),"chapter "+id+" exists")
		for step in chapters.get(id,{}).get("steps",[]):
			var owner: String=step[0];pages+=1
			var page: Dictionary=model.definitions.assemblies[model.assemblies[owner].definition].manual[int(step[1])]
			for objective in page.get("objectives",[]):
				if objective.get("op","")!="operate":continue
				var known: Array={"foot_jig":jig_commands,"foot_carrier":carrier_commands,"service_crane":crane_commands}.get(str(objective.machine),[])
				if not known.has(str(objective.command)):unknown.append(owner+"/"+str(page.title)+": "+str(objective.command))
			for sid in page.get("slots",[]):
				var slot: Dictionary=model.slot_definition(owner,sid)
				if not sources.has(slot.pose_source) and not model.assemblies.values().any(func(a):return a.slots.values().has(slot.pose_source)):untargeted.append(owner+"/"+sid)
				var error: String=_install(model,owner,sid,slot)
				if not error.is_empty():refused.append(owner+"/"+sid+": "+error)
	expect(pages>=87,"the foot chapters list every page (%d)"%pages)
	expect(unknown.is_empty(),"operate objectives name their machine's commands "+str(unknown.slice(0,4)))
	expect(untargeted.is_empty(),"every page slot has a source pose to target "+str(untargeted.slice(0,4)))
	expect(refused.is_empty(),"each page installs in chapter order, prerequisites met "+str(refused.slice(0,4)))
	# Every object once: the 736 FA-01 identities the foot owns, plus FA-605-L in the leg.
	var installed: Dictionary={}
	for owner in OWNERS:
		for sid in model.assemblies[owner].slots:
			var uid: String=model.assemblies[owner].slots[sid]
			if uid.is_empty() or model.assemblies.has(uid):continue
			installed[uid]=installed.get(uid,0)+1
	expect(installed.size()==736 and installed.values().all(func(n):return n==1),"736 foot objects are installed exactly once, got %d"%installed.size())
	var empty: Array=[]
	for owner in OWNERS:
		for sid in model.assemblies[owner].slots:
			if str(model.assemblies[owner].slots[sid]).is_empty():empty.append(owner+"/"+sid)
	expect(empty.is_empty(),"no foot slot is left empty "+str(empty.slice(0,4)))
	expect(model.slot_definition("left_leg","main_input").pose_source=="FA-605__001","FA-605-L stays the left leg's main input harness")
	expect(model.milestone("foot","complete") and model.integrity_errors().is_empty(),"the walked foot is complete with valid ownership "+str(model.integrity_errors().slice(0,3)))
	expect(foot_content.parts.size()+135==736,"the new stock plus the existing heel-pad and pitch identities is the whole foot")
	# Merge groups close: every member of every group is installed, groups never span owners' bodies.
	var groups: Dictionary={}
	for owner in OWNERS:
		var definition: Dictionary=model.definitions.assemblies[model.assemblies[owner].definition]
		for sid in definition.slots:
			var group: String=definition.slots[sid].get("merge_group","")
			if group.is_empty():continue
			var key: String=owner+":"+group
			if not groups.has(key):groups[key]=[]
			groups[key].append(sid)
	var open: Array=groups.keys().filter(func(key):return groups[key].any(func(sid):return str(model.assemblies[key.get_slice(":",0)].slots[sid]).is_empty()))
	expect(groups.size()>=20 and open.is_empty(),"all %d merge groups close once their last member is in %s"%[groups.size(),str(open)])
	var harnesses: Array=["FA-606__001","FA-606__002","FA-606__003"]
	expect(harnesses.all(func(sid):return model.slot_definition("foot",sid).get("render","")=="separate" and not model.slot_definition("foot",sid).has("merge_group")),"harnesses render separately and never merge")
	# Rig-state gates the design depends on.
	for sid in ["FA-402__001","FA-401__001","FA-400__001","FA-403__001","FA-404__001"]:
		var gate: Dictionary=model.slot_definition("foot",sid).get("requires_state",{})
		expect(JSON.stringify(gate).contains("\"rear_clamps_closed\":false"),"armour "+sid+" waits for the rear clamps to open")
	expect(JSON.stringify(model.slot_definition("foot","FA-400__001").requires_state).contains("\"carriage\":\"stow\""),"the toe cap waits for the stowed carriage")
	for sid in ["toe_drive","FA-230__005","FA-230__006"]:
		expect(JSON.stringify(model.slot_definition("foot",sid).get("requires_state",{})).contains("FA-220__006"),sid+" needs the forefoot lever clevis")
	expect(model.slot_definition("foot","ring").source_supports==["foot_prop"] and model.slot_definition("foot","forefoot").source_supports==["foot_carriage"],"the prop and the toe carriage seat the ring and the forefoot")
	expect(model.slot_definition("foot","FA-103__001").get("support_required",false),"the cradle arrives by crane")
	expect(foot_content.placement.underside.has("foot/FA-107__001") and foot_content.placement.underside.has("foot/FA-302__001") and not foot_content.placement.underside.has("foot/FA-101__001"),"underside work is placed rolled; the rest upright")
	expect(loaded.scenario.builds.all(func(build):return build.id not in ["pad_1","pad_2"]),"the bench heel-pad builds are retired")
	var failed=checks.filter(func(check):return not check.passed).size()
	print("FOOT_BUILD_CONTENT ","PASS " if failed==0 else "FAIL ",checks.size()," checks")
	quit(1 if failed else 0)

## One slot through the model, as the player's hands or the rig would fill it.
func _install(model: AssemblyModel, owner: String, sid: String, slot: Dictionary) -> String:
	if not str(model.assemblies[owner].slots[sid]).is_empty():return "already filled"
	if slot.has("assembly"):
		var child: String=sid if model.assemblies.has(sid) else ""
		if child.is_empty():
			for id in model.assemblies:
				if model.assemblies[id].definition==slot.assembly and model.assemblies[id].parent.is_empty():child=id
		if not model.milestone(child,slot.milestone):return "child "+child+" is not "+slot.milestone
		var result: Dictionary
		if slot.get("support_required",false):result=model.install_supported(owner,sid,child,slot.source_supports[0])
		else:
			model.assemblies[child].location="held"
			result=model.install(owner,sid,child)
		return "" if result.ok else str(result.error)
	var uid: String=slot.pose_source
	var item: Dictionary=model.items[uid]
	if slot.get("support_required",false):
		var from: String=str(item.location).trim_prefix("support:")
		var to: String=slot.source_supports[0]
		if from!=to:
			var moved: String=model.transfer_supported_item(uid,from,to)
			if not moved.is_empty():return moved
		var supported: Dictionary=model.install_supported(owner,sid,uid,to)
		return "" if supported.ok else str(supported.error)
	if model.definitions.parts[item.kind].carry_class=="pocket":model.transfer(item.kind,"bin","pocket",uid)
	else:
		var carried: String=model.carry_item(uid)
		if not carried.is_empty():return carried
	var result: Dictionary=model.install(owner,sid,uid)
	return "" if result.ok else str(result.error)
