extends "res://tests/chest_base_down_input_test.gd"
## A finished cockpit mount carried from its stand to the chest's lowered floor and screwed down, then
## the second one: its bare base from the drawer, swapped on the stand for the finished mount there.
const FIRST = "chest_mount_1"
const NEXT = "chest_mount_2"
var latch: Node

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("chest_mounts"))
	latch = game.equipment.get_equipment("mount_latch");trolley = game.equipment.get_equipment("parts_trolley")
	await frames(30)
	var lit: Array = game.manual_placement_guidance.sources
	expect(lit.size() == 1 and lit[0].get("build","") == FIRST and lit[0].node == game.components.drawer_of(FIRST),"the stage opens with the drawer of the first mount's base lit: "+str(lit).left(200))
	var error: String = game.automation.suspend_at_station(FIRST,latch.stand)
	Staging.fill(game,FIRST,game.runtime.definition(FIRST).milestones.ready)
	expect(error.is_empty() and latch.busy_reason("build:"+FIRST) == "Finish the mount","untried, it stays on the stand: "+error)
	latch._finish(FIRST)
	await frames(30)
	if await lifted_off(FIRST) and await down_on_deck(FIRST,1):
		if await swapped() and await lifted_off(NEXT) and await down_on_deck(NEXT,2):
			await saves("two mounts on the floor",func(twin):return twin.equipment.get_equipment("mount_latch").capture() == latch.capture())
	finish("MOUNT_DECK")

func lifted_off(id: String) -> bool:
	for along in [0.0,-.4,.4]:
		await aim("workbench, at the finished mount",middle(id),front(latch.stand,along))
		if target().get("build","") == id:break
	expect(target().get("build","") == id and key_line() == "E Carry","the finished mount is to carry: "+shown().replace("\n"," | ")+" / "+key_line())
	driver.tap(KEY_E)
	await frames(6)
	expect(at(id) == "held","E takes it off the stand: "+at(id)+" "+toast())
	return at(id) == "held"

func down_on_deck(id: String, n: int) -> bool:
	var sid := "mount_%d"%n
	var page: int = game.runtime.definition(BASE).manual.find_custom(func(row):return sid in row.slots)
	stand = Vector3.ZERO
	var lit := await cue()
	for wait in 60:
		if lit.place.any(func(row):return row.get("sid","") == sid):break
		lit = await cue()
	expect(lit.place.any(func(row):return row.get("sid","") == sid),id+": its place on the floor is the next "+str(lit.place).left(200))
	var guide: Node = game.manual_placement_guidance
	expect(guide.assembly_ghost.visible and guide.assembly_ghost.global_position.distance_to(game.components.slot_point(BASE,sid)) < .3,"it glows in the player's hands' view, washers and screws in the pocket or not "+str(guide.sources.map(func(found):return found.get("bin",""))))
	var seen := await aim_from_floor("on the chest's floor, at "+sid,func():return game.components.slot_point(BASE,sid),func():
		return target().get("type","") == "mount" and target().get("mount","") == sid and game.automation.access_error().is_empty())
	expect(seen,id+": its place is in sight and in reach: "+shown())
	if not seen:return false
	await caught_up(game.bodies[id])
	if n == 1:await elsewhere(id)
	click()
	await frames(4)
	expect(filled(BASE,sid) and game.model.assemblies[id].parent == BASE,id+": a click sets it down "+toast())
	for piece in game.runtime.definition(BASE).manual[page].slots.slice(1):
		stand = Vector3.ZERO
		await put(BASE,piece)
		if not filled(BASE,piece):return false
	expect(page_done(BASE,page),"the page is done: "+game.runtime.definition(BASE).manual[page].title)
	return page_done(BASE,page)

## The places of the later mounts aren't for this one: said without naming what the hands hold.
func elsewhere(id: String) -> void:
	var feet := stand
	var point: Vector3 = game.components.slot_point(BASE,"mount_2")
	if await aim_from_floor("on the chest's floor, at another mount's place",func():return point,func():return target().get("mount","") == "mount_2"):
		await caught_up(game.bodies[id])
		var said := shown()
		game.hud.toast_time = 0
		click()
		await frames(4)
		expect("Wrong place" in said and toast() == "Wrong place" and at(id) == "held","another mount's place refuses it in two words: '"+said.replace("\n"," | ")+"' '"+toast()+"'")
	else:expect(false,"another mount's place can be aimed at")
	stand = feet
	await aim("on the chest's floor, at the mount's own place",game.components.slot_point(BASE,"mount_1"),feet)
	await caught_up(game.bodies[id])

func swapped() -> bool:
	var drawer: Node3D = game.components.drawer_of(NEXT)
	var point: Vector3 = drawer.global_transform*Vector3(0,.02,.27)
	var feet: Vector3 = point+drawer.global_basis.z*1.2
	await aim("in the aisle, at the mount bases' drawer",point,Vector3(feet.x,.025,feet.z))
	expect(target().get("build","") == NEXT,"the drawer offers the next base: "+shown())
	driver.tap(KEY_E)
	await frames(6)
	await aim("in front of the stand",game.stations[latch.stand].global_position,front(latch.stand))
	await caught_up(game.bodies[NEXT])
	click()
	await frames(12)
	expect(at(NEXT) == "station:"+latch.stand,"the second base hangs on the stand: "+at(NEXT)+" "+toast())
	expect(latch.copy.visible and latch.copy.mesh != null and latch.copy.material_overlay != null,"beside it the finished mount glows")
	var offered: Vector3 = latch.controls()[0].point
	expect(latch.copy in game.manual_control_guidance.visible_controls and game.manual_cue_marker.pointed is Vector3 and game.manual_cue_marker.pointed.distance_to(offered) < .25,"and the arrow goes to it, not to the pins' drawer: "+str(game.manual_cue_marker.pointed)+" "+str(offered))
	var needed := needs(NEXT)
	var before := in_stock(needed.keys())
	await aim("in front of the stand, at the finished mount",latch.controls()[0].point,front(latch.stand))
	expect(target().get("action","") == "swap:"+NEXT and shown().contains("Finished mount") and key_line() == "E Swap","and is offered: "+shown().replace("\n"," | ")+" / "+key_line())
	driver.tap(KEY_E)
	await frames(8)
	var after := in_stock(needed.keys())
	expect(game.build_finished(NEXT) and needed.keys().all(func(kind):return before[kind]-after[kind] == needed[kind]),"E finishes it with its own parts from the drawers "+toast())
	expect(not latch.copy.visible and latch.busy_reason("build:"+NEXT).is_empty(),"the offer is gone and the mount may go")
	return game.build_finished(NEXT)
