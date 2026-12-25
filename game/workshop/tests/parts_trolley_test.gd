extends "res://tests/kit/crane_ride_section.gd"
## The parts trolley's rules without input: where parts lie on it, what the model
## and a save make of them, which shelves its lamps light, and that its place is
## clear (parts_trolley_input_test drives it by keys and mouse).
const Save=preload("res://scripts/workshop_save.gd")
var trolley: Node
var PATH:="user://parts-trolley-test-%d.json"%OS.get_process_id()

func run() -> void:
	summary_label="PARTS_TROLLEY"
	if not await start("foot"):finish();return
	trolley=game.equipment.get_equipment("parts_trolley")
	expect(trolley!=null and trolley.global_position.is_equal_approx(trolley.HOME) and trolley.cargo.is_empty(),"a stage starts with the trolley at its place, empty")
	expect(trolley._depth(trolley.global_transform,trolley._ignored())==0.0,"its place is clear of every solid")
	expect(trolley.HALF.x*2<=1.6,"it stands inside its painted outline")
	way_past()
	packing()
	await refusals()
	await lamps()
	await saves()
	await take_backs()
	Save.delete(PATH)
	finish()

## Between the parked arm rig and the foot cradle, the way to the benches: room to spare
## either side of it, whichever way round it goes.
func way_past() -> void:
	var room:=INF
	for x in range(48,69):
		for turn in [0.0,PI]:
			for side in [-1,1]:
				var spare:=0.0
				while spare<1.0 and trolley._depth(Transform3D(Basis(Vector3.UP,turn),Vector3(x*.25,0,.375+side*spare)),trolley._ignored())==0.0:spare+=.05
				room=minf(room,spare-.05)
	expect(room>=.35,"it passes the parked arm rig with %.2f m either side"%room)

func uids(kind: String) -> Array:return game.model.uids_at("bin").filter(func(uid):return game.model.items[uid].kind==kind)

## Puts one stocked part on the trolley through the model's own rules.
func put(kind: String) -> bool:
	var room: Array=trolley.room_for(kind)
	var stock:=uids(kind)
	if room.is_empty() or stock.is_empty() or not game.model.carry_item(stock[0]).is_empty():return false
	if not game.model.load_trolley(stock[0]).is_empty():return false
	trolley._add(stock[0],room[0],room[1]);trolley._reconcile()
	return true

func boxed(uid: String) -> AABB:
	var shown: MeshInstance3D=trolley.holders[uid].get_child(0)
	return trolley.holders[uid].transform*shown.transform*shown.mesh.get_aabb()

func empty() -> void:
	for uid in game.model.uids_at("trolley"):game.model.set_item_location(uid,"bin")
	trolley._reconcile()

