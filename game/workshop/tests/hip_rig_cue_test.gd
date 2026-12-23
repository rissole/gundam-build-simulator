extends "res://tests/leg_dock_cue_test.gd"
## The hip rig's hand controls in normal play (rig redesign step 4, hip.md §2).
## From the hip_frame boundary through the hip frame, waist and armour
## chapters, with no page pinned: every row the manual tracks is taken in
## turn. Each page's hardware is supplied by the stage runner once its bins
## glow (the pickup trip), and each crane trip by the runner. Every rig row on
## the way is cued and worked by real input:
## - its handle glows, takes the cone from across the hangar, and offers Hold
##   E (the captive screws: E) from where a person works it (check_cue);
## - both socket stands: the wheel taken and turned by circling the mouse
##   until the socket is upright, the ghost of the socket upright going green;
## - the keel slide: the T-bar walked out (stepping back) and walked in
##   (stepping forward), running in seats the keel;
## - the three plugs and both waist locks: pushed home along their line;
## - the captive screws: one tapped with E per page, the rest supplied (the
##   side skirts' screws come after the legs dock, outside these chapters).
## Each row must tick after its control is worked. On the way: a plug let go
## part-way springs back out; a seated plug held 5 mm short stays seated (no
## chatter), nor does the seated keel's T-bar held 20 mm out; the keel slide
## refuses Push with the manifold missing.
const CHAPTERS = ["hip_frame","hip_waist","hip_armour"]
const Objectives=preload("res://scripts/manual_objectives.gd")
var hip: Node
var supports: Node
var crane: Node
var pages: Dictionary = {}
var unglowing: Array = []

func run() -> void:
	if not await begin("hip_frame"):finish("HIP_RIG_CUE");return
	hip=game.equipment.get_equipment("hip_rig");supports=game.equipment.get_equipment("module_supports");crane=game.equipment.get_equipment("service_crane")
	var chapters=JSON.parse_string(FileAccess.get_file_as_string("res://assets/hip-workshop.json")).chapters
	for chapter in CHAPTERS:
		for step in chapters[chapter]:pages[str(step[0])+":"+str(int(step[1]))]=true
	var worked: Array=[]
	var screws: Array=[]
	var last:="";var repeats:=0
	for guard in 500:
		var row: Dictionary=await tracked_row()
		if row.is_empty():break
		if row.get("locked",false):
			expect(false,row.title+" is locked: the chapter can't go on")
			break
		var key: String="%s:%d:%d"%[row.owner,row.page,row.index]
		if key==last:
			repeats+=1
			if repeats>2:
				expect(false,row.title+": the manual stays on "+str(row.objective))
				break
		else:last=key;repeats=0
		var objective: Dictionary=row.objective
		var machine: String=str(objective.get("machine",""))
		var command: String=str(objective.get("command",""))
		if str(row.raw.get("op",""))=="fit":
			await fit(row)
		elif machine=="service_crane":
			await step_off()
			# The trip's own slot as its retention: nothing else is filled.
			var task: Dictionary=crane.tasks[str(row.raw.get("task",objective.get("task","")))]
			var error: String=stages._hip_trip(str(row.raw.get("task",objective.get("task",""))),str(task.owner),[str(task.slot)])
			expect(error.is_empty(),row.title+": supplied: the crane trip: "+error)
			if not error.is_empty():break
		elif machine=="hip_rig" and command.begins_with("fasten:"):
			if await fasten(row):screws.append(command)
			else:break
		elif machine in ["hip_rig","module_supports"]:
			var text: String=Objectives.text(game,row.owner,row.raw)
			await check_cue(row,row.title+" · "+text)
			if not await work(row,text):break
			worked.append(command)
			row=await tracked_row()
			expect(row.is_empty() or "%s:%d:%d"%[row.owner,row.page,row.index]!=key,text+": the row ticks once its control is worked")
		else:
			expect(false,row.title+": no supplied step for "+str(row.raw))
			break
	expect(worked==["turn:socket_stand_l","turn:socket_stand_r","slide:out","slide:in","couple:services","lock:yaw","couple:cassette_lower","lock:lean","couple:cassette_upper"],"every hip rig row on the normal path was cued and worked by hand, in order: "+str(worked))
	# The side skirts' screws come after the legs dock, outside these chapters.
	var groups: Array=hip.spec.fasten_groups.keys().filter(func(g):return not str(g).contains("side_skirt"))
	expect(screws.size()==groups.size(),"every captive screw row of the hip chapters was cued and a screw fastened by E: %d of %d"%[screws.size(),groups.size()])
	expect(unglowing.is_empty(),"every hardware row's bins glow before it is supplied (the pickup trip): "+", ".join(unglowing))
	expect(supports.rig_built(),"the hip is finished on the rig")
	finish("HIP_RIG_CUE")

