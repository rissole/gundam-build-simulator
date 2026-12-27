extends "res://tests/rear_up_ride_test.gd"
## The shroud stop puts the deck lever out of reach from the stair. Walk up,
## ride by the top handle, then leave the deck HIGH and bring it down from
## the same stair by its linked handle. Test both sides of the built leg.

func run() -> void:
	if await start("left_leg_dock"):
		bind();driver=PlayerDriver.new(game);pace=4
		var error: String=stages.turn_rear_up(rail)
		expect(error.is_empty() and is_equal_approx(rail.gallery_high(),4.35),"the shelled leg turns rear up for the shroud stop: "+error)
		if error.is_empty():
			await clearance()
			for side in ["l","r"]:await recover(side)
	finish_as("WALKWAY_RECOVERY_INPUT")

## Could the platform land past the davits if both walkways were already up?
func clearance() -> void:
	for stop in [2,1]:
		for gallery in ["gallery_l","gallery_r"]:
			var error: String=stages.gallery_to(rail,gallery,stop)
			expect(error.is_empty(),"%s to stop %d: %s"%[gallery,stop,error])
		await frames(2)
		var ends:=route_ends("shroud")
		expect(ends.landing.is_empty() and ends.seat.is_empty(),"shroud platform clears both walkways at stop %d: %s"%[stop,ends])

func recover(side: String) -> void:
	var id: String="walkway_"+side
	var handle: Dictionary=rail.kit.parts[id]
	var stand: Vector3=rail.kit.stand(id)
	if not await up_stair(side,Vector3(stand.x,0,stand.z)):return
	if not await throw_walkway(side,2,side+" up to the shroud"):return
	expect(on_deck(side,4.35) and control(rail,"kit:"+id).node==handle.grip,side+" rides to the upper grip")
	var walkway: Dictionary=rail.layout.cradle.station.walkways[-1 if side=="l" else 1]
	var top:=1.045
	for ram in walkway.stages:
		expect(ram.position.y-top<.74 and ram.position.y>top,side+" ram tubes overlap by at least 260 mm")
		top=ram.position.y
	expect(absf(top+.37-4.35)<.001,side+" ram head supports the deck")
	# Back at the foot, leaving the walkway HIGH as after a fall.
	if not await up_stair(side,stair(side,true),false):return
	var entries: Array=rail.controls().filter(func(entry):return entry.action=="kit:"+id)
	expect(entries.size()==1 and entries[0].node==handle.lower.grip and entries[0].point.distance_to(handle.lower.hand.global_position)<.005,side+" stair targets only the lower grip")
	var cue: Array=rail.manual_control_entries({"command":"gallery_"+side+":low"})
	expect(cue.size()==1 and cue[0].node==handle.lower.grip,side+" the descent cue lights only that same grip")
	expect(game.camera.global_position.distance_to(handle.grip.global_position)>game.REACH,side+" top grip is out of reach")
	if not await throw_walkway(side,1,side+" down from the shroud",true):return
	expect(control(rail,"kit:"+id).node==handle.grip,side+" the top grip comes back into reach")
	expect(await walked(Vector3(stand.x,0,stand.z),300) and on_deck(side,1.5),side+" the deck can be boarded again")
