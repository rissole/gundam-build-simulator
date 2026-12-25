extends "res://tests/kit/parts_trolley_section.gd"
## The parts trolley by real keys and mouse, from its place at the hall to the
## foot's work: hand parts off their shelves and onto it by a click, E and W to
## push, A and D to steer along a clear route; there the manual's first rail off
## it, carried over on foot, fitted, undone, put back and fitted again, and a
## bushing the same way at a bench; what stops it, and that it always comes free
## again. In the hall the crossings on foot are placed. How the pushing feels is
## the user's playtest.
## The first page's part, on the rack; a bench page's part, on the top deck; one for below.
const RAIL:="fa-100-a"
const RAIL_SLOT:="FA-100__001"
const BUSHING:="fa-205"
const BUSHING_SLOT:="FA-205__001"
const BELOW:="fa-104-b"

func run() -> void:
	summary_label="PARTS_TROLLEY_INPUT"
	if not await start("foot"):finish();return
	trolley=game.equipment.get_equipment("parts_trolley");driver=PlayerDriver.new(game)
	await loading()
	await stops()
	# Beside the foot's work.
	await journey("the foot",Vector3(12.0,0,.6))
	await fitting()
	await journey("the benches",Vector3(19.75,0,.5))
	await at_the_bench()
	await wedged()
	print("TROLLEY_US ",worst)
	finish()

func loading() -> void:
	expect(trolley.lights.visible==false or game.player.global_position.distance_to(trolley.global_position)<=8.0,"the lamps wait for the trolley's company")
	var step: Dictionary=game.manual_progress.tracked()
	expect(step.owner=="foot" and game.manual_progress._tracked_slots(game.runtime.definition("foot").manual[step.page])==[RAIL_SLOT] and wanted_kinds().has(RAIL),"the stage opens on the first rail's page, and its shelf is lit")
	await put(BUSHING,"top",.3,1.3)
	# On the lower deck, seen between the decks from a step away.
	await put(BELOW,"low",-.2,1.55)
	# A long part goes to the rack.
	if await take_from_shelf(RAIL):
		await driver.stage_aim("before the rack",trolley.to_global(Vector3(0,.5,.35)),beside(0,1.6),30)
		expect(aimed("store:rack:0"),"a long part goes to the rack's lowest hole: "+str(game.target.get("action","")))
		driver.click();driver.click(MOUSE_BUTTON_LEFT,false,false);await frames(3)
		expect(trolley.kinds().has(RAIL),"the rail is on the rack: "+trolley.action_error("store:rack:0:0"))
	await frames(20)
	expect(trolley.lights.visible and not wanted_kinds().has(RAIL) and not trolley.lights.lit.has(RAIL),"with the rail on it, its shelf's lamp is out")

func wanted_kinds() -> Array:return trolley.lights.needed().keys()

## At its place: into the shelving's end and back, looking round meanwhile.
func stops() -> void:
	expect(await grab(1),"E takes the bar")
	var at: Vector3=trolley.global_position
	expect(game.targeting.offered_key.is_empty() and absf(offset().x-1.2)<.05,"you stand behind it: %s"%str(offset()))
	driver.key(KEY_W);await frames(8)
	var early: float=absf(trolley.speed);await frames(52)
	expect(early>.2 and early<1.6 and absf(absf(trolley.speed)-trolley.WALK)<.05,"it gets going with weight: %.2f then %.2f m/s"%[early,trolley.speed])
	var side: float=game.player.rotation.y
	driver.look_angles(side+1.2,-.2);await frames(5)
	expect(trolley.grip==1 and absf(wrapf(game.player.rotation.y-side-1.2,-PI,PI))<.02 and absf(offset().x-1.2)<.05,"the mouse only looks")
	driver.key(KEY_W,false)
	var rolling: Vector3=trolley.global_position;await frames(40)
	var on: float=trolley.global_position.distance_to(rolling)
	expect(on>.2 and on<1.4 and is_zero_approx(trolley.speed),"it rolls on %.2f m and stops"%on)
	# S brings it back with the player ahead of it.
	driver.key(KEY_S);await frames(90);driver.key(KEY_S,false);await frames(40)
	expect(trolley.global_position.x>rolling.x+1.0 and absf(offset().x-1.2)<.05,"S pulls it back: %s"%str(trolley.global_position))
	# Turned into the shelving: both stop, still, and touch nothing.
	driver.key(KEY_D);await frames(45);driver.key(KEY_D,false);driver.key(KEY_W)
	var steady:=true
	await frames(200)
	var stood: Vector3=trolley.global_position;var feet: Vector3=game.player.global_position
	for tick in 40:
		await frames(1)
		steady=steady and trolley.global_position.distance_to(stood)<.004 and game.player.global_position.distance_to(feet)<.004
	expect(steady and trolley._depth(trolley.global_transform,trolley._ignored())==0.0,"a shelf stops both of them, without a tremble: %s"%str(trolley.global_transform))
	driver.key(KEY_W,false);driver.key(KEY_S);await frames(60)
	expect(trolley.global_position.distance_to(stood)>.8,"and it comes away again")
	await let_go()

