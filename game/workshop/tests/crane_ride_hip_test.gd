extends "res://tests/kit/crane_ride_check.gd"
## The frame-up hip's five rig trips, judged and ridden in their own stages
## (crane ride clearance, 2026-12-22: the bearing's and cradle's platforms hung
## over the socket stands, and the bearing's descent stalled; the sockets'
## hung over the stored head parts). In hip_frame both sockets' ends are
## checked, then each socket is ridden end to end from its turned stand to the
## crossbeam and retained; the stage's own runner finishes the frame. In
## hip_waist the bearing, yoke and cradle are checked at their ends and ridden
## from the heavy-part rack, with the stage's work between them.

func run() -> void:
	if not await start("hip_frame"):finish_as("CRANE_RIDE_HIP");return
	bind()
	if await sockets() and frame_done():await waist()
	finish_as("CRANE_RIDE_HIP")

## The sockets prepared and turned upright on their stands, the pedestal and
## braces in, as the hip frame stage runs before its socket trips.
func sockets() -> bool:
	for side in ["l","r"]:
		stages._fill("socket_"+side)
		var error: String=stages._rig_once("turn:socket_stand_"+side)
		expect(error.is_empty(),"socket stand "+side+" turns upright: "+error)
		if not error.is_empty():return false
	stages._fill("pelvis",stages._slots("pelvis",["pedestal","brace_l","brace_r"]))
	ends_clear(["socket_l","socket_r"],"hip_frame")
	for side in ["l","r"]:
		if not await ride_route("socket_"+side):return false
		stages._fill("pelvis",stages._slots("pelvis",["housing_"+side]))
	return true

## The stage's runner resumes after the ridden sockets: outriggers, keel,
## services and the crane parked.
func frame_done() -> bool:
	var error: String=stages._hip_frame()
	expect(error.is_empty(),"the hip frame stage finishes after the ridden sockets: "+error)
	var problems: Array[String]=[]
	if error.is_empty():problems=stages.stage_errors("hip_waist")
	expect(problems.is_empty(),"the workshop stands at the hip waist's boundary: "+"; ".join(problems))
	return error.is_empty() and problems.is_empty()

func waist() -> void:
	stages._fill("pelvis",stages._slots("pelvis",["baseplate"]))
	ends_clear(["hip_bearing","hip_yaw","hip_lean"],"hip_waist")
	if not await ride_route("hip_bearing"):return
	stages._fill("pelvis",stages._slots("pelvis",["base_ring","pinion","yaw_stop_1","yaw_stop_2","yaw_lock","cassette"]))
	var error: String=stages._lock_once("yaw")
	if error.is_empty():error=stages._rig_once("couple:cassette_lower")
	expect(error.is_empty(),"the yaw lock and the cassette's lower coupling close before the yoke: "+error)
	if not error.is_empty() or not await ride_route("hip_yaw"):return
	stages._fill("yaw",stages._slots("yaw",["ring","trunnion_1","trunnion_2","lean_stop_1","lean_stop_2","lean_pin"]))
	await ride_route("hip_lean")
