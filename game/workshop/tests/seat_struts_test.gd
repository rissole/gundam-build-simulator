extends "res://tests/kit/seat_bench.gd"

func run() -> void:await exercise(12,13)

func gesture(command: String) -> bool:
	if command in ["rod_0","rings_0"]:
		var hand: Node = game.equipment.get_equipment("seat_work")
		await frames(3)
		var entry: Dictionary = hand.controls()[0]
		await aim(command,entry.point,Vector3(entry.point.x,.025,2.85))
		await frames(3)
		var cue = game.manual_control_guidance
		var marker = game.manual_cue_marker
		expect(not cue.visible_controls.has(entry.node) and not hand.ghost.visible and not hand.hand_arrows.visible,"no stroke through the work "+command)
		var spot: Variant = marker.pointed
		expect(spot is Vector3 and spot.y<.1,"step shown for "+command+" "+str(spot))
		if spot is Vector3 and spot.y<.1:
			await aim(command,entry.point,spot)
			await frames(3)
			expect(aimed("equipment","action",command) and hand.ghost.visible and hand.hand_arrows.visible,"stroke works from the indicated spot "+command)
	return await super(command)
