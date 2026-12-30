extends "res://tests/kit/core_bench_input.gd"
## A calf engine built on a workbench by real input (author_engine_build.py), some of
## its pages at a time (tests/leg_engine_*_test.gd): E at each part's drawer or shelf,
## a click on its place from the floor in front of the bench, the crank by its knob, and
## what is put together first on a stand of the next bench, carried over and set in. The
## pages must work as written: the bell's end faces the player, and the engine is turned by
## hand only on the pages that say so. Half built, it is there again after a load.
const Roundtrip = preload("res://tests/kit/save_roundtrip.gd")
const Stages = preload("res://scripts/build_stages.gd")
const BUILD = "leg_engine_1"
const SPAN = "bench_2_span"
## Where a sub-assembly hangs: the next bench's nearer stand.
const STAND = "prep"
## Half the clear width of the shelves the first pieces stand on (tools/core_storage.py KINDS).
const HALF_BAY = .795
## How the engine is turned (y) and rolled (x) on a page, as its text says, one move after another.
const TURNED = {"Throttle rod":[Vector2(0,PI)],"Spring and plug":[Vector2(0,PI)],
	"Chamber":[Vector2(0,1.45),Vector2(-PI/2,0),Vector2(-PI/2,0),Vector2(-PI/2,0)],"Open and shut":[Vector2(-PI/2,0)],"Retaining ring":[Vector2(0,-1.45)],"Belt":[Vector2(0,PI)]}
var saved_after := ""
var path := "user://leg-engine-bench-%d.json"%OS.get_process_id()
var turns: Array = []
var moved := {}
var views := {}
## The build being worked on, where it hangs, and that bench.
var build := BUILD
var station := SPAN
var bench: Dictionary

func _initialize() -> void:call_deferred("run")

func run() -> void:pass

func begin() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("foot"))
	work_on(BUILD)
	# The robot has work before the engine; without it the manual gives the engine's cues.
	for chapter in game.manual_progress._data.chapters:
		if chapter.id == "leg_engine":chapter.after = []
	await frames(30)

func work_on(id: String) -> void:
	build = id;station = SPAN if id == BUILD else STAND
	bench = World.benches().filter(func(b):return b.get("span",{}).get("id","") == station or b.stations.any(func(spec):return spec.id == station))[0]

## The chapter's steps, {"owner","page","definition"}.
func steps() -> Array:return game.manual_progress.chapters().filter(func(chapter):return chapter.id == "leg_engine")[0].steps

func crank() -> Node:return game.equipment.get_equipment("engine_crank")

## The pages from `first` to `last` by hand, the ones before them supplied.
func build_pages(first: String, last: String) -> void:
	var all := steps();var titles: Array = all.map(func(step):return step.definition.title)
	var from := titles.find(first);var to := titles.find(last)
	if from > 0:await supply_pages(all.slice(0,from),all.slice(from))
	var done := true
	for step in all.slice(from,to+1):done = done and await page_built(step)
	expect(turns == TURNED.keys().filter(func(title):return titles.find(title) >= from and titles.find(title) <= to),"it is turned only on the pages that say so: "+str(turns))
	expect(all.slice(0,to+1).all(func(step):return page_done(step.owner,step.page)),"every page up to "+last+" is done: "+str(all.slice(0,to+1).filter(func(step):return not page_done(step.owner,step.page)).map(func(step):return step.definition.title)))
	print("places seen from: ",views)

## Setup only: the pages `before` as if built, the engine turned as they leave it.
func supply_pages(before: Array, to_come: Array) -> void:
	var stages := Stages.new(game)
	for step in before:
		work_on(step.owner)
		if at(build) == "loose":
			var error: String = game.automation.suspend_at_station(build,station)
			expect(error.is_empty(),"setup: "+build+" on "+station+" "+error)
		if not step.definition.slots.is_empty():
			var error: String = stages.fill_whole(build,step.definition.slots)
			expect(error.is_empty(),"setup: "+step.definition.title+" "+error)
	# A supplied knob screw or final chamber pin brings its page's turns with it; the pages to come make their own.
	for step in to_come:
		for objective in step.definition.objectives:crank().engines[BUILD].made.erase(objective.get("command",""))
	work_on(BUILD)
	game.refresh_assembly_collision(BUILD)
	await frames(4)
	var angle := Vector2.ZERO
	for step in before:
		for move in TURNED.get(step.definition.title,[]):angle += move
	await turn(Vector2(wrapf(angle.x,-PI,PI),wrapf(angle.y,-PI,PI)))

