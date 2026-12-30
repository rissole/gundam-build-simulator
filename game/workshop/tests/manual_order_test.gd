extends "res://tests/manual_walk_test.gd"
## Follows the robot manual as a player does, one row of the page it has open at
## a time, from a fresh workshop to the finished robot, in five cases cut
## at chapter starts (manual_order_*_test). The open page must always be the first
## unfinished one: never past it (review 2026-12-25: the leg rig, left standing
## as a later page wants it, took the manual there three times) and never back to
## one already done.
## The machines rest where the last page left them; nothing tidies them between
## pages. Rows, effects and proofs are the game's own; the machines only report
## the walked state (manual_walk_test), so nothing here proves they reach it.

## What else a control changes, that its row's effect leaves out.
const CARRIED={
	"ride_call":{"hooked":false,"loaded":false,"over":false,"attached":0,"station":"park","raised":true},
	"ride_engage":{"attached":2},"ride_release":{"loaded":false,"hooked":false,"over":false,"clear":false},
	"table:hip":{"at_station":false,"home":false,"parked":false},"travel:bay":{"on_table":false,"at_station":false,"home":false},
	"rise":{"lying":false},"lower":{"seated":false},"travel:home":{"at_bay":false},"table:build":{"at_hip":false,"parked":false,"home":true},"table:park":{"at_hip":false,"at_station":false,"home":false},
	"lift:travel":{"stop":1},"drive:rig":{"stop":2},"turn:seat":{"stop":3,"bolted":true},"drive:back_off":{"bolted":false},"drive:in":{"bolted":true},"lift:home":{"stop":0},"lift:handover":{"stop":0}}
var progress
var crane: WalkMachine
var reached:=-1

## The pages this case follows, as shares of the manual, cut at a chapter's start.
## Every row asks the whole manual again, so the time grows with its square; a
## later case does the pages before its own quickly.
func share() -> Array:return [0,1,4]
func cut(part: int) -> int:
	var order: Array=progress._order
	if part<=0:return 0
	if part>=int(share()[2]):return order.size()
	var at: int=order.size()*part/int(share()[2])
	while at>0 and order[at].chapter.id==order[at-1].chapter.id:at-=1
	return at

## Supply earlier work one build at a time. Refresh before switching
## owners so interchangeable builds rebind. In this case’s chapter
## range we still refresh after every single row.
func prepare(until: int) -> void:
	for turn in until*2:
		var next:=0
		while next<until and progress.status(progress._order[next].owner,progress._order[next].page)=="done":next+=1
		if next>=until:break
		var owner: String = progress._order[next].owner
		while next<until and progress._order[next].owner==owner:
			var open: Dictionary = progress._order[next]
			if progress.status(owner,open.page)!="done":
				var page: Dictionary = open.definition
				for row in page.objectives if page.has("objectives") else [{"op":"fit","slots":page.slots}]:work(open,row)
			next+=1
		progress.refresh()
	reached=until-1

func run() -> void:
	var started:=Time.get_ticks_msec()
	var workshop: Node=await boot_workshop("foot")
	game=preload("res://tests/kit/model_workshop.gd").new();root.add_child(game)
	game.model=workshop.model
	for real in workshop.equipment.all():
		if real.equipment_id=="orientation":continue
		var walker:=WalkMachine.new();game.add_child(walker);walker.game=game;walker.equipment_id=real.equipment_id;walker.real=real
		if real.equipment_id=="chamber_frames":
			walker.real=preload("res://tests/kit/manual_frames.gd").new();game.add_child(walker.real);walker.real.setup(game)
		if real.equipment_id=="engine_head":
			walker.real=preload("res://tests/kit/manual_frames.gd").new();game.add_child(walker.real);walker.real.setup_head(game)
		walker.state=walker.real.manual_state().duplicate(true);game.equipment.register(walker)
	crane=game.equipment.get_equipment("service_crane")
	progress=Progress.new(game)
	var strays: Dictionary={}
	var rows:=0
	var from:=cut(share()[0])
	var until:=cut(share()[1])
	prepare(from)
	expect(until>from,"pages %d to %d of %d are this case's"%[from+1,until,progress._order.size()])
	while rows<2000:
		var open:=opened(strays)
		if open.is_empty() or reached>=until:break
		open=hung(open)
		var stuck:=""
		for turn in 40:
			var state: Dictionary=progress.evaluation(open.owner,open.page)
			if progress.status(open.owner,open.page)=="done":break
			var page: Dictionary=open.definition
			var row: Dictionary=page.objectives[state.current] if page.has("objectives") else {"op":"fit","slots":page.slots}
			work(open,row);rows+=1
			progress.refresh()
			if progress.status(open.owner,open.page)=="done":break
			opened(strays)
			if turn==39 or progress.evaluation(open.owner,open.page).get("current")==state.get("current"):stuck=_describe(row);break
		if not stuck.is_empty():
			expect(false,"%s stays unfinished after its row %s"%[named(open),stuck]);break
	for chapter in progress.chapters():
		var out: Array=strays.get(chapter.id,[])
		expect(out.is_empty(),"%s: the manual opens its %d pages in order: %s"%[chapter.title,chapter.steps.size(),"; ".join(out)])
	expect(reached>=until,"every page of this case was reached: %d of %d"%[reached,until])
	var catches: WalkMachine = game.equipment.get_equipment("ring_catch")
	var here: Array=progress._order.slice(from,until).map(func(row):return row.owner)
	for id in ["booster_ring_1","booster_ring_2"]:
		if not id in here:continue
		for stop in ["pull","level"]:
			expect(catches.manual_proves({"owner":id,"turned":stop}),id+" walked its own "+stop+" stop")
	if until==progress._order.size():expect(progress.complete(),"followed row by row, the manual ends with every page done")
	var passed=checks.all(func(check):return check.passed)
	print("MANUAL_ORDER ","PASS " if passed else "FAIL ",checks.size()," checks, ",rows," rows in ",Time.get_ticks_msec()-started," ms")
	quit(0 if passed else 1)

