extends "res://tests/kit/harness.gd"
## Chapter order, step status and the tracked step against authored manuals.
class Crane extends "res://scripts/service_crane.gd":
	func _refresh() -> void:pass
const Progress = preload("res://scripts/manual_progress.gd")
## Only the held manual matters to the chapter list.
const OrientationStub = preload("res://tests/kit/orientation_stub.gd")
func _initialize() -> void:call_deferred("run")

func joined(lines: Array) -> String:
	var text := ""
	for line in lines:text += str(line)+" | "
	return text

func authored_entries(raw: Dictionary) -> Array:
	var entries: Array = []
	var chapters: Array = raw.get("chapters",[]) if raw.get("chapters") is Array else []
	for chapter in chapters:
		if not chapter is Dictionary:continue
		var steps: Array = chapter.get("steps",[]) if chapter.get("steps") is Array else []
		for entry in steps:entries.append(entry)
	var reference: Dictionary = raw.get("reference",{}) if raw.get("reference") is Dictionary else {}
	var reference_steps: Array = reference.get("steps",[]) if reference.get("steps") is Array else []
	for entry in reference_steps:entries.append(entry)
	return entries

func fit_slot(model, owner: String, sid: String) -> String:
	if not str(model.assemblies[owner].slots[sid]).is_empty():return ""
	var spec: Dictionary = model.slot_definition(owner,sid)
	var uid := str(spec.get("pose_source",""))
	if not model.items.has(uid) or not str(model.items[uid].owner).is_empty() or str(model.items[uid].kind) != str(spec.accepts):
		uid = ""
		for candidate in model.items:
			if str(model.items[candidate].kind) == str(spec.accepts) and str(model.items[candidate].owner).is_empty():
				uid = str(candidate)
				break
	if uid.is_empty():return "no "+str(spec.accepts)
	if str(model.definitions.parts[spec.accepts].get("carry_class","")) == "pocket":
		if str(model.items[uid].location) != "pocket":
			var moved = model.transfer(str(spec.accepts),"bin","pocket",uid)
			if str(moved).is_empty():return "pocket "+uid+" from "+str(model.items[uid].location)
	else:
		var carried := str(model.carry_item(uid))
		if not carried.is_empty():return carried
	var result: Dictionary = model.install(owner,sid,uid)
	return "" if result.ok else str(result.get("error",result))

func fit_slots(model, owner: String, slot_ids: Array) -> void:
	if str(model.assemblies[owner].location) == "loose":
		var moved := str(model.move_assembly(owner,"station:"+owner))
		expect(moved.is_empty(),"Station for "+owner+": "+moved)
	for sid in slot_ids:
		var error := fit_slot(model,owner,str(sid))
		expect(error.is_empty(),"Fill "+owner+"/"+str(sid)+": "+error)

## A page tracked on one of two identical builds stays that build's as its twin draws
## level and gets ahead; tracked before either is picked up, it goes to the one that is.
func twins(game, progress) -> void:
	var fit := func(build: String, page: int):fit_slots(game.model,build,progress._tracked_slots(progress._manual(build)[page]));progress.refresh()
	var shows := func(build: String, page: int) -> bool:
		var step: Dictionary = progress.tracked()
		return str(step.get("owner","")) == build and int(step.get("page",-1)) == page
	progress.pin("knee_1",0)
	expect(shows.call("knee_1",0),"the first cylinder's page is tracked")
	game.model.assemblies.knee_2.location = "station:prep1";progress.refresh()
	expect(shows.call("knee_2",0),"picked up for it, the other cylinder takes the page: "+str(progress.tracked().get("owner","")))
	game.model.assemblies.knee_1.location = "station:prep2"
	for page in 2:fit.call("knee_2",page)
	fit.call("knee_1",0)
	progress.pin("knee_1",1)
	expect(shows.call("knee_1",1),"the cylinder behind is tracked: "+str(progress.tracked().get("owner","")))
	progress.pin("knee_2",2)
	fit.call("knee_1",1);progress._claims.assign(["knee_1","knee_2"]);progress.refresh()
	expect(shows.call("knee_2",2),"its twin level with it, the tracked one stays: "+str(progress.tracked().get("owner","")))
	fit.call("knee_1",2)
	expect(shows.call("knee_2",2) and progress._bound["knee_1#2"] == "knee_1","its twin ahead, the tracked one stays: "+str(progress.tracked().get("owner","")))
	fit.call("knee_2",2)
	expect(not shows.call("knee_2",2) and progress.status("knee_2",2) == "done","its page done, the manual goes on")
	progress.unpin()

