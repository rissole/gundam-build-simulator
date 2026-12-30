extends "res://tests/frame_build_test.gd"
## What hangs in the first chamber's two ports before it goes onto the pump: six flange screws, the clip
## nut and the actuator lead, by real input from the floor under it, on the service bed's shoes.
const CHAMBER := "booster_chamber_1"
const PAGE := 14

func work_on(id: String) -> void:build = id

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("booster_served"))
	var bed: Node = game.equipment.get_equipment("engine_bed")
	work_on(CHAMBER)
	expect(tracked() == [CHAMBER,PAGE] and bed.pressed == 1.0,"the chamber stands on the shoes and its port screws are next: "+str(tracked()))
	for objective in game.runtime.definition(CHAMBER).manual[PAGE].objectives:
		if not await all_hung(objective.slots.duplicate()):break
	expect(page_done(CHAMBER,PAGE) and game.model.milestone(CHAMBER,"hung"),"the page is done")
	await kept("the chamber with its port screws")
	expect(game.model.integrity_errors().is_empty(),"every piece is in one place: "+str(game.model.integrity_errors()))
	finish("CHAMBER_PORTS")

func all_hung(open: Array) -> bool:
	while not open.is_empty():
		await stand_up()
		if not await taken(open[0]):return false
		var sid := await next_hung(open)
		if sid.is_empty():return false
		open.erase(sid)
	return true

## Standing first, then crouched, from round the chamber's lower end.
func next_hung(open: Array) -> String:
	var tried: Array = []
	var mid: Vector3 = game.assembly_node(CHAMBER).global_position
	for crouch in [false,true]:
		for sid in open:
			var point: Vector3 = game.components.slot_point(CHAMBER,sid)
			for k in 8:
				var feet := Vector3(mid.x,.025,mid.z)+Vector3(.85,0,0).rotated(Vector3.UP,TAU*k/8)
				await aim("under the chamber, at "+sid,point,feet)
				if crouch and not game.crouched:
					driver.tap(KEY_C);await frames(20)
					driver.look(point);await frames(2)
				if aimed("component","sid",sid):
					click();await frames(1)
					expect(filled(CHAMBER,sid),sid+": a click hangs it: "+told()+" "+toast())
					return sid if filled(CHAMBER,sid) else ""
				tried.append("%s %s %s: %s"%[sid,feet,crouch,told()])
	expect(false,"a place is in sight and in reach under the chamber: "+"; ".join(tried.slice(0,16)))
	return ""