func journey(what: String, goal: Vector3) -> void:
	expect(await grab(1 if trolley.to_local(game.player.global_position).x>0 else -1),"take the bar for "+what)
	var began: Vector3=trolley.global_position;var on: int=trolley.pieces()
	expect(await push_to(goal),"pushed to %s at %s, now %s"%[what,str(goal),str(trolley.global_position)])
	print("TROLLEY_JOURNEY ",began," -> ",trolley.global_position," yaw ",trolley.global_rotation.y)
	expect(trolley.pieces()==on and trolley.cargo.all(func(entry):return trolley.holders[entry.uids[0]].global_position.distance_to(trolley.global_position)<1.3),"with its load on it")
	await let_go()

## E on a piece on the trolley, from the first free floor round it that offers it.
func take_off(kind: String) -> String:
	if not trolley.carries_kind(kind):expect(false,kind+" is on the trolley");return ""
	var entry: Dictionary=trolley.cargo.filter(func(held):return held.kind==kind)[0]
	var middle: Vector3=trolley._box_of(entry).get_center()
	var uid: String=entry.uids.back()
	expect(trolley.manual_sources(kind).size()==1 and game.manual_placement_guidance._part_sources(kind)[0].get("trolley","")==uid,"out of the hall the manual points at the %s on it"%kind)
	for at in standing([beside(middle.x,1.35),beside(1.35,0),beside(-1.35,0)] if entry.at=="rack" else [beside(middle.x,-1.3),beside(1.45,0),beside(-1.45,0),beside(middle.x,1.4)]):
		await driver.stage_aim("beside the trolley",trolley.to_global(middle),at,6)
		if aimed("take:"+uid):break
	expect(aimed("take:"+uid) and game.targeting.offered_key=="E" and game.manual_placement_guidance._previewed({"trolley":uid}),"the %s is offered, the manual's glow at rest: %s"%[kind,str(game.target.get("action",""))])
	driver.tap(KEY_E);await frames(4)
	expect(game.model.held_item()==uid and is_instance_valid(game.components.held_body) and not trolley.holders.has(uid),"E takes the %s in the hands"%kind)
	return uid if game.model.held_item()==uid else ""

## Walked with it in the hands, aimed at its place in the build and clicked in.
func fit(owner: String, sid: String, uid: String, from: Vector3) -> bool:
	if not await walk_to(from):return false
	var there: Vector3=game.components.slot_point(owner,sid)
	driver.look(there)
	for tick in 60:
		await frames(1)
		if game.target.get("sid","")==sid and game.automation.access_error().is_empty():break
	expect(game.target.get("sid","")==sid and game.automation.access_error().is_empty(),"%s is offered in %s: %s"%[sid,owner,game.hud.target_label.text.replace("\n"," | ")])
	driver.click();driver.click(MOUSE_BUTTON_LEFT,false,false);await frames(4)
	var fitted: bool=game.model.assemblies[owner].slots[sid]==uid
	expect(fitted and game.model.held_item().is_empty(),"a click fits it: "+str(game.model.assemblies[owner].slots[sid]))
	return fitted

## Z at the part just fitted: back on the trolley, where it lay.
func undo_back(owner: String, sid: String, uid: String) -> bool:
	var lay: Dictionary=trolley.taken[uid]
	driver.look(game.components.slot_point(owner,sid));await frames(4)
	driver.tap(KEY_Z);await frames(5)
	var entry: Array=trolley.cargo.filter(func(held):return uid in held.uids)
	expect(str(game.model.assemblies[owner].slots[sid]).is_empty() and game.model.items[uid].location=="trolley" and not game.loose.has(uid) and entry.size()==1 and entry[0].at==lay.at and entry[0].cell==lay.cell,"Z takes the %s out, back to its place on the trolley: %s %s"%[sid,game.model.items[uid].location,str(entry)])
	return game.model.items[uid].location=="trolley"

