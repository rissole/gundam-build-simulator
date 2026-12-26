extends "res://tests/leg_armour_input_test.gd"
## The engine's own three children stay with it from pickup to the turned leg.
## Flight follows the shared desktop driver. Only the player positions for
## checking screws, the stocks in the pockets and the preceding build are staged.
func run() -> void:
	if await begin("left_calf"):
		bind()
		await exercise()
	finish_as("CALF_ENGINE_RIDE")

func exercise() -> void:
	for key in ["upper_engine","lower_engine"]:
		var uid: String = crane.tasks[key].load_uid
		var source: Transform3D = crane.layout.crane_contract(key).source_pose
		var seat: Transform3D = game.runtime.mount_pose(LEG,key,uid)
		var expected: Transform3D = crane.layout.crane_contract(key).receiver_pose
		expect(game.bodies[uid].global_transform.is_equal_approx(source),key+" waits at the magnetic pickup")
		expect(seat.origin.distance_to(expected.origin)<.0001 and seat.basis.is_equal_approx(expected.basis),key+" ends on the bore axis")
		ends_clear([key],"left_calf")
		ways_clear([key],"left_calf")
		expect(crane._ready_error(key).is_empty(),key+" available: "+crane._ready_error(key))
		if not await ride_route(key):return
		expect(crane._installed() and not crane.secured() and game.runtime.descendants(uid).size()==4,key+" releases with its three children")
		expect(game.bodies[uid].global_position.distance_to(seat.origin)<.0001,key+" seated exactly")
		expect(not rail.kit_error("roll",-1).is_empty() and not rail.kit_error("lift",-1).is_empty(),key+" holds the leg until secured")
		expect(rail.kit_error("walkway_r",-1).is_empty(),key+" still lets the player move the walkway")
		for gallery in ["gallery_r","gallery_l"]:
			var error: String = stages.gallery_to(rail,gallery,2)
			expect(error.is_empty(),gallery+" rises beside the unbolted engine: "+error)
		for hole in range(1,7):
			for piece in ["washer","bolt"]:
				var sid: String="%s/%s_%d"%[key,piece,hole]
				var kind: String=game.model.slot_definition(LEG,sid).accepts
				game.model.stock_pocket(kind)
				driver.select_kind(kind);await frames(2)
				if not await fit(sid,3):return
		expect(crane.secured() and game.model.integrity_errors().is_empty(),key+" secured by six washers and six bolts")
	for sid in ["hanger_rail_1","hanger_rail_2"]:
		game.components.collect("lg-444");await frames(4)
		if not await fit(sid,30):return
	for sid in ["hanger_rail_1","hanger_rail_2"]:
		for n in [1,2]:
			for piece in ["washer","bolt"]:
				var hole: String = "%s/%s_%d"%[sid,piece,n]
				var kind: String = game.model.slot_definition(LEG,hole).accepts
				game.model.stock_pocket(kind)
				driver.select_kind(kind);await frames(2)
				if not await fit(hole,3):return
	expect(game.model.integrity_errors().is_empty(),"both hanger rails bolted to the cradle")
