extends "res://tests/kit/knee_ram_section.gd"
## The right knee axle in the hands: picked up anywhere it is held the other way
## round from the left's, turned for the right leg, and goes in from every spot
## on the walkway that reaches the bore. Once the left one is wanted again, it is
## held the left's way. Then a real save and load on the right leg.

func side() -> String:return "right"

func run() -> void:
	if not await begin_ram():quit(1);return
	var kind: String = game.model.slot_definition(leg,"axle").accepts
	driver.stage_pose("away from the leg",Vector3(20,.05,4));driver.look_angles(0,0);await frames(2)
	game.components.collect(kind);await frames(30)
	var body: WorkshopPart = game.components.held_body
	expect(game.model.held_item().begins_with("R-"),"the right leg's own axle is in hand")
	expect(turned(body),"picked up away from the leg, it is held turned for the right leg")
	var slots: Dictionary = game.model.assemblies.left_leg.slots;var was: String = slots.axle
	slots.axle = "";await frames(30)
	expect(not turned(body),"wanted on the left leg, it is held the left's way")
	slots.axle = was;await frames(30)
	expect(turned(body),"and turned again for the right")
	var refused: Array = [];var reached := 0
	for out in [2.2,2.5,2.74]:
		for k in 8:
			driver.stage_pose("walkway",Vector3(rail.index_x+rec.side*out,1.55,13.3+k*.3));await frames(2)
			driver.look(game.components.slot_point(leg,"axle"));await frames(16)
			if game.camera.global_position.distance_to(game.components.slot_point(leg,"axle")) > game.REACH:continue
			reached += 1
			if not game.ghost.visible:refused.append("%.2f/%.2f"%[out,13.3+k*.3])
	expect(reached >= 15 and refused.is_empty(),"it goes in from all %d spots in reach, refused at %s"%[reached,refused])
	if await axle_in("the axle by hand"):
		# Another part held where the ram comes down holds it, and is named.
		game.components.collect(game.model.slot_definition(leg,"cap").accepts)
		for tick in 150:
			driver.look(own.grip_point());await frames(1)
			if not ram.blocked_reason.is_empty():break
		print("HELD ",ram.blocked_reason," | ",game.hud.toast_label.text)
		expect(ram.blocked_reason.begins_with("Move the ") and ram.blocked_reason.ends_with(" away from the knee ram.") and not ram.blocked_reason.contains("component"),"the ram waits for the cap in hand and names it, got "+ram.blocked_reason)
		game.components.drop(true);await frames(2)
		await wait_ram(true)
		rec.driven = Ram.BLOW;ram._pose_axle(leg,true);await wait_ram(true);await frames(40)
		await reload()
	finish_ram("KNEE_RAM_CARRY")

## Whether the held part's own X points back toward the player.
func turned(body: WorkshopPart) -> bool:return body.global_basis.x.dot(-game.camera.global_basis.z) < 0 != (_left_way() < 0)
## The way the authored grip points it, before any turn.
func _left_way() -> float:
	var grip := Basis.from_euler(AssemblyRuntime.vec(game.model.definitions.parts[game.components.held_body.kind].get("handling",{}).get("rotation_degrees",[0,0,0]))*PI/180.0)
	return (game.camera.global_basis*grip).x.dot(-game.camera.global_basis.z)