func aimed(type: String, field: String, value: String) -> bool:
	return target().get("type","") == type and str(target().get(field,"")) == value and game.automation.access_error().is_empty()

func told() -> String:
	var now := target()
	return "%s %s: %s"%[now.get("type",""),now.get("sid",now.get("build",now.get("station",now.get("kind","")))),game.automation.access_error()]

## `id`'s bare first piece from its shelf to its bench.
func hung(id := BUILD) -> bool:
	work_on(id)
	expect(game.bodies[id].global_position.distance_to(game.components.home_pose(id).origin) < .02 and at(id) == "loose",id+": its first piece lies still on the shelf")
	var shelf: Node3D = game.bins[game.runtime.definition(id).slots[game.runtime.definition(id).root_slot].accepts]
	var box: AABB = shelf.global_transform.affine_inverse()*game.bodies[id].global_transform*preload("res://scripts/solid_handling.gd").bounds(game.bodies[id])
	expect(box.position.x > -HALF_BAY and box.end.x < HALF_BAY,"the first piece stands clear of the shelf posts")
	var point := middle(id)
	var feet: Vector3 = point+shelf.global_basis.z*1.35
	await aim("in the aisle, at "+id,point,Vector3(feet.x,.025,feet.z))
	expect(aimed("assembly","build",id),"the first piece is aimed at from the aisle: "+told())
	driver.tap(KEY_E)
	await frames(3)
	expect(at(id) == "held","E picks up "+id+": "+at(id))
	return await set_on_bench()

## Occupying both hands must remove the working glow as well as refuse input.
func check_full_hands(machine: Node, command: String) -> void:
	var model: AssemblyModel = game.model
	var uid := model.find_item("ch-797","bin")
	expect(not uid.is_empty() and model.carry_item(uid).is_empty(),"take the heel plate for the occupied hands check")
	if uid.is_empty() or model.held_item()!=uid:return
	var objective := {"command":command}
	expect(machine.action_error(command)==machine.Refusal.HANDS_FULL and machine.manual_control_entries(objective).is_empty(),"full hands refuse "+command+" without a cue")
	model.release_item("bin")

func carry_finished(place: String, offset: Vector3) -> bool:
	if not await grasped():return false
	var point: Vector3 = game.stations[place].global_position
	var feet := point+offset
	feet.y = .025
	await aim(place,point,feet)
	await caught_up(game.bodies[build])
	expect(aimed("prep","station",place),"carry to "+place+" "+told())
	click()
	await frames(5)
	expect(at(build)=="station:"+place,place+" "+toast())
	return at(build)=="station:"+place

## The held build onto its place on the bench.
func set_on_bench() -> bool:
	await to_hold()
	expect(aimed("prep","station",station),"the bench takes "+build+": "+told())
	click()
	await frames(3)
	expect(at(build) == "station:"+station,"a click hangs it there: "+at(build)+" "+toast())
	if build == BUILD:
		var axis: Vector3 = (game.bodies[build].global_basis*Vector3.UP).normalized()
		expect(axis.z > .999,"the bell's end faces the player: "+str(axis))
	return at(build) == "station:"+station

func to_hold() -> void:
	var point: Vector3 = game.stations[station].global_position
	await aim("in front of "+str(bench.title)+", at its hold",point,Vector3(point.x,.025,float(bench.z1)+.75))
	await caught_up(game.bodies[build])

func page_built(step: Dictionary) -> bool:
	var title: String = step.definition.title
	work_on(step.owner)
	if at(build) == "loose" and not await hung(build):return false
	if step.definition.slots.is_empty():game.manual_progress.pin(step.owner,step.page)
	# The chamber goes on before its pins have the engine turned; the other pages begin with it.
	if title != "Chamber":await turned(title)
	for objective in step.definition.objectives:
		match str(objective.op):
			"seat":
				if not await carried_over(objective.slot) or (await fitted([objective.slot],title)).is_empty():return false
			"fit":
				# Alike pieces go into the places in view first.
				var open: Array = objective.slots.duplicate()
				while not open.is_empty():
					if not await taken(open[0]):return false
					var sid := await fitted(open,title)
					if sid.is_empty():return false
					open.erase(sid)
			"operate":
				if objective.command == "index":
					await stands_up_by_the_arrow()
					await turn(Vector2(PI/2,0))
					expect(crank().engines[BUILD].made.has("index"),"turned up, the finished engine catches upright")
				elif not await knob_turned(str(objective.command),title):return false
	if title == saved_after:await saved()
	return true