func packing() -> void:
	var by_hand: Array=[]
	var kinds: Array=game.model.definitions.parts.keys().filter(func(kind):return game.model.definitions.parts[kind].carry_class in ["hand","two_hand"] and not uids(kind).is_empty())
	for kind in kinds:
		if trolley.room_for(kind).is_empty():by_hand.append(kind)
	print("TROLLEY_BY_HAND ",by_hand.size()," of ",kinds.size()," ",by_hand)
	expect(by_hand.size()*8<kinds.size(),"nearly every hand part fits the empty trolley")
	var flat: Array=kinds.filter(func(kind):return trolley.stack_limit(kind,"low")>1 and uids(kind).size()>1)
	var long: Array=kinds.filter(func(kind):return trolley.is_long(kind) and trolley.attitude(kind,"rack").get("size",Vector3.ONE).y<.4)
	kinds=flat+long+kinds.filter(func(kind):return kind not in flat and kind not in long)
	var on:=0
	for kind in kinds:
		for uid in uids(kind):
			if put(kind):on+=1
	print("TROLLEY_FULL ",on," pieces, ",trolley.cargo.size()," places")
	print("TROLLEY_RACK ",trolley.cargo.filter(func(entry):return entry.at=="rack").map(func(entry):return [entry.kind,entry.cell[0]]))
	expect(on>=15 and trolley.cargo.filter(func(entry):return entry.at=="rack").size() in [2,3,4],"it fills: %d pieces"%on)
	var boxes: Array=trolley.cargo.map(func(entry):return [entry.at,trolley._shrunk(trolley._box_of(entry),.006)])
	var apart:=true;var inside:=true
	for i in boxes.size():
		var room: AABB=AABB(Vector3(-1.5,.2,.24),Vector3(3,1.1,.47)) if boxes[i][0]=="rack" else AABB(Vector3(-.61,trolley.DECKS[boxes[i][0]].y,-.41),Vector3(1.22,trolley.DECKS[boxes[i][0]].room+.01,.62))
		if not room.encloses(boxes[i][1]):inside=false;print("OUTSIDE ",trolley.cargo[i]," ",boxes[i][1])
		for j in range(i+1,boxes.size()):
			if boxes[i][1].intersects(boxes[j][1]):apart=false;print("OVERLAP ",trolley.cargo[i]," ",trolley.cargo[j])
	expect(apart,"no two places overlap")
	expect(inside,"nothing overhangs a deck or its height")
	expect(trolley.cargo.any(func(entry):return entry.uids.size()>1),"flat ones of a kind lie on each other")
	var drawn: bool=trolley.cargo.all(func(entry):return trolley._box_of({"at":entry.at,"cell":entry.cell,"kind":entry.kind,"uids":[0]}).grow(.03).encloses(boxed(entry.uids[0])))
	for entry in trolley.cargo:
		if not trolley._box_of({"at":entry.at,"cell":entry.cell,"kind":entry.kind,"uids":[0]}).grow(.03).encloses(boxed(entry.uids[0])):print("TROLLEY_DRAWN ",entry.kind," ",entry.at," ",trolley._box_of(entry)," ",boxed(entry.uids[0]))
	expect(drawn,"every part is drawn where it is stored")
	expect(game.model.integrity_errors().is_empty() and not trolley._solids.top.disabled and not trolley._solids.rack.disabled,"the model is sound and the load is solid")
	empty()
	expect(trolley.cargo.is_empty() and trolley.holders.is_empty() and trolley._solids.top.disabled,"emptied, nothing of it is left")
	# A pocket part, a wrong place and full hands are refused.
	var hand: String=uids(kinds[0])[0]
	expect(not game.model.load_trolley(hand).is_empty() and not game.model.unload_trolley(hand).is_empty(),"only what is in hand goes on, only what is on it comes off")