## Z once something else lies in its place: loose before its own shelf, as the game
## undoes any hand part. Fetched there and put back on the trolley; that walk is placed.
func undo(owner: String, sid: String, uid: String, at: String, side: float) -> bool:
	driver.look(game.components.slot_point(owner,sid));await frames(4)
	driver.tap(KEY_Z);await frames(75)
	expect(str(game.model.assemblies[owner].slots[sid]).is_empty() and game.loose.has(uid) and game.loose[uid].global_position.distance_to(game.bins[game.model.items[uid].kind].global_position)<3.0,"Z takes the %s out, to its shelf: %s"%[sid,game.model.items[uid].location])
	if not game.loose.has(uid):return false
	var lying: Vector3=game.loose[uid].global_transform*SolidHandling.bounds(game.loose[uid]).get_center()
	var out: Vector3=game.bins[game.model.items[uid].kind].global_basis.z
	await driver.stage_aim("where it lies",lying,Vector3(lying.x,.02,lying.z)+out*.9,6)
	driver.tap(KEY_E);await frames(4)
	expect(game.model.held_item()==uid,"picked up there: "+game.hud.target_label.text)
	if game.model.held_item()!=uid:return false
	for place in standing([beside(.3,side),beside(1.45,0),beside(-1.45,0),beside(.3,-side)]):
		await driver.stage_aim("beside the trolley",trolley.to_global(Vector3(0,.5,.35)) if at=="rack" else deck_point(at,.3),place,30)
		if aimed("store:"+at):break
	expect(aimed("store:"+at),"the %s takes it again: %s %s"%[at,str(game.target.get("action","")),game.hud.target_label.text.replace("\n"," | ")])
	driver.click();driver.click(MOUSE_BUTTON_LEFT,false,false);await frames(4)
	expect(game.model.items[uid].location=="trolley","undone, it goes back on the trolley")
	return game.model.items[uid].location=="trolley"

## The purpose of it all: a real page's part from the trolley into the build.
func fitting() -> void:
	var foot:=Vector3(12.75,0,3.25)
	var rail:=await take_off(RAIL)
	if rail.is_empty() or not await fit("foot",RAIL_SLOT,rail,foot):return
	if not await undo_back("foot",RAIL_SLOT,rail):return
	if await take_off(RAIL)!=rail or not await fit("foot",RAIL_SLOT,rail,foot):return
	await frames(20)
	var step: Dictionary=game.manual_progress.tracked()
	expect(step.owner=="foot" and step.page==1,"and the manual turns to the second rail: %s %d"%[step.owner,step.page])

## The same at a workbench, the adapter supplied on a stand there.
func at_the_bench() -> void:
	var error: String=game.automation.suspend_at_station("adapter","prep9")
	expect(error.is_empty(),"the adapter stands on its bench: "+error)
	var there:=Vector3(21.25,0,.9)
	var bushing:=await take_off(BUSHING)
	if bushing.is_empty() or not await fit("adapter",BUSHING_SLOT,bushing,there):return
	if not await undo_back("adapter",BUSHING_SLOT,bushing):return
	if await take_off(BUSHING)!=bushing or not await fit("adapter",BUSHING_SLOT,bushing,there):return
	# Its place filled meanwhile.
	var other: String=game.model.uids_at("bin").filter(func(uid):return game.model.definitions.parts[game.model.items[uid].kind].carry_class=="hand" and game.model.items[uid].kind!=BUSHING and trolley._why_not(uid,trolley.taken[bushing].at,trolley.taken[bushing].cell).is_empty())[0]
	game.model.set_item_location(other,"trolley");trolley._add(other,trolley.taken[bushing].at,trolley.taken[bushing].cell);trolley._reconcile();await frames(2)
	expect(trolley._why_not(bushing,trolley.taken[bushing].at,trolley.taken[bushing].cell)!="","another part lies where the bushing lay")
	if not await undo("adapter",BUSHING_SLOT,bushing,"top",-1.3):return
	game.model.set_item_location(other,"bin");trolley._reconcile()
	if await take_off(BUSHING)!=bushing or not await fit("adapter",BUSHING_SLOT,bushing,there):return
	expect(game.model.integrity_errors().is_empty() and trolley.kinds()=={BELOW:1},"the model is sound and the rest is still on it: "+str(trolley.kinds()))

## A machine or a build that closes in on it: it eases out, and never further in.
func wedged() -> void:
	expect(await grab(1),"take the bar beside the work")
	var wall:=StaticBody3D.new();var shape:=CollisionShape3D.new();shape.shape=BoxShape3D.new();shape.shape.size=Vector3(.4,1.2,2.0)
	wall.add_child(shape);game.add_child(wall);wall.global_transform=trolley.global_transform*Transform3D(Basis.IDENTITY,Vector3(-.75,.6,0));await frames(3)
	var from: Vector3=trolley.global_position
	driver.key(KEY_W);await frames(30);driver.key(KEY_W,false);await frames(5)
	expect(trolley.global_position.distance_to(from)<.02,"no further into what has closed in on it")
	driver.key(KEY_S);await frames(30);driver.key(KEY_S,false);await frames(20)
	expect(trolley.global_position.distance_to(from)>.25 and trolley._depth(trolley.global_transform,trolley._ignored())==0.0,"but out of it")
	wall.free()
	# A menu or a pause lets go.
	game.set_paused(true);await frames(2);game.set_paused(false);await frames(2)
	expect(trolley.grip==0,"a pause lets go of the bar")
	driver.key(KEY_E,false)
	await let_go()
