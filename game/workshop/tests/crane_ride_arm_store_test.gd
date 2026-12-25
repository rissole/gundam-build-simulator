extends "res://tests/kit/crane_ride_check.gd"
## Fetching the right arm from its store (chest page "Bring the right arm onto
## the arm rig"), ridden end to end in its own stage: the crane console is the
## only way to it. The deck hung outside the east wall there, so the ride was
## always refused at the wall (2026-12-26).

## Along the hall beside the gantry and across behind the Foot cradle, at the
## height held C then carries the arm down the bay.
const LANE_Z := -5.5
const CARRY_Y := 7.4

## Held `way`, the crane meets `obstacle` and is told to rise over it, or only
## to turn back when no height clears it (`over` false). The way over is looked
## up one short sweep a tick: with the arm on, the whole rise in one held a
## frame up to 137 ms (2026-12-26).
func told_over(way: Vector3, obstacle: String, over: bool, label: String) -> void:
	var plain: String="The crane hits the %s. Send it back."%obstacle
	var known: String="Raise the crane over the %s."%obstacle if over else plain
	ride.velocity=Vector3.ZERO;ride._over_judged={}
	var said:={};var planned:=0;var left:=0;var most:=0;var longest:=0.0
	for i in 400:
		ride.drive(way,1.0/60)
		if not ride.blocked_reason.is_empty():said[ride.blocked_reason]=true
		var now:=0
		for sweeps in ride._over_judged.values().filter(func(entry):return entry is Array and entry.all(func(part):return part is Array)):
			now+=sweeps.size()
			for sweep in sweeps:longest=maxf(longest,sweep[1].length())
		if now>left:planned+=now+1
		else:most=maxi(most,left-now)
		left=now
	expect(ride.blocked_reason==known and said.keys().all(func(text):return text in [plain,known]),label+" meets the "+obstacle+": "+known+" (got "+str(said.keys())+", last "+ride.blocked_reason+" at "+str(crane._beam_pose().origin)+")")
	if over:expect(planned>4 and most==1 and longest<=ride.OVER_SLICE+.001,label+": the way over the "+obstacle+" is looked up one sweep of 0.25 m a tick: "+str([planned,most,longest]))
	else:expect(planned==0,label+": no way over the "+obstacle+" is looked up: "+str(planned))

func straight_flight() -> void:
	ride._bring("right_arm_store")
	for flight in [[Vector3(14.1,6.15,12.5),Vector3.FORWARD,"foot clamp",true],[Vector3(-7.8,1.9,20),Vector3.LEFT,"crane column",false]]:
		ride.hook=flight[0];crane._refresh()
		told_over(flight[1],flight[2],flight[3],"the empty hook")
	ride.end_flight();crane._refresh()

## The arm, on its way across, is flown at the leg rig's foot clamp first.
func fly_to(goal: Vector3, leg: String) -> bool:
	if leg.ends_with("the loaded crossing"):
		var kept: Transform3D=ride.load_frame
		ride.load_frame.origin=Vector3(16,4.35,1.3);crane._refresh()
		told_over(Vector3.BACK,"foot clamp",true,"the arm")
		ride.load_frame=kept;ride.velocity=Vector3.ZERO;crane._refresh()
	return await super(goal,leg)

func run() -> void:
	if not await start("right_arm"):finish_as("CRANE_RIDE_ARM_STORE");return
	bind()
	ends_clear(["right_arm_store","right_arm"],"right_arm")
	# The arm rig's own trip, earlier, passes the same parked walkway.
	ends_clear(["cassette"],"right_arm")
	ways_clear(["right_arm_store","cassette"],"right_arm")
	straight_flight()
	await ride_route("right_arm_store",LANE_Z,Vector3.ZERO,CARRY_Y)
	finish_as("CRANE_RIDE_ARM_STORE")
