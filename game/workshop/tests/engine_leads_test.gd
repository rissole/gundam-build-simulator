extends "res://tests/flange_screws_test.gd"
## The first engine's outside by real input from the floor round the cart: two socket blocks, three leads
## hung over them and plugged in, then the armour ring, its four dowels tapped in from above.
const LEADS := 17

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("booster_covers"))
	cart = game.equipment.get_equipment("engine_cart")
	machine = game.equipment.get_equipment("engine_frame")
	spec = game.runtime.definition(ENGINE).engine
	work_on(ENGINE)
	expect(tracked() == [ENGINE,LEADS],"the barrel holds the chamber and the outside leads are next: "+str(tracked()))
	if await fits(LEADS) and await plugged_in() and await fits(LEADS+1) and await tapped_in():
		expect(tracked() == [ENGINE,LEADS+2],"the ring is whole and the last spin is next: "+str(tracked()))
		await kept("the first engine with its armour ring")
	expect(game.model.integrity_errors().is_empty(),"every piece is in one place: "+str(game.model.integrity_errors()))
	finish("ENGINE_LEADS")

func fits(page: int) -> bool:
	for objective in game.runtime.definition(ENGINE).manual[page].objectives:
		if objective.op == "fit" and not await fitted_in_order(objective.slots.duplicate()):return false
	return true

func plugged_in() -> bool:
	while machine._next(ENGINE,"leads") != "":
		var sid: String = machine._next(ENGINE,"leads")
		expect(out(sid) > .029,sid+": it hangs over its socket: %.4f"%out(sid))
		if not await reached(sid):return false
		expect(key_line() == "Hold E Plug in" and machine.arrows.ghost.is_visible_in_tree(),sid+": held E plugs it in: '"+key_line()+"'")
		driver.key(KEY_E);await frames(50)
		driver.key(KEY_E,false);await frames(3)
		expect(out(sid) < .0002,sid+": it is home: %.4f"%out(sid))
		if out(sid) > .0002:return false
	expect(page_done(ENGINE,LEADS),"all three are in")
	return page_done(ENGINE,LEADS)

func tapped_in() -> bool:
	while machine._next(ENGINE,"ring_pins") != "":
		var sid: String = machine._next(ENGINE,"ring_pins")
		if not await reached(sid):return false
		for tap in machine.TAPS:
			driver.tap(KEY_E);await frames(30)
		expect(out(sid) < .0002,sid+": three taps send it home: %.4f"%out(sid))
		if out(sid) > .0002:return false
	return page_done(ENGINE,LEADS+1)
