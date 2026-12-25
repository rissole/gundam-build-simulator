extends "res://tests/kit/core_bench_input.gd"
## Finishing the first coil by real input, from six supplied pages: cover, shoe
## and straps fitted by hand, every connection in sight and reach from the floor
## at the bench's front with TURN and TILT. The terminals:
## coil_terminals_input_test. The sleeve and outer layer: coil_outer_input_test.
const COIL = "core_coil_1"

func _initialize() -> void:call_deferred("run")

func run() -> void:
	await begin()
	await supply(COIL,"prep",6)
	expect(winder.turns_of(COIL,"outer") == 12.0 and page_done(COIL,4) and not winder._reels.has(COIL) and page_done(COIL,5),"setup: both layers are wound and the terminals are on")
	for page in [6,7]:
		for sid in page_slots(COIL,page):await fit(COIL,sid)
		expect(page_done(COIL,page),"page %d is done by hand"%(page+1))
	expect(game.model.milestone(COIL,"ready") and winder.finished(COIL),"the first coil is finished")
	await frames(8)
	expect(not winder.rack_piece.visible and drawn("core_coil_2").size() <= 1,"the next tube stays bare on the rack, and empty hands are offered nothing")
	finish("COIL_WINDER_FINISH_INPUT")
