extends "res://tests/chest_ribs_trolley_input_test.gd"
## What the parts trolley brings to close the chest, by real input: a cover over each backpack rail from behind, and both
## plates of the spine's column. The rest is supplied.

func run() -> void:
	# Somebody in a part's way: chest_ribs_trolley_input_test.
	started = Time.get_ticks_msec();struck = true;tried_up = true;waited = true
	adopt(await boot_workshop("chest_covers"))
	trolley = game.equipment.get_equipment("parts_trolley");chest_lift = game.equipment.get_equipment("chest_lift")
	var manual: Array = game.runtime.definition(BASE).manual
	for page in range(manual.find_custom(func(row):return row.title == "Rib covers"),manual.size()):
		var heavy: Array = manual[page].slots.filter(func(sid):return game.components.mover(BASE,sid) == trolley)
		if not heavy.is_empty() and not await load_up(heavy,heavy.size()):finish("CHEST_COVERS_TROLLEY_INPUT");return
		for sid in heavy:
			at_lift = places(sid)
			await put_in([sid])
			if not filled(BASE,sid):finish("CHEST_COVERS_TROLLEY_INPUT");return
		Staging.fill(game,BASE,manual[page].slots.filter(func(sid):return not filled(BASE,sid)));await frames(6)
		for sid in manual[page].slots:game.equipment.get_equipment("thread_wind").supplied(BASE,sid)
		expect(page_done(BASE,page),manual[page].title+" is done")
	finish("CHEST_COVERS_TROLLEY_INPUT")

## Behind the rails, and behind and before the column.
func places(sid: String) -> Vector3:
	var at: Vector3 = game.components.slot_point(BASE,sid)
	return Vector3(at.x,0,at.z+(1.0 if game.model.slot_definition(BASE,sid).pose_source != "CH-272__002" else -1.0))

## Round the place itself, on the hall's floor behind the chest and on its own floor before the column.
func floors(point: Vector3) -> Array:
	var found: Array = []
	for out in [1.2,1.5,1.8]:
		for turn in range(0,360,20):
			var at := point*Vector3(1,0,1)+Vector3(out,0,0).rotated(Vector3.UP,deg_to_rad(turn))
			found.append(at+Vector3.UP*.05)
	return found
