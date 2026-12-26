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
	await supply_pages(all.slice(14,16),[])
	var engine: Dictionary = crank().engines[BUILD]
	expect(engine.made.has("let_go"),"supplying the last chamber pin supplies the test")

	var undo: Dictionary = game.model.undo(BUILD)
	expect(undo.ok and undo.step.slot.begins_with("D-12025"),"undo a chamber pin")
	if undo.ok:
		expect(not engine.made.has("throttle") and not engine.made.has("let_go"),"undo cancels the throat test")
		expect(game.model.next_connection(BUILD,engine.spec.cover) == undo.step.slot,"the head cover waits for that pin")
		check_return(false,"one chamber pin short")
		var result: Dictionary = game.model.install(BUILD,undo.step.slot,undo.step.uid)
		expect(result.ok,"refit the chamber pin")
		expect(crank().placement_error(BUILD,engine.spec.cover) == crank().UNTRIED,"refitting a pin by hand needs a new test")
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