## Each refusal names the part or what is in the way, and what to do about it.
func refusals() -> void:
	var part:=func(kind: String) -> String:return trolley.Names.inline(trolley.Names.part(game.model,kind))
	var why:=func(kind: String, at: String, point: Vector3) -> String:
		var spot: Dictionary=trolley._place(kind,at,point)
		return trolley._why_not(uids(kind)[0],spot.at,spot.cell)
	var stocked: Array=game.model.definitions.parts.keys().filter(func(kind):return game.model.definitions.parts[kind].carry_class in ["hand","two_hand"] and not uids(kind).is_empty())
	var middle:=Vector3(0,.5,trolley.DECK_Z)
	trolley._stand(Transform3D(Basis.IDENTITY,Vector3(6.0,0,1.3)))
	var big: String=stocked.filter(func(kind):return trolley.room_for(kind).is_empty())[0]
	expect(why.call(big,"top",middle)=="Carry the %s by hand."%part.call(big),"too big for it: "+why.call(big,"top",middle))
	var tall: String=stocked.filter(func(kind):return not trolley.is_long(kind) and trolley.attitude(kind,"low").is_empty() and not trolley.attitude(kind,"top").is_empty())[0]
	expect(why.call(tall,"low",middle)=="Put the %s on the top deck."%part.call(tall),"too tall for the lower deck: "+why.call(tall,"low",middle))
	# A full spot sends it to the nearest free one, without a word.
	var flat: String=stocked.filter(func(kind):return not trolley.is_long(kind) and trolley.attitude(kind,"low").get("size",Vector3.ZERO).x>.5 and trolley.stack_limit(kind,"low")==1)[0]
	trolley._add(uids(flat)[0],"low",[0,0])
	expect(why.call(flat,"low",Vector3(-.5,.3,-.3)).is_empty(),"over a part, the place beside it is taken")
	var filled:=0
	while filled<60 and not trolley.room_for(flat).is_empty():
		var room: Array=trolley.room_for(flat);trolley.cargo.append({"at":room[0],"cell":room[1],"kind":flat,"uids":["x%d"%filled]});filled+=1
	expect(why.call(flat,"low",middle)=="Take a part off the parts trolley first.","full: "+why.call(flat,"low",middle))
	trolley.cargo=[];trolley._sync()
	# Full but for its own pile: it goes on that, wherever the deck is pointed at.
	var pile: Array=stocked.filter(func(kind):return trolley.stack_limit(kind,"top")>1)
	expect(not pile.is_empty(),"some kinds lie on each other")
	if not pile.is_empty():
		trolley.cargo.append({"at":"top","cell":[0,0],"kind":pile[0],"uids":["p"]})
		var other: String=stocked.filter(func(kind):return kind!=pile[0] and not trolley.is_long(kind) and not trolley.attitude(kind,"top").is_empty() and trolley.stack_limit(kind,"top")==1)[0]
		for x in trolley.CELLS.x:for z in trolley.CELLS.y:
			for kind in [other,pile[0]]:
				if trolley._open("top",Vector2i(x,z),trolley.attitude(kind,"top").cells):trolley.cargo.append({"at":"top","cell":[x,z],"kind":kind,"uids":range(trolley.stack_limit(kind,"top")).map(func(i):return "f%d"%i)})
		trolley.revision+=1
		var far: Dictionary=trolley._place(pile[0],"top",Vector3(.55,.86,trolley.DECK_Z+.25))
		expect(far.at=="top" and far.cell==[0,0] and why.call(pile[0],"top",Vector3(.55,.86,trolley.DECK_Z+.25)).is_empty(),"on a full deck it goes on its own pile: %s %s"%[far,why.call(pile[0],"top",Vector3(.55,.86,trolley.DECK_Z+.25))])
	trolley.cargo=[];trolley._sync()
	var long: Array=stocked.filter(func(kind):return trolley.is_long(kind) and not trolley.attitude(kind,"rack").is_empty())
	for i in 4:trolley.cargo.append({"at":"rack","cell":[i*12,0],"kind":long[0],"uids":["x%d"%i]})
	expect(why.call(long[0],"rack",middle)=="Take a long part off the parts trolley first.","the rack is full: "+why.call(long[0],"rack",middle))
	trolley.cargo=[];trolley._sync()
	PlayerDriver.new(game).stage_pose("at the rack",trolley.to_global(Vector3(0,.02,.75)));await frames(3)
	expect(why.call("fa-100-a","rack",middle)=="Step back from the parts trolley.","where the player stands: "+why.call("fa-100-a","rack",middle))
	PlayerDriver.new(game).stage_pose("in the hall",Vector3(8.15,.02,4.0))
	# A part thinner than the test's own margin still meets what stands there.
	var thin: Array=stocked.filter(func(kind):return trolley.attitude(kind,"top").get("size",Vector3.ONE).y<.01)
	expect(not thin.is_empty(),"some parts are under 1 cm thick: %d kinds"%thin.size())
	if not thin.is_empty():
		var box: AABB=trolley._shrunk(trolley._box_of({"at":"top","cell":[0,0],"kind":thin[0],"uids":["x"]}),.01)
		expect(box.size[box.size.min_axis_index()]>0 and why.call(thin[0],"top",middle).is_empty(),"and lie on the top deck: "+why.call(thin[0],"top",middle))
	expect(why.call(long[0],"rack",middle).is_empty(),"a long part goes on the empty rack")
	trolley._stand(Transform3D(Basis(Vector3.UP,PI/2),Vector3(8.2,0,-1.2)))
	expect(why.call("fa-100-a","rack",middle)=="Pull the parts trolley clear of the parts shelf first.","across an aisle: "+why.call("fa-100-a","rack",middle))
	trolley.apply({})

