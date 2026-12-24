extends "res://tests/kit/harness.gd"
## The frame-up left foot's manual data, walked on the model alone: following the
## four foot chapters page by page installs every FA-02 foot source
## (assets/foot-fa02/sources.json) exactly once (FA-605-L and the flange bolts
## stay the left leg's), every bolt sits on its own FA-02 stack's washer, page
## part lists keep their pre-switch lengths, each page's slots have
## a source pose to target, operate pages name commands their machine knows,
## every merge group closes, and the rig-state gates are authored where the
## design needs them. No workshop scene, equipment or rendering.
const Content=preload("res://scripts/workshop_content.gd")
const FOOT_CHAPTERS=["left_foot_frame","left_foot_core","left_foot_drives","left_foot_sole"]
const OWNERS=["foot","ring","forefoot","adapter","junction_box","pitch","roll_drive","toe_drive"]
## Page slot counts per definition, taken from main before the FA-02 identity
## switch (fa02-identity-switch-plan.md §4: no page's part list changes length).
## Phase 2 (08a): clevis B rides in on the pitch actuator, pinned to its rod eye
## on the bench ("Ring clevis") and bolted to the ring at D02; K08 keeps C.
const PAGE_SLOTS={
	"foot":{"F01":1,"F02":1,"F03":0,"F05":0,"F06":0,"F07":0,"F08":20,"F09":10,"F11":0,"F12":9,"F13":9,"C01":1,"C02":8,"C03":10,"K01":0,"K02":0,"K04":1,"K05":2,"K06":12,"K07":10,"K08":5,"K09":1,"K10":2,"K11":17,"D01":5,"D02":9,"H03":1,"H04":2,"H05":6,"H06":10,"D03":9,"D04":0,"E01":9,"E02":10,"E03":10,"E04":15,"D05":5,"D06":9,"D07":0,"D08":0,"E05":4,"P01":0,"P02":13,"P03":9,"P04":13,"P05":13,"P06":13,"P07":13,"P08":13,"P09":13,"P10":0,"R01":0,"R02":0,"R03":0,"A01":13,"A02":13,"A03":13,"A04":13,"A05":13},
	"ring":{"K03":2},
	"forefoot":{"F04":1,"F10":20,"F14":9,"F15":9,"H01":2,"H02":5},
	"ankle_adapter":{"BA01":2,"Ready to install":3},
	"junction_box":{"BJ01":4,"BJ02":9,"BJ03":10,"Ready to install":24},
	"roll_actuator":{"BR01":9,"BR02":14,"BR03":6,"BR04":18,"BR05":11,"BR06":18,"BR07":14,"Ready to install":91},
	"forefoot_actuator":{"BF01":9,"BF02":14,"BF03":6,"BF04":18,"BF05":11,"BF06":18,"BF07":14,"Ready to install":91},
	"pitch_actuator":{"Drive cartridge":9,"Coupling & bearing":2,"Lead screw":5,"Retain the shaft":7,"Travelling nut":1,"Output rod":5,"Enclose the drive":13,"Guide key":5,"End sensors":7,"Front guide & seals":4,"Close the housing":18,"Base eye":7,"Rod eye":7,"Ring clevis":5,"Ready to install":96},
}
## Foot sources the left leg owns (its flange bolts and the main input harness).
const LEG_OWNED=["FA-605__001","H-36090__001","H-36090__002","H-36090__003","H-36090__004","W-36__021","W-36__022","W-36__023","W-36__024"]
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
	# Every foot source once: the installed pose sources plus the leg-owned ids are
	# exactly sources.json.
	var foot_sources: Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://assets/foot-fa02/sources.json")).sources
	var installed: Dictionary={}
	for owner in OWNERS:
		for sid in model.assemblies[owner].slots:
			var uid: String=model.assemblies[owner].slots[sid]
			if uid.is_empty() or model.assemblies.has(uid):continue
			installed[uid]=installed.get(uid,0)+1
	var covered: Dictionary=installed.duplicate()
	for uid in LEG_OWNED:covered[uid]=covered.get(uid,0)+1
	var stray: Array=covered.keys().filter(func(uid):return not foot_sources.has(uid))
	var missing: Array=foot_sources.keys().filter(func(uid):return not covered.has(uid))
	expect(stray.is_empty() and missing.is_empty() and covered.values().all(func(n):return n==1),
		"installed foot sources plus the leg-owned ones are sources.json, each once (%d installed; stray %s, missing %s)"%[installed.size(),str(stray.slice(0,3)),str(missing.slice(0,3))])
	# Every bolt slot waits on the washer slot of its own FA-02 stack.
	var split: Array=[]
	for owner in OWNERS:
		var definition: Dictionary=model.definitions.assemblies[model.assemblies[owner].definition]
		for sid in definition.slots:
			var bolt: String=str(definition.slots[sid].get("pose_source",""))
			if not foot_sources.has(bolt) or not bolt.substr(0,2) in ["H-","S-"]:continue
			var washers: Array=definition.slots[sid].requires.map(func(r):return str(definition.slots[r].get("pose_source","")))
			if not washers.has(str(foot_sources[bolt].partner)):split.append(owner+"/"+sid)
	expect(split.is_empty(),"every bolt and washer slot pair is one FA-02 stack "+str(split.slice(0,4)))
	# Page part lists keep their pre-switch lengths.
	var lengths: Array=[]
	for definition_id in PAGE_SLOTS:
		var now: Dictionary={}
		for page in model.definitions.assemblies[definition_id].manual:now[str(page.get("step",page.title))]=page.slots.size()
		if now!=PAGE_SLOTS[definition_id]:lengths.append(definition_id)
	expect(lengths.is_empty(),"page slot counts equal the pre-switch snapshot "+str(lengths))
	var empty: Array=[]
	for owner in OWNERS:
		for sid in model.assemblies[owner].slots:
			if str(model.assemblies[owner].slots[sid]).is_empty():empty.append(owner+"/"+sid)
	expect(empty.is_empty(),"no foot slot is left empty "+str(empty.slice(0,4)))
	expect(model.slot_definition("left_leg","main_input").pose_source=="FA-605__001","FA-605-L stays the left leg's main input harness")
	expect(model.milestone("foot","complete") and model.integrity_errors().is_empty(),"the walked foot is complete with valid ownership "+str(model.integrity_errors().slice(0,3)))
	expect(foot_content.parts.size()+135==foot_sources.size()-LEG_OWNED.size(),"the new stock plus the existing heel-pad and pitch identities is the whole foot")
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
	# The armour waits for the clamp beams to stand up: the Foot cradle's own
	# placement rule (a slot gate would hold the beams up for good once a shell
	# is on).
	for sid in ["FA-402__001","FA-401-L__001","FA-400__001","FA-403-L__001","FA-404-L__001"]:
		expect(foot_content.placement.armour.has("foot/"+sid) and not model.slot_definition("foot",sid).has("requires_state"),"armour "+sid+" is placed with the clamp beams up")
	var foot_def: Dictionary=model.definitions.assemblies[model.assemblies.foot.definition]
	var shell_page: Dictionary=foot_def.manual.filter(func(p):return p.get("step","")=="A01")[0]
	expect(shell_page.slots.all(func(sid):return foot_content.placement.armour.has("foot/"+sid)),"a shell's screws, washers and collars wait with it")
	var raise: Array=foot_def.manual.filter(func(p):return p.get("step","")=="R03")
	expect(raise.size()==1 and raise[0].objectives.size()==1 and raise[0].objectives[0].get("command","")=="beams:up" and foot_def.manual.find(raise[0])==foot_def.manual.find(shell_page)-1,"R03 raises the clamp beams just before the heel cover")
	expect(JSON.stringify(model.slot_definition("foot","toe_drive").get("requires_state",{})).contains("FA-220__006"),"the forefoot actuator needs the forefoot lever clevis")
	# The 08b forefoot stops bear on FA-106, not on FA-220-F (no lever): they follow the axle only.
	for sid in ["FA-230__005","FA-230__006"]:
		expect(not model.slot_definition("foot",sid).has("requires_state"),sid+" does not wait for the lever clevis")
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
