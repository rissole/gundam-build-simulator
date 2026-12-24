extends "res://tests/kit/rig_input_section.gd"
## The clamp beams come down behind the last foot: the last row of the right
## leg's "Clamp the foot" page, from the right_leg_build boundary. The right
## foot is taken to the leg rig and the shin bolted (supplied), the foot
## clamp goes in and the foot rig comes home; then the page stays open on its
## lowering row, with the beams' ghost and the lever cued, until the beams
## are down by the player's hand.
## Mechanical evidence only.
const Objectives = preload("res://scripts/manual_objectives.gd")
var jig: Node

func page_index() -> int:
	var pages: Array=game.runtime.definition("right_leg").manual
	return range(pages.size()).filter(func(k):return pages[k].title=="Clamp the foot")[0]
## [tracked page title, the page's status, its current row].
func row() -> Array:
	await frames(3)
	var tracked: Dictionary=game.manual_progress.tracked()
	var index: int=page_index()
	var evaluated: Dictionary=Objectives.evaluate(game,"right_leg",game.runtime.definition("right_leg").manual[index])
	return [str(tracked.get("title","")),str(game.manual_progress.status("right_leg",index)),int(evaluated.current)]

func run() -> void:
	if not await begin("right_leg_build"):finish("CLAMP_BEAMS_LOWER");return
	jig=game.equipment.get_equipment("foot_jig")
	var page: Dictionary=game.runtime.definition("right_leg").manual[page_index()]
	var last: int=page.objectives.size()-1
	expect(page.objectives[last].get("machine","")=="foot_jig" and page.objectives[last].get("command","")=="beams:down" and jig.beams_stop()=="up","right_leg_build: the beams stand up, and the page's last row lowers them")
	await crane_at_foot_rig()
	# Supplied: the right foot to the leg rig, the shin delivered and bolted.
	# The crane down over the landed foot holds the beams too; raised and
	# parked, the waiting foot does.
	for step in [[func():return stages._park(),""],[func():return stages._transfer("right_foot"),"Raise the crane first."],[func():return stages._park(),"Take the foot to the leg rig first."],
			[func():return stages.dock_foot(carrier),""],[func():return stages._transfer("right_shin"),""]]:
		var error: String=str(step[0].call())
		expect(error.is_empty(),"supplied right foot and shin: "+error)
		if not step[1].is_empty():expect(game.equipment.control_error(jig,"beams-")==step[1],"the beams lever, lowering ("+step[1]+"): "+game.equipment.control_error(jig,"beams-"))
	stages._fill("right_leg",game.runtime.definition("right_leg").slots.keys().filter(func(sid):return sid not in ["shin","fork","spar"]))
	var braces=game.equipment.get_equipment("joint_restraints")
	for fixture in braces.fixtures:
		if fixture.owner=="right_leg" and fixture.spec.milestone=="shin_secured":expect(stages.command(braces,"engage:"+fixture.id).is_empty(),"supplied shin brace "+fixture.id)
	expect(str(stages._park()).is_empty(),"supplied: the crane parks")
	# Supplied: the foot clamp in and the foot rig home.
	for step in [func():return stages.jog(rail,"carriage-"),func():return stages.tail_stroke(rail,"in"),func():return stages.jog(carrier,"drive-"),func():return stages.jog(carrier,"lift-"),
			func():return stages.jog(carrier,"turn-"),func():return stages.jog(carrier,"drive-"),func():return stages.jog(carrier,"lift-")]:
		var error: String=str(step.call())
		expect(error.is_empty(),"supplied foot clamp and foot rig home: "+error)
	var at: Array=await row()
	expect(carrier.path<=.0001 and jig.beams_stop()=="up" and at==["Clamp the foot","in_progress",last],"the foot rig home, the page stays open on the lowering row: "+str(at))
	var cue: Array=jig.manual_control_entries(page.objectives[last])
	expect(jig.ghost.visible and cue.size()==1 and cue[0].get("kit_id","")=="beams","the lowering row shows the beams' ghost and cues their lever")
	# By hand: part way is not done; down is.
	if await take(jig,"beams","lowering row: clamp beams lever","Move"):
		await throw(jig,"beams",-1.0,120)
		await let_go();await frames(4)
		at=await row()
		expect(jig.beams_stop()=="between" and at==["Clamp the foot","in_progress",last],"let go part way (%.0f°), the row is still the current one: %s"%[jig.beams_deg,str(at)])
	await supply(jig,{"beams_deg":3.0})
	if await take(jig,"beams","lowering row: the last stretch","Move"):
		await throw(jig,"beams",-1.0,40)
		await let_go();await frames(4)
	at=await row()
	expect(jig.beams_stop()=="down" and at[0]!="Clamp the foot" and at[1]=="done" and not jig.ghost.visible,"the beams down, the page is done and the manual moves on: "+str(at))
	finish("CLAMP_BEAMS_LOWER")

