extends "res://tests/kit/leg_engine_bench.gd"
## The flares on the low bed, by real input: every piece of the first from its drawer or shelf in
## aisle 8 and onto its place from the floor on the bed's two long sides, and the half of the
## second that faces the first. Between two pages the workshop is saved and loaded.
## chamber_haul_test walks the two wide rings there.
const CHAMBERS := ["booster_chamber_1","booster_chamber_2"]
const NORTH := 1.49
const SOUTH := 2.61
var sides := {}

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("booster_chambers"))
	for id in CHAMBERS:
		if id==CHAMBERS[1] and not test_part("second"):break
		build = id
		if test_part("first") or id==CHAMBERS[1]:
			var flare: Node3D = game.runtime.node(id)
			var lip: float = flare.global_position.y-.295
			expect(at(id)=="support:"+id.replace("booster_chamber","chamber_bed") and absf(lip-.44)<.0005,id+": the flare stands on its pads: %.4f"%lip)
			expect(tracked()==[id,0],"the manual comes to "+id+": "+str(tracked()))
			await empty_handed(flare)
			if id==CHAMBERS[1]:await supply_far_half()
			for page in 2:
				if not await page_on(page):finish("CHAMBER_BED");return
				if id==CHAMBERS[0] and page==0:await reload()
			expect(sides.size()==2,id+" is built from both long sides of the bed: "+str(sides))
		# The jacket and the liner are chamber_jacket_test's.
		var error: String = Stages.new(game)._booster_whole(CHAMBERS.find(id))
		game.refresh_assembly_collision(id)
		await frames(4)
		expect(error.is_empty() and game.model.milestone(id,"ready"),"setup: "+id+" is filled: "+error)
		sides.clear()
	expect(game.model.integrity_errors().is_empty(),"every piece is in one place: "+str(game.model.integrity_errors()))
	if test_part("second"):expect(tracked()==["booster_axle_1",0],"the manual goes on to the first axle: "+str(tracked()))
	finish("CHAMBER_BED")

## The flare stays on its bed: hands are offered nothing there, and nothing without a name. The second
## one, with the first chamber built, offers the finished copy instead (chamber_swap_test takes it).
func empty_handed(flare: Node3D) -> void:
	await aim("beside the low bed, at the flare",flare.global_position+Vector3.DOWN*.15,Vector3(flare.global_position.x,.025,SOUTH+.6))
	var met := target()
	var offered: String = game.targeting.offered_key
	if build == CHAMBERS[1]:
		expect(aimed("equipment","action","swap:"+build) and offered == "E","empty-handed at the second flare the swap is offered: "+told()+" '"+offered+"'")
		return
	driver.tap(KEY_E)
	await frames(4)
	expect(not game.model.hands_occupied() and at(build).begins_with("support:") and offered.is_empty(),"empty-handed at the flare: "+str(met.get("type",""))+" '"+shown()+"' '"+toast()+"'")

func tracked() -> Array:
	var step: Dictionary = game.manual_progress.tracked()
	return [str(step.get("owner","")),int(step.get("page",-1))]

func page_on(page: int) -> bool:
	if page_done(build,page):return true
	expect(tracked()==[build,page],"the manual is on page %d of %s: %s"%[page,build,tracked()])
	for objective in game.runtime.definition(build).manual[page].objectives:
		var open: Array = objective.slots.filter(func(sid):return not filled(build,sid))
		while not open.is_empty():
			if not await taken(open[0]):return false
			var sid := await placed(open)
			if sid.is_empty():return false
			open.erase(sid)
	expect(page_done(build,page),"page %d of %s is done"%[page,build])
	return page_done(build,page)

## Setup only: the second chamber's fuel ring, and its spokes on the side away from the first.
func supply_far_half() -> void:
	var middle_x: float = game.runtime.node(build).global_position.x
	var pages: Array = game.runtime.definition(build).manual
	var given: Array = pages[0].slots.duplicate()
	given.append_array(pages[1].slots.filter(func(sid):return sid.begins_with("BP-160") and game.components.slot_point(build,sid).x>middle_x))
	var error: String = Stages.new(game).fill_whole(build,given)
	expect(error.is_empty(),"setup: "+error)
	game.refresh_assembly_collision(build)
	await frames(4)

## A click on the first of `open` that is in sight from the floor beside the bed.
func placed(open: Array) -> String:
	var mid: Vector3 = game.runtime.node(build).global_position
	var tried: Array = []
	for z in [NORTH-.45,SOUTH+.45]:
		for sid in open:
			var point: Vector3 = game.components.slot_point(build,sid)
			for x in [point.x,mid.x,mid.x-.5,mid.x+.5]:
				await aim("beside the low bed, at "+sid,point,Vector3(x,.025,z))
				if aimed("component","sid",sid):
					click();await frames(2)
					expect(filled(build,sid),sid+": a click fits it: "+told()+" "+toast())
					sides[z] = true
					return sid if filled(build,sid) else ""
				tried.append("%s %.1f %.1f: %s"%[sid,x-mid.x,z,told()])
	expect(false,"a place is in sight and in reach from the floor beside the bed: "+"; ".join(tried.slice(0,12)))
	return ""

func reload() -> void:
	path = "user://chamber-bed-%d.json"%OS.get_process_id()
	game.save.path = path
	var error: String = game.save.save_now()
	var before: Dictionary = Roundtrip.state(game)
	var loaded: Node = await Roundtrip.boot_isolated(self,path)
	var differences: Array = Roundtrip.differences(before,Roundtrip.state(loaded))
	expect(error.is_empty() and loaded.restored_save and differences.is_empty(),"saved with the fuel ring on, it is all there after a load: "+error+" "+"; ".join(differences))
	loaded.get_parent().free()
	preload("res://scripts/workshop_save.gd").delete(path)
	await frames(2)

## Aimed at a control that wants both hands, with a part in them: it says so, stays dark, and the
## part's own shelf is lit instead.
func hands_full(label: String) -> void:
	var guide: Node = game.manual_control_guidance
	expect(not guide.visible_controls.is_empty() or guide.marked != null,label+": with free hands it is lit")
	var uid := ""
	for other in game.model.items:
		var item: Dictionary = game.model.items[other]
		if item.location == "bin" and str(game.model.definitions.parts[item.kind].carry_class) == "hand" and not game.components.shelf_place(other).is_empty():uid = other;break
	# Read the prompt after _process has seen the new hand state.
	var error: String = game.model.carry_item(uid)
	await frames(2,false)
	expect(error.is_empty() and "Hands full" in game.hud.target_label.text.split("\n"),"%s: with %s in the hands it says so: %s %s"%[label,uid,game.hud.target_label.text.split("\n"),error])
	expect(guide.asked_entries().is_empty(),label+": and isn't lit: "+str(guide.visible_controls))
	expect(game.manual_placement_guidance.placements().any(func(place):return place.get("home","") == uid),label+": its shelf is: "+str(game.manual_placement_guidance.placements()))
	game.model.release_item("bin")
	await frames(2,false)
	expect(not guide.asked_entries().is_empty(),label+": the hands free, it is lit again")
