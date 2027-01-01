extends "res://tests/axle_build_test.gd"
## One click at the axle block drives a star. The next pocket stops a sweep.
const START := "booster_axle_3"
const NEXT := "booster_engine_2"
const SCREW := "H-12040__BP028"

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("booster_axles_second"))
	work_on(START)
	machine = game.equipment.get_equipment("axle_nut")
	spec = machine.axles[START].spec
	var stages := Stages.new(game)
	if await hung(START):
		stages._fill(START,game.runtime.definition(START).manual[0].slots+[spec.ring,spec.nut])
		await frames(5)
		var open: Array = spec.screws.duplicate()
		if await taken(open[0]):
			var count: int = game.model.count_at("h-10040","pocket")
			var hit: String = await fitted(open,"start the star")
			driver.tap(KEY_0)
			await frames(16)
			expect(not hit.is_empty() and open.filter(func(sid):return filled(START,sid)).size() == 1,"leaving the pocket stops the sweep")
			open.erase(hit)
			driver.select_kind("h-10040")
			await frames(3)
			hit = await fitted(open,"resume the star")
			await frames(24)
			expect(not hit.is_empty() and open.all(func(sid):return filled(START,sid)),"one more click drives every remaining screw")
			expect(count-game.model.count_at("h-10040","pocket") == spec.screws.size(),"one pocket identity per hole")
			expect(not machine.finished(START),"the lock is still required")
	await washers(stages)
	expect(game.model.integrity_errors().is_empty(),"the physical ledger balances")
	finish("ENGINE_STAR")

## Screws that each need their own washer: the sweep drives the ones that can go in and says nothing of the rest.
func washers(stages: RefCounted) -> void:
	for part in ["_booster_axles","_booster_frame","_booster_beams","_booster_base"]:
		var error: String = str(stages.call(part,1))
		expect(error.is_empty(),"setup: "+part+" "+error)
	var definition: Dictionary = game.runtime.definition(NEXT)
	stages.fill_whole(NEXT,definition.milestones.bracketed+["pump"])
	var star: Array = definition.screw_stars.filter(func(holes):return SCREW in holes)[0]
	var under: Array = star.map(func(sid):return game.model.slot_definition(NEXT,sid).requires.filter(func(below):return str(below).begins_with("W-"))[0])
	stages._fill(NEXT,[under[0]])
	await frames(3)
	var kind: String = game.model.slot_definition(NEXT,star[0]).accepts
	game.model.stock_pocket(kind)
	await sweep(star[0],kind)
	expect(star.filter(func(sid):return filled(NEXT,sid)) == [star[0]] and toast().is_empty(),"one washer down takes one screw, and no refusal: "+toast())
	stages._fill(NEXT,under.slice(1))
	await frames(3)
	await sweep(star[1],kind)
	expect(star.all(func(sid):return filled(NEXT,sid)) and toast().is_empty(),"with every washer down one screw brings the others: "+str(star.filter(func(sid):return not filled(NEXT,sid)))+toast())

func sweep(sid: String, kind: String) -> void:
	game.selected_kind = kind
	game.hud.toast_time = 0
	await frames(2)
	expect(game.model.install(NEXT,sid,game.model.find_item(kind,"pocket")).ok,"the screw goes in")
	game.equipment.get_equipment("engine_cart").fitted(NEXT,sid)
	await frames(90)
