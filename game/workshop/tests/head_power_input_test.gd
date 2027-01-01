extends "res://tests/kit/head_hands.gd"
## Power comes on at the bayonet stop.

const Seats = preload("res://scripts/core_parts.gd")

func run() -> void:
	await section(65,65,"head_power")
	var book: Node = game.hud.browser
	var progress = game.manual_progress
	var pickup = game.manual_placement_guidance
	var first: Array = pickup.pickup_sources().map(func(source):return source.get("bin",""))
	expect(progress.tracked().page==65 and "hd-737" in first,"Find the plug shell first")
	driver.tap(KEY_M)
	await frames(3)
	for i in 2:driver.tap(KEY_DOWN)
	await frames(2)
	expect(book.visible and book.selected_step().page==67 and progress.status(build,67)=="locked","Read Power ahead")
	expect(not book.track_button.visible,"Locked Power offers no pin")
	driver.tap(KEY_ENTER)
	driver.tap(KEY_M)
	await frames(3)
	expect(not book.visible and progress.tracked().page==65 and machine.pending().is_empty(),"Enter leaves Coupling ring active")
	expect(first==pickup.pickup_sources().map(func(source):return source.get("bin","")),"Keep the coupling ring pickup cue")
	var setup := Stages.new(game)._supply_stand(65,67)
	expect(setup.is_empty(),"Prepare the unconnected plug "+setup)
	await frames(3)
	var grip: String = machine.strokes.push_neck_plug.contact
	var ring: String = machine.strokes.couple_neck.contact
	var shell: Transform3D = machine.pose(grip)
	expect(is_equal_approx(Seats.seat(grip).origin.z-shell.origin.z,.050),"Fifty mm to the socket")
	expect(not machine.action_error("couple_neck:head_frame").is_empty(),"Cannot turn before insertion")
	if await stroke("push_neck_plug"):
		expect(machine.pose(grip).is_equal_approx(Seats.seat(grip)),"Grip home")
		expect(machine.powered.is_empty() and not page_done(build,67),"Unlatched plug stays dark")
		expect(not machine.bench.get_node("PlugRest").visible,"Cradle retracts")
		var at: Transform3D = machine.pose(ring)
		expect(is_equal_approx(at.origin.z-Seats.seat(ring).origin.z,.002),"Wave spring compressed")
		expect(is_equal_approx(at.basis.get_rotation_quaternion().get_angle(),deg_to_rad(40)),"Forty degrees to lock")
		if await stroke("couple_neck"):
			expect(page_done(build,67) and machine.pose(ring).is_equal_approx(Seats.seat(ring)),"Ring clicks back")
			await frames(30)
			for sid in machine.seats["HD-778"]:
				var lamp: StandardMaterial3D = machine._mesh(sid).material_override
				expect(lamp and lamp.emission_enabled,"Signal lamp on "+sid)
			var blade: MeshInstance3D = machine._mesh(machine.seats["HD-792"][0])
			var before := blade.transform
			await frames(5)
			expect(not blade.transform.is_equal_approx(before),"Fan running")
			for id in ["eye_drive","second_drive"]:
				var eye: Node = game.equipment.get_equipment(id)
				var body: Node3D = game.runtime.node(eye.ID)
				var target: Vector3 = body.to_local(game.camera.global_position)-eye.AXIS
				var yaw := clampf(atan2(-target.x,-target.z),-PI/6,PI/6)
				var lens: String = eye.seats["HD-631"][0]
				expect(eye.lit and eye.pitch==0 and is_equal_approx(eye.gaze,yaw),"Turn to player "+id)
				expect(eye._mesh(lens).transform.is_equal_approx(eye.pose(lens)),"Lens follows the table "+id)
	finish("HEAD_POWER_INPUT")
