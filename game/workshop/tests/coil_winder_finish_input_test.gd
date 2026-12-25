extends "res://tests/kit/core_bench_input.gd"
## The rest of the first coil by real input, from a supplied inner layer: the
## layer sleeve, the outer layer taken from stock by the first hold (hands free),
## undone and wound, then terminals to straps by hand. Every connection is in
## sight and reach from the floor at the bench's front with TURN and TILT.
const COIL = "core_coil_1"

func _initialize() -> void:call_deferred("run")

func run() -> void:
	await begin()
	await supply(COIL,"prep",3)
	expect(winder.turns_of(COIL,"inner") == 12.0 and winder.reel_stand(COIL) == "prep2" and page_done(COIL,2),"setup: the inner layer is wound and the strip is on")
	await frames(4)
	expect(layer_mesh(COIL,"inner").mesh == game.source[winder.coils[COIL].inner].mesh,"at twelve the inner layer draws as wound turns, not the reel it comes off")
	for sid in page_slots(COIL,3):await fit(COIL,sid)
	await outer_layer()
	for page in [5,6,7]:
		for sid in page_slots(COIL,page):await fit(COIL,sid)
		expect(page_done(COIL,page),"page %d is done by hand"%(page+1))
	expect(game.model.milestone(COIL,"ready") and winder.finished(COIL),"the first coil is finished")
	await frames(8)
	expect(winder.offered("core_coil") == "core_coil_2" and game.bodies.core_coil_2.get_node_or_null("Finished") != null,"the next coil now stands finished in its place")
	finish("COIL_WINDER_FINISH_INPUT")

func outer_layer() -> void:
	var outer: String = winder.coils[COIL].outer
	var terminal: String = page_slots(COIL,5)[0]
	await fetch("pc-312")
	await at_dial("prep")
	expect(target().get("action","") == "wind:prep" and shown().contains("Set down the terminal cover first."),"hands must be free for the outer layer: "+shown())
	driver.tap(KEY_E)
	await frames(3)
	expect(not filled(COIL,outer) and winder.turns_of(COIL,"outer") == 0.0,"held hands take no strip")
	expect(winder.placement_error(COIL,terminal) == "Hold TURN to wind the outer layer first.","the terminals wait for the outer layer: "+winder.placement_error(COIL,terminal))
	driver.tap(KEY_Q)
	await frames(10)
	await at_dial("prep")
	expect(target().get("action","") == "wind:prep","hands empty, stand A's TURN winds again: "+str(target().get("action",""))+" "+shown())
	driver.key(KEY_E)
	await frames(3)
	var strip: String = game.model.assemblies[COIL].slots[outer]
	expect(not strip.is_empty() and game.model.items[strip].location == "installed","the first hold takes the strip from stock and clips it on")
	while winder.turns_of(COIL,"outer") < 2.2:await frames(1)
	driver.key(KEY_E,false)
	await frames(3)
	expect(turns_drawn(COIL,"outer") == 2 and layer_mesh(COIL,"inner").visible,"the outer turns come back down over the inner layer")
	driver.tap(KEY_Z)
	await frames(4)
	expect(not filled(COIL,outer) and game.model.items[strip].location == "bin" and winder.turns_of(COIL,"outer") == 0.0 and turns_drawn(COIL,"outer") == 0,"Z takes the whole outer layer off")
	expect(winder.turns_of(COIL,"inner") == 12.0 and winder._reels.has(COIL),"the inner layer and the strip stay")
	await at_dial("prep")
	winder.cues.tick = 0
	winder.cues.clunk = 0
	await wind(COIL,"outer",12.0)
	await frames(8)
	expect(winder.turns_of(COIL,"outer") == 12.0 and winder.cues.tick == 12 and winder.cues.clunk == 1,"twelve more turns, ticks %d, clunk %d"%[winder.cues.tick,winder.cues.clunk])
	expect(not winder._reels.has(COIL) and winder.reel_stand(COIL).is_empty() and layer_mesh(COIL,"outer").visible and turns_drawn(COIL,"outer") == 0,"the reel and strip leave the stand")
	expect(page_done(COIL,4),"the outer layer page is done")
	expect(game.station_error("prep2","core_coil_2").is_empty(),"stand B takes work again")