## The tracked row while it is one of the hip chapters' pages, or {}.
func tracked_row() -> Dictionary:
	await frames(1)
	game.manual_progress.refresh()
	var step: Dictionary=game.manual_progress.tracked()
	if step.is_empty() or not pages.has(str(step.owner)+":"+str(int(step.page))):return {}
	var title: String=str(step.definition.get("title",""))
	if str(game.manual_progress.status(str(step.owner),int(step.page)))=="locked":return {"locked":true,"title":title}
	var index: int=int(game.manual_progress.evaluation(str(step.owner),int(step.page)).get("current",-1))
	var objectives: Array=step.definition.get("objectives",[])
	if index<0 or index>=objectives.size():return {}
	var raw: Dictionary=objectives[index]
	var objective: Dictionary=raw.via if raw.get("op","")=="seat" and raw.get("via") is Dictionary else raw
	return {"owner":str(step.owner),"page":int(step.page),"index":index,"title":title,"objective":objective,"raw":raw}

## A hardware row: its bins glow, then the runner fits it.
func fit(row: Dictionary) -> void:
	await frames(2)
	var cue=game.manual_placement_guidance
	cue.update()
	if cue.pickup_sources().is_empty():unglowing.append(row.title)
	stages._fill(row.owner,row.raw.get("slots",[]))

## A person stands where the hip rig finds a robot-side handle's stand (a
## captive screw); kit handles declare theirs.
func stand_for(machine: Node, action: String) -> Vector3:
	if machine==hip and action.begins_with("fasten:"):
		var entry: Dictionary=control(machine,action)
		return hip.handle_stand(entry.point,entry.get("allowed",[]))
	return super(machine,action)

## The row's control worked by hand.
func work(row: Dictionary, text: String) -> bool:
	var command: String=str(row.objective.command)
	var arg: String=command.get_slice(":",1)
	await step_off()
	match command.get_slice(":",0):
		"turn":
			var id: String=hip._command_kit(command)
			var ghost: Dictionary=hip.objective_target()
			expect(not ghost.is_empty() and hip.ghost.visible and not ghost.ready,text+": the socket's ghost shows it upright, not yet green")
			if not await take(hip,id,text,"Turn"):return false
			await turn(hip,id,3.4,90)
			await let_go()
			await until(func():return not hip.moving,240)
			expect(is_equal_approx(hip.stands[arg],1.0),text+": three turns of the wheel stand the socket upright (%.3f)"%hip.stands[arg])
			return is_equal_approx(hip.stands[arg],1.0)
		"slide":
			var out: bool=arg=="out"
			if not out:await push_refused()
			var target: Dictionary=hip.objective_target()
			expect(not target.is_empty() and hip.ghost.visible and not target.ready,text+": the keel's ghost waits at the drawer's "+arg+" end")
			if not await walk_keel(1.0 if out else 0.0,text,"Pull" if out else "Push"):return false
			if not out:
				expect(game.model.assemblies.keel.parent=="pelvis",text+": run in, the keel seats in the pedestal")
				await keel_held_short(text)
			return true
		"couple":
			var id: String=hip._command_kit(command)
			if arg=="services":await springs_back(hip,id,text)
			if not await push_home(hip,id,text):return false
			expect(hip.coupled[arg],text+": pushed home, the plug couples")
			if arg=="services":await held_short(hip,id,text)
			return hip.coupled[arg]
		"lock":
			var id: String="lock_"+arg
			if not await push_home(supports,id,text):return false
			expect(supports.locks[arg],text+": pushed home, the pin locks the waist")
			return supports.locks[arg]
	expect(false,text+": no hand gesture for "+command)
	return false

## A plug or pin taken and pushed home the way a player does: E held on its
## ring, the aim moved on past its seat along its line until it clicks home.
func push_home(machine: Node, id: String, label: String) -> bool:
	var before: float=float(machine.kit_value(id))
	if not await take(machine,id,label,"Push"):return false
	var path: Array=machine.kit.specs[id].path
	var home: Vector3=path[0];var inward: Vector3=(path[0] as Vector3)-(path[1] as Vector3)
	for k in range(1,7):
		await look_to(handle_frame(machine,id)*(home+inward*k),6)
		await frames(6)
		if float(machine.kit_value(id))<=.001:break
	var after: float=float(machine.kit_value(id))
	expect(after<=.001,label+": pushed along its line, it goes home (%.3f -> %.3f) %s"%[before,after,str(machine.blocked_reason)])
	await let_go();await frames(4)
	return after<=.001

