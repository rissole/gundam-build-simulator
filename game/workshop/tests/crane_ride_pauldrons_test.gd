extends "res://tests/kit/crane_ride_check.gd"
## Both pauldrons ridden from their stands behind the gantry to the shoulders,
## round the left lift's west side, every free leg swept as held keys fly it.
const LANE := 13.0
const HIGH := 18.7

func run() -> void:
	if not await start("pauldrons"):finish_as("CRANE_RIDE_PAULDRONS");return
	bind()
	ends_clear(["left_pauldron","right_pauldron"],"pauldrons",{})
	for side in [["left",-1.9],["right",-4.6]]:
		if not gantry_front("upper",true):break
		var stand: Vector3=AssemblyRuntime.vec(crane.tasks[side[0]+"_pauldron"].source_pose.position)
		var by: Array[Vector2]=[Vector2(side[1],stand.z),Vector2(side[1],LANE)]
		if not await ride_route(side[0]+"_pauldron",NAN,Vector3.ZERO,HIGH,by):break
		var receiver=game.equipment.get_equipment(side[0]+"_pauldron_receiver")
		stages._fill(receiver.spec.owner,receiver.spec.retention_slots)
		stages._fill(receiver.spec.owner,receiver.spec.closure_slots)
		for operation in receiver.spec.operations:
			var error: String=receiver.request("release:"+operation.id)
			expect(error.is_empty(),side[0]+" "+operation.id+" lets go: "+error)
	finish_as("CRANE_RIDE_PAULDRONS")
