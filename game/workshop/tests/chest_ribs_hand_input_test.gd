extends "res://tests/chest_base_down_input_test.gd"
## The chest's ribs by hand, by real input from its own floor and round the pit: every pin, washer and screw from its
## drawer into its place. What the crane, the hoist and the trolley bring is supplied; their own tests bring it.
var from := "Rib feet"
var until := "Second rear fork"

func run() -> void:
	if not test_part("forks"):until="Second header half"
	if not test_part("header"):from="Leaning ribs"
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("chest_ribs"))
	trolley = game.equipment.get_equipment("parts_trolley");chest_lift = game.equipment.get_equipment("chest_lift")
	var manual: Array = game.runtime.definition(BASE).manual
	var titled := func(title):return manual.find_custom(func(row):return row.title == title)
	var supplied: Array = []
	for page in range(titled.call("Rib feet"),titled.call(from)):supplied.append_array(manual[page].slots)
	if not supplied.is_empty():Staging.fill(game,BASE,supplied);await frames(6)
	for page in range(titled.call(from),titled.call(until)+1):
		var heavy: Array = manual[page].slots.filter(func(sid):return not game.model.slot_definition(BASE,sid).get("source_supports",[]).is_empty())
		expect(not heavy.is_empty() and heavy.size() < manual[page].slots.size(),manual[page].title+": %d come by machine, %d by hand"%[heavy.size(),manual[page].slots.size()-heavy.size()])
		Staging.fill(game,BASE,heavy);await frames(6)
		expect(heavy.all(func(sid):return filled(BASE,sid)) and not filled(BASE,manual[page].slots.back()),manual[page].title+": the hands' own pieces are still to come")
		for sid in manual[page].slots:
			if not filled(BASE,sid):await put(BASE,sid)
			if not filled(BASE,sid):finish(named());return
		expect(page_done(BASE,page),manual[page].title+" is done")
	if until == "Second rear fork":await saves("the ribs up to their forks")
	finish(named())

func named() -> String:return "CHEST_RIBS_HAND_INPUT"
