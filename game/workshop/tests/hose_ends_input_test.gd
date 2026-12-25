extends "res://tests/manifold_input_test.gd"
## The knee cylinders' hose ends and sensor leads on the live game, by real input, from the floor
## under the knee, the leg front up in its clamps: each in plain sight, pushed on with E. What the
## inner thigh plate says until all are on; one pulled off and pushed on again.

func run() -> void:
	await ends()
	finish_as("HOSE_ENDS_INPUT")

func ends() -> void:
	if not await start("left_leg_build"):return
	bind();driver=PlayerDriver.new(game);pace=4
	if not dock(carrier) or not await supplied(["shin","fork","spar"]) or not knee_done():return
	stages._fill(LEG,["propellant_pipes","hydraulic_pipes","thigh_harness","inner_hoses"]+stages._slots(LEG,["outer_front_stay","inner_front_stay"]))
	var error: String=stages._join_couplings(LEG)
	var lines:=couplings()
	expect(error.is_empty() and lines.open_error(LEG)=="Push on the outer hose end first.","supplied rear up: every nut and the collar, no end or lead: %s, %s"%[error,lines.open_error(LEG)])
	# Undo with the inner hoses fitted last: it names an end that can come off as the leg lies, or what the rig has to do first.
	lines.made.inner_end_1=true
	expect(undo_says("inner_hoses")=="Loosen the inner hose nut first.","rear up, undo names the nut: "+undo_says("inner_hoses"))
	for id in ["inner_nut_1","inner_nut_2"]:lines.made[id]=false
	expect(undo_says("inner_hoses")==rail.lower_next() and not rail.lower_next().is_empty(),"rear up, a hose end still on waits for the leg front up: "+undo_says("inner_hoses"))
	for id in ["inner_nut_1","inner_nut_2"]:lines.made[id]=true
	lines.made.inner_end_1=false
	if error.is_empty():error=stages.turn_front_up(rail)
	if error.is_empty():error=stages.back_to_clamps(rail)
	expect(error.is_empty() and rail.roll_deg==0 and rail.roll_height_m==0,"and turned front up: "+error)
	if not error.is_empty():return
	expect(page_asks("Hose ends and sensor leads")=="hose_ends" and game.equipment.slot_state_error(LEG,"inner_cheek")=="Push on the outer hose end first.","the page asks for the hose ends, and so does the inner plate: "+game.equipment.slot_state_error(LEG,"inner_cheek"))
	driver.stage_pose("on the floor beside the knee",Vector3(rail.index_x+1.6,.1,15.6));await frames(8)
	await look_again()
	for id in ["outer_end_1","outer_end_2","inner_end_1","inner_end_2"]:
		if not await worked(id):return
	expect(page_asks("Hose ends and sensor leads")=="sensor_leads" and game.equipment.slot_state_error(LEG,"inner_cheek")=="Plug in the outer sensor lead first.","then for the leads: "+game.equipment.slot_state_error(LEG,"inner_cheek"))
	if not await worked("outer_lead") or not await worked("inner_lead"):return
	expect(page_asks("Hose ends and sensor leads")=="done" and game.equipment.slot_state_error(LEG,"inner_cheek").is_empty(),"all on, the page is done and the plate no longer waits for them: "+game.equipment.slot_state_error(LEG,"inner_cheek"))
	if not await worked("inner_end_2",false) or not await worked("inner_end_2"):return
	expect(lines.action_error("inner_nut_1")=="Close the hip clamp first.","the nuts wait for the leg rear up, from the first thing that takes: "+lines.action_error("inner_nut_1"))
	expect(undo_says("inner_hoses")=="Pull off the inner hose end first.","front up, undo names the hose end: "+undo_says("inner_hoses"))
	lines.made.inner_nut_1=false
	expect(game.equipment.slot_state_error(LEG,"inner_cheek")=="Close the hip clamp first.","front up with a nut loose, the inner plate asks for the way back to it: "+game.equipment.slot_state_error(LEG,"inner_cheek"))
	lines.made.inner_nut_1=true

func undo_says(slot: String) -> String:
	var history: Array=game.model.assemblies[LEG].history
	history.append({"slot":slot})
	var said: String=couplings().undo(LEG).error
	history.pop_back()
	return said

func page_asks(title: String) -> String:
	var page: Dictionary=game.model.definitions.assemblies[LEG].manual.filter(func(each):return each.title==title)[0]
	var now: int=preload("res://scripts/manual_objectives.gd").evaluate(game,LEG,page).current
	return "done" if now<0 else str(page.objectives[now].command)
