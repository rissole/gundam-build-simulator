extends "res://tests/kit/core_bench_input.gd"
## The waiting rack's offers on the coils, by real aim and keys from the floor in
## front of the rack: a bare coil always lifts bare; once a coil is built, the
## carried bare one's own place shows a finished one and E swaps for it; a
## finished one goes back to its place by a click, and so does a bare one. The last untouched coil:
## rack_last_coil_input_test. Supplied coils are only setup.
const BUILT = "core_coil_1"
const SPARE = "core_coil_2"
const LAST = "core_coil_4"

func _initialize() -> void:call_deferred("run")

func run() -> void:
	await begin()
	await frames(4)
	await nothing_built()
	await one_built()
	finish("RACK_COIL_INPUT")

## The player lifts the last coil bare and hangs it on a stand, untouched.
func nothing_built() -> void:
	expect(not winder.rack_piece.visible and rack_offers().is_empty(),"nothing on the rack is offered to empty hands")
	await take_from_rack(LAST)
	expect(game.model.assemblies[LAST].history.is_empty() and drawn(LAST).size() <= 1,"the bare tube comes up bare")
	await expect_no_swap(LAST,"nothing built yet: no finished coil is offered")
	# Lifted by mistake, it goes back bare.
	await set_on_rack(LAST)
	await take_from_rack(LAST)
	await hang(LAST,"prep4")
	expect(not winder.rack_piece.visible,"off to a bench, its place stands empty: no ghost calls it back")

func one_built() -> void:
	await supply(BUILT,"prep",8)
	await frames(4)
	expect(winder.finished(BUILT) and not winder.rack_piece.visible and rack_offers().is_empty(),"setup: one coil is finished; empty hands are offered nothing")
	# A spare left lying must stay lying through a swap.
	var spare: String = await leave_on_floor("pc-304")
	await take_from_rack(SPARE)
	expect(game.model.assemblies[SPARE].history.is_empty() and drawn(SPARE).size() <= 1,"with a coil built, the next tube still comes up bare")
	await frames(3)
	expect(winder.offered() == SPARE and winder.rack_piece.visible and winder.rack_piece.material_override == null,"a finished coil now stands in its empty place")
	driver.tap(KEY_Q)
	await frames(10)
	expect(game.held_build().is_empty() and not winder.rack_piece.visible and rack_offers().is_empty(),"set down, the offer is gone")
	await frames(60)
	await take_home(SPARE)
	await swap(SPARE,"Finished coil")
	expect(game.loose.has(spare) and game.model.items[spare].location == "loose","the cheek ring on the floor stays there")
	await on_and_off_the_rack(SPARE)
	await tidy(spare)
