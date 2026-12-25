extends "res://tests/kit/crane_ride_section.gd"
## The parts trolley by real keys and mouse, from its place at the hall to the
## foot benches: a hand part off its shelf and onto a deck by a click, E and W to
## push, A and D to steer along a clear route, a part off it and into the foot,
## undone; what stops it, and that it always comes free again. Crossings on foot
## are placed. How the pushing feels is the user's playtest.
const GRID:=.25
var trolley: Node
var worst:={"aim":0,"push":0}

func run() -> void:
	summary_label="PARTS_TROLLEY_INPUT"
	if not await start("foot"):finish();return
	trolley=game.equipment.get_equipment("parts_trolley");driver=PlayerDriver.new(game)
	await loading()
	await stops()
	await journey()
	await fitting()
	await wedged()
	print("TROLLEY_US ",worst)
	finish()

func aimed(action: String) -> bool:return str(game.target.get("action","")).begins_with(action) and game.target.get("controller")==trolley
func deck_point(at: String, x: float, z: float=0.0) -> Vector3:return trolley.to_global(Vector3(x,trolley.DECKS[at].y,trolley.DECK_Z+z))
func beside(x: float, z: float) -> Vector3:return trolley.to_global(Vector3(x,.02,z))

## Hand kinds the lamps are lit for, that go on a deck.
func wanted() -> Array:
	return trolley.lights.needed().keys().filter(func(kind):return game.model.definitions.parts[kind].carry_class!="pocket" and not trolley.is_long(kind))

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
	var kinds:=wanted()
	expect(not kinds.is_empty(),"the pages ahead need a hand part for a deck")
	if kinds.is_empty():return
	if not await put(kinds[0],"top",.3,1.3):return
	# The next goes on the lower deck, seen between the decks from a step away.
	var low: Array=game.storage.shelf_kinds.filter(func(kind):return kind!=kinds[0] and str(game.bins[kind].get_meta("section")).begins_with("foot") and game.model.definitions.parts[kind].carry_class in ["hand","two_hand"] and not trolley.is_long(kind) and not trolley.attitude(kind,"low").is_empty())
	await put(low[0],"low",-.2,1.55)
	await frames(20)
	expect(trolley.lights.visible and not trolley.lights.lit.has(kinds[0]) or trolley.lights.lit.get(kinds[0],0)>0,"its shelf's lamp follows")
	# A long part goes to the rack.
	if await take_from_shelf("fa-100-a"):
		await driver.stage_aim("before the rack",trolley.to_global(Vector3(0,.5,.35)),beside(0,1.6),30)
		expect(aimed("store:rack:0"),"a long part goes to the rack's lowest hole: "+str(game.target.get("action","")))
		driver.click();driver.click(MOUSE_BUTTON_LEFT,false,false);await frames(3)
		expect(trolley.kinds().has("fa-100-a"),"the rail is on the rack: "+trolley.action_error("store:rack:0:0"))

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

## A clear way over the open floor for the trolley in any direction.
func route(goal: Vector3) -> Array:
	var open:={}
	var first:=Vector2i(roundi(trolley.global_position.x/GRID),roundi(trolley.global_position.z/GRID))
	var free:=func(cell: Vector2i) -> bool:
		if absi(cell.x-first.x)<5 and absi(cell.y-first.y)<5:return true
		if not open.has(cell):open[cell]=[0.0,PI/4,PI/2,PI*.75].all(func(yaw):return trolley._depth(Transform3D(Basis(Vector3.UP,yaw),Vector3(cell.x*GRID,0,cell.y*GRID)),trolley._ignored()+[game.player.get_rid()] as Array[RID])==0.0)
		return open[cell]
	var last:=Vector2i(roundi(goal.x/GRID),roundi(goal.z/GRID))
	var came:={first:first};var queue: Array=[first]
	while not queue.is_empty():
		var cell: Vector2i=queue.pop_front()
		if cell==last:break
		for step in [Vector2i(1,0),Vector2i(-1,0),Vector2i(0,1),Vector2i(0,-1)]:
			var next: Vector2i=cell+step
			if came.has(next) or absi(next.x)>72 or next.y<-24 or next.y>56 or not free.call(next):continue
			came[next]=cell;queue.append(next)
	if not came.has(last):return []
	var way: Array=[]
	var at:=last
	while at!=first:way.push_front(Vector3(at.x*GRID,0,at.y*GRID));at=came[at]
	return way

