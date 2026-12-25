extends "res://tests/kit/crane_ride_section.gd"
## The parts trolley by real keys and mouse, from its place at the hall to the
## foot's work: hand parts off their shelves and onto it by a click, E and W to
## push, A and D to steer along a clear route; there the manual's first rail off
## it, carried over on foot, fitted, undone, put back and fitted again, and a
## bushing the same way at a bench; what stops it, and that it always comes free
## again. In the hall the crossings on foot are placed. How the pushing feels is
## the user's playtest.
const GRID:=.25
const SPARE:=.04
## The first page's part, on the rack; a bench page's part, on the top deck; one for below.
const RAIL:="fa-100-a"
const RAIL_SLOT:="FA-100__001"
const BUSHING:="fa-205"
const BUSHING_SLOT:="FA-205__001"
const BELOW:="fa-104-b"
var trolley: Node
var worst:={"aim":0,"push":0}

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

func aimed(action: String) -> bool:return str(game.target.get("action","")).begins_with(action) and game.target.get("controller")==trolley
func deck_point(at: String, x: float, z: float=0.0) -> Vector3:return trolley.to_global(Vector3(x,trolley.DECKS[at].y,trolley.DECK_Z+z))
func beside(x: float, z: float) -> Vector3:return trolley.to_global(Vector3(x,.02,z))

func take_from_shelf(kind: String) -> bool:
	var bin: Node3D=game.bins[kind]
	var point: Vector3=game.storage.aim_point(bin)
	var feet:=point+bin.global_basis.z*1.0;feet.y=.02
	await driver.stage_aim("at the shelf of "+kind,point,feet)
	driver.tap(KEY_E);await frames(3)
	return not game.model.held_item().is_empty() and game.model.items[game.model.held_item()].kind==kind

func put(kind: String, at: String, x: float, side: float) -> bool:
	if not await take_from_shelf(kind):expect(false,"carry "+kind);return false
	await driver.stage_aim("beside the trolley",deck_point(at,x),beside(x,side),30)
	var uid: String=game.model.held_item()
	var began:=Time.get_ticks_usec();trolley.controls();worst.aim=maxi(worst.aim,Time.get_ticks_usec()-began)
	expect(aimed("store:"+at) and trolley._ghost.visible and trolley._ghost.material_override==trolley._fits_colour and game.hud.target_panel.visible,"%s: green on the %s deck where the view meets it: %s %s"%[kind,at,str(game.target.get("action","")),trolley.action_error(str(game.target.get("action","")))])
	driver.click();driver.click(MOUSE_BUTTON_LEFT,false,false);await frames(3)
	expect(game.model.items[uid].location=="trolley" and trolley.holders.has(uid) and not is_instance_valid(game.components.held_body),"a click sets "+kind+" down on it")
	return game.model.items[uid].location=="trolley"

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

func grab(end: int) -> bool:
	await driver.stage_aim("behind the push bar",trolley.to_global(Vector3(end*.62,trolley.BAR_Y,trolley.DECK_Z)),beside(end*1.45,trolley.DECK_Z),6)
	expect(aimed("push:"+str(end)),"the bar is aimed at: "+str(game.target.get("action","")))
	driver.key(KEY_E);await frames(20)
	return trolley.grip==end

func let_go() -> void:
	for code in [KEY_W,KEY_S,KEY_A,KEY_D,KEY_SHIFT,KEY_E]:driver.key(code,false)
	await frames(25)
	expect(trolley.grip==0 and is_zero_approx(trolley.speed),"let go, it stays")

func offset() -> Vector3:return trolley.to_local(game.player.global_position)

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