## The first unfinished page, which is the one the manual must have open.
func opened(strays: Dictionary) -> Dictionary:
	var order: Array=progress._order
	var first:=0
	while first<order.size() and progress.status(order[first].owner,order[first].page)=="done":first+=1
	var due: Dictionary=order[first] if first<order.size() else {}
	var open: Dictionary=progress.tracked()
	var id: String=str((due if not due.is_empty() else order[-1]).chapter.id)
	var fault:=""
	if first<reached:fault="back from %s to %s"%[named(order[reached]) if reached<order.size() else "the end",named(due)]
	elif named(open)!=named(due):fault="%s (%s) is due, the manual has %s"%[named(due),progress.status(due.owner,due.page) if not due.is_empty() else "",named(open)]
	reached=first
	if not fault.is_empty():
		if not strays.has(id):strays[id]=[]
		if not strays[id].has(fault):strays[id].append(fault)
	return due

## Of several identical builds the player builds the last, the others hung bare on
## workbenches before it, and the manual follows that one through all its pages. On
## the way one of the others gets its first page, and the game is loaded again.
func hung(open: Dictionary) -> Dictionary:
	var twins: Array=progress._order.filter(func(row):return row.chapter.id==open.chapter.id and int(row.page)==0 and game.model.assemblies[row.owner].definition==game.model.assemblies[open.owner].definition).map(func(row):return row.owner)
	var first: Array=progress._tracked_slots(progress._manual(open.owner)[0])
	# One piece is the whole page (the copper liner's seal): there is nothing to leave half done.
	if twins.size()<2 or first.size()<2:return open
	var build: String=open.owner
	if int(open.page)==0 and twins.all(func(id):return str(game.model.assemblies[id].location)=="loose"):
		twins.sort();build=twins[-1]
		game.model.assemblies[build].location="station:"+build;progress.refresh()
		expect(progress.tracked().get("owner")==build,"%s, picked up before its twins, is the one the manual goes on with: %s"%[build,named(progress.tracked())])
		game.model.assemblies[build].location="loose";progress.refresh()
		for id in twins:game.model.assemblies[id].location="station:"+id
		progress.refresh()
		game.model.assemblies[build].slots[first[0]]="supplied"
	elif int(open.page)==3:
		for id in twins:
			if first.all(func(sid):return str(game.model.assemblies[id].slots[sid]).is_empty()):
				for sid in first:game.model.assemblies[id].slots[sid]="supplied"
				break
	elif int(open.page)%3==2:progress._claims.clear()
	else:return open
	progress.refresh()
	expect(progress.tracked().get("owner")==build,"%s, the furthest built, stays the one the manual goes on with: %s"%[build,named(progress.tracked())])
	return progress._find(build,int(open.page))

func named(row: Dictionary) -> String:
	return "nothing" if row.is_empty() else "%s %d %s"%[row.owner,row.index,row.title]

func work(open: Dictionary, row: Dictionary) -> void:
	var owner: String=open.owner
	for id in open.definition.get("machine_scope",{}):
		if id!="service_crane":game.equipment.get_equipment(id).state.merge(open.definition.machine_scope[id],true)
	var via: Dictionary=row.get("via",row)
	if via.has("machine"):
		var state: Dictionary=game.equipment.get_equipment(str(via.machine)).state
		state.merge(CARRIED.get(str(via.get("command","")),{}),true)
		# Released at the hip, the leg rig lets go of its leg.
		if via.get("command")=="clamps:release":state.engaged=str(game.model.assemblies[state.active_assembly].parent).is_empty()
	perform(owner,row,crane)
	# With its hardware in, a shoulder sets its own brakes and takes the arm's weight.
	for side in ["left","right"]:
		var shoulder: WalkMachine=game.equipment.get_equipment(side+"_shoulder")
		if shoulder.real._has(shoulder.real.spec.structural_slots):shoulder.state.merge({"brakes":true,"transferred":true},true)

## A slot for any of several identical builds takes the finished one.
func fill(owner: String, sid: String) -> void:
	var wanted:=str(game.model.slot_definition(owner,sid).get("assembly",""))
	for id in game.model.assemblies:
		var build: Dictionary=game.model.assemblies[id]
		if build.definition!=wanted or not str(build.parent).is_empty() or wanted in ["hip_cylinder","knee_cylinder","chest_mount"] and not made(id):continue
		game.model.assemblies[owner].slots[sid]=id;build.parent=owner;build.parent_slot=sid;return
	super.fill(owner,sid)

func made(build: String) -> bool:return game.model.assemblies[build].slots.values().all(func(uid):return not str(uid).is_empty())
