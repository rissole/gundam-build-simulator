extends "res://tests/kit/core_bench_input.gd"
## A calf engine built on a workbench by real input (author_engine_build.py), some of
## its pages at a time (tests/leg_engine_*_test.gd): E at each part's drawer or shelf,
## a click on its place from the floor in front of the bench, the crank by its knob. The
## pages must work as written: the bell's end faces the player, and TURN swings the
## engine half round only on the pages that say so. Half built, it is there again after
## a load.
const Roundtrip = preload("res://tests/kit/save_roundtrip.gd")
const BUILD = "leg_engine_1"
const SPAN = "bench_1_span"
## The pages that begin with a half turn, as their text says.
const TURNED = ["Throttle rod"]
var saved_after := ""
var path := "user://leg-engine-bench-%d.json"%OS.get_process_id()
var bench: Dictionary
var turns: Array = []
var views := {}

func _initialize() -> void:call_deferred("run")

func run() -> void:pass

func begin() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("foot"))
	bench = World.benches().filter(func(b):return b.get("span",{}).get("id","") == SPAN)[0]
	# The robot has work before the engine; without it the manual gives the engine's cues.
	for chapter in game.manual_progress._data.chapters:
		if chapter.id == "leg_engine":chapter.after = []
	await frames(30)

func manual() -> Array:return game.runtime.definition(BUILD).manual

## The pages from `first` to `last` by hand, the ones before them supplied.
func build_pages(first: String, last: String) -> void:
	var titles: Array = manual().map(func(page):return page.title)
	var from := titles.find(first);var to := titles.find(last)
	if from > 0:
		await supply(BUILD,SPAN,from)
		# A supplied knob or nut brings its page's turns with it; the pages to come make their own.
		for page in manual().slice(from):
			for objective in page.objectives:game.equipment.get_equipment("engine_crank").engines[BUILD].made.erase(objective.get("command",""))
		if titles.slice(0,from).filter(func(title):return title in TURNED).size()%2 == 1:await turn_half("");turns.clear()
	var done := true
	for page in manual().slice(from,to+1):done = done and await page_built(page)
	expect(turns == TURNED.filter(func(title):return titles.find(title) >= from and titles.find(title) <= to),"it is turned only on the pages that say so: "+str(turns))
	expect(range(to+1).all(func(at_):return page_done(BUILD,at_)),"every page up to "+last+" is done")
	print("places seen from: ",views)

func aimed(type: String, field: String, value: String) -> bool:
	return target().get("type","") == type and str(target().get(field,"")) == value and game.automation.access_error().is_empty()

func told() -> String:
	var now := target()
	return "%s %s: %s"%[now.get("type",""),now.get("sid",now.get("build",now.get("station",now.get("kind","")))),game.automation.access_error()]

## The bulkhead from its shelf to the bench's long hold.
func hung() -> bool:
	for build in ["leg_engine_1","leg_engine_2"]:
		expect(game.bodies[build].global_position.distance_to(game.components.home_pose(build).origin) < .02 and at(build) == "loose",build+": its bulkhead lies still on the shelf")
	var ways: Array = []
	for build in ["leg_engine_2","leg_engine_1"]:
		var point := middle(build)
		await aim("in aisle 1, at the bulkhead",point,Vector3(point.x+1.25,.025,point.z))
		ways.append(aimed("assembly","build",build))
		if not ways[-1]:ways.append(told())
	expect(ways == [true,true],"each bulkhead on the shelf is aimed at from the aisle: "+str(ways))
	driver.tap(KEY_E)
	await frames(3)
	expect(at(BUILD) == "held","E picks up the bulkhead: "+at(BUILD))
	await to_hold(BUILD)
	expect(aimed("prep","station",SPAN),"the bench's long hold takes the bulkhead: "+told())
	click()
	await frames(3)
	expect(at(BUILD) == "station:"+SPAN,"a click hangs it there: "+at(BUILD))
	var axis: Vector3 = (game.bodies[BUILD].global_basis*Vector3.UP).normalized()
	expect(axis.z > .999,"the bell's end faces the player: "+str(axis))
	return at(BUILD) == "station:"+SPAN

