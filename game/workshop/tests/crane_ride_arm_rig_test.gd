extends "res://tests/kit/crane_ride_check.gd"
## The arm rig's trip to the Limb Bay, in its own stage: its route has four
## points, so the ghost, the lamps, the green and held C sat over the pickup and
## a load flown to the bay by hand landed nowhere, then sank through the floor
## (2026-12-26).

## Held C away from its receiver, the arm rig stops on the floor and is told so
## all the while: in the open hall and beside its receiver. The rider's platform hangs four metres west of the arm rig:
## north of the first place it would come down on the finished chambers on the low bed, which are in the
## engines by the time the arms are built.
func stops_at_floor() -> void:
	for at in [Vector3(6,0,0),Vector3(10,0,10)]: # south of the first the intakes' stand waits
		ride.load_frame.origin=at+Vector3.UP*.6;ride.velocity=Vector3.ZERO;crane._refresh();await board()
		var told:=0
		game.scripted_controls[KEY_C]=true
		for i in 150:
			await frames(1)
			if ride.blocked_reason=="Raise the crane":told+=1
			elif told>0:told=-1000
		game.scripted_controls[KEY_C]=false;await frames(2)
		var low:=INF
		for entry in crane.load_geometry().shapes:low=minf(low,(ride.load_frame*entry.transform*(MotionSweep.local_bounds(entry.shape) as AABB)).position.y)
		expect(ride.phase=="fly" and low>=0.0 and low<.02 and ride._deck_world().y>0.0 and told>40,"held C at "+str(at)+" stops the arm rig on the floor and says so: its feet at %.3f, "%low+ride.phase+", told "+str(told)+" ticks "+ride.blocked_reason)
		if at.x==6:
			game.player.rotation.y=0
			await steady_on_floor(KEY_W,"booster bell","Raise the crane","the arm rig: ")
		ride.load_frame.origin.y=.3;crane._refresh();await board()
		await hold_key(KEY_SPACE,func():return ride.load_frame.origin.y>.5,90)
		expect(ride.load_frame.origin.y>.5 and ride.blocked_reason.is_empty(),"held Space lifts it off again: "+ride.blocked_reason)

## Held C over its own pickup sets it back down there, its magnets still on, and
## held Space lifts it off again.
func goes_back(from: Transform3D) -> void:
	ride.load_frame.origin=Vector3(from.origin.x,.6,from.origin.z);ride.velocity=Vector3.ZERO;crane._refresh();await board()
	await hold_key(KEY_C,func():return not crane.raised and crane.motion.is_empty(),900)
	expect(not crane.raised and crane.load_pose().origin.distance_to(crane.source_pose.origin)<.001 and crane.attached_count()>0,"held C over the pickup sets the arm rig back down: "+str(crane.load_pose().origin)+" "+ride.blocked_reason)
	await hold_key(KEY_SPACE,func():return ride.phase=="fly",1500)
	expect(ride.phase=="fly","held Space lifts it off its pickup again: "+ride.blocked_reason)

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
		await stops_at_floor()
		await goes_back(lifted)
		ride.load_frame=lifted;ride.velocity=Vector3.ZERO;crane._refresh();await board()
		await lands_at_ghost("the arm rig: ")
	finish_as("CRANE_RIDE_ARM_RIG")
