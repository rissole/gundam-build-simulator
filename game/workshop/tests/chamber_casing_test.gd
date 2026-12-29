extends "res://tests/chamber_injector_test.gd"
## The first chamber's air casing and crossover pipes by real input, everything under them supplied.
## The band's halves stand off until both screws draw them shut. Two pipes stand side by side on the
## low bed for their seals; each is pushed in from its own side of the bed and locked.
const PIPES := ["booster_crossover_1","booster_crossover_2"]

func opened() -> Node:return await boot_workshop("booster_casing")

func work_on(id: String) -> void:
	super(id)
	if not id in PIPES:return
	station = "chamber_bed_pipe_%d"%(PIPES.find(id)+1)
	bench.z1 = NORTH-1.4

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await opened())
	machine = game.equipment.get_equipment("chamber_build")
	build = FIRST
	if await clamped() and await rolled() and await pushed():
		expect(game.model.milestone(FIRST,"ready") and tracked() == ["booster_chamber_2",0],"the first chamber is built: "+str(tracked()))
		await kept("the closed casing")
	expect(game.model.integrity_errors().is_empty(),"every piece is in one place: "+str(game.model.integrity_errors()))
	finish("CHAMBER_CASING")

func gap() -> float:
	var band: Array = machine.chambers[FIRST].spec.band
	var widest := 0.0
	for child in game.runtime.node(FIRST).get_children():
		if child is MeshInstance3D and child.get_meta("slot_id","") in band:
			widest = maxf(widest,child.position.distance_to(game.runtime.local_slot_pose(FIRST,child.get_meta("slot_id"),false).origin))
	return widest

func clamped() -> bool:
	expect(tracked() == [FIRST,6],"the manual asks for the air casing: "+str(tracked()))
	var page: Dictionary = game.runtime.definition(FIRST).manual[6]
	for objective in page.objectives.slice(0,2):
		var open: Array = objective.slots.duplicate()
		while not open.is_empty():
			if not await taken(open[0]):return false
			var sid := await placed(open)
			if sid.is_empty():return false
			open.erase(sid)
	expect(absf(gap()-.008) < .0005,"the band's halves stand off the joint: %.4f"%gap())
	var band: Array = machine.chambers[FIRST].spec.band
	var drawn: Array = game.runtime.node(FIRST).get_children().filter(func(child):return child is MeshInstance3D and child.get_meta("slot_id","") in band)
	expect(drawn.size() == 2 and drawn.all(func(half):return half.has_meta("render_separate") and half.layers != 0),"each half is drawn by itself, so it is seen to move")
	if not await fits(6):return false
	await frames(60)
	expect(gap() < .0001 and sides.size() == 2,"both screws draw it shut, from both sides: %.4f %s"%[gap(),sides.keys()])
	return true

## Both pipes on the bed at once, then two seals on each.
func rolled() -> bool:
	for id in PIPES:
		if not await hung(id):return false
		var foot := INF
		for child in game.bodies[id].get_children():
			if child is MeshInstance3D:
				for corner in child.mesh.get_faces():foot = minf(foot,(child.global_transform*corner).y)
		expect(foot > .2995 and foot < .3035,id+" stands on the bed's deck: %.4f"%foot)
	for id in PIPES:
		work_on(id)
		if not await fits(0):return false
	return true

func pushed() -> bool:
	for i in PIPES.size():
		var id: String = PIPES[i]
		var sid := "crossover_%d"%(i+1)
		work_on(id)
		if not await grasped():return false
		expect(tracked() == [FIRST,7],"the manual asks for the pipes: "+str(tracked()))
		var point: Vector3 = game.mount_point(sid,FIRST,id)
		await aim("beside the low bed, holding "+id,point,Vector3(point.x,.025,NORTH-.6 if i == 0 else SOUTH+.6))
		await caught_up(game.bodies[id])
		expect(aimed("mount","mount",sid) and target().owner == FIRST and game.ghost.visible,"its place in the chamber shows: "+told())
		click();await frames(4)
		expect(filled_slot(sid) and game.model.assemblies[id].parent == FIRST,"a click pushes it in: "+told()+" "+toast())
		if not filled_slot(sid):return false
	build = FIRST
	return await fits(7)