## A way over the open floor for the trolley, nose first as it is pushed: straight on
## where it is clear along that line, turning only where it is clear any way round.
func route(goal: Vector3) -> Array:
	var mine: Array[RID]=trolley._ignored();mine.append(game.player.get_rid())
	var known:={}
	# `turn`: eighths of a full turn from +x, for the cart's own +x.
	var clear:=func(cell: Vector2i, turn: int) -> bool:
		var key:=Vector3i(cell.x,cell.y,turn%8)
		if not known.has(key):
			var at:=Transform3D(Basis(Vector3.UP,turn*PI/4),Vector3(cell.x*GRID,0,cell.y*GRID))
			# With room to spare either side.
			known[key]=[-SPARE,SPARE].all(func(aside):return trolley._depth(at.translated_local(Vector3(0,0,aside)),mine)==0.0)
		return known[key]
	var behind: int=0 if trolley.grip<0 else 4
	return way_over(trolley.global_position,goal,2,func(cell: Vector2i, going: int, was: int) -> bool:
		if going==was:return clear.call(cell,going*2+behind)
		return range(8).all(func(turn):return clear.call(cell,turn)))

const WAYS:=[Vector2i(1,0),Vector2i(0,-1),Vector2i(-1,0),Vector2i(0,1)]

## The shortest way over the grid where `clear(cell, going, was)` holds, `near` cells
## round the start taken as they are.
func way_over(from: Vector3, goal: Vector3, near: int, clear: Callable) -> Array:
	var first:=Vector2i(roundi(from.x/GRID),roundi(from.z/GRID))
	var last:=Vector2i(roundi(goal.x/GRID),roundi(goal.z/GRID))
	var came:={};var queue: Array=[]
	for going in 4:came[Vector3i(first.x,first.y,going)]=null;queue.append(Vector3i(first.x,first.y,going))
	var found: Variant=null
	var next_up:=0
	while next_up<queue.size():
		var at: Vector3i=queue[next_up];next_up+=1
		var cell:=Vector2i(at.x,at.y)
		if cell==last:found=at;break
		for going in 4:
			var next: Vector2i=cell+(WAYS[going] if going==at.z else Vector2i.ZERO)
			var state:=Vector3i(next.x,next.y,going)
			if came.has(state) or absi(next.x)>96 or next.y<-24 or next.y>56:continue
			if (absi(next.x-first.x)>=near or absi(next.y-first.y)>=near) and not clear.call(next,going,at.z):continue
			came[state]=at;queue.append(state)
	var way: Array=[]
	while found!=null:
		var here:=Vector3(found.x*GRID,0,found.y*GRID)
		if way.is_empty() or way[0]!=here:way.push_front(here)
		found=came[found]
	return way.slice(1)

## On foot by W and the mouse, round what stands there, the trolley too.
func walk_to(goal: Vector3) -> bool:
	var mine: Array[RID]=[game.player.get_rid()]
	if is_instance_valid(game.components.held_body):mine.append(game.components.held_body.get_rid())
	var person:=AABB(Vector3(-.32,.1,-.32),Vector3(.64,1.6,.64))
	var way:=way_over(game.player.global_position,goal,1,func(cell: Vector2i, _going: int, _was: int) -> bool:return trolley._overlap(person,Transform3D(Basis.IDENTITY,Vector3(cell.x*GRID,0,cell.y*GRID)),game.WORLD_MASK,mine)==null)
	for i in way.size():
		# Straight runs in one go, as a person walks.
		if i+1<way.size() and i>0 and (way[i+1]-way[i]).is_equal_approx(way[i]-way[i-1]):continue
		if not await driver.walk(way[i],300,.09,0):break
	var there: bool=not way.is_empty() and (game.player.global_position*Vector3(1,0,1)).distance_to(way[-1])<.3
	expect(there,"walked to %s in %d stretches: %s"%[str(goal),way.size(),str(game.player.global_position)])
	return there

