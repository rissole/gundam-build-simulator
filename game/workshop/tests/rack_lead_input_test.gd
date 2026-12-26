extends "res://tests/kit/core_bench_input.gd"
## The waiting rack's offers on the leads and earth cap, by real aim and keys
## from the floor in front of the rack: a bare lead always lifts bare; once a
## lead is built, the carried bare one's own place shows a finished one and E
## swaps for it; a finished lead or cap goes back to its place by a click. The
## last untouched lead is both taken bare and built, and swapped; the one cap is
## never offered. Supplied leads and the supplied cap are only setup.
const BUILT = "core_lead_1"
const SPARE = "core_lead_2"
const SETUP = "core_lead_3"
const LAST = "core_lead_4"
const CAP = "core_cap"

func _initialize() -> void:call_deferred("run")

func run() -> void:
	await begin()
	await frames(4)
	await nothing_built()
	await last_lead()
	await earth_cap()
	finish("RACK_LEAD_INPUT")

func nothing_built() -> void:
	await take_from_rack(LAST)
	expect(game.model.assemblies[LAST].history.is_empty() and drawn(LAST).size() <= 1,"the bare jacket comes up bare")
	await expect_no_swap(LAST,"nothing built yet: no finished lead is offered")
	await hang(LAST,"prep4")
	await supply(BUILT,"prep",2)
	await frames(4)
	expect(winder.finished(BUILT) and rack_offers().is_empty(),"setup: one lead is finished, locks shut")
	await take_from_rack(SPARE)
	expect(game.model.assemblies[SPARE].history.is_empty() and drawn(SPARE).size() <= 1,"with a lead built, the next jacket still comes up bare")
	await frames(3)
	expect(winder.offered() == SPARE and winder.rack_piece.visible,"a finished lead now stands in its empty place")
	await hang(SPARE,"prep2")
	await frames(3)
	expect(not winder.rack_piece.visible and rack_offers().is_empty(),"hung on a stand, the offer is gone")

func last_lead() -> void:
	await supply(SPARE,"prep2",2)
	await supply(SETUP,"prep3",2)
	await frames(4)
	expect(winder.finished(SPARE) and winder.finished(SETUP),"setup: only the last lead is untouched")
	await lift(LAST)
	expect(winder.offered() == LAST,"the last untouched lead lifts bare off its stand, with a finished one on offer")
	await hang(LAST,"prep4")
	var first: String = page_slots(LAST,0)[0]
	var bare: Dictionary = game.model.capture().duplicate(true)
	await fit(LAST,first)
	await lift(LAST)
	expect(game.held_build() == LAST and filled(LAST,first),"its first piece is in it")
	await expect_no_swap(LAST,"once it is started, no finished lead is offered")
	await hang(LAST,"prep4")
	expect(game.model.restore(bare).is_empty(),"Reload the untouched build to try the swap branch")
	game.components.sync(LAST)
	await frames(6)
	await lift(LAST)
	await swap(LAST,"Finished lead")
	expect(game.loose.is_empty(),"the swap leaves nothing loose")
	expect(winder.locked[LAST].all(func(lock):return winder.lock_of(LAST,lock.name) == 1.0),"its knobs are already locked")
	await on_and_off_the_rack(LAST)

func earth_cap() -> void:
	await take_from_rack(CAP)
	await expect_no_swap(CAP,"there is one earth cap: none finished is offered")
	await hang(CAP,"prep4")
	await supply(CAP,"prep4",1)
	await frames(4)
	await aim("at the front of the bench, at the cap's middle",middle(CAP),front("prep4"))
	expect(target().get("type","") == "assembly" and target().get("build","") == CAP,"aimed at its middle, where its knob is, the finished cap is the target: "+shown())
	driver.tap(KEY_E)
	await frames(3)
	expect(winder.finished(CAP) and game.held_build() == CAP,"E lifts the finished earth cap off its stand")
	await on_and_off_the_rack(CAP)