## Whichever of several alike builds is taken first is the one the manual goes on with, though a
## later chapter names it.
func taken_first(game, progress) -> void:
	var alike := {}
	for chapter in progress._data.chapters:
		if chapter.get("distinct",false):continue
		for entry in chapter.get("steps",[]):
			if int(entry[1]) == 0 and game.model.assemblies.has(str(entry[0])):alike.get_or_add(game.model.assemblies[str(entry[0])].definition,[]).append(str(entry[0]))
	var pairs := alike.values().filter(func(builds):return builds.size() > 1)
	expect(pairs.any(func(builds):return "booster_swirler_1" in builds) and pairs.any(func(builds):return "cyl_6" in builds),"alike builds of two chapters are found: "+str(pairs))
	for builds in pairs:
		game.model.assemblies[builds[-1]].location = "station:prep1";progress.refresh()
		expect(progress._bound.get(builds[0]+"#0") == builds[-1] and progress._bound.get(builds[-1]+"#0") != builds[-1],"%s, taken first, is the one built at %s's step: %s"%[builds[-1],builds[0],progress._bound.get(builds[0]+"#0")])
		game.model.assemblies[builds[-1]].location = "loose";progress.refresh()

func run() -> void:
	var game = preload("res://tests/kit/model_workshop.gd").new();root.add_child(game)
	expect(game.setup().is_empty(),"authored stock configures")
	var crane = Crane.new();game.add_child(crane);crane.game = game
	crane.equipment_id = "service_crane";game.equipment.register(crane)
	crane.tasks = preload("res://scripts/hangar_layout.gd").layout().crane.tasks
	crane.task = "shin";crane.uid = "LG-100__001";crane.config = {"spec":crane.tasks.shin}
	crane.END_IDS = ["a","b"]
	crane.endpoints = {"a":{"state":"stowed","point":""},"b":{"state":"stowed","point":""}}
	crane.station = "park";crane.raised = true;crane.motion = "";crane.moving = false
	var progress = Progress.new(game)
	taken_first(game,progress)
	var registry=JSON.parse_string(FileAccess.get_file_as_string("res://assets/manual-chapters.json")).procedures
	var registered: Dictionary={}
	for chapter in progress.chapters():
		for step in chapter.steps:
			var procedure=progress.procedure(step.owner,step.page)
			if procedure.is_empty():continue
			registered[procedure.id]=true
			var origin: Array=registry[procedure.id].first
			expect(procedure.repeat==(step.owner!=origin[0] or step.page!=origin[1]),str(step.title)+" repeats only after its registered first use")
			if procedure.repeat:expect(procedure.label.begins_with("Procedure: p.") and not procedure.step.is_empty(),str(step.title)+" links to its first-use page")
	expect(registered.size()==4 and registry.size()==4,"all four authored leg and gantry procedures resolve")
	# Fixture metadata only: no crane page or control changes are imported.
	var first_row: Dictionary=progress._order[0]
	var repeat_row: Dictionary=progress._order[1]
	first_row.definition["procedure"]="fixture"
	repeat_row.definition["procedure"]="fixture"
	progress._data["procedures"]={"fixture":{"title":"Operate the rig","machines":["leg_rail"],"first":[first_row.owner,first_row.page]}}
	var first=progress.procedure(first_row.owner,first_row.page)
	var repeat=progress.procedure(repeat_row.owner,repeat_row.page)
	expect(not first.repeat and repeat.repeat and repeat.number==1 and repeat.step.owner==first_row.owner and repeat.step.page==first_row.page,"repeat links to the first chapter page")
	expect(repeat.label=="Procedure: p.1 — Operate the rig","procedure label includes a stable page number and title")
	var before=progress.evaluation(repeat_row.owner,repeat_row.page).duplicate(true)
	progress.pin(repeat_row.owner,repeat_row.page)
	progress.procedure(repeat_row.owner,repeat_row.page);progress.refresh()
	expect(before==progress.evaluation(repeat_row.owner,repeat_row.page),"procedure lookup and tracking cannot complete physical work")
	progress.unpin()
	first_row.definition.erase("procedure");repeat_row.definition.erase("procedure")
	progress._data.erase("procedures")
	expect(progress.procedure(repeat_row.owner,repeat_row.page).is_empty(),"unregistered procedure leaves the full tutorial visible")
	var seen: Dictionary = {}
	var dupes: Array[String] = []
	var bad: Array[String] = []
	var listed: Array = []
	for chapter in progress.chapters():
		for step in chapter.steps:listed.append(step)
	for step in progress.reference_steps():listed.append(step)
	# The orientation manual's chapter shows only while that book is held.
	var book = OrientationStub.new();game.add_child(book);game.equipment.register(book)
	expect(progress.chapters().size()==1 and progress.chapters()[0].id=="orientation","holding the orientation manual shows only its chapter")
	# Its story chapter comes first in the book and is never tracked.
	var contents: Array=progress.contents()
	expect(contents.map(func(chapter):return chapter.id)==["welcome","orientation"] and contents[0].story.map(func(page):return page.title)==["Welcome","The FAB-1"],"the book reads Welcome, The FAB-1, then Orientation: "+str(contents.map(func(chapter):return chapter.id)))
	expect(progress.first_story()=={"chapter":"welcome","page":0},"the book opens at its Welcome page")
	expect(progress.chapters()[0].steps.map(func(step):return step.title)==["Basic movement","Build the drive cog","Fit the drive cog"],"the orientation chapter has three tracked steps")
	progress.refresh()
	# This model fixture supplies the cog already seated, so "Fit the drive cog" is in
	# progress and tracked first; orientation_test checks Basic movement in the real room.
	var tracked_title := str(progress.tracked().get("title",""))
	expect(tracked_title in ["Basic movement","Build the drive cog","Fit the drive cog"] and progress.status("door_lock",0)!="done","a story page is never tracked, and Basic movement is not done untouched: "+tracked_title)
	for chapter in progress.chapters():
		for step in chapter.steps:listed.append(step)
	book.manual = "none"
	expect(progress.chapters().is_empty() and progress.contents().is_empty(),"holding no manual shows no chapter")
	book.manual = "robot"
	progress.refresh()
	# The Human Manual opens with its own story chapter, never tracked.
	var human: Array=progress.contents()
	expect(human[0].id=="read_this_first" and human[0].story.map(func(page):return page.title)==["Do Not Panic","How to Use This Manual"] and progress.chapters().all(func(chapter):return chapter.id!="read_this_first"),"the Human Manual reads FAB-1 Failure Protocol, untracked, before its steps")
	expect(progress.first_story()=={"chapter":"read_this_first","page":0},"the Human Manual opens at its first story page")
	for step in listed:
		var owner := str(step.owner)
		var page := int(step.page)
		var key := owner+":"+str(page)
		if seen.has(key):dupes.append(key)
		seen[key] = true
		var manual: Array = game.model.definitions.assemblies[game.model.assemblies[owner].definition].get("manual",[])
		if page < 0 or page >= manual.size() or manual[page] != step.definition:bad.append(key+" "+str(step.title))
	var raw = JSON.parse_string(FileAccess.get_file_as_string("res://assets/manual-chapters.json"))
	var unresolved: Array[String] = []
	for entry in authored_entries(raw):
		var key := str(entry[0])+":"+str(int(entry[1]))
		if not seen.has(key):unresolved.append(key)
	expect(dupes.is_empty() and bad.is_empty() and unresolved.is_empty(),"every chapter step references an existing page once; dupes "+joined(dupes)+" bad "+joined(bad)+" unresolved "+joined(unresolved))
	var skip: Dictionary = {}
	for build in game.leg_content.builds:
		if build.has("prepared"):skip[build.id]=true
	var branches = game.leg_content.get("prepared_branches",{})
	if branches is Dictionary:
		for id in branches:
			skip[str(id)] = true
			var value = branches[id]
			if value is Array:
				for item in value:skip[str(item)] = true
			elif value is String:skip[value] = true
	var covered: Dictionary = {}
	for step in listed:
		covered[str(step.owner)+":"+str(int(step.page))] = true
	var missing: Array[String] = []
	for owner in game.model.assemblies:
		if skip.has(str(owner)):continue
		var definition: Dictionary = game.model.definitions.assemblies[game.model.assemblies[owner].definition]
		var manual: Array = definition.get("manual",[]) if definition.get("manual") is Array else []
		for index in manual.size():
			var step_page = manual[index]
			if not step_page is Dictionary:continue
			var view := str(step_page.get("view",""))
			if view != "components" and view != "prepare" and view != "install":continue
			var key := str(owner)+":"+str(index)
			if covered.has(key):continue
			missing.append("[%s,%d,%s]"%[str(owner),index,str(step_page.get("title",""))])
	expect(missing.is_empty(),"pages missing from chapters and reference: "+joined(missing))
	# The frame-up foot starts on the foot rig with its outer rear rail.
	var first_step := "Outer rear rail"
	var tracked: Dictionary = progress.tracked()
	expect(str(tracked.get("title","")) == first_step,"tracked starts at "+first_step+", got "+str(tracked.get("title","")))
	expect(progress.status("foot",0) == "ready","the first foot-frame step is ready, got "+progress.status("foot",0))
	expect(progress.status("pitch",0) == "locked","the pitch actuator waits for the foot frame chapter, got "+progress.status("pitch",0))
	var unlocked: Array[String] = []
	for chapter in progress.chapters():
		var title := str(chapter.title)
		if title != "Hip assembly delivery" and title != "Left-leg construction":continue
		for step in chapter.steps:
			var state := progress.status(str(step.owner),int(step.page))
			if state != "locked":unlocked.append(title+" / "+str(step.title)+"="+state)
	expect(unlocked.is_empty(),"Hip assembly delivery and left-leg steps are locked: "+joined(unlocked))
	var others := 0
	for chapter in progress.chapters():
		for step in chapter.steps:
			var state := progress.status(str(step.owner),int(step.page))
			if state in ["ready","in_progress"] and not (str(step.owner) == str(tracked.owner) and int(step.page) == int(tracked.page)):others += 1
	expect(others >= 2,"other ready steps, got "+str(others))
	# Fitting the outer rail finishes the first step; the inner rail is next.
	game.model.assemblies.foot.location="support:foot_jig"
	fit_slots(game.model,"foot",["FA-100__001"])
	progress.refresh()
	tracked = progress.tracked()
	expect(progress.status("foot",0) == "done" and str(tracked.get("owner","")) == "foot" and int(tracked.get("page",-1)) == 1,"the outer rail completes step one and tracks the inner rail, got "+str(tracked.get("title","")))
	progress.pin("forefoot",0)
	progress.refresh()
	tracked = progress.tracked()
	expect(str(tracked.get("owner","")) == "forefoot" and int(tracked.get("page",-1)) == 0,"pin tracks the forefoot rail page, got "+str(tracked.get("owner",""))+" "+str(tracked.get("page","")))
	progress.unpin()
	tracked = progress.tracked()
	expect(str(tracked.get("owner","")) == "foot" and int(tracked.get("page",-1)) == 1,"unpin returns to the inner rail, got "+str(tracked.get("title","")))
	var kind := str(game.model.slot_definition("foot","FA-100__002").get("accepts",""))
	var found: Dictionary = progress.step_for_part(kind)
	expect(str(found.get("owner","")) == "foot" and str(found.get("title","")) == "Inner rear rail","the inner rail's kind finds its step, got "+str(found.get("owner",""))+" "+str(found.get("title","")))
	expect(progress.step_for_part("not-a-part").is_empty(),"unknown kind has no step")
	# Change-driven updates: no refresh() calls from here on. Earlier fits queued
	# one update; let it run before counting.
	await process_frame
	var updates := [0]
	progress.updated.connect(func():updates[0] += 1)
	await process_frame
	await process_frame
	expect(updates[0] == 0,"quiet frames do not recompute the manual, got "+str(updates[0]))
	fit_slots(game.model,"foot",["FA-100__002"])
	await process_frame
	expect(updates[0] == 1 and progress.status("foot",1) == "done","fitting parts updates the manual once by the next frame, got "+str(updates[0])+" "+progress.status("foot",1))
	game.equipment.manual_state_changed.emit()
	await process_frame
	expect(updates[0] == 2,"a machine state change updates the manual, got "+str(updates[0]))
	twins(game,progress)
	var passed = checks.all(func(check):return check.passed)
	print("MANUAL_PROGRESS ","PASS " if passed else "FAIL ",checks.size()," checks")
	game.free();quit(0 if passed else 1)
