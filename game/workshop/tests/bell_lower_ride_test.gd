extends "res://tests/bell_ride_test.gd"
## The lower ring returns to the same skid until the first wedge is in.
var LOWER := "BP-267__001"

func run() -> void:
	configure(test_part("second") and not test_part("first"))
	if unit==2:LOWER = "BP-267__002"
	if await begin("booster_bell_mouth_second" if unit==2 else "booster_bell_mouth"):
		bind()
		pace = 3
		var table: Node = game.equipment.get_equipment("bell_table_2" if unit==2 else "bell_table")
		expect(not crane._ready_error("bell_lower_%d"%unit).is_empty(),"The ring waits for its seal")
		stages._fill(BELL,game.runtime.definition(BELL).milestones.gasket)
		await frames(4)
		if await deliver("bell_lower_%d"%unit):
			expect(game.model.assemblies[BELL].slots[LOWER]==LOWER,"The same ring rests on the seal")
			stages._fill(BELL,["BP-268__013" if unit==2 else "BP-268__001"])
			expect(not table.reacquire_error(LOWER).is_empty(),"One wedge retains the ring")
	finish_as("BELL_LOWER_RIDE")
