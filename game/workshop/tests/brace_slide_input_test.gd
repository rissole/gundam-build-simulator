extends "res://tests/leg_dock_cue_test.gd"
## The joint braces are slid by hand (rig redesign ⑧, leg.md) and the manual
## leads to them in normal play. A leg member hangs on the crane until its
## joint is fastened and both braces lock, so the magnets' release ends each
## bracing page and the delivery page completes at the seat: the tracked row
## moves on to the hardware (whose bins glow), then to each brace, then to
## the release.
##
## From the left_leg_build boundary the stage runner docks the foot and craned
## the shin onto it. Then, with nothing pinned:
## - "Secure the ankle flange" tracks its flange hardware, and the pickup cue
##   glows its bins; the hardware is supplied;
## - each ankle brace row: its handle glows, takes the cone from across the
##   hangar and offers Hold E Push from its stand; carried home by real input
##   it snaps onto its stop, locks and the row ticks;
## - held 3 cm short of home after locking, it stays locked (no chatter); let
##   go at half stroke, it stays there, unlocked, offering Push; slid home
##   again it locks;
## - the page's last row is the crane's magnet release;
## - after the runner releases the crane, T05 and the shin's later pages, the
##   fork delivery completes at its seat and the knee axle, then its cap and
##   screws, are tracked with their bins glowing.
## - with the fork secured and the spar seated, both short beam slides can
##   be reached and pushed onto their stops before the magnets release.
const Objectives=preload("res://scripts/manual_objectives.gd")
var braces: Node

func run() -> void:
	if not await begin("left_leg_build"):finish("BRACE_SLIDE_INPUT");return
	braces=game.equipment.get_equipment("joint_restraints")
	expect(stages.dock_foot(carrier).is_empty(),"supplied: the foot docks on the left leg")
	var error: String=stages._transfer("shin")
	expect(error.is_empty(),"supplied: the shin craned onto the foot adapter: "+error)
	# The delivery page is done at the seat; the bracing page's hardware is next.
	var row: Dictionary=await tracked_row()
	expect(row.get("title","")=="Secure the ankle flange" and str(row.objective.get("op",""))=="fit","the seated shin moves the manual on to the ankle flange hardware, got "+str(row.get("title",""))+" "+str(row.get("objective",{})))
	await hardware_cued("the ankle flange")
	fill_tracked()
	var done: Array=[]
	for guard in 4:
		row=await tracked_row()
		if row.is_empty() or str(row.objective.get("machine",""))!="joint_restraints":break
		var fixture: Dictionary=braces._fixture(str(row.objective.command).trim_prefix("engage:"))
		var text: String=Objectives.text(game,"left_leg",row.objective)
		expect(text==("Outer" if fixture.side=="outboard" else "Inner")+" ankle brace: slide it home","the row names the brace and the verb: "+text)
		await check_cue(row,text)
		await step_off()
		if not await carry(fixture.kit_id,1.0,text+": slid home","Push"):break
		await frames(30)
		expect(fixture.locked and is_equal_approx(fixture.progress,1.0),text+": carried home, the shoe snaps onto its stop and locks (progress %.3f)"%fixture.progress)
		done.append(fixture.side)
	expect(done==["outboard","inboard"],"both ankle brace rows were tracked, cued and slid home by hand: "+str(done))
	var outer: Dictionary=braces._fixture("left_leg:ankle:outboard")
	if outer.locked:
		await hold_short(outer)
		await let_go_half(outer)
	row=await tracked_row()
	expect(row.get("title","")=="Secure the ankle flange" and str(row.objective.get("command",""))=="ride_release","with both braces home, the page's last row releases the magnets, got "+str(row.get("objective",{})))
	await fork_hardware()
	await beam_slides()
	finish("BRACE_SLIDE_INPUT")

## Locked, then held 3 cm short of home for 30 frames: no lock flips.
func hold_short(fixture: Dictionary) -> void:
	await step_off()
	if not await take(braces,fixture.kit_id,"outer ankle brace: held short","Pull"):return
	var stroke: float=absf(float(fixture.spec.moving_y)-float(fixture.spec.parked_y))
	var short: Vector3=handle_frame(braces,fixture.kit_id)*braces.kit._path_point(fixture.kit_id,1.0-.03/stroke)
	var flips: int=0;var was: bool=fixture.locked
	for tick in 30:
		driver.look(short)
		await frames(1)
		if fixture.locked!=was:flips+=1;was=fixture.locked
	expect(flips==0 and fixture.locked,"held 3 cm short of home, the locked shoe stays locked: %d lock flips"%flips)
	await let_go();await frames(4)

## Drawn back to half stroke and let go: the shoe stays there, unlocked, and
## its handle offers Push; slid home again it locks.
func let_go_half(fixture: Dictionary) -> void:
	await step_off()
	if not await carry(fixture.kit_id,.5,"outer ankle brace: drawn back to half","Pull"):return
	var at: float=float(fixture.progress)
	await frames(30)
	var entry: Dictionary=braces.controls().filter(func(e):return e.get("control_id","")==fixture.id).front()
	expect(not fixture.locked and absf(float(fixture.progress)-at)<.005 and absf(at-.5)<.05 and entry.verb=="Push" and braces.blocked_reason.is_empty(),"let go at half stroke, the shoe stays put, unlocked, offering Push (%.3f -> %.3f, %s)"%[at,fixture.progress,entry.verb])
	await step_off()
	if await carry(fixture.kit_id,1.0,"outer ankle brace: home again","Push"):
		await frames(30)
		expect(fixture.locked,"slid home again, it locks again")

