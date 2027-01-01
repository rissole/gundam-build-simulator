extends "res://tests/kit/head_hands.gd"
## The two eyes look alike on their deck: the second carried over first is no mistake.

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_fixture("head_bridge_p8"))
	build = "head_frame"
	machine = game.equipment.get_equipment("head_hoist")
	survey = Cue.new(game)
	await frames(6)
	var page: Dictionary = game.runtime.definition(build).manual[59]
	var seats: Array = page.objectives.filter(func(row):return row.op == "fit").map(func(row):return row.slots[0])
	if await carry_instrument("head_second",seats[1]):
		await frames(4)
		expect(toast().is_empty(),"and nothing is refused: "+toast())
		expect(game.manual_progress.evaluation(build,59).current == 0,"the other eye is the next thing to fetch")
		var finder: String = game.runtime.definition(build).manual[60].objectives[0].slots[0]
		expect(not game.model.placement_error(build,finder,"head_range").is_empty(),"the range finder waits for both")
		if await carry_instrument("head_eye",seats[0]):
			for row in page.objectives:
				if row.op == "operate" and not await stroke(row.command):break
	await frames(2)
	expect(page_done(build,59),"both eyes are locked")
	expect(game.model.integrity_errors().is_empty(),"Every piece accounted for")
	finish("HEAD_BRIDGE_93_EITHER")
