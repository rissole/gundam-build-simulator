extends "res://tests/backpack_struts_input_test.gd"
## The backpack's hinge pins and their keepers, fitted by a player on the ropes the page
## lights (F10, 2026-12-26: each keeper's aim point was its middle, behind its own bracket
## from every floor and rope, so the page could not be finished). Clipped in, lowered, aimed
## and clicked by keys and mouse. Supplied: the crane's delivery.

func run() -> void:
	if await start("backpack"):await hinges()
	finish_as("KEEPER_ROPE_INPUT")

func hinges() -> void:
	hang()
	var error:=await landed()
	expect(error.is_empty() and pack.active,"supplied: the open backpack on the chest, nothing pinned: "+error)
	if not error.is_empty():return
	stock(["backpack/hinge_pin_1","backpack/hinge_keeper_1"])
	for n in 2:
		for part in ["pin","keeper"]:await lit(ROPES[n],"backpack/hinge_%s_%d"%[part,n+1])
		if not await clip_in(ROPES[n]):return
		for part in ["pin","keeper"]:
			if not await fit("backpack/hinge_%s_%d"%[part,n+1]):return
		if not await climb_out():return
	expect(pack._has(pack.spec.hinge_slots),"both hinges are pinned and kept")

func stock(sids: Array) -> void:
	for sid in sids:
		var kind: String=game.model.slot_definition(OWNER,sid).accepts
		if game.model.pocket_for(kind)<0:game.model.stock_pocket(kind)

## The rope that reaches `sid` is offered by the page's own cue.
func lit(id: String, sid: String) -> void:
	var clips: Array=[]
	var gate: Vector3=rope.gate_point(id)
	driver.stage_pose("on the upper walkway",Vector3(gate.x,rope.deck_height(id)+.02,gate.z)+rope.deck_direction(id)*.9);await frames(6)
	for tick in 40:
		clips.append_array(rope.access_control_entries({"op":"fit","slots":[sid]},OWNER,null).map(func(entry):return entry.action))
		if "clip:"+id in clips:break
	expect("clip:"+id in clips,"the page lights %s for %s"%[id,sid])
