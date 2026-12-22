extends "res://tests/kit/crane_ride_check.gd"
## The hip waist's three trips from the heavy-part rack, judged and ridden in
## their own stage (crane ride clearance, 2026-12-22: the bearing's and
## cradle's platforms hung over the socket stands, and the bearing's descent
## stalled). Their ends are checked with the baseplate in, then the bearing,
## yoke and cradle are each ridden end to end, with the stage's work between
## them.

func run() -> void:
	if not await start("hip_waist"):finish_as("CRANE_RIDE_HIP_WAIST");return
	bind()
	stages._fill("pelvis",stages._slots("pelvis",["baseplate"]))
	ends_clear(["hip_bearing","hip_yaw","hip_lean"],"hip_waist")
	if await ride_route("hip_bearing"):
		stages._fill("pelvis",stages._slots("pelvis",["base_ring","pinion","yaw_stop_1","yaw_stop_2","yaw_lock","cassette"]))
		var error: String=stages._lock_once("yaw")
		if error.is_empty():error=stages._rig_once("couple:cassette_lower")
		expect(error.is_empty(),"the yaw lock and the cassette's lower coupling close before the yoke: "+error)
		if error.is_empty() and await ride_route("hip_yaw"):
			stages._fill("yaw",stages._slots("yaw",["ring","trunnion_1","trunnion_2","lean_stop_1","lean_stop_2","lean_pin"]))
			await ride_route("hip_lean")
	finish_as("CRANE_RIDE_HIP_WAIST")