## Holds E and steers by the keys, as a player does, until it is near `goal`: where it
## won't go on, S backs it off for another try. `backs` counts those.
func push_to(goal: Vector3, limit: int=2400) -> bool:
	var way:=route(goal)
	if way.is_empty():return false
	var held:={};var costs: Array=[];var backs:=0;var back:=0;var still:=0
	var was: Transform3D=trolley.global_transform
	var press:=func(code: Key, on: bool):
		if held.get(code,false)!=on:held[code]=on;driver.key(code,on)
	for tick in limit:
		while way.size()>1 and trolley.global_position.distance_to(way[0])<.6:way.pop_front()
		if trolley.global_position.distance_to(goal)<.35:break
		var nose: Vector3=trolley.global_basis.x*-trolley.grip
		var off: float=nose.signed_angle_to(way[0]-trolley.global_position,Vector3.UP)
		still=still+1 if trolley.global_position.distance_to(was.origin)<.002 and trolley.global_basis.x.distance_to(was.basis.x)<.002 else 0
		was=trolley.global_transform
		if still>25 and back==0:back=40;backs+=1;still=0
		press.call(KEY_S,back>0);press.call(KEY_A,back==0 and off>.12);press.call(KEY_D,back==0 and off<-.12);press.call(KEY_W,back==0 and absf(off)<.35)
		back=maxi(0,back-1)
		var began:=Time.get_ticks_usec();trolley.physics(0.0);costs.append(Time.get_ticks_usec()-began)
		await frames(1)
	costs.sort();print("TROLLEY_PUSH ",way.size()," left of the way, backed off ",backs,", ticks ",costs.size(),", us median ",costs[costs.size()/2]," p95 ",costs[costs.size()*95/100])
	for code in held:driver.key(code,false)
	await frames(30)
	return trolley.global_position.distance_to(goal)<.8

func journey(what: String, goal: Vector3) -> void:
	expect(await grab(1 if trolley.to_local(game.player.global_position).x>0 else -1),"take the bar for "+what)
	var began: Vector3=trolley.global_position;var on: int=trolley.pieces()
	expect(await push_to(goal),"pushed to %s at %s, now %s"%[what,str(goal),str(trolley.global_position)])
	print("TROLLEY_JOURNEY ",began," -> ",trolley.global_position," yaw ",trolley.global_rotation.y)
	expect(trolley.pieces()==on and trolley.cargo.all(func(entry):return trolley.holders[entry.uids[0]].global_position.distance_to(trolley.global_position)<1.3),"with its load on it")
	await let_go()

## A place to stand for the piece of `kind` on it, at the deck's or the rack's side.
func stand_for_piece(kind: String) -> Array:
	var entry: Dictionary=trolley.cargo.filter(func(held):return held.kind==kind)[0]
	var middle: Vector3=trolley._box_of(entry).get_center()
	return [trolley.to_global(middle),beside(middle.x,1.35 if entry.at=="rack" else -1.3),entry.uids.back()]

## E on a piece on the trolley, from the floor beside it.
func take_off(kind: String) -> String:
	if not trolley.carries_kind(kind):expect(false,kind+" is on the trolley");return ""
	var place:=stand_for_piece(kind)
	var uid: String=place[2]
	expect(trolley.manual_sources(kind).size()==1 and game.manual_placement_guidance._part_sources(kind)[0].get("trolley","")==uid,"out of the hall the manual points at the %s on it"%kind)
	await driver.stage_aim("beside the trolley",place[0],place[1],6)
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

## Z at the part just fitted: loose before its own shelf, as the game undoes any
## hand part. Fetched there and put back on the trolley; that walk is placed.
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
	await driver.stage_aim("beside the trolley",trolley.to_global(Vector3(0,.5,.35)) if at=="rack" else deck_point(at,.3),beside(.3,side),30)
	expect(aimed("store:"+at),"the %s takes it again: %s %s"%[at,str(game.target.get("action","")),game.hud.target_label.text.replace("\n"," | ")])
	driver.click();driver.click(MOUSE_BUTTON_LEFT,false,false);await frames(4)
	expect(game.model.items[uid].location=="trolley","undone, it goes back on the trolley")
	return game.model.items[uid].location=="trolley"

## The purpose of it all: a real page's part from the trolley into the build.
func fitting() -> void:
	var foot:=Vector3(12.75,0,3.25)
	var rail:=await take_off(RAIL)
	if rail.is_empty() or not await fit("foot",RAIL_SLOT,rail,foot):return
	if not await undo("foot",RAIL_SLOT,rail,"rack",1.35):return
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
	if not await undo("adapter",BUSHING_SLOT,bushing,"top",-1.3):return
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
