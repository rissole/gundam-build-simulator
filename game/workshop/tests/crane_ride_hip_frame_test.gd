extends "res://tests/kit/crane_ride_check.gd"
## The hip sockets' trips, judged and ridden in their own stage (crane ride
## clearance, 2026-12-22: behind the load their platforms hung over the stored
## head parts). Both sockets' ends are checked with the sockets prepared on
## their turned stands, then each is ridden end to end from its stand to the
## crossbeam and retained. The bearing, yoke and cradle are
## crane_ride_hip_waist_test's.

func run() -> void:
	if not await start("hip_frame"):finish_as("CRANE_RIDE_HIP_FRAME");return
	bind()
	# As the hip frame stage runs before its socket trips: the sockets prepared
	# and turned upright on their stands, the pedestal and braces in.
	var error: String=""
	for side in ["l","r"]:
		stages._fill("socket_"+side)
		if error.is_empty():error=stages._rig_once("turn:socket_stand_"+side)
	expect(error.is_empty(),"both socket stands turn upright: "+error)
	stages._fill("pelvis",stages._slots("pelvis",["pedestal","brace_l","brace_r"]))
	ends_clear(["socket_l","socket_r"],"hip_frame")
	for side in ["l","r"]:
		if not error.is_empty() or not await ride_route("socket_"+side):break
		stages._fill("pelvis",stages._slots("pelvis",["housing_"+side]))
	finish_as("CRANE_RIDE_HIP_FRAME")
