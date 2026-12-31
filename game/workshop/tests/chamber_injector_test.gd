extends "res://tests/chamber_jacket_test.gd"
## The first chamber's air swirler, injectors and igniters by real input, up to the copper liner
## supplied: both rings flat on the low bed, the twelve vanes in their slots, the swirler lowered in,
## and the rest from above, from the bed's two long sides. What goes on too early says what is missing.
## The one the manual doesn't name: whichever swirler is taken first counts for the page.
const SWIRLER := "booster_swirler_2"
const NAMED := "booster_swirler_1"
const PLATE := "BP-167__001"

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await opened())
	machine = game.equipment.get_equipment("chamber_build")
	if await swirled() and await lowered():
		sides.clear()
		build = FIRST
		if await fits(4) and await fits(5):
			expect(sides.size() == 2,"it is closed from both long sides of the bed: "+str(sides))
			expect(game.model.milestone(FIRST,"closed") and tracked() == [FIRST,6],"the first chamber is closed: "+str(tracked()))
			await kept("the closed injector")
	expect(game.model.integrity_errors().is_empty(),"every piece is in one place: "+str(game.model.integrity_errors()))
	finish("CHAMBER_INJECTOR")

func opened() -> Node:return await boot_workshop("booster_injectors")

## The outer ring from its shelf flat onto the bed, the inner ring in it and the vanes in both.
func swirled() -> bool:
	expect(tracked() == [NAMED,0],"the manual asks for the swirler: "+str(tracked()))
	expect(game.manual_placement_guidance.placements().any(func(place):return place.get("pickup","") == NAMED),"its outer ring is lit on its shelf")
	if not await hung(SWIRLER):return false
	expect(tracked() == [SWIRLER,0],"with the other outer ring on the bed the manual goes on with that one: "+str(tracked()))
	var up: float = game.bodies[SWIRLER].global_basis.y.y
	var foot: float = (game.bodies[SWIRLER].global_transform*preload("res://scripts/solid_handling.gd").bounds(game.bodies[SWIRLER])).position.y
	expect(up > .999 and foot > .2995 and foot < .3025,"the outer ring lies flat on the bed's deck: %.3f at %.4f"%[up,foot])
	if not await other_ring_back():return false
	var inner: String = game.runtime.definition(SWIRLER).manual[0].slots[0]
	if not await taken(inner) or (await placed([inner])).is_empty():return false
	await too_early()
	return await fits(0)

## With one outer ring on the bed the other goes nowhere: in the hands, its own shelf glows and has the
## arrow, a click there puts it back, and only then is the inner ring the thing to fetch. The vanes'
## drawer glows all along: they go in a pocket.
func other_ring_back() -> bool:
	var point := middle(NAMED)
	var out: Vector3 = game.bins["bp-164"].global_basis.z
	await aim("in the aisle, at the other outer ring",point,Vector3(point.x+out.x*1.35,.025,point.z))
	driver.tap(KEY_E);await frames(6)
	expect(at(NAMED) == "held","E takes the other one too: "+at(NAMED)+" "+toast())
	return await goes_back(NAMED,point,out,["BP-166"],"BP-165")

## What is in the hands (a build, or a part's item) is sent back to its shelf at `point`, open to `out`; `beside` it
## only those drawers are lit, and put back there `next`, the hand part or the build, is lit instead.
func goes_back(what: String, point: Vector3, out: Vector3, beside: Array, next: String) -> bool:
	var guide: Node = game.manual_placement_guidance
	var drawers: Array = guide.sources.map(func(found):return str(found.get("bin",found.get("build",""))).to_upper())
	var places: Array = guide.placements()
	expect(places.size() == 1 and places[0].get("home","") == what and drawers == beside,"in the hands, its shelf is lit: %s and %s"%[places,drawers])
	for away in [1.35,1.1,1.6]:
		await aim("in the aisle, at its shelf",point,Vector3(point.x+out.x*away,.025,point.z))
		if key_line() == "Click Place":break
	await frames(6)
	var marker: Node = game.manual_cue_marker
	var off: float = (marker.pointed-point).length() if marker.pointed is Vector3 else INF
	expect(key_line() == "Click Place" and off < .25,"the arrow is on it and a click puts it back: %.2f %s"%[off,shown().replace("\n"," | ")])
	click();await frames(2,false)
	drawers = guide.sources.map(func(found):return str(found.get("bin",found.get("build",""))).to_upper())
	drawers.append_array(guide.placements().map(func(found):return str(found.get("pickup",""))))
	expect(not game.model.hands_occupied() and next.to_upper() in drawers,"back on its shelf, and the next part is lit: %s %s"%[drawers,toast()])
	return not game.model.hands_occupied()