## The T-bar walked the way a player does: E held on it, eyes on the grip,
## stepping back to draw it out or forward to push it in, never far ahead of it.
func walk_keel(to: float, label: String, verb: String) -> bool:
	var before: float=hip.slide
	if not await take(hip,"keel",label,verb):return false
	var arrived:=false
	var held: Dictionary={KEY_S:false,KEY_W:false}
	for tick in 900:
		var grip: Vector3=hip.kit.grip_point("keel")
		driver.look(grip)
		var gap: float=game.camera.global_position.distance_to(grip)
		for k in held:
			var want: bool=(to>hip.slide and gap<1.35) if k==KEY_S else (to<hip.slide and gap>.95)
			if want!=held[k]:driver.key(k,want);held[k]=want
		await frames(1)
		if is_equal_approx(hip.slide,to) and not hip.moving:arrived=true;break
		if game.desktop_input.held_control().get("kit_id","")!="keel":break
	driver.key(KEY_S,false);driver.key(KEY_W,false)
	expect(arrived,label+": walked, the drawer follows the T-bar to %.0f (%.3f -> %.3f) %s"%[to,before,hip.slide,hip.blocked_reason])
	await let_go();await frames(4)
	return arrived

## Before the manifold is in, the keel slide's T-bar refuses Push (checked
## with the manifold taken out again and refitted).
func push_refused() -> void:
	var sid: String="manifold"
	if game.model.assemblies.keel.slots[sid].is_empty():return
	var result: Dictionary=game.model.undo("keel")
	if not result.ok:return
	game.components.sync("keel")
	if await approach(hip,"kit:keel","Keel slide, no manifold"):
		var p: Dictionary=prompt()
		expect(not p.detail.is_empty() and p.key.is_empty(),"Keel slide, no manifold: the T-bar's prompt refuses Push with one reason, got "+_said(p))
	stages._fill("keel",[sid])
	await step_off()

## A plug pushed part-way and let go springs back out.
func springs_back(machine: Node, id: String, label: String) -> void:
	if not await take(machine,id,label+": half way","Push"):return
	await look_to(handle_frame(machine,id)*machine.kit._path_point(id,.55),6)
	await frames(6)
	var at: float=float(machine.kit_value(id))
	await let_go()
	await frames(30)
	expect(at<.95 and at>.3 and is_equal_approx(float(machine.kit_value(id)),1.0) and not machine.coupled[machine.PLUGS[id]],label+": let go part-way (%.2f), the plug springs back out (%.2f)"%[at,machine.kit_value(id)])
	await step_off()

## The seated keel's T-bar held 20 mm out for 30 frames: the keel stays seated.
func keel_held_short(label: String) -> void:
	await step_off()
	if not await take(hip,"keel",label+": held short","Pull"):return
	var short: Vector3=handle_frame(hip,"keel")*hip.kit._path_point("keel",.02/float(hip.spec.slide.travel))
	var flips:=0;var was: bool=game.model.assemblies.keel.parent=="pelvis"
	for tick in 30:
		driver.look(short)
		await frames(1)
		var seated: bool=game.model.assemblies.keel.parent=="pelvis"
		if seated!=was:flips+=1;was=seated
	expect(flips==0 and was and hip.slide<=0.0,label+": the seated keel's T-bar held 20 mm out leaves it seated: %d flips"%flips)
	await let_go();await frames(4)

## A seated plug held 5 mm short of home for 30 frames stays coupled.
func held_short(machine: Node, id: String, label: String) -> void:
	await step_off()
	if not await take(machine,id,label+": held short","Pull"):return
	var short: Vector3=handle_frame(machine,id)*machine.kit._path_point(id,.005/machine.PLUG_STROKE)
	var flips:=0;var was: bool=machine.coupled[machine.PLUGS[id]]
	for tick in 30:
		driver.look(short)
		await frames(1)
		if machine.coupled[machine.PLUGS[id]]!=was:flips+=1;was=machine.coupled[machine.PLUGS[id]]
	expect(flips==0 and was,label+": held 5 mm short, the seated plug stays coupled: %d flips"%flips)
	await let_go();await frames(4)

## A captive screw row: cued, one screw tapped with E, the rest supplied.
func fasten(row: Dictionary) -> bool:
	var text: String=Objectives.text(game,row.owner,row.raw)
	await check_cue(row,row.title+" · "+text)
	var guide=game.manual_control_guidance
	var cued: Array=hip.manual_control_entries(guide.objective)
	if cued.is_empty():return false
	var action: String=str(cued[0].action)
	var slot: String=action.get_slice(":",2)
	var owner: String=action.get_slice(":",1)
	if await press(hip,action,text):
		await frames(2)
		expect(not game.model.assemblies[owner].slots[slot].is_empty(),text+": E on the glowing screw fastens it")
	await step_off()
	for left in hip.manual_control_actions(guide.objective):hip.request(str(left))
	return true

func until(done: Callable, limit: int) -> void:
	for tick in limit:
		if done.call():return
		await frames(1)
