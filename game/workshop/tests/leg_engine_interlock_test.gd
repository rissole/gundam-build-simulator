extends "res://tests/kit/leg_engine_bench.gd"
## Separate the spring's physical return from the throat test recorded in the manual.
func run() -> void:
	await begin()
	var all := steps()
	await supply_pages(all.slice(0,12),[])
	expect(crank().sprung(BUILD),"the nut holds the spring at step 12")
	check_return(false,"spring alone")
	await supply_pages(all.slice(12,14),[])
	check_return(false,"throat ring without the chamber")
	var engine: Dictionary = crank().engines[BUILD]
	var chamber: Array = all[15].definition.slots.duplicate()
	var pin: String = chamber.pop_back()
	expect(pin.begins_with("D-12025"),"the last chamber pin")
	await supply_pages(all.slice(14,15),[])
	expect(Stages.new(game).fill_whole(BUILD,chamber).is_empty(),"supply the chamber except for the last pin")
	expect(game.model.next_connection(BUILD,engine.spec.cover) == pin,"the head cover waits for that pin")
	check_return(false,"one chamber pin short")
	var kind: String = game.model.slot_definition(BUILD,pin).accepts
	game.model.stock_pocket(kind)
	expect(game.model.install(BUILD,pin,game.model.find_item(kind,"pocket")).ok,"fit the last chamber pin")
	expect(crank().placement_error(BUILD,engine.spec.cover) == crank().UNTRIED,"fitting a pin by hand needs a test")
	expect(game.equipment.answer_controls(crank().UNTRIED).map(func(entry):return entry.action) == ["crank:"+BUILD],"and lights the hand knob")
	check_return(true,"chamber secured")
	expect(crank().placement_error(BUILD,engine.spec.cover).is_empty(),"the throat test releases the cover")
	finish("LEG_ENGINE_INTERLOCK")

func check_return(credit: bool, when: String) -> void:
	var made: Dictionary = crank().engines[BUILD].made
	expect(made.has("open") and made.has("shut"),when+": the first crank test still counts")
	expect(crank().turns(BUILD),when+": the knob turns")
	crank()._turn_to(BUILD,TAU)
	expect(is_equal_approx(crank().opened(BUILD),1.0) and made.has("throttle") == credit,when+": open")
	crank().physics(.3)
	expect(is_zero_approx(crank().opened(BUILD)) and made.has("let_go") == credit,when+": spring return")