func to_hold(build: String) -> void:
	var point: Vector3 = game.stations[SPAN].global_position
	await aim("in front of "+str(bench.title)+", at its long hold",point,Vector3(point.x,.025,float(bench.z1)+.75))
	await caught_up(game.bodies[build])

func page_built(page: Dictionary) -> bool:
	for sid in page.slots:
		if not await taken(sid) or not await fitted(sid,str(page.title)):return false
	if page.slots.is_empty():game.manual_progress.pin(BUILD,manual().find(page))
	for objective in page.objectives:
		if objective.op == "operate" and not await knob_turned(str(objective.command),str(page.title)):return false
	if page.title == saved_after:await saved()
	return true

## The hand knob dragged until its move is made, or let go for the spring to shut it.
func knob_turned(move: String, title: String) -> bool:
	var crank: Node = game.equipment.get_equipment("engine_crank")
	var guide: Node = game.manual_control_guidance
	var goal: float = crank.MOVES[move].to
	if move != "let_go":
		if not await at_knob(title+", "+move):return false
		expect(guide.visible_controls == [crank._mesh(BUILD,crank.engines[BUILD].spec.knob[0])] and crank.ghost.visible,title+": the knob is lit and the throttle's next place shows: "+str(guide.visible_controls))
		await driver.drag(Vector2(knob_way(crank)*(560.0 if goal > 0.0 else -560.0),0),24)
	await frames(30)
	expect(is_equal_approx(crank.opened(BUILD),goal) and crank.engines[BUILD].made.has(move),title+": "+move+" leaves the throttle "+("open" if goal > 0.0 else "shut")+": %.2f %s"%[crank.opened(BUILD),crank.engines[BUILD].made])
	return crank.engines[BUILD].made.has(move)

## Which way along the screen the knob is pulled to open.
func knob_way(crank: Node) -> float:
	var before: float = crank.engines[BUILD].angle
	crank.engines[BUILD].angle = .5
	crank.drag("crank:"+BUILD,Vector2(1,0))
	var way: float = signf(crank.engines[BUILD].angle-.5)
	crank.engines[BUILD].angle = before
	return way

func at_knob(label: String) -> bool:
	var crank: Node = game.equipment.get_equipment("engine_crank")
	var knob: Node3D = crank._mesh(BUILD,crank.engines[BUILD].spec.knob[0])
	var mid: Vector3 = game.stations[SPAN].global_position
	var tried: Array = []
	for x in [0.0,-.4,.4]:
		var feet := Vector3(mid.x+x,.025,float(bench.z1)+.6)
		await aim("by "+str(bench.title)+", at the hand knob",crank._grip(BUILD,knob),feet)
		driver.look(crank._grip(BUILD,knob))
		if aimed("equipment","action","crank:"+BUILD):return true
		tried.append("%.1f: %s"%[x,told()])
	expect(false,label+": the hand knob is in sight and in reach from in front of the bench: "+"; ".join(tried))
	return false

func on() -> int:
	return game.model.assemblies[BUILD].slots.values().filter(func(uid):return not str(uid).is_empty()).size()

func saved() -> void:
	game.save.path = path
	var error: String = game.save.save_now()
	var before: Dictionary = Roundtrip.state(game)
	var loaded: Node = await Roundtrip.boot_isolated(self,path)
	var differences: Array = Roundtrip.differences(before,Roundtrip.state(loaded))
	var there: Dictionary = loaded.model.assemblies[BUILD]
	# A stand's angle isn't saved: the bell's end faces the player again, as when it was hung.
	differences = differences.filter(func(line):return not str(line).begins_with(BUILD+" body moved"))
	var axis: Vector3 = (loaded.bodies[BUILD].global_basis*Vector3.UP).normalized()
	expect(error.is_empty() and loaded.restored_save and differences.is_empty() and there.location == "station:"+SPAN and axis.z > .999
		and there.slots.values().filter(func(uid):return not str(uid).is_empty()).size() == on(),"half built (%d pieces), it hangs there again after a load: %s %s"%[on(),error,"; ".join(differences)])
	loaded.get_parent().free()
	preload("res://scripts/workshop_save.gd").delete(path)
	await frames(2)

