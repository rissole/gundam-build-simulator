extends "res://tests/leg_dock_cue_test.gd"
## "Clamp the foot" (leg S03, foot T05) cues each rig row's control the way
## the docking chapter does (leg_dock_cue_test): first the foot clamp lift's
## own row lowers the carriage, then the fork goes in, then the foot rig backs
## off and goes home. From the left_leg_build boundary the foot is docked and
## the shin supplied by the stage runner; each row's control must glow, take
## the cone from across the hangar, and offer E from its stand; the runner
## then supplies its motion. The T06 raise is leg_dock_cue_test's.

func run() -> void:
	if not await begin("left_leg_build"):finish("LEG_CLAMP_CUE");return
	expect(stages.dock_foot(carrier).is_empty(),"supplied: the foot docks on the left leg")
	if not await supply_member("left_leg","shin"):finish("LEG_CLAMP_CUE");return
	var supply_row: Dictionary={
		"carriage:lower":func():return stages.jog(rail,"carriage-"),
		"support:under":func():return stages.tail_stroke(rail,"in"),
		"drive:back_off":func():return stages.jog(carrier,"drive-"),
		"lift:low":func():return stages.jog(carrier,"lift-"),
		"turn:upright":func():return stages.jog(carrier,"turn-"),
		"drive:home":func():return stages.jog(carrier,"drive-"),
		"lift:home":func():return stages.jog(carrier,"lift-"),
	}
	var cued: Array=[]
	for guard in 20:
		var row: Dictionary=await clamp_row()
		if row.is_empty():break
		var command: String=str(row.objective.get("command",""))
		if not supply_row.has(command):
			expect(false,"Clamp the foot: no supplied motion for the row "+command)
			break
		await check_cue(row,"Clamp the foot · "+command)
		cued.append(command)
		await step_off()
		var error: String=supply_row[command].call()
		expect(error.is_empty(),"Clamp the foot · "+command+": supplied: "+error)
		if not error.is_empty():break
	expect(cued.slice(0,2)==["carriage:lower","support:under"],"the page cues the foot clamp lift down before the fork goes in: "+str(cued))
	expect(cued.size()==supply_row.size(),"every rig row of the page was cued: "+str(cued))
	finish("LEG_CLAMP_CUE")

## The tracked row while "Clamp the foot" is the left leg's page in progress.
func clamp_row() -> Dictionary:
	await frames(1)
	game.manual_progress.refresh()
	var step: Dictionary=game.manual_progress.tracked()
	if step.is_empty() or str(step.owner)!="left_leg" or str(step.definition.get("title",""))!="Clamp the foot":return {}
	var index: int=int(game.manual_progress.evaluation("left_leg",int(step.page)).get("current",-1))
	var objectives: Array=step.definition.get("objectives",[])
	if index<0 or index>=objectives.size():return {}
	return {"title":"Clamp the foot","objective":objectives[index]}
