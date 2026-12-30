extends "res://tests/frame_pipe_test.gd"
## The finished pump by hand from its bench onto the thrust frame's brackets, its washers and screws, and
## the wiring loom pressed into its five clips one by one, by real input from the floor round the cart.
const PUMP := "booster_pump_1"

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("booster_engine_pump"))
	cart = game.equipment.get_equipment("engine_cart")
	machine = game.equipment.get_equipment("engine_frame")
	spec = game.runtime.definition(ENGINE).engine
	expect(tracked() == [ENGINE,12],"the brackets are on and the pump is next: "+str(tracked()))
	if await pumped() and await rows(12) and await loom():
		expect(game.model.milestone(ENGINE,"loomed"),"the pump is wired")
		await kept("the thrust frame with its pump and loom")
	expect(game.model.integrity_errors().is_empty(),"every piece is in one place: "+str(game.model.integrity_errors()))
	finish("FRAME_PUMP")

func pumped() -> bool:
	await frames(4)
	expect(game.manual_placement_guidance.sources.any(func(place):return place.get("pickup","") == PUMP),"the pump is lit on its stand")
	work_on(PUMP)
	if not await grasped():return false
	await frames(6)
	expect(game.manual_placement_guidance.assembly_ghost.is_visible_in_tree(),"in the hands its place on the brackets glows")
	var drive: Node = game.equipment.get_equipment("pump_drive")
	expect(drive.validate(drive.capture()).is_empty(),"a save with it in the hands is whole")
	work_on(ENGINE)
	var tried: Array = []
	var point: Vector3 = game.mount_point("pump",ENGINE,PUMP)
	for feet in around(point):
		await aim("beside the engine cart, at the pump's place",point,feet)
		await caught_up(game.bodies[PUMP])
		if aimed("mount","build",PUMP):break
		tried.append("%s: %s"%[feet,told()])
	expect(aimed("mount","build",PUMP),"the brackets offer their place: "+"; ".join(tried))
	click();await frames(3)
	expect(filled(ENGINE,"pump") and at(PUMP) == "parent","a click sets it down: "+at(PUMP)+" "+toast())
	return filled(ENGINE,"pump")

func loom() -> bool:
	var page: Array = game.runtime.definition(ENGINE).manual[13].objectives
	if not await fitted_in_order(page[0].slots.duplicate()) or not await fitted_in_order(page[1].slots.duplicate()):return false
	var sid: String = spec.moves.loom.pieces[0]
	var clips: RefCounted = machine.engines[ENGINE].clips[sid]
	expect(absf(out(sid)-spec.moves.loom.far) < .0005 and clips.open().size() == 5,"it lies on all five clips: %.4f"%out(sid))
	while not clips.open().is_empty():
		var left: int = clips.open().size()
		var k: int = clips.open()[0]
		await frames(4)
		expect(machine.arrows.ghost.is_visible_in_tree() and not game.manual_control_guidance.visible_controls.is_empty(),"%d clips to go: the loom is lit and arrowheads show the nearest"%left)
		var action: String = machine._action(ENGINE,sid,k)
		for feet in around(machine._spot(ENGINE,sid,k)):
			await aim("beside the engine cart, at clip %d"%k,machine._spot(ENGINE,sid,k),feet)
			if aimed("equipment","action",action):break
		expect(aimed("equipment","action",action),"clip %d is offered: %s"%[k,told()])
		if not aimed("equipment","action",action):return false
		driver.tap(KEY_E);await frames(20)
		expect(clips.open().size() == left-1,"a press snaps the loom into it: %s %s %s"%[clips.drawn,told(),toast()])
		if clips.open().size() != left-1:return false
		if left == 4:await kept("the loom in two of its clips")
	expect(out(sid) < .0002,"it lies in all of them: %.4f"%out(sid))
	return await fitted_in_order(page[3].slots.duplicate())