## The crane's spreader hangs between the raised beams while it lifts pallet
## #1 off the foot rig: the beams wait for it, on its way down, down, hooked
## on and on its way up, and the crane is never held by them in turn.
func crane_at_foot_rig() -> void:
	var crane: Node=game.equipment.get_equipment("service_crane")
	var said: Callable=func(action: String) -> String:return game.equipment.control_error(jig,action)
	expect(crane.next_route()=="empty_pallet" and said.call("beams-").is_empty(),"the crane parked, the beams over the empty pallet may come down: "+said.call("beams-"))
	var error: String=stages.gantry_front("upper",true)
	if error.is_empty():error=stages.command(crane,"pickup")
	expect(error.is_empty() and crane.station=="source" and crane.raised and said.call("beams-").is_empty(),"the crane raised over the foot rig leaves the beams free: "+error+said.call("beams-"))
	# Lowered beams turn the crane back before it comes down, by name.
	await supply(jig,{"beams_deg":40.0})
	expect(crane.action_error("down")=="Raise the clamp beams first." and said.call("beams+").is_empty(),"beams part way, the crane will not come down, and the beams may go up: "+crane.action_error("down")+said.call("beams+"))
	await supply(jig,{"beams_deg":90.0})
	expect(crane.request("down").is_empty(),"beams up, the crane starts down")
	for tick in 8:crane.physics(.1)
	expect(crane.moving and crane.motion=="down" and said.call("beams-")=="Raise the crane first.","on its way down the crane holds the beams up: "+said.call("beams-"))
	await refused(jig,"kit:beams","Raise the crane first.","beams lever, the crane coming down over the foot rig",true)
	error=stages.settle(crane)
	expect(error.is_empty() and not crane.raised and said.call("beams-")=="Raise the crane first." and said.call("beams+")=="Lower the clamp beams instead.","lowered, the crane holds the beams up: "+error+said.call("beams-"))
	stages.supply_rig(crane,true)
	expect(said.call("beams-")=="Raise the crane first." and crane.action_error("up").is_empty(),"hooked on to the pallet, the beams wait and the crane may lift: "+crane.action_error("up"))
	expect(crane.request("up").is_empty(),"the crane starts up with the pallet")
	for tick in 8:crane.physics(.1)
	expect(crane.motion=="up" and said.call("beams-")=="Raise the crane first.","on its way up the crane still holds the beams: "+said.call("beams-"))
	error=stages.settle(crane)
	expect(error.is_empty() and crane.raised and said.call("beams-")=="Move the crane away first." and crane.action_error("go:receiver").is_empty(),
		"the pallet hangs at the beams' tips: they wait for the crane to go, and it may: "+error+said.call("beams-")+crane.action_error("go:receiver"))
	# The pallet's trip goes on to its rest (supplied).
	error=stages._commands(crane,["go:receiver","down"])
	expect(error.is_empty() and said.call("beams-").is_empty(),"the empty pallet on its rest, the beams are free again: "+error+said.call("beams-"))
