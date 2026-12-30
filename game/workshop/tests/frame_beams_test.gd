extends "res://tests/frame_build_test.gd"
## The thrust frame's cross beams by real input, from the floor round the engine cart: each set in the
## slots of both side plates and drawn down by hand, let go half way on the way, then the four dowels
## tapped in from outside and the screws driven.
var machine: Node

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("booster_beams"))
	cart = game.equipment.get_equipment("engine_cart")
	machine = game.equipment.get_equipment("engine_frame")
	spec = game.runtime.definition(ENGINE).engine
	work_on(ENGINE)
	expect(tracked() == [ENGINE,5],"both axles stand on the flange and the beams are next: "+str(tracked()))
	if await beams() and await dowels():
		expect(game.model.milestone(ENGINE,"beamed"),"the frame's box is closed")
		await kept("the thrust frame with its beams")
	expect(game.model.integrity_errors().is_empty(),"every piece is in one place: "+str(game.model.integrity_errors()))
	finish("FRAME_BEAMS")

func out(sid: String) -> float:
	var frame: Transform3D = game.runtime.node(ENGINE).global_transform
	return (machine._mesh(ENGINE,sid).global_position-(frame*game.runtime.local_slot_pose(ENGINE,sid,false)).origin).length()

func beams() -> bool:
	for command in ["fore","aft"]:
		var sid: String = spec.moves[command].pieces[0]
		if not await taken(sid) or (await placed([sid])).is_empty():return false
		expect(absf(out(sid)-spec.moves[command].far) < .0005,"it stands in the slots, %.3f up"%out(sid))
		var next: String = spec.moves.aft.pieces[0] if command == "fore" else spec.moves.dowels.pieces[0]
		expect(machine.LABELS[command] in machine.placement_error(ENGINE,next),"nothing goes on before it is down: "+machine.placement_error(ENGINE,next))
		if not await drawn_down(command,sid):return false
	expect(page_done(ENGINE,5),"both beams are down")
	return page_done(ENGINE,5)

func drawn_down(command: String, sid: String) -> bool:
	var tried: Array = []
	var action: String = machine._action(ENGINE,sid)
	for feet in around(machine._spot(ENGINE,sid)):
		await aim("beside the engine cart, at the beam's top",machine._spot(ENGINE,sid),feet)
		if aimed("equipment","action",action):break
		tried.append("%s: %s"%[feet,told()])
	expect(aimed("equipment","action",action),"its top edge is offered: "+"; ".join(tried.slice(0,8)))
	expect(key_line() == "Drag Down","the prompt says which way: "+key_line())
	expect(machine.arrows.ghost.is_visible_in_tree(),"arrowheads show the way down")
	await driver.drag(Vector2(0,90))
	await frames(4)
	var half: float = machine.engines[ENGINE].home[sid]
	expect(half > .1 and half < .9 and not machine._done(ENGINE,command),"let go on the way it stays there: %.2f"%half)
	if command == "fore":await kept("a beam half way down")
	for go in 6:
		if machine._done(ENGINE,command):break
		await aim("at its top again",machine._spot(ENGINE,sid),game.player.global_position)
		await driver.drag(Vector2(0,140))
		await frames(3)
	expect(machine._done(ENGINE,command) and out(sid) < .0005,"it is down in its place: %.4f"%out(sid))
	return machine._done(ENGINE,command)

func dowels() -> bool:
	var pins: Array = spec.moves.dowels.pieces.duplicate()
	while not pins.is_empty():
		if not await taken(pins[0]):return false
		var sid := await placed(pins)
		if sid.is_empty():return false
		expect(absf(out(sid)-spec.moves.dowels.far) < .0005,"it stands proud: %.4f"%out(sid))
		pins.erase(sid)
	while machine._next(ENGINE,"dowels") != "":
		var sid: String = machine._next(ENGINE,"dowels")
		var action: String = machine._action(ENGINE,sid)
		for feet in around(machine._spot(ENGINE,sid)):
			await aim("beside the engine cart, at a dowel",machine._spot(ENGINE,sid),feet)
			if aimed("equipment","action",action):break
		expect(aimed("equipment","action",action),sid+" is offered: "+told())
		if not aimed("equipment","action",action):return false
		if sid.ends_with("4"):
			# Close by and off to one side the end shows still, not only its glow through the side plate.
			await aim("close by the dowel",machine._spot(ENGINE,sid),cart.global_position+Vector3(-1.2,.025,-.4))
			expect(aimed("equipment","action",action) and hides(sid).is_empty(),sid+" is seen where it is aimed at: %s %s"%[told(),hides(sid)])
		for tap in machine.TAPS:
			driver.tap(KEY_E);await frames(30)
		expect(out(sid) < .0002,"three taps send it home: %.4f"%out(sid))
		if out(sid) > .0002:return false
	return await rows(6)

## What is drawn between the player's eye and the place `sid` is taken hold of.
func hides(sid: String) -> Array:return before(machine._spot(ENGINE,sid),machine._mesh(ENGINE,sid))

func before(spot: Vector3, own: MeshInstance3D) -> Array:
	var eye: Vector3 = game.camera.global_position
	return game.runtime.node(ENGINE).find_children("*","MeshInstance3D",true,false).filter(func(piece):
		if not piece.is_visible_in_tree() or piece.mesh == null or piece == own:return false
		var into: Transform3D = piece.global_transform.affine_inverse()
		return not piece.mesh.generate_triangle_mesh().intersect_segment(into*eye,into*spot.move_toward(eye,.0005)).is_empty()).map(func(piece):return str(piece.get_meta("slot_id",piece.name)))
