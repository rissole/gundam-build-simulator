extends "res://tests/chest_covers_trolley_input_test.gd"

func run() -> void:
	started=Time.get_ticks_msec()
	struck=true;tried_up=true;waited=true
	adopt(await boot_workshop("chest_dock_cage"))
	trolley=game.equipment.get_equipment("parts_trolley")
	chest_lift=game.equipment.get_equipment("chest_lift")
	var stages:=preload("res://scripts/build_stages.gd").new(game)
	expect(stages.supply_cage(2).is_empty(),"both cradles pinned")
	await frames(5)
	for sid in ["CH-153__001","CH-153__002"]:
		if not await load_up([sid],1):break
		at_lift=clear_of(game.components.slot_point(BASE,sid)*Vector3(1,0,1),Vector3.FORWARD if sid.ends_with("001") else Vector3.BACK)
		await put_in([sid])
		if not filled(BASE,sid):break
	finish("CHEST_CAGE_TROLLEY_INPUT")