## The crane released and parked, T05 and the shin's later pages supplied;
## the fork's delivery completes at its seat, then the axle and the cap are
## tracked in turn with their bins glowing.
func fork_hardware() -> void:
	await step_off()
	var error: String=stages._park()
	if error.is_empty():error=stages.jog(rail,"carriage-")
	if error.is_empty():error=stages.tail_stroke(rail,"in")
	if error.is_empty():error=stages._carrier_jogs(carrier,["drive-","lift-","turn-","drive-","lift-"])
	expect(error.is_empty(),"supplied: magnets released, T05 run: "+error)
	for guard in 6:
		var row: Dictionary=await tracked_row()
		if row.is_empty() or str(row.objective.get("op",""))!="fit" or row.title.begins_with("Insert the knee axle"):break
		fill_tracked()
	await step_off()
	error=stages._transfer("fork")
	expect(error.is_empty(),"supplied: the knee fork craned onto the shin: "+error)
	for title in ["Insert the knee axle","Retain the knee axle"]:
		var row: Dictionary=await tracked_row()
		expect(row.get("title","")==title and str(row.objective.get("op",""))=="fit","the manual tracks "+title+" while the crane still holds the fork, got "+str(row.get("title",""))+" "+str(row.get("objective",{})))
		if row.get("title","")!=title:return
		await hardware_cued(title)
		fill_tracked()
	var row: Dictionary=await tracked_row()
	if row.get("title","")=="Retain the knee axle" and str(row.objective.get("op",""))=="fit":
		for what in ["the knee axle cap screws","the knee stops","the knee stop bolts"]:
			await hardware_cued(what)
			fill_tracked()
		row=await tracked_row()
	expect(row.get("title","")=="Retain the knee axle" and str(row.objective.get("machine",""))=="joint_restraints","after the cap, its screws and the knee stops the knee brace rows are tracked, got "+str(row.get("objective",{})))

func beam_slides() -> void:
	await step_off()
	var error: String=""
	for side in ["outboard","inboard"]:
		if error.is_empty():error=stages.command(braces,"engage:left_leg:knee:"+side)
	if error.is_empty():error=stages._park()
	if error.is_empty():error=stages._transfer("spar")
	expect(error.is_empty(),"supplied: fork locked and spar seated: "+error)
	if not error.is_empty():return
	var row: Dictionary=await tracked_row()
	if row.get("objective",{}).get("op","")=="fit":fill_tracked()
	for side in ["outboard","inboard"]:
		row=await tracked_row()
		var id: String="left_leg:beam:"+side
		var action: String=row.get("objective",{}).get("command","")
		expect(action=="engage:"+id,id+" is tracked, got "+action)
		if action!="engage:"+id:return
		await check_cue(row,id)
		await step_off()
		var fixture: Dictionary=braces._fixture(id)
		if not await carry(fixture.kit_id,1.0,id,"Push"):return
		expect(fixture.locked,id+" snaps onto its stop")
	row=await tracked_row()
	expect(row.get("objective",{}).get("command","")=="ride_release","both beam braces lock before the magnets release")

## The tracked row's hardware: its bins glow (the pickup cue).
func hardware_cued(what: String) -> void:
	await frames(2)
	var cue=game.manual_placement_guidance
	cue.update()
	expect(not cue.pickup_sources().is_empty(),what+": the pickup cue glows the bins for the tracked hardware")

## The tracked row's fit slots, supplied by the runner.
func fill_tracked() -> void:
	var step: Dictionary=game.manual_progress.tracked()
	var index: int=int(game.manual_progress.evaluation(str(step.owner),int(step.page)).get("current",-1))
	var objective: Dictionary=step.definition.objectives[index]
	stages._fill(str(step.owner),objective.get("slots",[]))

## The left leg's tracked page and row, or {}.
func tracked_row() -> Dictionary:
	await frames(1)
	game.manual_progress.refresh()
	var step: Dictionary=game.manual_progress.tracked()
	if step.is_empty() or str(step.owner)!="left_leg":return {}
	var index: int=int(game.manual_progress.evaluation("left_leg",int(step.page)).get("current",-1))
	var objectives: Array=step.definition.get("objectives",[])
	if index<0 or index>=objectives.size():return {}
	return {"title":str(step.definition.get("title","")),"objective":objectives[index]}

## Carries a long slide the way a player does: E held on the handle, looking at
## where the shoe should go and walking that way (W) until it gets there.
func carry(id: String, to: float, label: String, verb: String, limit: int = 240) -> bool:
	var before: float=float(braces.kit_value(id))
	if not await take(braces,id,label,verb):return false
	var target: Vector3=handle_frame(braces,id)*braces.kit._path_point(id,to)
	var arrived: bool=false
	for tick in limit:
		driver.look(target)
		driver.key(KEY_W);await frames(1)
		var value: float=float(braces.kit_value(id))
		if (to>=1.0 and value>=1.0) or (to<1.0 and absf(value-to)<.03):arrived=true;break
		if game.desktop_input.held_control().get("kit_id","")!=id:break
	driver.key(KEY_W,false)
	var after: float=float(braces.kit_value(id))
	expect(arrived,label+": carried, the shoe follows the hand toward %.2f (%.3f -> %.3f) %s"%[to,before,after,str(braces.blocked_reason)])
	await let_go();await frames(4)
	return arrived
