extends "res://tests/chest_ribs_trolley_input_test.gd"
## What the parts trolley brings to close the chest, by real input: a cover over each backpack rail from behind, and both
## plates of the spine's column. The rest is supplied.

func run() -> void:
	started = Time.get_ticks_msec();struck = true;tried_up = true
	adopt(await boot_workshop("chest_covers"))
	trolley = game.equipment.get_equipment("parts_trolley");chest_lift = game.equipment.get_equipment("chest_lift")
	var manual: Array = game.runtime.definition(BASE).manual
	for page in range(manual.find_custom(func(row):return row.title == "Rib covers"),manual.size()):
		var heavy: Array = manual[page].slots.filter(func(sid):return game.components.mover(BASE,sid) == trolley)
		for sid in heavy:
			at_lift = places(sid)
			await bring([sid],heavy.size()-heavy.find(sid))
			if not filled(BASE,sid):finish("CHEST_COVERS_TROLLEY_INPUT");return
		Staging.fill(game,BASE,manual[page].slots.filter(func(sid):return not filled(BASE,sid)));await frames(6)
		for sid in manual[page].slots:game.equipment.get_equipment("thread_wind").supplied(BASE,sid)
		expect(page_done(BASE,page),manual[page].title+" is done")
	finish("CHEST_COVERS_TROLLEY_INPUT")

## Behind the rails, and behind and before the column.
func places(sid: String) -> Vector3:
	var at: Vector3 = game.components.slot_point(BASE,sid)
	return Vector3(at.x,0,at.z+(1.0 if game.model.slot_definition(BASE,sid).pose_source != "CH-272__002" else -1.0))