## E at the part's drawer or shelf.
func taken(sid: String) -> bool:
	var kind: String = str(game.model.slot_definition(BUILD,sid).accepts)
	# One E takes all a drawer has, so later pieces of a kind are in the pockets already.
	if game.model.pocket_for(kind) >= 0:
		driver.select_kind(kind);await frames(2)
		return true
	var bin: Node3D = game.bins.get(kind)
	if bin == null:
		expect(false,sid+": "+kind+" has a place in the parts hall");return false
	var tried: Array = []
	for reach in [1.2,.9,1.5]:
		var front_of: Vector3 = bin.global_transform*Vector3(0,.02 if bin.get_meta("drawer",false) else .1,.27)
		var feet: Vector3 = front_of+bin.global_basis.z*reach;feet.y = .025
		await aim("at the "+kind+" bin",front_of,feet)
		if target().get("kind","") == kind:break
		tried.append(told())
	expect(target().get("kind","") == kind,sid+": the aimed bin is the "+kind+" one: "+str(tried))
	driver.tap(KEY_E)
	await frames(3)
	var item: String = game.model.held_item()
	var held: bool = game.model.pocket_for(kind) >= 0 or (not item.is_empty() and game.model.items[item].kind == kind)
	expect(held,sid+": E at the bin takes a "+kind+": "+told()+" "+toast())
	if game.model.pocket_for(kind) >= 0:driver.select_kind(kind);await frames(2)
	return held

func turn_half(title: String) -> void:
	var dial: Node3D = work.turn_control(SPAN).node
	await aim("in front of "+str(bench.title)+", at its TURN dial",dial.global_position,Vector3(dial.global_position.x,.025,float(bench.z1)+.45))
	await driver.drag(Vector2(PI/Stands.SENSITIVITY,0),12)
	turns.append(title)

## A click on its place, from the first standing place in front of the bench that sees it.
func fitted(sid: String, title: String) -> bool:
	var mid: Vector3 = game.stations[SPAN].global_position
	var tried: Array = []
	for turned in 2:
		if turned == 1:
			if title not in TURNED:print("not seen before the turn: ",sid," ","; ".join(tried))
			await turn_half(title)
		var point: Vector3 = game.components.slot_point(BUILD,sid)
		for x in [point.x,mid.x,point.x-.5,point.x+.5,mid.x-.9,mid.x+.9]:
			await aim("by "+str(bench.title)+", at "+sid,point,Vector3(x,.025,float(bench.z1)+.6))
			if aimed("component","sid",sid):
				click()
				await frames(2)
				expect(filled(BUILD,sid),title+", "+sid+": a click fits it: "+told()+" "+toast())
				views[sid] = snappedf(x-mid.x,.1)
				return filled(BUILD,sid)
			tried.append("%.1f: %s"%[x-mid.x,told()])
	expect(false,title+", "+sid+": its place is in sight and in reach from in front of the bench: "+"; ".join(tried))
	return false

## What is built in both hands, and back on its bench.
func lifted() -> void:
	# Its middle offers the next part's place; the bulkhead's rim is the engine itself.
	for rim in [Vector3.ZERO,Vector3(.27,0,0),Vector3(-.27,0,0),Vector3(0,0,.27)]:
		var point: Vector3 = middle(BUILD) if rim == Vector3.ZERO else game.bodies[BUILD].global_transform*rim
		await aim("in front of "+str(bench.title)+", at the engine",point,Vector3(point.x,.025,float(bench.z1)+.6))
		if aimed("assembly","build",BUILD):break
	expect(aimed("assembly","build",BUILD),"aiming at the engine targets it: "+told())
	driver.tap(KEY_E)
	await frames(3)
	expect(at(BUILD) == "held","E lifts it off the bench: "+at(BUILD)+" "+toast())
	await to_hold(BUILD)
	expect(aimed("prep","station",SPAN),"the empty long hold takes it back: "+told())
	click()
	await frames(3)
	expect(at(BUILD) == "station:"+SPAN,"a click hangs it back: "+at(BUILD))
