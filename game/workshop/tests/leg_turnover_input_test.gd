extends "res://tests/kit/rig_input_section.gd"
const Roundtrip=preload("res://tests/kit/save_roundtrip.gd")
const Save=preload("res://scripts/workshop_save.gd")
const PATH="user://leg-turnover-input-test.json"
## The left leg turned rear up and brought back by the player's own controls
## (design/legs/turnover.md), from the left_leg_dock boundary: the hip clamp's
## wheel, the leg clamps' handle, the foot clamp lift's chain, the roll ring and
## the walkway levers, each worked by real input from its stand, stop to stop.
## On the way: what each refuses, the leg in view with the hand on the control, a
## player on a walkway holding the roll, and saves with the leg up and rolled.
## While a machine only travels, it runs at `pace` 4 (rig_input_section.gd). Mechanical evidence only.

## The workshop saved to a file and loaded into a new one, where the leg is now.
func reload(what: String) -> void:
	await step_off();await frames(8)
	game.save.path=PATH
	var error: String=game.save.save_now()
	expect(error.is_empty(),what+" saves: "+error)
	var saved: Dictionary=Roundtrip.state(game)
	game.free();await frames(2)
	Save.notice=""
	game=await boot_workshop("",8,{"save_path":PATH})
	stages=Stages.new(game);driver=PlayerDriver.new(game)
	rail=game.equipment.get_equipment("leg_rail");carrier=game.equipment.get_equipment("foot_carrier")
	saved.poses.erase("sole_pallet")
	var differences: Array=Roundtrip.differences(saved,Roundtrip.state(game))
	expect(game.restored_save and differences.is_empty() and game.model.integrity_errors().is_empty(),what+" loads as it was: "+Save.notice+" "+"; ".join(differences))
	DirAccess.remove_absolute(ProjectSettings.globalize_path(PATH))

## Anyone on a LOW walkway holds the roll or is clear of it, wherever they
## stand along the leg; nothing else stands in its way, braces on.
func roll_passes_walkways() -> void:
	var g: Dictionary=rail.spec.galleries;var sole: float=float(rail.spec.home_z)-float(rail.spec.holder.trunnion.y)
	var stops: Dictionary={};var on_deck:=0
	for side in [-1.0,1.0]:
		for along in [3.2,4.6,6.2]:
			for x in [1.95]:
				driver.stage_pose("on a walkway beside the leg",Vector3(float(rail.spec.station_x)+side*x,float(g.heights[1])+.05,sole+along));await frames(12)
				if absf(game.player.global_position.y-float(g.heights[1]))<.1:on_deck+=1
				var a: Dictionary=rail._state();a.roll_deg=0.0
				for k in 18:
					var b: Dictionary=a.duplicate();b.roll_deg=(k+1)*10.0
					var error: String=rail.motion_error(a,b)
					if not error.is_empty():
						stops["%s %.1f along, %.1f out, feet %.2f"%["left" if side<0 else "right",along,x,game.player.global_position.y]]="%d: %s"%[k*10,error];break
					a=b
	print("TURNOVER walkway: ",on_deck," places on deck, stops ",stops)
	expect(stops.values().all(func(why):return str(why).contains("Step out")),"the roll waits only for a person: "+str(stops))
	await step_off()

func run() -> void:
	if not await begin("left_leg_dock"):finish("LEG_TURNOVER_INPUT");return
	pace=4
	print("TURNOVER start ",rail.capture())
	# Before the hip clamp holds the leg: what each control asks for.
	await refused(rail,"kit:roll","Close the hip clamp first.","hip clamp parked: the ring")
	await refused(rail,"kit:lift","Close the hip clamp first.","hip clamp parked: the chain")
	if not await whole_wheel(1,"hip clamp closed"):finish("LEG_TURNOVER_INPUT");return
	await refused(rail,"kit:lift","Release the leg clamps first.","leg clamps closed: the chain")
	await refused(rail,"kit:table","Open the hip clamp and pull back the foot clamp first.","hip clamp closed: the table lever")
	expect(rail.kit_error("hip",-1).is_empty(),"closed, the hip clamp opens again at once: "+rail.kit_error("hip",-1))
	if not await clamps("clamps_left","leg clamps open","Release",-1):finish("LEG_TURNOVER_INPUT");return
	await refused(rail,"kit:hip","Close the leg clamps first.","leg on both ends: the wheel")
	await refused(rail,"kit:roll","Raise the leg fully with the foot clamp lift first.","leg low: the ring")
	if not await whole_chain(1,"leg raised"):finish("LEG_TURNOVER_INPUT");return
	await reload("leg raised")
	for side in ["l","r"]:expect(rail.kit_error("walkway_"+side,3)=="Roll the leg rear up first.","front up: walkway "+side+" stays off HIGH: "+rail.kit_error("walkway_"+side,3))
	if not await walkways(1,"walkways low"):finish("LEG_TURNOVER_INPUT");return
	await roll_passes_walkways()
	if not await whole_roll(1,"rolled rear up"):finish("LEG_TURNOVER_INPUT");return
	await refused(rail,"kit:lift","Roll the leg front up first.","rear up: the chain")
	await refused(rail,"kit:clamps_left","Roll the leg front up first.","rear up: the leg clamps")
	if not await walkways(2,"walkways high"):finish("LEG_TURNOVER_INPUT");return
	await refused(rail,"kit:roll","Lower the walkways from HIGH first.","walkways high: the ring")
	await reload("walkways high")
	if not await walkways(1,"walkways low again"):finish("LEG_TURNOVER_INPUT");return
	if not await whole_roll(-1,"rolled front up"):finish("LEG_TURNOVER_INPUT");return
	if not await whole_chain(-1,"leg lowered"):finish("LEG_TURNOVER_INPUT");return
	if not await clamps("clamps_left","leg clamps closed","Close"):finish("LEG_TURNOVER_INPUT");return
	if not await whole_wheel(-1,"hip clamp open for the dock"):finish("LEG_TURNOVER_INPUT");return
	# Back where it began: the foot clamp and the table go on to the dock.
	if await slide(rail,"clamp",float(rail.spec.tailstock.quill.hold)/float(rail.spec.tailstock.quill.engaged)-.1,"foot clamp back","Pull",240):await settle(rail)
	expect(rail.kit_error("table",3).is_empty(),"after the whole cycle the table goes to the hip: "+rail.kit_error("table",3))
	finish("LEG_TURNOVER_INPUT")
