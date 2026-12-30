extends "res://tests/chest_neck_trolley_input_test.gd"
## The neck's foot by real input: slid from its shelf onto the parts trolley and off it onto the empty trestles, upside
## down; key and screws; then, once both flights are over (their own cases), the pins' screws and the earth strap from the
## floor beside the lowered chest; saved. The build before it is supplied.

func run() -> void:
	started = Time.get_ticks_msec();struck = true;tried_up = true;waited = true;BASE = "chest_foot"
	adopt(await boot_workshop("chest_neck_on"))
	trolley = game.equipment.get_equipment("parts_trolley");chest_lift = game.equipment.get_equipment("chest_lift")
	var foot := "CH-361__001";var page: Dictionary = game.runtime.definition(BASE).manual[0]
	expect(game.manual_progress.tracked().owner == BASE,"the manual opens at the foot: "+str(game.manual_progress.tracked().owner))
	if test_part("key"):
		if not await load_up([foot],1):finish("CHEST_FOOT_HAND_INPUT");return
		at_lift = places(foot);await put_in([foot])
		if not filled(BASE,foot):finish("CHEST_FOOT_HAND_INPUT");return
		expect(game.assembly_node(BASE).global_transform.basis.y.dot(Vector3.DOWN) > .999,"it lies upside down on the trestles")
		for sid in page.slots.slice(1):await put(BASE,sid)
	else:
		Staging.fill(game,BASE)
		await frames(6)
	expect(page_done(BASE,0) and game.model.milestone(BASE,"ready"),"Foot and key is done")
	if not test_part("strap") and not test_part("pins"):finish("CHEST_FOOT_HAND_INPUT");return
	BASE = "chest_base"
	for sid in game.runtime.definition(BASE).manual.filter(func(row):return row.title in ["Foot on","Neck on","Earth strap"]).reduce(func(all,row):return all+row.slots,[]):
		if sid in ["chest_foot","chest_neck"]:
			expect(Stages.new(game)._seated(sid).is_empty(),sid+" is on the chest");await frames(6)
		elif test_part("pins") and sid.begins_with("H-08060"):await put(BASE,sid)
		elif test_part("strap") and sid in ["CH-374__001","H-10020__CH001","H-10020__CH002"]:await put(BASE,sid)
		else:Staging.fill(game,BASE,[sid]);await frames(4)
		if not filled(BASE,sid):finish("CHEST_FOOT_HAND_INPUT");return
	expect(game.model.milestone(BASE,"necked") and game.manual_progress.tracked().owner == BASE and game.manual_placement_guidance.current_objective(game.manual_progress.tracked()).get("slots",[]) == ["CH-194__001"],"the neck is on, and the manual goes on: "+str(game.manual_progress.tracked().owner))
	await saves("the neck on the chest")
	finish("CHEST_FOOT_HAND_INPUT")

## South of the west pair, where the trolley has the room.
func places(sid: String) -> Vector3:return clear_of(game.components.slot_point("chest_foot",sid)*Vector3(1,0,1),Vector3.BACK)

## Round the lowered chest, near and far, on whatever carries a player there.
func floors(point: Vector3) -> Array:
	var found: Array = []
	for out in [.7,.85,1.0,1.2,1.45,1.7]:
		for turn in 16:found.append(point*Vector3(1,0,1)+Vector3.LEFT.rotated(Vector3.UP,turn*TAU/16)*out+Vector3.UP*.05)
	return found
