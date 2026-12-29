extends "res://tests/kit/crane_ride_check.gd"
## The core's delivery pages played from the rig's INSERT button, which the shell's
## first page asks for, and the console, asking the game's own guidance on every frame what it lights: each objective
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
	if not await begin("core_shell"):return
	bind()
	guide=game.equipment.get_equipment("core_guide");supports=game.equipment.get_equipment("module_supports");lid=game.equipment.get_equipment("core_clamps")
	process_frame.connect(_sample)
	sampling=true
	await insert()
	await shell_and_coils()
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
	# The rail's own trip to the saddles: its shelf, then the saddles.
	if not game.manual_placement_guidance.machine_load(now.tracked).is_empty():target=not game.manual_placement_guidance.pickup_sources().is_empty() or not game.manual_placement_guidance.placements().is_empty()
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
		if ["power_core 0","chest 1","chest 2","chest 3"].any(func(page):return key.begins_with(page)):expect(row.dark<=2,key+" is lit throughout: dark %d of %d frames"%[row.dark,row.frames])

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

## Setup: the shell and the coils built by hand (core_shell_input_test, coil_*_input_test).
## The manual then asks for the core, with INSERT's work already done.
func shell_and_coils() -> void:
	await frames(10)
	expect(rows.has("power_core 0.1 load"),"with the inserts on, the manual asks for the narrow keel rail: "+str(order))
	sampling=false
	for stage in ["core_shell","core_coils","core_door","core_heart","core_close"]:
		var error: String=await stages.complete(stage)
		expect(error.is_empty(),"setup: "+stage+": "+error)
	await frames(10)
	var now:=step()
	expect(not now.is_empty() and now.tracked.owner=="chest" and int(now.tracked.page)==1 and game.manual_control_guidance.objective.get("command","")=="ride_call","then for the core, by the crane's console: %s %s"%[now.get("key",""),game.manual_control_guidance.objective.get("command","")])
	sampling=true

## Saved with the clamps left part-way over the core, the workshop loads as it was and still lights them.
func reloaded() -> void:
	sampling=false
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
	expect(cue.machine==loaded.equipment.get_equipment("core_clamps"),"and that is the clamps")
	loaded.get_parent().free();DirAccess.remove_absolute(ProjectSettings.globalize_path(PATH))
	sampling=true

## The clamps left over the core on its rig: the page cues them before the crane.
## A rider who goes anyway sees no green, and held C is refused with what to work lit.
func clamps_in_the_way() -> void:
	var cue=game.manual_control_guidance
	for at in [[.5,0.0,"kit:up"],[1.0,.4,"kit:bar"]]:
		lid.lift=at[0];lid.swing=at[1];lid._pose()
		driver.stage_pose("by the lid clamps",lid.STAND);driver.look(lid.kit.grip_point(str(at[2]).trim_prefix("kit:")));await frames(6)
		var cued: Array=cue.machine.manual_control_entries(cue.objective).map(func(entry):return entry.action) if is_instance_valid(cue.machine) else []
		expect(cue.machine==lid and cued==[at[2]] and lid.ghost.visible,"the page asks for the clamps, by %s: %s"%[at[2],cued])
		expect(game.manual_cue_marker.pointed==lid._entry(at[2])[0].point,"and the arrow is on it, not on the clamps' ghost: "+str(game.manual_cue_marker.pointed))
	await reloaded()
	expect((await teleport_to_crane()).is_empty(),"the console still takes a rider up")
	var beside_console: Vector3=ride.hook
	await board();ride.request("operate")
	ride.hook=ride._pickup_beam().origin+Vector3.UP*.4;ride._pose();ride.velocity=Vector3.ZERO
	await board();await frames(4)
	expect(ride.in_pickup_zone() and ride.ghost.visible and not ride.ghost_ready,"over the clamped core the target isn't green")
	await hold_key(KEY_C,func():return not ride.blocked_reason.is_empty(),60)
	game.scripted_controls[KEY_C]=true;await frames(3)
	expect(ride.blocked_reason==lid.ASIDE_FIRST and not ride.docked(),"held C is refused: "+ride.blocked_reason)
	expect(cue.lit_reason==lid.ASIDE_FIRST and cue.lit_left>0.0 and (cue.marked==lid._entry("kit:bar")[0].node or cue.visible_controls.has(lid._entry("kit:bar")[0].node)),"and the clamps' grip is what lights: "+cue.lit_reason)
	game.scripted_controls[KEY_C]=false
	lid.swing=1.0;lid._pose();await board();await frames(14)
	expect(ride.ghost_ready,"with the clamps aside it turns green")
	ride.hook=beside_console;ride._pose();await board();ride.controls_ui.shut();await frames(2)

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