func lamps() -> void:
	var lights: Node=trolley.lights
	PlayerDriver.new(game).stage_pose("in the hall",Vector3(10.2,.02,-2.0))
	var need: Dictionary=lights.needed()
	expect(not need.is_empty(),"the pages ahead light shelves: %s"%str(need))
	var hand: Array=need.keys().filter(func(kind):return game.model.definitions.parts[kind].carry_class!="pocket")
	expect(not hand.is_empty() and need.keys().any(func(kind):return game.model.definitions.parts[kind].carry_class=="pocket"),"hand and pocket kinds both")
	var kind: String=hand[0]
	for i in need[kind]:expect(put(kind),"load one "+kind)
	expect(not lights.needed().has(kind),"a kind with enough on the trolley goes out")
	await frames(3)
	expect(trolley.supplies(kind) and trolley.manual_sources(kind).is_empty() and game.manual_placement_guidance._part_sources(kind).is_empty(),"in the hall the manual asks for it nowhere")
	await cues()
	var tours:=0
	while tours<60:
		var left: Dictionary=lights.needed()
		if left.is_empty():break
		for want in left:
			for i in left[want]:
				if game.model.definitions.parts[want].carry_class=="pocket":game.model.stock_pocket(want)
				elif not put(want):expect(false,"a lit %s has room"%want)
		tours+=1
	expect(tours<60 and lights.needed().is_empty(),"picking what is lit ends with every lamp out (%d rounds)"%tours)
	lights.refresh()
	print("TROLLEY_LIGHTS_US ",lights.last_usec)
	expect(trolley.lamps[0].visible,"and the bars' lamp green")
	empty()
	for i in 10:game.model.clear_pocket(i)
	var worst:=0
	for i in 5:lights.refresh();worst=maxi(worst,lights.last_usec)
	print("TROLLEY_LIGHTS_US empty ",worst)
	expect(not trolley.lamps[0].visible and lights.shelves.multimesh.visible_instance_count>0,"empty, the lamps are back and green is out")

## A loaded kind always leaves the manual somewhere to point: its shelf while more of it
## are wanted, the trolley once its lamps are out of sight.
func cues() -> void:
	var sources:=func(kind: String) -> Array:return game.manual_placement_guidance._part_sources(kind)
	var kind: String=game.model.definitions.parts.keys().filter(func(each):return game.model.definitions.parts[each].carry_class=="hand" and uids(each).size()>1 and not trolley.room_for(each).is_empty() and not trolley.carries_kind(each))[0]
	expect(put(kind),"one %s of several"%kind)
	await frames(3)
	trolley.lights.lit[kind]=1
	expect(sources.call(kind).any(func(source):return source.has("bin")),"more of it wanted: its shelf, though one is loaded")
	trolley.lights.lit.erase(kind)
	trolley.lights.visible=false
	expect(sources.call(kind).size()==1 and sources.call(kind)[0].has("trolley"),"far down the hall, past the lamps: the trolley")
	trolley.lights.visible=true
	expect(trolley.in_hall(Vector3(8.15,0,-.58)) and trolley.in_hall(Vector3(-10,0,-6)) and not trolley.in_hall(Vector3(20,0,-1)),"the floor by the benches is no part of the hall")

func saves() -> void:
	expect(put(uids_kind(0)) and put(uids_kind(1)),"two parts on it")
	await frames(2)
	trolley._stand(Transform3D(Basis(Vector3.UP,.7),Vector3(6.0,0,1.3)))
	expect(trolley._depth(trolley.global_transform,trolley._ignored())==0.0,"stood in the open")
	var before: Dictionary=trolley.capture()
	var data: Dictionary=JSON.parse_string(JSON.stringify(game.save.snapshot(),"",false,true))
	expect(data.equipment.has("parts_trolley"),"a save has the trolley")
	empty();trolley.apply({})
	expect(trolley.global_position.is_equal_approx(trolley.HOME),"nothing known: at its place")
	expect(game.save._check(data).is_empty() and game.model.restore(data.model).is_empty(),"the save reads")
	trolley.apply(data.equipment.parts_trolley)
	await frames(3)
	expect(same(trolley.capture(),before),"place, direction and load come back: %s"%str(trolley.capture()))
	# A load the record doesn't know goes to a free place; a record without its part goes.
	trolley.apply({"at":before.at,"load":[]})
	expect(trolley.pieces()==2 and trolley.holders.size()==2,"parts with no place get one")
	var old: Dictionary=JSON.parse_string(JSON.stringify(data));old.equipment.erase("parts_trolley")
	empty();trolley.apply({})
	expect(game.save._check(old).is_empty() and old.equipment.parts_trolley.load.is_empty(),"an older save loads with it at its place, empty")
	old.equipment.parts_trolley=before.duplicate(true);old.equipment.parts_trolley.erase("taken")
	expect(game.save._check(old).is_empty() and old.equipment.parts_trolley.taken=={},"and one from before undo knew the trolley, with its load")
	# Saved where something now stands.
	trolley.apply({"at":[8.15,-3.0,0.0],"load":[]});await frames(3)
	expect(trolley.global_position.is_equal_approx(trolley.HOME),"a filled place sends it home")

