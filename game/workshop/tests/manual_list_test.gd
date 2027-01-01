extends "res://tests/kit/stage_section.gd"
## The parts a chapter opens with (manual_list.gd; user, 2027-01-01: "so much back and forth"). Every load of
## every chapter fits the pockets and has a drawer for each part. Then one chapter's list by real input: pictures
## and counts on the panel, all its drawers lit, and the first step once all is fetched; what the hands carry waits for its step.
var driver: RefCounted
var list: RefCounted

func run() -> void:
	if await start("chest_corners"):
		driver=PlayerDriver.new(game);list=game.manual_progress.list
		expect(list.rows().is_empty() and panel()==null,"off for the tests that drive the steps themselves")
		loads()
		list.on=true;list.changed();game.hud.step_panel.refresh_step_panel();await frames(3)
		await fetch()
	var passed: bool=checks.size()>1 and checks.all(func(check):return check.passed)
	print("MANUAL_LIST ","PASS " if passed else "FAIL ",checks.size()," checks")
	quit(0 if passed else 1)

func panel() -> Node:return game.hud.step_panel.objective_rows.get_node_or_null("PartsList")

func loads() -> void:
	var wrong:={};var count:=0;var parts:=0
	var stock:={}
	for item in game.model.items.values():stock[item.kind]=int(stock.get(item.kind,0))+1
	for row in game.manual_progress._order:
		var load: Array=list._load(row)
		if load.is_empty() or load[0].page!=row.page or load[0].owner!=row.owner:continue
		var pockets:={}
		var need: Dictionary=list._need(load)
		for kind in need:
			pockets[kind]=int(need[kind])
			parts+=int(need[kind])
			if not game.bins.has(kind) or game.storage.picture(kind)==null or int(stock.get(kind,0))<int(need[kind]) or game.model.definitions.parts[kind].carry_class!="pocket":wrong["%s: %s"%[row.chapter.id,kind]]=true
		count+=1
		if load.size()>1 and (pockets.size()>10 or pockets.values().any(func(n):return n>20)):wrong["%s step %d: %s"%[row.chapter.id,row.index,pockets]]=true
	expect(count>150 and parts>3000 and wrong.is_empty(),"%d loads with %d parts, each fits one fetch: %s"%[count,parts,str(wrong.keys().slice(0,6))])

func glowing() -> Array:return game.manual_placement_guidance.sources.map(func(source):return source.get("bin",""))

func fetch() -> void:
	var rows: Array=list.rows()
	expect(rows.size()>1 and panel()!=null and panel().get_child_count()==rows.size() and game.hud.step_panel.step_number.text=="PARTS","the chapter opens with a picture of each part: %d"%rows.size())
	expect(not game.hud.step_panel.diagram.visible and not game.hud.step_panel.goal_label.visible,"and no step beside them")
	expect(rows.all(func(row):return row.kind in glowing()),"every drawer on the list glows: %s of %s"%[glowing(),rows.map(func(row):return row.kind)])
	expect(game.manual_control_guidance.visible_controls.is_empty(),"no control glows yet")
	var small: Dictionary=rows[0]
	await take(small.kind)
	expect(row_of(small.kind).have>0,"E at a lit drawer counts on the list: %s"%[row_of(small.kind)])
	for row in rows:
		while game.model.count_at(row.kind,"pocket")<row.need:
			if int(game.model.stock_pocket(row.kind).get("taken",0))<=0:break
	await frames(5)
	expect(list.rows().is_empty() and panel()==null and game.hud.step_panel.step_number.text.begins_with("STEP 1 OF"),"all fetched, the first step shows: %s %s"%[game.hud.step_panel.step_number.text,list.rows().filter(func(row):return row.have<row.need)])
	expect(not game.manual_placement_guidance.placements().is_empty() or not game.manual_placement_guidance.pickup_sources().is_empty(),"and lights its work")
	# Never a gate: back to an empty pocket, then a first part fitted ends the list.
	game.model.clear_pocket(game.model.pockets.find(rows[-1].kind))
	await frames(4)
	expect(not list.rows().is_empty(),"a part put back is on the list again")
	var step: Dictionary=game.manual_progress.tracked()
	var station: String=game.manual_placement_guidance._free_station(step.owner)
	var refused: String=game.model.move_assembly(step.owner,"held")+game.model.move_assembly(step.owner,"station:"+station)
	game.suspend_build(step.owner,station)
	for sid in list._slots(step):
		var kind: String=game.model.slot_definition(step.owner,sid).accepts
		if game.model.count_at(kind,"pocket")==0:continue
		var done: Dictionary=game.model.install(step.owner,sid,game.model.find_item(kind,"pocket"));refused=str(done.get("error",""))
		if done.ok:break
	await frames(4)
	expect(list.rows().is_empty() and panel()==null,"a first part fitted ends the list: "+refused)

func row_of(kind: String) -> Dictionary:
	for row in list.rows():
		if row.kind==kind:return row
	return {"have":-1}

## To the lit drawer and E, from the aisle in front of it.
func take(kind: String) -> void:
	var bin: Node3D=game.bins[kind];var point: Vector3=game.storage.get_script().aim_point(bin)
	for back in [.9,1.2,.7]:
		for height in [0.0,.15]:
			var out: Vector3=bin.global_basis.z*Vector3(1,0,1)
			driver.stage_pose("at "+kind,Vector3(point.x,.05,point.z)+out.normalized()*back);await frames(2)
			driver.look(point+Vector3(0,height,0));await frames(3)
			if game.target.get("type","")=="bin" and game.target.get("kind","")==kind:
				driver.tap(KEY_E);await frames(4);return
	expect(false,"the drawer of %s is in reach: %s"%[kind,game.target.get("type","")])
