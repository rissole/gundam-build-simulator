extends "res://tests/frame_pipe_test.gd"
## The first chamber's six flange screws and the corner one, wound in from below with the chamber on the
## crane over the pump, by real input from the floor beside the cart: the player never stands under it.
const CHAMBER := "booster_chamber_1"
const JOIN := 14
var hung_at: Transform3D

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("booster_landed"))
	cart = game.equipment.get_equipment("engine_cart")
	machine = game.equipment.get_equipment("engine_frame")
	spec = game.runtime.definition(ENGINE).engine
	work_on(ENGINE)
	hung_at = game.runtime.node(CHAMBER).global_transform
	expect(tracked() == [ENGINE,JOIN] and machine._open(CHAMBER,"screws").size() == 6,"the chamber has landed and its six screws stand up off the pump: "+str(tracked()))
	var barrel: String = spec.moves.near.pieces[0]
	expect(machine.placement_error(ENGINE,barrel) == machine.LABELS.screws,"the barrel waits for them: "+machine.placement_error(ENGINE,barrel))
	if await wound() and await fitted_in_order(game.runtime.definition(ENGINE).manual[JOIN].objectives.back().slots.duplicate()):
		expect(page_done(ENGINE,JOIN) and tracked() == [ENGINE,JOIN+1],"the page is done and the barrel is next: "+str(tracked()))
	expect(game.runtime.node(CHAMBER).global_transform.is_equal_approx(hung_at),"the chamber never moved")
	expect(game.model.integrity_errors().is_empty(),"every piece is in one place: "+str(game.model.integrity_errors()))
	finish("FLANGE_SCREWS")

func home(sid: String) -> float:return machine.engines[CHAMBER].home[sid]

func wound() -> bool:
	var first := true
	while machine._next(CHAMBER,"screws") != "":
		var sid := await offered(machine._open(CHAMBER,"screws"))
		if sid.is_empty():return false
		expect(key_line() == "Hold E Screw in" and machine.arrows.ghost.is_visible_in_tree(),sid+": held E winds it, arrowheads show which way: '"+key_line()+"'")
		if first:
			first = false
			driver.key(KEY_E);await frames(25)
			driver.key(KEY_E,false);await frames(3)
			var half := home(sid)
			await frames(10)
			expect(half > .1 and half < .9 and home(sid) == half,"let go half way it stays there: %.2f"%half)
			await kept("a flange screw half wound in")
			await aim("at it again",machine._spot(CHAMBER,sid),game.player.global_position)
		driver.key(KEY_E);await frames(80)
		driver.key(KEY_E,false);await frames(3)
		expect(home(sid) == 1.0,sid+": it is home: %.2f"%home(sid))
		if home(sid) < 1.0:return false
	return true

## The first of them in sight from the floor beside the cart, standing or crouched.
func offered(open: Array) -> String:
	var tried: Array = []
	for crouch in [false,true]:
		for sid in open:
			var point: Vector3 = machine._spot(CHAMBER,sid)
			for feet in around(point):
				await aim("beside the engine cart, at "+sid,point,feet)
				if crouch and not game.crouched:
					driver.tap(KEY_C);await frames(20)
					driver.look(point);await frames(2)
				if aimed("equipment","action",machine._action(CHAMBER,sid)):
					expect(beside(),"from beside the cart: "+str(game.player.global_position))
					return sid
				tried.append("%s %s: %s"%[sid,feet,told()])
	expect(false,"a screw is offered from the floor: "+"; ".join(tried.slice(0,16)))
	return ""

## Out from under what hangs there: clear of the chamber's rim.
func beside() -> bool:
	var gap: Vector3 = game.player.global_position-hung_at.origin
	return Vector2(gap.x,gap.z).length() > .75
