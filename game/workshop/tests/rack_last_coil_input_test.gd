extends "res://tests/kit/core_bench_input.gd"
## The waiting rack's offer on the last untouched coil, by real aim and keys: it
## lifts bare and is built by hand and, undone, is swapped, with the parts the
## shelves are short of taken from the floor and the parts trolley, never off
## another build; full pockets refuse it by the part's name. Three finished coils
## are supplied.
## Bare lifts and the first swap: rack_coil_input_test.
const BUILT = "core_coil_1"
const SPARE = "core_coil_2"
const SETUP = "core_coil_3"
const LAST = "core_coil_4"

func _initialize() -> void:call_deferred("run")

func run() -> void:
	await begin()
	await frames(4)
	await supply(BUILT,"prep",8)
	await supply(SPARE,"prep3",8)
	expect(game.automation.suspend_at_station(LAST,"prep4").is_empty(),"setup: the last coil hangs bare on stand D")
	await last_coil()
	finish("RACK_LAST_COIL_INPUT")

func last_coil() -> void:
	await supply(SETUP,"prep2",8)
	await frames(4)
	expect([BUILT,SPARE,SETUP].all(winder.finished),"setup: only the last coil is untouched")
	# Taken bare and built.
	await lift(LAST)
	expect(winder.offered() == LAST,"the last untouched coil lifts bare off its stand, with a finished one on offer")
	await hang(LAST,"prep4")
	var first: String = page_slots(LAST,0)[0]
	await fit(LAST,first)
	await lift(LAST)
	expect(game.held_build() == LAST and filled(LAST,first),"its first piece is on it")
	await expect_no_swap(LAST,"once it is started, no finished coil is offered")
	await hang(LAST,"prep4")
	driver.tap(KEY_Z)
	await frames(6)
	expect(game.model.assemblies[LAST].history.is_empty(),"Z takes the piece off again: "+toast())
	expect(game.loose.size() == 1,"and leaves it lying in the workshop")
	await swap_from_the_floor()
	await set_on_rack(LAST)

## With one cheek ring on the floor, the other on the parts trolley and the piece
## Z left lying, no shelf has the coil's parts: the swap takes them from there.
func swap_from_the_floor() -> void:
	var ring: String = await leave_on_floor("pc-304")
	var other: String = game.model.find_item("pc-304","bin")
	game.model.set_item_location(other,"trolley")
	game.model.changed.emit()
	await frames(4)
	expect(game.model.count_at("pc-304","bin") == 0 and game.model.items[other].location == "trolley","setup: the last cheek ring rides on the parts trolley")
	await lift(LAST)
	await refusals(ring)
	var fitted: Dictionary = {}
	for build in [BUILT,SPARE,SETUP]:fitted[build] = game.model.assemblies[build].slots.duplicate()
	await swap(LAST,"Finished coil")
	expect([ring,other].all(func(uid):return game.model.items[uid].owner == LAST) and game.loose.is_empty(),"both rings and the piece Z left are on it, none left lying")
	expect(not game.equipment.get_equipment("parts_trolley").carries_kind("pc-304"),"the trolley's ring is gone from it")
	expect([BUILT,SPARE,SETUP].all(func(build):return game.model.assemblies[build].slots == fitted[build]),"no other coil lost a part")

## Refused on its own prompt, by the part's name: one with no free copy (a state
## set up here, since no play reaches it), and full pockets.
func refusals(ring: String) -> void:
	game.model.set_item_location(ring,"installed")
	await aim_place(LAST)
	var reason := "Undo the cheek ring on another build first."
	expect(target().get("action","") == "swap:"+LAST and shown() == "Finished coil\n"+reason and key_line().is_empty(),"short a ring, the prompt says so: "+shown().replace("\n"," | ")+" / "+key_line())
	driver.tap(KEY_E)
	await frames(3)
	expect(at(LAST) == "held" and game.model.assemblies[LAST].history.is_empty(),"E changes nothing")
	game.model.set_item_location(ring,"loose")
	var pockets: Array = game.model.pockets.duplicate()
	for index in pockets.size():game.model.pockets[index] = "pc-318"
	expect(winder.action_error("swap:"+LAST) == "Empty a pocket for the short terminal first.","full pockets are refused by the part's name: "+winder.action_error("swap:"+LAST))
	for index in pockets.size():game.model.pockets[index] = pockets[index]