## Holds E and steers by the keys, as a player does, until it is near `goal`.
func push_to(goal: Vector3, limit: int=2400) -> bool:
	var way:=route(goal)
	if way.is_empty():return false
	var held:={}
	var press:=func(code: Key, on: bool):
		if held.get(code,false)!=on:held[code]=on;driver.key(code,on)
	for tick in limit:
		while way.size()>1 and trolley.global_position.distance_to(way[0])<.7:way.pop_front()
		if trolley.global_position.distance_to(goal)<.35:break
		var nose: Vector3=trolley.global_basis.x*-trolley.grip
		var off: float=nose.signed_angle_to(way[0]-trolley.global_position,Vector3.UP)
		press.call(KEY_A,off>.12);press.call(KEY_D,off<-.12);press.call(KEY_W,absf(off)<.45)
		var began:=Time.get_ticks_usec();trolley.physics(0.0);worst.push=maxi(worst.push,Time.get_ticks_usec()-began)
		await frames(1)
	for code in held:driver.key(code,false)
	await frames(30)
	return trolley.global_position.distance_to(goal)<.8

func bench() -> Vector3:
	var best:=Vector3.INF
	for x in range(36,70):
		for z in range(0,40):
			var at:=Vector3(x*GRID,0,z*GRID)
			if at.distance_to(Vector3(13.6,0,1.0))<best.distance_to(Vector3(13.6,0,1.0)) and [0.0,PI/4,PI/2,PI*.75].all(func(yaw):return trolley._depth(Transform3D(Basis(Vector3.UP,yaw),at),trolley._ignored())==0.0) and not route(at).is_empty():best=at
	return best

func journey() -> void:
	trolley.request("take:"+str(trolley.cargo.filter(func(entry):return entry.kind=="fa-100-a").map(func(entry):return entry.uids[0]).front())) if trolley.kinds().has("fa-100-a") else ""
	driver.tap(KEY_B);await frames(3)
	expect(not trolley.kinds().has("fa-100-a") and game.model.held_item().is_empty(),"B puts a part from it back on its shelf")
	expect(await grab(1 if game.player.global_position.x>trolley.global_position.x else -1),"take the bar again")
	var goal:=bench()
	var began: Vector3=trolley.global_position
	if goal==Vector3.INF:expect(false,"a way to the foot's work from "+str(trolley.global_position));return
	expect(await push_to(goal),"pushed to the foot's work at %s, now %s"%[str(goal),str(trolley.global_position)])
	print("TROLLEY_JOURNEY ",began," -> ",trolley.global_position," at (13.6, 1.0) + ",trolley.global_position.distance_to(Vector3(13.6,0,1)))
	expect(trolley.pieces()==2 and trolley.cargo.all(func(entry):return trolley.holders[entry.uids[0]].global_position.distance_to(trolley.global_position)<1.3),"with its load on it")
	await let_go()

func fitting() -> void:
	if trolley.cargo.is_empty():expect(false,"a load to fit");return
	var step: Dictionary=game.manual_progress.tracked()
	var kind: String=trolley.cargo[0].kind
	expect(trolley.manual_sources(kind).size()==1 and game.manual_placement_guidance._part_sources(kind)[0].has("trolley"),"out of the hall the manual points at the piece on it")
	var uid: String=trolley.cargo[0].uids[0]
	var middle: Vector3=trolley.to_global(trolley._box_of(trolley.cargo[0]).get_center())
	await driver.stage_aim("beside the trolley",middle,beside(trolley._box_of(trolley.cargo[0]).get_center().x,-1.3),6)
	expect(aimed("take:"+uid) and game.targeting.offered_key=="E","the part is offered: "+str(game.target.get("action","")))
	expect(game.manual_placement_guidance._previewed({"trolley":uid}),"and the manual's glow rests under the aim")
	driver.tap(KEY_E);await frames(4)
	expect(game.model.held_item()==uid and is_instance_valid(game.components.held_body) and not trolley.holders.has(uid),"E takes it in the hands")
	print("TROLLEY_STEP ",step.owner," ",step.page," ",kind)
	# Fitted and undone by the model's own rules: where it came from leaves no trace.
	var seat:=""
	for sid in game.model.assemblies[step.owner].slots:
		if game.model.slot_definition(step.owner,sid).get("accepts","")==kind and game.model.placement_error(step.owner,sid,uid).is_empty():seat=sid;break
	if not seat.is_empty():
		var held: Node=game.components.held_body
		expect(game.model.install(step.owner,seat,uid).ok,"it fits "+seat)
		game.components.held_body=null;held.queue_free();game.components.sync(step.owner);await frames(3)
		driver.tap(KEY_Z);await frames(4)
		expect(game.model.items[uid].location in ["bin","held","loose"],"undone, it is "+game.model.items[uid].location)
	else:driver.tap(KEY_B);await frames(3)
	if not game.model.held_item().is_empty():driver.tap(KEY_B);await frames(3)
	expect(game.model.integrity_errors().is_empty(),"and the model is sound")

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
