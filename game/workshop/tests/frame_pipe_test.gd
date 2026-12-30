extends "res://tests/frame_beams_test.gd"
## The fuel pipe pushed down over the plug's stem on its seal, and the rear socket screwed into its
## housing, by real input from the floor round the engine cart. Half in, each stays where it is let go.
func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("booster_beamed"))
	cart = game.equipment.get_equipment("engine_cart")
	machine = game.equipment.get_equipment("engine_frame")
	spec = game.runtime.definition(ENGINE).engine
	work_on(ENGINE)
	expect(tracked() == [ENGINE,7],"the beams are pinned and the fuel pipe is next: "+str(tracked()))
	if await pipe() and await socket():
		await kept("the thrust frame with its fuel pipe and rear socket")
	expect(game.model.integrity_errors().is_empty(),"every piece is in one place: "+str(game.model.integrity_errors()))
	finish("FRAME_PIPE")

func reached(sid: String) -> bool:
	var action: String = machine._action(ENGINE,sid)
	var tried: Array = []
	for feet in around(machine._spot(ENGINE,sid)):
		await aim("beside the engine cart, at "+sid,machine._spot(ENGINE,sid),feet)
		if aimed("equipment","action",action):return true
		tried.append("%s: %s"%[feet,told()])
	expect(false,sid+" is offered: "+"; ".join(tried.slice(0,8)))
	return false

func fitted_in_order(open: Array) -> bool:
	while not open.is_empty():
		if not await taken(open[0]):return false
		var sid := await placed(open)
		if sid.is_empty():return false
		open.erase(sid)
	return true

func pipe() -> bool:
	var sid: String = spec.moves.pipe.pieces[0]
	if not await fitted_in_order(game.runtime.definition(ENGINE).manual[7].objectives[0].slots.duplicate()) or not await fitted_in_order([sid]):return false
	expect(absf(out(sid)-spec.moves.pipe.far) < .0005,"it stands off the plug: %.4f"%out(sid))
	if not await reached(sid):return false
	expect(key_line() == "Hold E Push","held E pushes it: '"+key_line()+"'")
	driver.key(KEY_E);await frames(20)
	driver.key(KEY_E,false);await frames(3)
	var half: float = out(sid)
	await frames(10)
	expect(half > .005 and half < .040 and is_equal_approx(out(sid),half),"let go half way it stays there: %.4f"%half)
	if not await reached(sid):return false
	driver.key(KEY_E);await frames(70)
	driver.key(KEY_E,false);await frames(3)
	expect(out(sid) < .0002 and page_done(ENGINE,7),"held again it goes home: %.4f"%out(sid))
	return page_done(ENGINE,7)

func socket() -> bool:
	for objective in game.runtime.definition(ENGINE).manual[8].objectives:
		if objective.op == "fit" and not await fitted_in_order(objective.slots.duplicate()):return false
	var sid: String = spec.moves.socket.pieces[0]
	expect(absf(out(sid)-spec.moves.socket.far) < .0005,"it stands in its housing's mouth: %.4f"%out(sid))
	for turns in [1.0,1.5]:
		if not await reached(sid):return false
		expect(key_line() == "Hold E Screw in","held E screws it in: '"+key_line()+"'")
		driver.key(KEY_E);await frames(2)
		await driver.circle(turns,60.0,72)
		driver.key(KEY_E,false);await frames(3)
		if turns == 1.0:
			var half: float = out(sid)
			expect(half > .002 and half < .010,"let go half way it stays there: %.4f"%half)
			await kept("the rear socket half screwed in")
	expect(out(sid) < .0002 and page_done(ENGINE,8),"it is screwed home: %.4f"%out(sid))
	return page_done(ENGINE,8)
