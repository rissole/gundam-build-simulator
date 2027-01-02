extends "res://tests/kit/stage_section.gd"
## Both gantry lifts carry what is put on them (user, 2027-01-01: "dropped something on the lift and it no
## longer went up"): a part clicked onto the shelf and taken off again, let go over the shelf, dropped on the
## deck or against the shelf's foot, and one on top of another. Every part starts up from the ground; one stored and
## one dropped part together make the whole trip to the top by the car's keys and back by a landing's call.
## The left lift; lift_load_right_input_test runs the right one.
var driver: RefCounted
var lift: Node
var shelf: Node

func run() -> void:
	if await start("chest"):
		driver=PlayerDriver.new(game)
		await loads(side())
	var passed=checks.size()>1 and checks.all(func(check):return check.passed)
	print("LIFT_LOAD_INPUT ","PASS " if passed else "FAIL ",checks.size()," checks")
	game.free();quit(0 if passed else 1)

func side() -> String:return "left"

func loads(side: String) -> void:
	lift=game.equipment.get_equipment(side+"_lift");shelf=game.equipment.get_equipment(side+"_shelf")
	var stock: Array=kinds()
	for kind in stock:
		for way in ["on the shelf","over the shelf","on the deck","at the shelf's foot"] if kind in [stock[1],stock[2]] else ["on the shelf","on the deck"]:
			var uid: String=await put(kind,way)
			if uid.is_empty():continue
			await trip("%s lift, %s %s"%[side,kind,way],[uid],["up"])
			if way=="on the shelf":await taken(uid)
			await clear(uid)
	var under: String=await put(stock[-1],"on the deck");var over: String=await put(stock[0],"on the deck")
	await trip(side+" lift, one part on another",[under,over],["up"])
	await clear(under);await clear(over)
	var stored: String=await put(stock[0],"on the shelf");var dropped: String=await put(stock[-1],"on the deck")
	await trip(side+" lift, to the top and back",[stored,dropped],["up","up","stop0"])
	await clear(stored);await clear(dropped)

## From the drawers' stock: a short and a long part for one hand, and the same for two.
func kinds() -> Array:
	var found:={"hand":[],"two_hand":[]}
	for uid in game.model.items:
		var item: Dictionary=game.model.items[uid]
		var carried: String=game.model.definitions.parts[item.kind].carry_class
		if item.location!="bin" or not found.has(carried) or not game.source.has(game.source_uid(uid)):continue
		var size: Vector3=game.source[game.source_uid(uid)].mesh.get_aabb().size
		var long: float=size[size.max_axis_index()]
		if long<1.3 and size[3-size.max_axis_index()-size.min_axis_index()]<.33 and not found[carried].any(func(entry):return entry[1]==item.kind):found[carried].append([long,item.kind])
	var result:=[]
	for carried in found:
		found[carried].sort();result.append(found[carried][0][1]);result.append(found[carried][-1][1])
	return result

## Takes a part of `kind` in hand in the car and puts it down by click or Q.
func put(kind: String, way: String) -> String:
	driver.stage_pose("in the car",lift.deck.global_position+Vector3(0,.02,.35));await frames(5)
	# In the hands inside the car: straight from its drawer it would hang up on the cage.
	var uid: String=game.model.find_item(kind,"bin")
	expect(game.model.carry_item(uid).is_empty(),"supplied: %s in hand"%kind)
	game.components.hold_at(uid,Transform3D(Basis.IDENTITY,lift.deck.global_position+Vector3(0,1.2,-.2)));await frames(3)
	match way:
		"on the shelf":driver.look(shelf.controls()[0].point);await frames(4);driver.click();await frames(3)
		"over the shelf":driver.look(shelf.to_global(Vector3(0,.5,0)));await frames(4);driver.tap(KEY_Q)
		"on the deck":driver.look(lift.deck.to_global(Vector3(0,.3,1.1)));await frames(4);driver.tap(KEY_Q)
		"at the shelf's foot":driver.look(shelf.to_global(Vector3(0,-.5,.3)));await frames(4);driver.tap(KEY_Q)
	# A long part may topple and roll first; the lift waits for it, so its trip starts from rest.
	for tick in 600:
		await frames(1)
		if tick>20 and (not game.loose.has(uid) or game.loose[uid].freeze):break
	if way=="on the shelf":expect(uid in shelf.occupants(),"a click puts %s on the shelf: %s"%[kind,prompt_text(game).replace("\n"," | ")])
	else:expect(game.loose.has(uid) and game.loose[uid].freeze,kind+" is let go "+way+" and comes to rest")
	return uid

func at(uid: String) -> Vector3:return (shelf.cargo[uid] if uid in shelf.occupants() else game.loose[uid]).global_position

func trip(what: String, uids: Array, actions: Array) -> void:
	var held:={}
	for action in actions:
		var from: float=lift.height;var before: Array=uids.map(at)
		var error: String=lift.request(action)
		if not error.is_empty():held[error]=true
		# One stretch up is enough to leave the ground; the whole trip runs to its stop.
		for tick in 1200 if actions.size()>1 else 60:
			await frames(1)
			if not lift.blocked_reason.is_empty():held["%s at %.2f"%[lift.blocked_reason,lift.height]]=true
			if not lift.moving or held.size()>0 and tick>30:break
		var rose: float=lift.height-from
		if absf(rose)<.5:held["moved %.2f m"%rose]=true
		for n in uids.size():
			if absf(at(uids[n]).y-before[n].y-rose)>.02 or Vector2(at(uids[n]).x-before[n].x,at(uids[n]).z-before[n].z).length()>.02:held["left behind: %s from %s to %s, car %s"%[uids[n],before[n],at(uids[n]),lift.deck.global_position]]=true
		if not held.is_empty():break
	expect(held.is_empty(),what+" rides along: "+str(held.keys()))
	lift.apply({"height":lift.stops[0],"destination":lift.stops[0],"moving":false,"call_remaining":0.0});await frames(3)

func taken(uid: String) -> void:
	if uid not in shelf.occupants():return
	driver.stage_pose("in the car",lift.deck.global_position+Vector3(0,.02,.35));await frames(5)
	driver.look(shelf.cargo[uid].global_transform*game.source[game.source_uid(uid)].mesh.get_aabb().get_center());await frames(4)
	driver.tap(KEY_E);await frames(4)
	expect(game.model.held_item()==uid,"E takes it off the shelf again: "+prompt_text(game).replace("\n"," | "))

func clear(uid: String) -> void:
	if game.model.held_item()==uid:game.components.drop(true)
	elif uid in shelf.occupants():
		game.model.carry_supported_item(uid,shelf.support_ids[shelf.occupants().find(uid)]);shelf.sync();game.model.set_item_location(uid,"bin")
	elif game.loose.has(uid):
		game.loose[uid].queue_free();game.loose.erase(uid);game.model.set_item_location(uid,"bin")
	await frames(3)
