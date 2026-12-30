extends "res://tests/chest_covers_trolley_input_test.gd"
## The neck's end plates by real input: both slid from their shelves onto the parts trolley and against the webs from
## there, the front one first. The rest is supplied.
const Stages = preload("res://scripts/build_stages.gd")

func run() -> void:
	# Somebody in a part's way: chest_ribs_trolley_input_test.
	started = Time.get_ticks_msec();struck = true;tried_up = true;waited = true;BASE = "chest_neck"
	adopt(await boot_workshop("chest_neck"))
	trolley = game.equipment.get_equipment("parts_trolley");chest_lift = game.equipment.get_equipment("chest_lift")
	for id in ["chest_gear","chest_nest"]:
		for page in game.runtime.definition(id).manual:
			Staging.fill(game,id,page.slots)
			for sid in page.slots:game.equipment.get_equipment("thread_wind").supplied(id,sid)
	Staging.fill(game,BASE,["CH-363__001"])
	expect(Stages.new(game).nest_over().is_empty(),"the nest lies on the bottom plate");await frames(6)
	var page: int = game.runtime.definition(BASE).manual.size()-1;var slots: Array = game.runtime.definition(BASE).manual[page].slots
	for sid in slots.filter(func(sid):return game.components.mover(BASE,sid) == trolley):
		if not await load_up([sid],1):finish("CHEST_NECK_TROLLEY_INPUT");return
		at_lift = places(sid);await put_in([sid])
		if not filled(BASE,sid):finish("CHEST_NECK_TROLLEY_INPUT");return
		var screws: Array = slots.slice(slots.find(sid)+1).filter(func(other):return other.begins_with("C-12050"))
		Staging.fill(game,BASE,screws.slice(0,4));await frames(6)
	expect(page_done(BASE,page),"End plates is done")
	finish("CHEST_NECK_TROLLEY_INPUT")

## Before the front plate and behind the rear one, where it has the room.
func places(sid: String) -> Vector3:
	return clear_of(game.components.slot_point(BASE,sid)*Vector3(1,0,1),Vector3.FORWARD if sid.begins_with("CH-364") else Vector3.BACK)
