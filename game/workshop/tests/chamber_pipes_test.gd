extends "res://tests/chamber_injector_test.gd"
## The first chamber's mounting ring and its two pipes by real input, everything under them supplied.
## Each guide vane is knocked home with three taps of E, the lit one next, once round the ring. The
## pipes go in through two loose nuts each, and E held with the mouse circled winds a nut tight.

func opened() -> Node:return await boot_workshop("booster_pipes")

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await opened())
	machine = game.equipment.get_equipment("chamber_build")
	build = FIRST
	if await placed_all(8) and await knocked() and await placed_all(9) and await wound():
		expect(game.model.milestone(FIRST,"piped") and tracked() == ["booster_valve_1",0],"the manual goes on to the main valve: "+str(tracked()))
		await kept("the first chamber with its pipes")
	expect(game.model.integrity_errors().is_empty(),"every piece is in one place: "+str(game.model.integrity_errors()))
	finish("CHAMBER_PIPES")

## Every piece of a page by hand; what is moved home after that is still to do.
func placed_all(page: int) -> bool:
	expect(tracked() == [build,page],"the manual is on page %d of %s: %s"%[page,build,tracked()])
	for objective in game.runtime.definition(build).manual[page].objectives:
		if objective.op != "fit":continue
		var open: Array = objective.slots.duplicate()
		while not open.is_empty():
			if not await taken(open[0]):return false
			var sid := await placed(open)
			if sid.is_empty():return false
			open.erase(sid)
	expect(not page_done(build,page),"the page waits for the last pieces to be moved home")
	return true

func piece(sid: String) -> MeshInstance3D:
	for child in game.runtime.node(FIRST).get_children():
		if child is MeshInstance3D and child.get_meta("slot_id","") == sid:return child
	return null

## How far a piece stands out of its seat.
func out(sid: String) -> float:return piece(sid).position.distance_to(game.runtime.local_slot_pose(FIRST,sid,false).origin)

func lit_pieces() -> Array:return game.manual_control_guidance.visible_controls.map(func(node):return node.get_meta("slot_id",""))

func beside(sid: String) -> Vector3:
	var at: Vector3 = piece(sid).global_position
	return Vector3(at.x,.025,NORTH-.45 if at.z < 2.05 else SOUTH+.45)

func reached(command: String, sid: String) -> bool:
	var action := "%s:%s:%s"%[command,FIRST,sid]
	await aim("beside the low bed, at "+sid,piece(sid).global_position,beside(sid))
	# Where it is taken hold of depends on where the player stands.
	for entry in machine.controls():
		if entry.action == action:driver.look(entry.point)
	await frames(6)
	return aimed("equipment","action",action)

func knocked() -> bool:
	var vanes: Array = machine.chambers[FIRST].spec.vanes
	expect(vanes.all(func(sid):return absf(out(sid)-machine.PROUD) < .0005 and piece(sid).has_meta("render_separate")),"every vane stands proud of the ring: "+str(vanes.map(out)))
	var order: Array = []
	for i in vanes.size():
		var sid: String = machine._next_vane(FIRST)
		order.append(vanes.find(sid))
		var there := await reached("drive",sid)
		expect(there and key_line() == "E Tap" and lit_pieces() in [[sid],[]],"%s is offered, and no other is lit: %s '%s' %s"%[sid,told(),key_line(),lit_pieces()])
		if not there:return false
		for tap in machine.TAPS:
			var before := out(sid)
			driver.tap(KEY_E);await frames(12)
			var held := out(sid)
			await frames(16)
			expect(absf(held-before) < .0001 and machine.mallet.global_position.distance_to(piece(sid).global_position) < .4,"the mallet comes over it before it moves: %.4f, %s"%[held,machine.mallet.global_position])
			expect(before-out(sid) > .0045,"tap %d drives it down: %.4f to %.4f"%[tap+1,before,out(sid)])
			if i == 1 and tap == 0:await kept("a vane one tap down")
		expect(out(sid) < .0001 and not aimed("equipment","action","drive:%s:%s"%[FIRST,sid]),"the third tap seats it: %.4f"%out(sid))
	var steps: Array = range(1,order.size()).map(func(i):return posmod(order[i]-order[i-1],order.size()))
	expect(steps.all(func(step):return step == 1),"the next one is always the vane beside it: "+str(order))
	await frames(100)
	expect(machine.mallet.global_transform.is_equal_approx(machine.MALLET_HOME),"the mallet hangs in its clip again: "+str(machine.mallet.global_position))
	expect(page_done(FIRST,8),"the mounting ring's page is done")
	return page_done(FIRST,8)

func wound() -> bool:
	var nuts: Array = machine.chambers[FIRST].spec.nuts.keys()
	expect(nuts.all(func(sid):return absf(out(sid)-machine.LOOSE) < .0005),"every nut waits loose: "+str(nuts.map(out)))
	for sid in nuts:
		var there := await reached("tighten",sid)
		expect(there and key_line() == "Hold E Tighten" and sid in lit_pieces()+[game.target.get("node").get_meta("slot_id","")],"%s is offered: %s '%s' %s"%[sid,told(),key_line(),lit_pieces()])
		if not there:return false
		driver.key(KEY_E);await frames(2)
		await driver.circle(1.0,60.0,72)
		driver.key(KEY_E,false);await frames(3)
		var half := out(sid)
		expect(half > .001 and half < machine.LOOSE-.001,"let go half way, it stays: %.4f"%half)
		if sid == nuts[1]:await kept("a nut half wound")
		await reached("tighten",sid)
		driver.key(KEY_E);await frames(2)
		await driver.circle(1.6,60.0,72)
		driver.key(KEY_E,false);await frames(3)
		expect(out(sid) < .0001 and not machine.controls().any(func(entry):return entry.action.ends_with(sid)),"wound home it is done: %.4f"%out(sid))
	expect(page_done(FIRST,9),"the pipes' page is done")
	return page_done(FIRST,9)
