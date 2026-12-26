extends "res://tests/leg_armour_input_test.gd"
## The engine's own three children stay with it from pickup to the turned leg.
## Flight follows the shared desktop driver. Only the player positions for
## checking screws, the stocks in the pockets and the preceding build are staged.
func run() -> void:
	if await begin("left_calf"):
		bind()
		await exercise()
	finish_as("CALF_ENGINE_RIDE")

func engage(label: String) -> bool:
	if not await super(label):return false
	var into: Transform3D = game.bodies[crane.uid].global_transform.affine_inverse()
	for id in crane.END_IDS:
		var tongue: MeshInstance3D = crane.tongues[id]
		var underside: Vector3 = into*(tongue.global_transform*(Vector3.DOWN*crane.FLANGE_TOE.y/2))
		# The chamber datum is 107.5 mm above the bulkhead origin.
		expect(tongue.is_visible_in_tree() and absf(absf(underside.x)-.37925)<.0001 and absf(underside.y-.268)<.0001 and absf(underside.z)<.0001,
			label+id+" lands on both LG-453 ears: "+str(underside))
	if crane.task=="upper_engine":
		await guard_pickup()
	return true

func guard_pickup() -> void:
	var engine: Dictionary = game.model.assemblies[crane.uid]
	var last: Dictionary = engine.history.back()
	ride.controls_ui.shut()
	var dial: Node3D = game.equipment.get_equipment("work_stands").turn_control(crane.source_support).node
	var bench: Dictionary = preload("res://scripts/workshop_world.gd").benches().filter(func(b):return b.get("span",{}).get("id","")==crane.source_support)[0]
	await driver.stage_aim("beside the engine",dial.global_position,Vector3(dial.global_position.x,.025,float(bench.z1)+.45))
	expect(game.target.get("undoes")==crane.uid,"the workbench dial targets the engine")
	driver.tap(KEY_Z);await frames(2)
	expect(game.hud.toast_label.text==AssemblyModel.LAND_ENGINE and engine.slots[last.slot]==last.uid,"Z at the dial leaves the clamped engine whole: "+game.hud.toast_label.text)
	await board()
	# Simulate a missing part without emitting a change or modifying history.
	engine.slots[last.slot]=""
	expect(not crane._waiting(crane.task) and crane.action_error("up")==AssemblyModel.FINISH_ENGINE,"a stale pickup cannot lift an incomplete engine")
	engine.slots[last.slot]=last.uid

func guard_flight() -> bool:
	if crane.task=="upper_engine":
		var undo: Dictionary = game.equipment.undo(crane.uid)
		expect(undo.handled and undo.error==AssemblyModel.LAND_ENGINE,"the crane protects the engine during flight")
		expect(game.model.undo(crane.uid).get("error")==AssemblyModel.LAND_ENGINE and game.model.milestone(crane.uid,"ready"),"the rigged engine keeps every part")
	return true

func guard_landing(sid: String) -> void:
	var undo: Dictionary = game.equipment.undo(LEG)
	expect(undo.handled and undo.error==crane._landed_undo_error(crane.task),sid+" tells the player to leave the engine in place: "+undo.error)
	game.hud.manual_id=LEG
	driver.tap(KEY_Z);await frames(2)
	expect(filled(sid) and crane._installed(),sid+" stays seated on Z")

func exercise() -> void:
	for sid in ["outer_front_stay","inner_front_stay","outer_cover","inner_cover"]:
		expect(not filled(sid),"Left calf starts before "+sid)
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
		if not await ride_route(key,NAN,Vector3.ZERO,0.0,[],[],guard_flight):return
		await guard_landing(key)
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
				if hole==1:await guard_landing(sid)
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
