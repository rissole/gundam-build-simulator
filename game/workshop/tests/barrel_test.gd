extends "res://tests/flange_screws_test.gd"
## The barrel closed round the pump by real input from the floor beside the engine cart: both halves set
## beside it and pushed in, a seam pin slid down each side and locked. The chamber stays on the crane
## throughout. barrel_screws_test.gd drives the big screws.
func run() -> void:
	open_on(await boot_workshop("booster_met"))
	expect(tracked() == [ENGINE,JOIN+1],"pump and chamber are joined and the barrel is next: "+str(tracked()))
	if await half("near") and await half("far") and await pins():
		expect(game.model.milestone(ENGINE,"barrelled") and tracked() == [ENGINE,JOIN+2],"the barrel is closed and the big screws are next: "+str(tracked()))
		await kept("the closed barrel")
	ended("BARREL")

func open_on(booted: Node) -> void:
	started = Time.get_ticks_msec()
	adopt(booted)
	cart = game.equipment.get_equipment("engine_cart")
	machine = game.equipment.get_equipment("engine_frame")
	spec = game.runtime.definition(ENGINE).engine
	work_on(ENGINE)
	hung_at = game.runtime.node(CHAMBER).global_transform

func ended(title: String) -> void:
	expect(game.runtime.node(CHAMBER).global_transform.is_equal_approx(hung_at),"the chamber never moved")
	expect(game.model.integrity_errors().is_empty(),"every piece is in one place: "+str(game.model.integrity_errors()))
	finish(title)

func half(command: String) -> bool:
	var sid: String = spec.moves[command].pieces[0]
	if not await taken(sid) or (await placed([sid])).is_empty():return false
	expect(absf(out(sid)-spec.moves[command].far) < .0005,"it stands beside the pump: %.3f"%out(sid))
	var pin: String = spec.moves.pins.pieces[0]
	expect(command == "near" or "barrel half" in machine.placement_error(ENGINE,pin),"no pin goes down the seam before it is in: "+machine.placement_error(ENGINE,pin))
	if not await reached(sid):return false
	expect(key_line() == "Hold E Push in" and machine.arrows.ghost.is_visible_in_tree(),"held E pushes it in: '"+key_line()+"'")
	driver.key(KEY_E);await frames(40)
	driver.key(KEY_E,false);await frames(3)
	var there: float = out(sid)
	expect(there > .02 and there < .28,"let go half way it stays there: %.3f"%there)
	if command == "near":await kept("a barrel half on its way in")
	if not await reached(sid):return false
	driver.key(KEY_E);await frames(130)
	driver.key(KEY_E,false);await frames(3)
	expect(out(sid) < .0005 and machine._done(ENGINE,command),"held again it closes: %.4f"%out(sid))
	return machine._done(ENGINE,command)

func pins() -> bool:
	if not await fitted_in_order(spec.moves.pins.pieces.duplicate()):return false
	while machine._next(ENGINE,"pins") != "":
		var sid: String = machine._next(ENGINE,"pins")
		if not await reached(sid):return false
		for go in 8:
			await aim("at its top",machine._spot(ENGINE,sid),game.player.global_position)
			await driver.drag(Vector2(0,140))
			await frames(3)
			if machine.engines[ENGINE].home[sid] == 1.0:break
		expect(out(sid) < .0005,"it is down its seam: %.4f"%out(sid))
		if out(sid) > .0005:return false
	return await rows(JOIN+1)
