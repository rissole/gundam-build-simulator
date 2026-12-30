extends "res://tests/frame_pipe_test.gd"
## The fuel elbow pushed into the fuel pipe's mouth and the three pump brackets screwed to the base
## plate, by real input from the floor round the engine cart. The brackets are one part: any of them
## goes in any of the three places, one of them astride the elbow.
func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("booster_based"))
	cart = game.equipment.get_equipment("engine_cart")
	machine = game.equipment.get_equipment("engine_frame")
	spec = game.runtime.definition(ENGINE).engine
	work_on(ENGINE)
	expect(tracked() == [ENGINE,10],"the base plate is on and the fuel elbow is next: "+str(tracked()))
	if await elbow() and await rows(11):
		expect(game.model.milestone(ENGINE,"bracketed"),"three brackets stand ready for the pump")
		await kept("the thrust frame with its pump brackets")
	expect(game.model.integrity_errors().is_empty(),"every piece is in one place: "+str(game.model.integrity_errors()))
	finish("FRAME_BRACKETS")

func elbow() -> bool:
	var sid: String = spec.moves.elbow.pieces[0]
	var page: Array = game.runtime.definition(ENGINE).manual[10].objectives
	if not await fitted_in_order(page[0].slots.duplicate()) or not await fitted_in_order([sid]):return false
	expect(absf(out(sid)-spec.moves.elbow.far) < .0005,"it stands off the pipe: %.4f"%out(sid))
	expect(machine.LABELS.elbow in machine.placement_error(ENGINE,page[3].slots[0]),"no screw goes in before it is home: "+machine.placement_error(ENGINE,page[3].slots[0]))
	if not await reached(sid):return false
	expect(key_line() == "Hold E Push","held E pushes it: '"+key_line()+"'")
	driver.key(KEY_E);await frames(70)
	driver.key(KEY_E,false);await frames(3)
	expect(out(sid) < .0002,"it is home on its seal: %.4f"%out(sid))
	for objective in page.slice(3):
		if not await fitted_in_order(objective.slots.duplicate()):return false
	expect(page_done(ENGINE,10),"its screws and the pump's seal are on")
	return page_done(ENGINE,10)
