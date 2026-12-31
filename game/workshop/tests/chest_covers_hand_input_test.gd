extends "res://tests/chest_ribs_hand_input_test.gd"
## Rib covers, rail blocks, rail covers and lower pads, by hand and real input. What the crane, the hoist and the trolley
## bring is supplied, the posts wound down; their own tests bring it. The pages after them: chest_lids_hand_input_test.

func named() -> String:return "CHEST_COVERS_HAND_INPUT"
## The pages this case builds.
func mine() -> Array:return ["Rib covers","Rail blocks"]

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("chest_covers"))
	trolley = game.equipment.get_equipment("parts_trolley");chest_lift = game.equipment.get_equipment("chest_lift")
	var manual: Array = game.runtime.definition(BASE).manual
	var first: int = manual.find_custom(func(row):return row.title == "Rib covers")
	var last: int = manual.find_custom(func(row):return row.title == "Header lids")
	for page in range(first,last+1):
		if manual[page].title not in mine():
			for sid in manual[page].slots:
				Staging.fill(game,BASE,[sid]);game.equipment.get_equipment("thread_wind").supplied(BASE,sid)
			await frames(6);continue
		for sid in manual[page].slots:
			if filled(BASE,sid):continue
			# A machine's piece in its turn.
			if game.model.slot_definition(BASE,sid).get("source_supports",[]).is_empty():await put(BASE,sid)
			else:
				Staging.fill(game,BASE,[sid]);game.equipment.get_equipment("thread_wind").supplied(BASE,sid);await frames(6)
			if not filled(BASE,sid):finish(named());return
		expect(page_done(BASE,page),manual[page].title+" is done")
	expect(game.model.milestone(BASE,"closed") and game.manual_progress.tracked().owner != BASE,"the skeleton is closed, and the manual goes on: %s"%game.manual_progress.tracked().owner)
	if "Header lids" in mine():await saves("the closed skeleton")
	finish(named())
