extends "res://tests/leg_dock_cue_test.gd"
## The joint braces are slid by hand (rig redesign ⑧, leg.md): a grab handle
## on each brace's sliding shoe, held with E and carried along the joint; the
## last 5 cm snap home and the lock pin pops in. From the left_leg_build
## boundary the foot is docked and the shin delivered and bolted by the stage
## runner; then the page "Secure the ankle flange" tracks both ankle brace
## rows. Each row's handle glows, takes the cone from across the hangar and
## offers Hold E Push from its stand; carried home by real input it locks and
## the row ticks. One brace is then drawn back (Pull, unlocked) and slid home
## again. The knee and beam flange braces are the same handle on other joints
## (joint_restraints_test covers their mechanics; the geometry review their
## reach).

func run() -> void:
	if not await begin("left_leg_build"):finish("BRACE_SLIDE_INPUT");return
	var braces=game.equipment.get_equipment("joint_restraints")
	expect(stages.dock_foot(carrier).is_empty(),"supplied: the foot docks on the left leg")
	var error: String=stages._transfer("shin")
	if error.is_empty():stages._fill("left_leg",game.runtime.definition("left_leg").slots.keys().filter(func(sid):return sid not in ["shin","fork","spar"]))
	expect(error.is_empty(),"supplied: the shin delivered and bolted: "+error)
	# The crane still holds the shin until both braces lock (its release row
	# waits on the delivery page), so the bracing page is opened in the manual.
	var manual: Array=game.runtime.definition("left_leg").manual
	for i in manual.size():
		if str(manual[i].get("title",""))=="Secure the ankle flange":game.manual_progress.pin("left_leg",i)
	var done: Array=[]
	for guard in 4:
		var row: Dictionary=await brace_row()
		if row.is_empty():break
		var fid: String=str(row.objective.command).trim_prefix("engage:")
		var fixture: Dictionary=braces._fixture(fid)
		var text: String=Objectives.text(game,"left_leg",row.objective)
		expect(text==("Outer" if fixture.side=="outboard" else "Inner")+" ankle brace: slide it home","the row names the brace and the verb: "+text)
		await check_cue(row,text)
		await step_off()
		if not await carry(braces,fixture.kit_id,1.0,text+": slid home","Push"):break
		await frames(30)
		expect(fixture.locked and is_equal_approx(fixture.progress,1.0),text+": carried home, the shoe snaps onto its stop and locks (progress %.3f)"%fixture.progress)
		done.append(fixture.side)
	expect(done==["outboard","inboard"],"both ankle brace rows were cued and slid home by hand: "+str(done))
	var outer: Dictionary=braces._fixture("left_leg:ankle:outboard")
	if outer.locked:
		await step_off()
		if await carry(braces,outer.kit_id,.4,"outer ankle brace: drawn back","Pull"):
			await frames(20)
			expect(not outer.locked and outer.progress<1.0,"drawn back, the shoe unlocks at once (progress %.3f)"%outer.progress)
			await step_off()
			if await carry(braces,outer.kit_id,1.0,"outer ankle brace: home again","Push"):
				await frames(30)
				expect(outer.locked,"slid home again, it locks again")
	finish("BRACE_SLIDE_INPUT")

const Objectives=preload("res://scripts/manual_objectives.gd")

## The tracked brace row on "Secure the ankle flange", or {}.
func brace_row() -> Dictionary:
	await frames(1)
	game.manual_progress.refresh()
	var step: Dictionary=game.manual_progress.tracked()
	if step.is_empty() or str(step.owner)!="left_leg" or str(step.definition.get("title",""))!="Secure the ankle flange":return {}
	var index: int=int(game.manual_progress.evaluation("left_leg",int(step.page)).get("current",-1))
	var objectives: Array=step.definition.get("objectives",[])
	if index<0 or index>=objectives.size() or str(objectives[index].get("machine",""))!="joint_restraints":return {}
	return {"title":"Secure the ankle flange","objective":objectives[index]}

## Carries a long slide the way a player does: E held on the handle, looking at
## where the shoe should go and walking that way (W) until it gets there.
func carry(machine: Node, id: String, to: float, label: String, verb: String, limit: int = 240) -> bool:
	var before: float=float(machine.kit_value(id))
	if not await take(machine,id,label,verb):return false
	var target: Vector3=handle_frame(machine,id)*machine.kit._path_point(id,to)
	var arrived: bool=false
	for tick in limit:
		driver.look(target)
		driver.key(KEY_W);await frames(1)
		var value: float=float(machine.kit_value(id))
		if (to>=1.0 and value>=1.0) or (to<1.0 and absf(value-to)<.03):arrived=true;break
		if game.desktop_input.held_control().get("kit_id","")!=id:break
	driver.key(KEY_W,false)
	var after: float=float(machine.kit_value(id))
	expect(arrived,label+": carried, the shoe follows the hand toward %.2f (%.3f -> %.3f) %s"%[to,before,after,str(machine.blocked_reason)])
	await let_go();await frames(4)
	return arrived