## An undone part goes back where it lay on the trolley, or to its shelf where it can't.
func take_backs() -> void:
	empty();trolley.apply({});await frames(1)
	var stocked: Array=game.model.definitions.parts.keys().filter(func(kind):return game.model.definitions.parts[kind].carry_class in ["hand","two_hand"] and uids(kind).size()>1 and not trolley.room_for(kind).is_empty())
	var long: String=stocked.filter(func(kind):return trolley.is_long(kind) and trolley.attitude(kind,"rack").get("size",Vector3.ONE).y<.4)[0]
	var small: String=stocked.filter(func(kind):return not trolley.is_long(kind) and not trolley.attitude(kind,"low").is_empty() and trolley.stack_limit(kind,"low")==1 and trolley.attitude(kind,"low").size.x<.5)[0]
	var pile: String=stocked.filter(func(kind):return not trolley.is_long(kind) and trolley.stack_limit(kind,"low")>1)[0]
	for kind in [long,small,pile]:
		expect(put(kind) and put(kind),"two %s on it"%kind)
		var entry: Dictionary=trolley.cargo.filter(func(held):return held.kind==kind)[0]
		var uid: String=entry.uids[0]
		var cell: Array=entry.cell.duplicate()
		var lifted:=func() -> void:
			trolley.request("take:"+uid);trolley.game.components.held_body.queue_free();trolley.game.components.held_body=null
			game.model.items[uid].location="loose";game.model.reindex()
		var lies:=func() -> bool:return trolley.cargo.any(func(held):return uid in held.uids and held.at==entry.at and held.cell==cell)
		lifted.call()
		var known: Dictionary=JSON.parse_string(JSON.stringify(trolley.capture(),"",false,true))
		expect(trolley.take_back(uid) and lies.call() and game.model.items[uid].location=="trolley" and trolley.holders.has(uid),"%s goes back where it lay"%kind)
		lifted.call()
		trolley.apply(known)
		expect(trolley.take_back(uid) and lies.call(),"%s: after a load too"%kind)
		lifted.call()
		trolley._stand(Transform3D(Basis.IDENTITY,Vector3(6.0,0,1.3)))
		expect(trolley.take_back(uid) and lies.call(),"%s: the trolley moved up beside the work is still there"%kind)
		lifted.call()
		var stood: Transform3D=trolley.global_transform
		trolley._stand(stood.translated(Vector3(9,0,0)))
		expect(not trolley.take_back(uid) and game.model.items[uid].location=="loose","%s: pushed away since, it goes to its shelf"%kind)
		trolley._stand(stood)
		# Something else in its place.
		var filler: Dictionary={"at":entry.at,"cell":cell,"kind":long if kind==long else small if kind==pile else pile,"uids":["x"]}
		trolley.cargo=trolley.cargo.filter(func(held):return held.at!=entry.at or held.cell!=cell);trolley.cargo.append(filler);trolley.revision+=1
		expect(not trolley.take_back(uid),"%s: another part in its place, it goes to its shelf"%kind)
		game.model.set_item_location(uid,"bin");trolley._reconcile()
		expect(not trolley.taken.has(uid) and not trolley.take_back(uid),"%s: back on its shelf, its place is forgotten"%kind)
		empty()

func uids_kind(index: int) -> String:
	var kinds: Array=trolley.lights.needed().keys().filter(func(kind):return game.model.definitions.parts[kind].carry_class!="pocket")
	return kinds[index]

func same(a: Dictionary, b: Dictionary) -> bool:
	return range(3).all(func(i):return absf(a.at[i]-b.at[i])<.001) and JSON.stringify(a.load)==JSON.stringify(b.load)