## The swirler without its vanes doesn't go in yet.
func too_early() -> void:
	if not await grasped():return
	var point: Vector3 = game.mount_point("swirler",FIRST,SWIRLER)
	await aim("beside the low bed, holding the bare swirler",point,Vector3(point.x,.025,SOUTH+.6))
	await caught_up(game.bodies[SWIRLER])
	game.hud.toast_time = 0
	var said := shown().replace("\n"," | ")
	click();await frames(3)
	expect(at(SWIRLER) == "held" and "Finish the air swirler" in said and toast() == "Finish the air swirler","without its vanes it is refused: '%s' '%s'"%[said,toast()])
	build = SWIRLER
	expect(await set_on_bench(),"and the bed takes it back")

## An injector plate held up first is told what is missing and put down. Then the swirler goes in.
func lowered() -> bool:
	build = FIRST
	if not await taken(PLATE):return false
	var hole: Vector3 = game.components.slot_point(FIRST,PLATE)
	await aim("beside the low bed, holding the injector plate",hole,Vector3(hole.x+.6,.025,SOUTH+.45))
	game.hud.toast_time = 0
	var said := shown().replace("\n"," | ")
	click();await frames(3)
	expect(not filled(FIRST,PLATE) and "Air swirler first" in said+toast(),"no plate before the swirler: '%s' '%s'"%[said,toast()])
	var stock: int = game.model.count_at("bp-167","bin")
	var shelf: Node3D = game.bins["bp-167"].get_node("ShelfPart")
	if not await goes_back(game.model.held_item(),shelf.global_transform*shelf.mesh.get_aabb().get_center(),game.bins["bp-167"].global_basis.z,["BP-168"],SWIRLER):return false
	expect(game.model.count_at("bp-167","bin") == stock+1 and at(SWIRLER) != "held","the plate is in stock again")
	build = SWIRLER
	if not await grasped():return false
	await frames(6)
	var marker: Node = game.manual_cue_marker
	var to_place: float = (marker.pointed-game.mount_point("swirler",FIRST,SWIRLER)).length() if marker.pointed is Vector3 else INF
	expect(game.manual_placement_guidance.assembly_ghost.is_visible_in_tree() and to_place < .1,"in both hands its place glows and has the arrow, the injectors still in their drawer: %.2f"%to_place)
	await wrong_flare()
	return await seated(SWIRLER,"swirler",4)

## The flare that isn't lit sends the swirler to the one that is, not after its own throat ring.
func wrong_flare() -> void:
	var point: Vector3 = game.mount_point("swirler","booster_chamber_2",SWIRLER)
	await aim("beside the low bed, holding the swirler at the second flare",point,Vector3(point.x,.025,SOUTH+.6))
	await caught_up(game.bodies[SWIRLER])
	game.hud.toast_time = 0
	var said := shown().replace("\n"," | ")
	click();await frames(3)
	expect(at(SWIRLER) == "held" and "Aim at the glow" in said and toast() == "Aim at the glow","the second flare refuses it: '%s' '%s'"%[said,toast()])

func fits(page: int) -> bool:
	expect(tracked() == [build,page],"the manual is on page %d of %s: %s"%[page,build,tracked()])
	for objective in game.runtime.definition(build).manual[page].objectives:
		if objective.op != "fit":continue
		var open: Array = objective.slots.filter(func(sid):return not filled(build,sid))
		while not open.is_empty():
			if not await taken(open[0]):return false
			var sid := await placed(open)
			if sid.is_empty():return false
			open.erase(sid)
			# The first and the last of a row by hand; the same click puts in those between them, which are supplied.
			var same: Array = open.filter(func(other):return game.model.slot_definition(build,other).accepts == game.model.slot_definition(build,sid).accepts)
			for other in same.slice(0,-1):
				Staging.fill(game,build,[other]);open.erase(other)
			if same.size() > 1:await frames(6)
	expect(page_done(build,page),"page %d of %s is done"%[page,build])
	return page_done(build,page)
