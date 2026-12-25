extends "res://tests/kit/core_bench_input.gd"
## The first coil's terminals by real input, from five supplied pages: both
## pushed in and screwed down by hand, every connection in sight and reach from
## the floor at the bench's front with TURN and TILT. The cover, shoe and straps:
## coil_winder_finish_input_test.
const COIL = "core_coil_1"

func _initialize() -> void:call_deferred("run")

func run() -> void:
	await begin()
	await supply(COIL,"prep",5)
	expect(winder.turns_of(COIL,"outer") == 12.0 and page_done(COIL,4) and not winder._reels.has(COIL),"setup: both layers are wound")
	for sid in page_slots(COIL,5):await fit(COIL,sid)
	expect(page_done(COIL,5),"page 6 is done by hand")
	finish("COIL_TERMINALS_INPUT")
