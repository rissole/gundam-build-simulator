extends "res://tests/kit/crane_ride_check.gd"
## The arm rig's trip to the Limb Bay, in its own stage: its route has four
## points, so the ghost, the lamps, the green and held C sat over the pickup and
## a load flown to the bay by hand landed nowhere, then sank through the floor
## (2026-12-26).

func lift_off(label: String) -> bool:
	gantry_front("upper",true)
	var error: String=await teleport_to_crane()
	expect(error.is_empty() and crane.task=="cassette",label+"the console brings the crane: "+error+" "+crane.task)
	await board();ride.request("operate")
	ride.hook=ride._pickup_beam().origin+Vector3.UP*.5;crane._refresh();await board()
	await hold_key(KEY_C,func():return ride.docked())
	if not ride.docked() or not await engage(label):return false
	return await hold_key(KEY_SPACE,func():return ride.phase=="fly",1500)

func run() -> void:
	if not await start("left_arm"):finish_as("CRANE_RIDE_ARM_RIG");return
	bind()
	ghosts_over_receivers()
	index_to(rail.spec.lanes.parking)
	if await lift_off("the arm rig: "):
		var lifted: Transform3D=ride.load_frame
		# Held C from the lift still flies it over by itself.
		ride.load_frame.origin.y=7.0;crane._refresh();await board()
		game.scripted_controls[KEY_C]=true
		await travel(600,func():return ride.held_motion=="down" and crane.load_pose().origin.z>-2.0)
		game.scripted_controls[KEY_C]=false
		expect(crane.load_pose().origin.z>-2.0,"held C over the pickup flies the arm rig to the bay by itself: "+str(crane.load_pose().origin))
		crane.station="source";crane.motion="";crane.progress=0;crane.moving=false;ride.held_motion="";ride.phase="fly";ride.load_frame=lifted;crane._refresh();await board()
		await lands_at_ghost("the arm rig: ")
	finish_as("CRANE_RIDE_ARM_RIG")
