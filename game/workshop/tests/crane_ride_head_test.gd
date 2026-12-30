extends "res://tests/kit/crane_ride_check.gd"
## The head's five pieces ridden from their stands behind the gantry to the
## Heavy Module Bay, round the left lift's west side, every free leg swept as
## held keys fly it. Their rides on from there are the journey diagnostic's.
const ROUND := -2.5
const HIGH := 6.0
const CAR := {"head_left":1,"head_right":2}
## What stops a piece taken low and straight. The two sides stand nested.
const LIFT := "Go around the lift"
# The crown platform meets C1 first on the deliberately low straight route.
const TOLD := {"head_left":["Go over the right wraparound side",LIFT],"head_crown":["Go over the parts shelf",LIFT]}
const BASE: Array[String]=["head_baseplate","head_left","head_right","head_top"]

func run() -> void:
	if not await start("head"):finish_as("CRANE_RIDE_HEAD");return
	bind()
	ends_clear((BASE+["head_crown"]).map(func(uid):return uid+"_to_fixture"),"head",{})
	for uid in BASE:
		if not await piece(uid):finish_as("CRANE_RIDE_HEAD");return
		stages._fill("chest",game.equipment.get_equipment(uid+"_receiver").spec.retention_slots)
		if not done(stages._park(),"the empty crane parks after "+uid):finish_as("CRANE_RIDE_HEAD");return
	for uid in ["head_sensors","head_faceplate","head_mask"]:
		var receiver=game.equipment.get_equipment(uid+"_receiver")
		done(stages._shelf_item(uid),uid+" goes on")
		for sid in receiver.spec.get("captive_slots",[]):done(receiver.request("fasten:"+sid),sid+" closes")
		stages._fill("chest",receiver.spec.retention_slots)
	await piece("head_crown")
	finish_as("CRANE_RIDE_HEAD")

## From its stand to the rig by the ride, then up to the robot by the stage driver.
func piece(uid: String) -> bool:
	if not done(stages.command(game.equipment.get_equipment("module_supports"),"template:"+uid),"the rig is set for "+uid):return false
	if not gantry_front("upper",uid!="head_crown"):return false
	var key: String=uid+"_to_fixture"
	var stand: Vector3=AssemblyRuntime.vec(crane.tasks[key].source_pose.position)
	var by: Array[Vector2]=[Vector2(ROUND,stand.z),Vector2(ROUND,AssemblyRuntime.vec(crane.tasks[key].receiver_pose.position).z)]
	# The left lift's car stands wherever its last rider left it.
	var lift=game.equipment.get_equipment("left_lift");var stop: float=lift.stops[CAR.get(uid,0)]
	lift.apply({"height":stop,"destination":stop,"moving":false})
	var told: Array[String]=[];told.assign(TOLD.get(uid,[LIFT]))
	if not await ride_route(key,NAN,Vector3.ZERO,HIGH,by,told):return false
	return done(stages._transfer(uid),uid+" goes up to the robot")

func done(error: String, label: String) -> bool:
	expect(error.is_empty(),label+": "+error)
	return error.is_empty()
