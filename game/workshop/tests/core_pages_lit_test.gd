extends "res://tests/kit/crane_ride_check.gd"
## The core's delivery pages played from the console and the rig's INSERT button,
## asking the game's own guidance on every frame what it lights: each objective
## has a control or a target lit from its first frame to its last, in motion, after
## a reload and with the clamps in the way. Prints one row per objective.
const Roundtrip = preload("res://tests/kit/save_roundtrip.gd")
const PATH = "user://core_pages_lit_save.json"
var rows: Dictionary = {}
var order: Array = []
var sampling := false
var guide: Node
var supports: Node
var lid: Node

func run() -> void:
	if not await begin("core"):return
	bind()
	guide=game.equipment.get_equipment("core_guide");supports=game.equipment.get_equipment("module_supports");lid=game.equipment.get_equipment("core_clamps")
	process_frame.connect(_sample)
	sampling=true
	await insert()
	var error: String=stages.gantry_front("upper",true)
	expect(error.is_empty(),"setup: the upper gantry is open: "+error)
	if await ride_route("core_store",NAN,Vector3(3.0,0,0)):
		await clamps_in_the_way()
		if await ride_core():await bolts()
	sampling=false
	table()
	expect(order.size()>=15,"every objective of the three pages was played: %d"%order.size())
	finish_as("CORE_PAGES_LIT")

func step() -> Dictionary:
	var tracked: Dictionary=game.manual_progress.tracked()
	if tracked.is_empty():return {}
	var at: Dictionary=game.manual_progress.evaluation(str(tracked.owner),int(tracked.page))
	return {"key":"%s %d.%d"%[tracked.owner,int(tracked.page),int(at.get("current",-1))],"tracked":tracked}

## What is lit this frame, as the guidance has it.
func _sample() -> void:
	if not sampling or not is_instance_valid(game) or game.paused:return
	var cue=game.manual_control_guidance
	var now:=step()
	if now.is_empty() or cue.objective.is_empty() or not is_instance_valid(cue.machine):return
	var row_key: String=now.key+" "+str(cue.objective.get("command",cue.objective.get("slot","")))
	if not rows.has(row_key):
		rows[row_key]={"frames":0,"control":0,"target":0,"green":0,"dark":0,"names":{},"dark_when":{}};order.append(row_key)
	var row: Dictionary=rows[row_key];row.frames+=1
	var entries: Array=cue.machine.manual_control_entries(cue.objective)
	entries.append_array(cue._performing_entries())
	var held: Dictionary=game.desktop_input.held_control()
	var target: bool=cue.machine.manual_target(cue.objective)!=null
	if not entries.is_empty():
		row.control+=1
		for entry in entries:row.names[str(entry.get("label",entry.action)).get_slice(":",0)]=true
	if target:
		row.target+=1
		if ride.ghost.visible and ride.ghost_ready:row.green+=1
	if entries.is_empty() and not target and held.is_empty():
		row.dark+=1
		row.dark_when["%s phase=%s station=%s motion=%s att=%d"%[row_key,ride.phase,crane.station,crane.motion,crane.attached_count()]]=int(row.dark_when.get("%s phase=%s station=%s motion=%s att=%d"%[row_key,ride.phase,crane.station,crane.motion,crane.attached_count()],0))+1

func table() -> void:
	for key in order:
		var row: Dictionary=rows[key]
		print("LIT ",key," | frames ",row.frames," | control ",row.control," ",row.names.keys()," | target ",row.target," | green ",row.green," | dark ",row.dark," ",row.dark_when)
		if key.begins_with("chest 1") or key.begins_with("chest 2") or key.begins_with("chest 3"):expect(row.dark<=2,key+" is lit throughout: dark %d of %d frames"%[row.dark,row.frames])

func insert_entry() -> Dictionary:
	for entry in supports.controls():
		if entry.get("cycle_templates",false):return entry
	return {}

func insert() -> void:
	await frames(10)
	expect(supports.manual_control_entries({"op":"operate","command":"template:core"}).size()==1,"INSERT is cued for the core's inserts")
	driver.stage_aim("a step back from INSERT",insert_entry().point,Vector3(-2.2,.05,12.0));await frames(6)
	expect(game.manual_control_guidance.visible_controls.has(insert_entry().node),"and glows")
	driver.stage_aim("in front of INSERT",insert_entry().point,Vector3(-1.05,.05,12.0));await frames(4)
	driver.tap(KEY_E);await frames(6)
	expect(supports.template=="core","E fits them")
	await reloaded()

## Saved with the clamps left part-way, the workshop loads as it was and still lights the page.
func reloaded() -> void:
	sampling=false
	lid.swing=.4;lid._pose();await frames(4)
	game.save.path=PATH
	var error: String=game.save.save_now()
	expect(error.is_empty(),"the clamps save part-way: "+error)
	var before: Dictionary=Roundtrip.state(game)
	var loaded: Node=await Roundtrip.boot_isolated(self,PATH)
	var differences: Array=Roundtrip.differences(before,Roundtrip.state(loaded))
	expect(loaded.restored_save and differences.is_empty() and is_equal_approx(loaded.equipment.get_equipment("core_clamps").swing,.4),"and load as they were: "+"; ".join(differences))
	await frames(4)
	var cue=loaded.manual_control_guidance;cue.refresh()
	expect(is_instance_valid(cue.machine) and not cue.machine.manual_control_entries(cue.objective).is_empty(),"after loading, the page's control is still lit: "+str(cue.objective.get("command","")))
	loaded.get_parent().free();DirAccess.remove_absolute(ProjectSettings.globalize_path(PATH))
	lid.swing=1.0;lid._pose();await frames(4);sampling=true

## The clamps left over the rig: the crane's refusal lights what to work.
func clamps_in_the_way() -> void:
	lid.swing=.4;lid._pose()
	expect(crane._ready_error("core")==lid.ASIDE_FIRST,"left over the core the clamps hold the crane")
	expect(lid.refusal_controls(crane._ready_error("core")).size()==1,"and that refusal lights their grip")
	lid.swing=1.0;lid.lift=.5;lid._pose()
	expect(lid.refusal_controls(crane._ready_error("core")).size()==1,"down, it lights Up")
	lid.lift=1.0;lid._pose();await frames(2)

## The flights between are placed, not steered: only their ends are the page's.
func fly_legs(legs: Array, _label: String) -> bool:
	for leg in legs:
		if crane._crane_owned():
			ride.load_frame=Transform3D(crane.route[crane.route.size()-3].basis,leg[0]);crane._refresh()
		else:
			ride.hook=leg[0];ride._pose()
		ride.velocity=Vector3.ZERO
		await board();await frames(4)
	return true

## The core's trip meets a closed upper gantry once the magnets are on.
func engage(label: String) -> bool:
	if not await super(label):return false
	if crane.task=="core":
		var error: String=stages.gantry_front("upper",false)
		await frames(12)
		if error.is_empty():error=stages.gantry_front("upper",true)
		expect(error.is_empty(),"setup: the upper gantry closes and opens again: "+error)
	return true

func ride_core() -> bool:
	return await ride_route("core",NAN,Vector3.ZERO,21.0)

func bolts() -> void:
	for action in ["bolt:0","bolt:1","bolt:2","bolt:3","connection"]:
		await frames(4)
		var error: String=stages.command(guide,action)
		expect(error.is_empty(),action+": "+error)
	await frames(4)
	expect(guide.secured(),"the core is bolted and connected")