## Close by the bench, however the finished engine lies: the turn arrow for standing it up is all there
## on the screen, alone.
func stands_up_by_the_arrow() -> void:
	var cue: Node = game.manual_cue_marker
	var mid: Vector3 = game.stations[station].global_position
	var was: Basis = work.stands[station].pose
	for pose in [was,Basis.IDENTITY,Basis(Vector3.RIGHT,PI),Basis(Vector3.RIGHT,.6)]:
		work.set_pose(station,pose)
		await aim("close by "+str(bench.title)+", at the finished engine",mid,Vector3(mid.x,.025,float(bench.z1)+.55))
		await turning.look_at_work(station)
		await frames(12)
		expect(crane_marks()==0,"lying down, none of the crane's pickup marks light up over it")
		expect(cue.arc.visible and not cue.marker.visible and not cue.edge_arrow.visible,"lying at %s, the turn arrow shows how to stand the engine up"%pose.get_euler().snappedf(.1))
	work.set_pose(station,was)
	await frames(2)

## The finished sub-assembly for `sid`, off the next bench and into both hands.
func carried_over(sid: String) -> bool:
	var child: String = game.model.slot_definition(BUILD,sid).assembly+"_1"
	work_on(child)
	var held := await grasped()
	work_on(BUILD)
	return held

## E at the build on its bench, wherever its rim is in view. E lifts it too where the look meets one
## of its open places, as it does with screws in the picked pocket.
func grasped() -> bool:
	var tried: Array = []
	var box: AABB = preload("res://scripts/solid_handling.gd").bounds(game.bodies[build])
	for rim in [Vector3.ZERO,Vector3(.45,0,0),Vector3(-.45,0,0),Vector3(0,0,.45),Vector3(0,.45,0),Vector3(0,-.45,0)]:
		var point: Vector3 = game.bodies[build].global_transform*(box.get_center()+box.size*rim)
		await aim("in front of "+str(bench.title)+", at "+build,point,Vector3(point.x,.025,float(bench.z1)+.6))
		if lifts():break
		tried.append(told())
	expect(lifts(),"aiming at "+build+" targets it: "+"; ".join(tried))
	# A first piece with nothing on it yet is named as the part it is (targeting.gd).
	var whole: bool = game.model.bare_piece(build) or game.model.assemblies[build].slots.values().all(func(uid):return not str(uid).is_empty())
	if target().get("type","") == "assembly":expect(("Unfinished" in shown()) != whole,build+" is called unfinished only while it is: "+shown().replace("\n"," | "))
	driver.tap(KEY_E)
	await frames(3)
	expect(at(build) == "held","E lifts it off the bench: "+at(build)+" "+toast())
	return at(build) == "held"

func lifts() -> bool:
	return target().get("build","") == build if target().get("type","") == "assembly" else target().get("type","") == "component" and target().get("owner","") == build

## The hand knob dragged until its move is made, or let go for the spring to shut it.
func knob_turned(move: String, title: String) -> bool:
	var goal: float = crank().MOVES[move].to
	if move != "let_go":
		if not await at_knob(title+", "+move):return false
		expect(game.manual_control_guidance.visible_controls == [crank()._mesh(BUILD,crank().engines[BUILD].spec.knob[0])] and crank().ghost.visible,title+": the knob is lit and the throttle's next place shows: "+str(game.manual_control_guidance.visible_controls))
		var way := knob_way()
		if move == "throttle":
			# Held open by the hand, shut by the spring as soon as it lets go.
			driver.click(MOUSE_BUTTON_LEFT);await frames(1)
			for step in 24:
				var event := InputEventMouseMotion.new();event.relative = way*24.0
				game.automation.send(event);await frames(1)
			await frames(20)
			expect(crank().opened(BUILD) == 1.0,title+": the knob holds the throat open against the spring: %.2f"%crank().opened(BUILD))
			expect(crank().engines[BUILD].made.has(move),title+": opening it is a move of its own")
			driver.click(MOUSE_BUTTON_LEFT,false,false);await frames(1)
			return crank().engines[BUILD].made.has(move)
		await driver.drag(way*(560.0 if goal > 0.0 else -560.0),24)
	await frames(30)
	expect(is_equal_approx(crank().opened(BUILD),goal) and crank().engines[BUILD].made.has(move),title+": "+move+" leaves the throttle "+("open" if goal > 0.0 else "shut")+": %.2f %s"%[crank().opened(BUILD),crank().engines[BUILD].made])
	return crank().engines[BUILD].made.has(move)

