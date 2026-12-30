extends "res://tests/engine_leads_test.gd"
## The turbine spun once more by hand through a window of the barrel, then both windows closed: a seal, a
## cover and four studs a quarter turn each, by real input from the floor round the cart.
const PUMP := "booster_pump_1"

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("booster_armoured"))
	cart = game.equipment.get_equipment("engine_cart")
	machine = game.equipment.get_equipment("engine_frame")
	spec = game.runtime.definition(ENGINE).engine
	work_on(ENGINE)
	expect(tracked() == [ENGINE,LEADS+2],"the last spin is next: "+str(tracked()))
	if await spun() and await fits(LEADS+2) and await turned_home():
		expect(page_done(ENGINE,LEADS+2) and game.model.milestone(ENGINE,"ready"),"the first engine is finished")
		await kept("the finished first engine")
	expect(game.model.integrity_errors().is_empty(),"every piece is in one place: "+str(game.model.integrity_errors()))
	finish("ENGINE_COVERS")

func spun() -> bool:
	var pump: Node = game.equipment.get_equipment("pump_drive")
	var seal: String = game.runtime.definition(ENGINE).manual[LEADS+2].objectives[1].slots[0]
	expect(pump.placement_error(ENGINE,seal) == "Spin the turbine","the windows stay open for it: "+pump.placement_error(ENGINE,seal))
	var action := "last:"+PUMP
	var other: String = game.model.definitions.parts.keys().filter(func(kind):return game.model.definitions.parts[kind].carry_class == "hand" and game.model.count_at(kind,"bin") > 0)[0]
	game.components.collect(other);await frames(3)
	expect(pump.action_error(action) == "Hands full" and game.manual_control_guidance.asked_entries().is_empty() and not pump.arrows.ghost.is_visible_in_tree(),"with a part in the hands it says so and isn't lit: "+pump.action_error(action))
	game.model.set_item_location(game.model.held_item(),"bin");await frames(3)
	var tried: Array = []
	for feet in around(pump._last(PUMP).point):
		await aim("beside the engine cart, at the turbine in the window",pump._last(PUMP).point,feet)
		await aim("at it again",pump._last(PUMP).point,feet)
		if game.targeting.press_error() == "Crouch":
			driver.tap(KEY_C);await frames(20)
			driver.look(pump._last(PUMP).point);await frames(2)
			if aimed("equipment","action",action):break
			driver.tap(KEY_C);await frames(20)
		tried.append("%s: %s"%[feet,told()])
	expect(aimed("equipment","action",action),"standing before a window it says to crouch, and its rim is offered: "+"; ".join(tried.slice(0,8)))
	var hidden: Array = before(pump._last(PUMP).point,pump._piece(PUMP,"BP-101"))
	expect(hidden.is_empty(),"nothing drawn is before it: "+str(hidden))
	expect(pump.arrows.ghost.is_visible_in_tree(),"arrowheads show the way round")
	for go in 6:
		if pump.pumps[PUMP].made.has("last"):break
		await driver.drag(Vector2(120,0))
		await frames(3)
		await aim("at it again",pump._last(PUMP).point,game.player.global_position)
	if game.crouched:driver.tap(KEY_C);await frames(20)
	expect(pump.pumps[PUMP].made.has("last"),"a turn by hand and it is done: %.2f"%pump.pumps[PUMP].last)
	return pump.pumps[PUMP].made.has("last")

func turned_home() -> bool:
	while machine._next(ENGINE,"studs") != "":
		var sid: String = machine._next(ENGINE,"studs")
		if not await reached(sid):return false
		expect(key_line() == "Hold E Turn",sid+": held E turns it: '"+key_line()+"'")
		driver.key(KEY_E);await frames(2)
		await driver.circle(.5,60.0,36)
		driver.key(KEY_E,false);await frames(3)
		expect(out(sid) < .0002,sid+": a quarter turn and it holds: %.4f"%out(sid))
		if out(sid) > .0002:return false
	return true
