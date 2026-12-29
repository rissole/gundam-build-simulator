extends "res://tests/chest_base_down_input_test.gd"
## What the parts trolley brings to the chest's skeleton, by real input from beside the pit: the four rib channels, two
## from each side, and both sides of the spine from behind, with the rungs between them by hand. The rest is supplied.
var tried_up := false

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("chest_ribs"))
	trolley = game.equipment.get_equipment("parts_trolley");chest_lift = game.equipment.get_equipment("chest_lift")
	var manual: Array = game.runtime.definition(BASE).manual
	for page in range(manual.find_custom(func(row):return row.title == "Rib feet"),manual.size()):
		var heavy: Array = manual[page].slots.filter(func(sid):return game.components.mover(BASE,sid) == trolley)
		if heavy.is_empty():Staging.fill(game,BASE,manual[page].slots);await frames(6);continue
		for side in [1.0,-1.0]:
			var here: Array = heavy.filter(func(sid):return signf(game.components.slot_point(BASE,sid).x+7.4) == side)
			if here.is_empty():continue
			at_lift = Vector3(-7.4,0,12.75) if heavy.size() == 1 else Vector3(-7.4+side*2.6,0,10.4)
			await bring(here,here.size())
			if not filled(BASE,here.back()):finish("CHEST_RIBS_TROLLEY_INPUT");return
		if manual[page].title == "First column side":
			for sid in manual[page].slots:
				if not filled(BASE,sid):stand = Vector3.ZERO;await put(BASE,sid)
		else:Staging.fill(game,BASE,manual[page].slots);await frames(6)
		expect(page_done(BASE,page),manual[page].title+" is done")
	finish("CHEST_RIBS_TROLLEY_INPUT")

## At a side of the pit its long side lies along it.
func roll_to(at: Vector3, yaw: float) -> void:await super(at,PI/2 if at == at_lift and absf(at.x+7.4) > 2.0 else yaw)

## The first one also with the chest up: the deck says to lower it.
func slide(sid: String, uid: String) -> void:
	if not tried_up:tried_up = true;await super(sid,uid)
	else:driver.tap(KEY_E);await frames(100)
