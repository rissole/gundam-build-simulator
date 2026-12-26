extends "res://tests/service_block_input_test.gd"
## The hip hydraulic manifold from its shelf into the keel by real input, the keel slide pulled
## out: its seat is 200 mm down inside the housing and every place to stand said "Step to one
## side: the manifold housing is in the way." (2026-12-25), so nobody got past HF-21.
func run() -> void:
	await dropped_in()
	finish_as("KEEL_MANIFOLD_INPUT")

func dropped_in() -> void:
	if not await start("hip_frame"):return
	driver=PlayerDriver.new(game)
	var error: String=stages.command(game.equipment.get_equipment("hip_rig"),"slide:out")
	game.manual_progress.pin("keel",0);await frames(4)
	expect(error.is_empty() and lit().any(func(goal):return goal.get("bin","")=="pv-400"),"the slide out, the manifold's shelf is lit: %s %s"%[error,lit()])
	if not await take_from_bin("pv-400"):return
	expect(lit().any(func(goal):return goal.get("sid","")=="manifold"),"in hand, its place in the keel is lit: %s"%[lit()])
	var seat: Vector3=game.components.slot_point("keel","manifold")
	var stood:=0
	for side in [Vector3(-1.3,0,0),Vector3(1.3,0,0),Vector3(0,0,-1.3)]:
		driver.stage_pose("beside the keel",Vector3(seat.x,.02,seat.z)+side);await frames(4);driver.look(seat);await frames(6)
		if game.target.get("sid","")=="manifold" and game.targeting.access().is_empty():stood+=1
		else:print("SAID ",side," ",game.hud.target_label.text)
	expect(stood==3,"it goes in from both sides of the slide and from its end: %d of 3"%stood)
	driver.click();await frames(6)
	expect(not str(game.model.assemblies.keel.slots.manifold).is_empty(),"a click drops it in: "+game.hud.toast_label.text)

func lit() -> Array:return game.manual_placement_guidance.pickup_sources() if game.model.held_item().is_empty() else game.manual_placement_guidance.placements()