## Which way along the screen the knob is pulled to open.
func knob_way() -> Vector2:
	var before: float = crank().engines[BUILD].angle
	var way := Vector2.ZERO
	for along in [Vector2.RIGHT,Vector2.DOWN]:
		crank().engines[BUILD].angle = .5
		crank().drag("crank:"+BUILD,along)
		way += along*(crank().engines[BUILD].angle-.5)
	crank().engines[BUILD].angle = before
	return way.normalized()

func at_knob(label: String) -> bool:
	var knob: Node3D = crank()._mesh(BUILD,crank().engines[BUILD].spec.knob[0])
	var mid: Vector3 = game.stations[station].global_position
	var tried: Array = []
	for x in [0.0,-.4,.4]:
		var feet := Vector3(mid.x+x,.025,float(bench.z1)+.6)
		await aim("by "+str(bench.title)+", at the hand knob",crank()._grip(BUILD,knob),feet)
		driver.look(crank()._grip(BUILD,knob))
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
	expect(error.is_empty() and loaded.restored_save and differences.is_empty() and there.location == "station:"+SPAN
		and there.slots.values().filter(func(uid):return not str(uid).is_empty()).size() == on(),"saved at %d pieces, it hangs there again as it was turned after a load: %s %s"%[on(),error,"; ".join(differences)])
	loaded.get_parent().free()
	preload("res://scripts/workshop_save.gd").delete(path)
	await frames(2)

## E at the part's drawer or shelf.
func taken(sid: String) -> bool:
	var kind: String = str(game.model.slot_definition(build,sid).accepts)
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

## The work rolled by `by.x` along the bench and spun by `by.y` on itself, with R held.
func turn(by: Vector2) -> void:
	if by.length() < .1:return
	await pose_to(station,Basis(Vector3.RIGHT,by.x)*work.stands[station].pose*Basis(Vector3.UP,by.y))

## A click on the first of `open` in view from somewhere in front of the bench, once turned as the
## page says if need be: which one, or "".
func fitted(open: Array, title: String) -> String:
	var mid: Vector3 = game.stations[station].global_position
	var whole: bool = game.model.slot_definition(build,open[0]).has("assembly")
	while true:
		var tried: Array = []
		for sid in open:
			var point: Vector3 = game.components.slot_point(build,sid)
			for x in [point.x,mid.x] if open.size() > 4 else [point.x,mid.x,point.x-.5,point.x+.5,mid.x-.9,mid.x+.9]:
				await aim("by "+str(bench.title)+", at "+sid,point,Vector3(x,.025,float(bench.z1)+(.75 if whole else .6)))
				if whole:await caught_up(game.bodies[game.held_build()])
				if (aimed("mount","build",game.held_build()) if whole else aimed("component","sid",sid)):
					click()
					await frames(2)
					expect(filled(build,sid),title+", "+sid+": a click fits it: "+told()+" "+toast())
					views[sid] = snappedf(x-mid.x,.1)
					return sid if filled(build,sid) else ""
				tried.append("%s %.1f: %s"%[sid,x-mid.x,told()])
		if not await turned(title):
			expect(false,"%s, %s: a place is in sight and in reach from in front of the bench: %s"%[title,", ".join(open),"; ".join(tried)])
			return ""
	return ""

## The page's next turn, or false when its text has no more.
func turned(title: String) -> bool:
	var made: int = moved.get(title,0)
	if made >= TURNED.get(title,[]).size():return false
	if made == 0:turns.append(title)
	moved[title] = made+1
	await turn(TURNED[title][made])
	return true

## What is built in both hands, and back on its bench.
func lifted() -> void:
	work_on(BUILD)
	if not await grasped():return
	await to_hold()
	expect(aimed("prep","station",station),"the empty long hold takes it back: "+told())
	click()
	await frames(3)
	expect(at(build) == "station:"+station,"a click hangs it back: "+at(build))

## How many of the crane's pickup marks light up.
func crane_marks() -> int:
	var crane=game.equipment.get_equipment("service_crane")
	return crane.markers.values().filter(func(mark):return mark.visible and mark.material_override==crane.ride.glow).size()
