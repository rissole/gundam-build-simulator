extends "res://tests/kit/core_bench_input.gd"
## The waiting rack's offers on the coils, by real aim and keys from the floor in
## front of the rack: a bare coil always lifts bare; once a coil is built, the
## carried bare one's own place shows a finished one and E swaps for it; a
## finished one goes back to its place by a click. The last untouched coil is
## both taken bare and built, and swapped. Supplied coils are only setup.
const BUILT = "core_coil_1"
const SPARE = "core_coil_2"
const SETUP = "core_coil_3"
const LAST = "core_coil_4"

func _initialize() -> void:call_deferred("run")

func run() -> void:
	await begin()
	await frames(4)
	await nothing_built()
	await one_built()
	await last_coil()
	finish("RACK_COIL_INPUT")

## The player lifts the last coil bare and hangs it on a stand, untouched.
func nothing_built() -> void:
	expect(not winder.rack_piece.visible and rack_offers().is_empty(),"nothing on the rack is offered to empty hands")
	await take_from_rack(LAST)
	expect(game.model.assemblies[LAST].history.is_empty() and drawn(LAST).size() <= 1,"the bare tube comes up bare")
	await expect_no_offer(LAST,"nothing built yet: no finished coil is offered")
	await hang(LAST,"prep4")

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

func last_coil() -> void:
	await supply(SETUP,"prep2",8)
	await frames(4)
	expect(winder.finished(SETUP),"setup: only the last coil is untouched")
	await short_of_parts()
	# Taken bare and built.
	await lift(LAST)
	expect(winder.offered() == LAST,"the last untouched coil lifts bare off its stand, with a finished one on offer")
	await hang(LAST,"prep4")
	var first: String = page_slots(LAST,0)[0]
	await fit(LAST,first)
	await lift(LAST)
	expect(game.held_build() == LAST and filled(LAST,first),"its first piece is on it")
	await expect_no_offer(LAST,"once it is started, no finished coil is offered")
	await hang(LAST,"prep4")
	driver.tap(KEY_Z)
	await frames(6)
	expect(game.model.assemblies[LAST].history.is_empty(),"Z takes the piece off again: "+toast())
	await restock()
	# And, separately, swapped.
	await lift(LAST)
	await swap(LAST,"Finished coil")
	await set_on_rack(LAST)

## A part missing from its shelf refuses the swap on its own prompt, by name; so
## do full pockets.
func short_of_parts() -> void:
	var ring: String = await leave_on_floor("pc-304")
	await lift(LAST)
	await frames(3)
	await aim_place(LAST)
	var reason := "Build the coil by hand: the cheek ring is off its shelf."
	expect(target().get("action","") == "swap:"+LAST and shown() == "Finished coil\n"+reason and key_line().is_empty(),"short a ring, the prompt says so: "+shown().replace("\n"," | ")+" / "+key_line())
	driver.tap(KEY_E)
	await frames(3)
	expect(at(LAST) == "held" and game.model.assemblies[LAST].history.is_empty(),"E changes nothing")
	await hang(LAST,"prep4")
	await tidy(ring)
	await lift(LAST)
	var pockets: Array = game.model.pockets.duplicate()
	for index in pockets.size():game.model.pockets[index] = "pc-318"
	expect(winder.action_error("swap:"+LAST) == "Empty a pocket for the short terminal first.","full pockets are refused by the part's name: "+winder.action_error("swap:"+LAST))
	for index in pockets.size():game.model.pockets[index] = pockets[index]
	await hang(LAST,"prep4")
