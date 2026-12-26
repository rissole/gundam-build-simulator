extends "res://tests/kit/crane_ride_section.gd"
## The parts trolley by the player's own keys and mouse (parts_trolley_input_test,
## parts_trolley_floor_test): a part off its shelf and onto it, the bar taken and let
## go, pushed along a clear way, and the walks round it.
const GRID:=.25
const SPARE:=.04
var trolley: Node
var worst:={"aim":0}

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

func grab(end: int) -> bool:
	await driver.stage_aim("behind the push bar",trolley.to_global(Vector3(end*.62,trolley.BAR_Y,trolley.DECK_Z)),beside(end*1.45,trolley.DECK_Z),6)
	expect(aimed("push:"+str(end)),"the bar is aimed at: "+str(game.target.get("action","")))
	driver.key(KEY_E);await frames(20)
	expect(trolley.grip==end,"E takes the bar")
	return trolley.grip==end

func let_go() -> void:
	for code in [KEY_W,KEY_S,KEY_A,KEY_D,KEY_SHIFT,KEY_E]:driver.key(code,false)
	await frames(25)
	expect(trolley.grip==0 and is_zero_approx(trolley.speed),"let go, it stays")

func offset() -> Vector3:return trolley.to_local(game.player.global_position)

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
	# Include a deep-aisle shelf when the route goes there, without searching the
	# full depth of the hall on short trips between the benches.
	var north:=mini(-24,mini(first.y,last.y)-2)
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
			if came.has(state) or absi(next.x)>96 or next.y<north or next.y>56:continue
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

## Free floor to stand on by the trolley, at a side or an end of it.
func standing(places: Array) -> Array:
	var person:=AABB(Vector3(-.3,.1,-.3),Vector3(.6,1.6,.6))
	return places.filter(func(at):return trolley._overlap(person,Transform3D(Basis.IDENTITY,at),PhysicsLayers.ALL,[game.player.get_rid()] as Array[RID])==null)

## E on a piece on the trolley, from the first free floor round it that offers it.
func take_off(kind: String, wanted: String = "") -> String:
	if not trolley.carries_kind(kind):expect(false,kind+" is on the trolley");return ""
	var stacks: Array=trolley.cargo.filter(func(held):return held.kind==kind)
	var match_uid: Array=stacks.filter(func(stack):return wanted.is_empty() or stack.uids.back()==wanted)
	if match_uid.is_empty():expect(false,kind+" is available at the manual's cue");return ""
	var entry: Dictionary=match_uid.front()
	var bounds: AABB=trolley._box_of(entry)
	var middle:=bounds.get_center()
	# The centre of a brick in a full row can be behind the next one.
	if entry.at=="top":middle.y=bounds.end.y-minf(bounds.size.y*.1,.005)
	var uid: String=entry.uids.back()
	var sources: Array=game.manual_placement_guidance._part_sources(kind)
	expect(sources.size()==stacks.size() and sources==trolley.manual_sources(kind) and sources.any(func(source):return source.get("trolley","")==uid),"out of the hall the manual points at the %s on it"%kind)
	for at in standing([beside(middle.x,1.35),beside(1.35,0),beside(-1.35,0)] if entry.at=="rack" else [beside(middle.x,-1.3),beside(1.45,0),beside(-1.45,0),beside(middle.x,1.4)]):
		await driver.stage_aim("beside the trolley",trolley.to_global(middle),at,6)
		driver.look(trolley.to_global(middle))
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
