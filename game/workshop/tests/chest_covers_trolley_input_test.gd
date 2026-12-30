extends "res://tests/chest_ribs_trolley_input_test.gd"
## What the parts trolley brings to close the chest, by real input: a cover over each backpack rail, from behind. The rest is
## supplied.

func run() -> void:
	# Somebody in a part's way: chest_ribs_trolley_input_test.
	started = Time.get_ticks_msec();struck = true;tried_up = true;waited = true
	adopt(await boot_workshop("chest_covers"))
	trolley = game.equipment.get_equipment("parts_trolley");chest_lift = game.equipment.get_equipment("chest_lift")
	var chapter := trolley_chapter("chest_covers")
	var delivered := 0
	for step in chapter.steps:
		var slots: Array = step.definition.slots
		var heavy: Array = slots.filter(func(sid):return game.components.mover(BASE,sid) == trolley)
		if not heavy.is_empty() and not await load_up(heavy,heavy.size()):finish("CHEST_COVERS_TROLLEY_INPUT");return
		for sid in heavy:
			delivered += 1
			at_lift = places(sid)
			await put_in([sid])
			if not filled(BASE,sid):finish("CHEST_COVERS_TROLLEY_INPUT");return
		Staging.fill(game,BASE,slots.filter(func(sid):return not filled(BASE,sid)));await frames(6)
		for sid in slots:game.equipment.get_equipment("thread_wind").supplied(BASE,sid)
		expect(page_done(BASE,step.page),step.title+" is done")
	expect(delivered == 2,"both rail covers arrived by trolley")
	check_parked(chapter)
	finish("CHEST_COVERS_TROLLEY_INPUT")

## Behind the rails, where it has the room.
func places(sid: String) -> Vector3:return clear_of(game.components.slot_point(BASE,sid)*Vector3(1,0,1),Vector3.BACK)

func clear_of(at: Vector3, side: Vector3) -> Vector3:
	var free: Array = [1.0,1.05,.95,1.1,1.2].filter(func(out):return trolley._depth(Transform3D(Basis.IDENTITY,at+side*out),others()) <= .005)
	return at+side*(1.0 if free.is_empty() else free[0])

## Round the place itself, on the hall's floor behind the chest.
func floors(point: Vector3) -> Array:
	var found: Array = []
	for out in [1.2,1.5,1.8]:
		for turn in range(0,360,20):
			var at := point*Vector3(1,0,1)+Vector3(out,0,0).rotated(Vector3.UP,deg_to_rad(turn))
			found.append(at+Vector3.UP*.05)
	return found

## Later chapters reuse the same assembly manual.
func trolley_chapter(id: String) -> Dictionary:
	return game.manual_progress.chapters().filter(func(row):return row.id == id).front()

func check_parked(chapter: Dictionary) -> void:
	var count: Vector2i = game.manual_progress.chapter_progress(chapter)
	expect(count.x == chapter.steps.size() and count.x == count.y and count.x > 0,
		"%s stays complete with the trolley parked (%s)"%[chapter.title,count])
