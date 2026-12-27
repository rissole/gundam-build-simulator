extends "res://tests/knee_feed_input_test.gd"
## V12 and V09. Carry the harness and guard on successive rides. Keep
## the trunk fitted as the shin crossover replaces the parked hank.
func run() -> void:
	await harness_and_guard()
	preload("res://scripts/workshop_save.gd").delete(PATH)
	finish_as("KNEE_HARNESS_INPUT")

func deployed(lines: Node) -> bool:
	var trunks: Array=lines.game.runtime.node(LEG).get_children().filter(func(node):return node.get_meta("slot_id","")=="harness")
	if trunks.size()!=1 or not str(trunks[0].get_meta("visual_model","")).ends_with(".trunk"):return false
	return not lines.branches.hank.visible and lines.branches.x.visible and lines.branches.ign_u_wait.visible and lines.branches.size()==3

func harness_and_guard() -> void:
	if not await clamps_done():return
	stages._fill(LEG,["crossover_feed"])
	var lines:=couplings()
	expect(lines.branches.hank.visible and not lines.branches.x.visible and not lines.branches.ign_u_wait.visible,"only the hank shows beside the fitted trunk")
	expect(game.equipment.slot_state_error(LEG,"crossover_harness")=="Tighten the thigh feed nut first.","no harness over a loose feed nut")
	var error: String=stages._join_couplings(LEG)
	expect(error.is_empty() and asks("crossover_feed")=="done","feed nuts all tight before the crossover: "+error)
	game.manual_progress.pin(LEG,game.runtime.definition(LEG).manual.find_custom(func(page):return page.get("step_id")=="V12"))
	await frames(3)
	var lit:=lights()
	expect(lit.shelves==["lg-511"] and lit.levers.is_empty(),"empty hands light only the harness shelf: %s"%lit)
	if not await ridden("crossover_harness","lg-511","l"):return
	expect(deployed(lines) and filled("harness"),"the trunk stays fitted and the igniter waits beside the connected branch")
	expect(asks("inner_hoses")=="done" and asks("crossover_harness")=="crossover_collars","the inner hoses stay done and the harness needs both collars")
	expect(not lines.request("shin_feed_nut_1").is_empty() and lines.made.shin_feed_nut_1,"no loosening the feed nuts under the harness")
	expect(game.equipment.slot_state_error(LEG,"cable_guard")=="Turn the thigh harness collar first.","no guard over an open collar")
	lit=lights()
	expect(lit.levers==["line_couplings thigh_collar","line_couplings shin_collar"],"both loose collars light: %s"%lit)
	if not await worked("thigh_collar"):return
	if not await worked("thigh_collar",false) or not await worked("thigh_collar"):return
	await saved([2,1],func(loaded):
		var saved_lines=loaded.equipment.get_equipment("line_couplings")
		return deployed(saved_lines) and saved_lines.made.thigh_collar and not saved_lines.made.shin_collar,"harness deployed with just the thigh collar turned")
	lit=lights()
	expect(lit.levers==["line_couplings shin_collar"],"only the open collar lights: %s"%lit)
	if not await worked("shin_collar"):return
	if not await down("crossover_harness","l"):return
	expect(asks("crossover_harness")=="done","the harness stays done with the walkway down")
	game.manual_progress.pin(LEG,game.runtime.definition(LEG).manual.find_custom(func(page):return page.get("step_id")=="V09"))
	await frames(3)
	lit=lights()
	expect(lit.shelves==["lg-230","w-12","lg-h12230"] and lit.levers.is_empty(),"the guard and both kinds of fastener light before the lever: %s"%lit)
	if not await pocketed("lg-h12230",6) or not await pocketed("w-12",mini(AssemblyModel.STACK_LIMIT,game.model.count_at("w-12","bin"))):return
	if not await ridden("cable_guard","lg-230","r"):return
	expect(asks("crossover_feed")=="done","the raised walkway leaves the earlier feed page complete")
	expect(not lines.request("thigh_collar").is_empty() and lines.made.thigh_collar,"no undoing a collar under the guard")
	var invalid: Dictionary=lines.capture();invalid.made.thigh_collar=false
	expect(not lines.validate(invalid).is_empty(),"a save with an unreachable loose joint is refused")
	var bolt: String=game.model.find_item("lg-h12230","pocket")
	expect(not game.model.placement_error(LEG,"cable_guard/bolt_1",bolt).is_empty(),"the bolt needs its washer first")
	if not await guard_holes([1,2,3]):return
	await saved([1,2],func(loaded):
		var slots: Dictionary=loaded.model.assemblies[LEG].slots
		return deployed(loaded.equipment.get_equipment("line_couplings")) and not slots["cable_guard/bolt_3"].is_empty() and slots["cable_guard/bolt_4"].is_empty(),"guard fitted, three bolts in")
	if not await guard_holes([4,5,6]):return
	if not await down("cable_guard","r"):return
	expect(asks("cable_guard")=="done" and game.model.milestone(LEG,"cable_guard_secured") and game.model.integrity_errors().is_empty(),"all six bolts in and both walkways down")

## Use only the two stacks actually fetched. The far knee hole has
## seven stands in reach at 10 cm spacing. Every one must show it.
func guard_holes(holes: Array) -> bool:
	for n in holes:
		for part in [["washer","w-12"],["bolt","lg-h12230"]]:
			var sid := "cable_guard/%s_%d"%[part[0],n]
			driver.select_kind(part[1]);await frames(2)
			if not await walked_fit(sid,maxi(7,floor_places(sid).size()) if n==4 else 10):return false
	return true
