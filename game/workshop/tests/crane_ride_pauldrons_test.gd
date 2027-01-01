extends "res://tests/kit/crane_ride_check.gd"
## Both pauldrons ridden from their stands behind the gantry to the shoulders,
## round the left lift's west side, every free leg swept as held keys fly it. The left
## one first goes low past the chest lift's post, where its boom was left turned.
const LANE := 13.0
const HIGH := 18.7
## What stops a pauldron taken low and straight, behind the gantry.
const ROPES := "Blocked by the rope rig"

## The load as the crane's own sweep sees it, in the world.
func load_bounds() -> AABB:
	var whole: AABB;var first:=true
	for entry in crane.load_geometry().shapes:
		var part: AABB=ride.load_frame*(entry.transform as Transform3D)*MotionSweep.local_bounds(entry.shape)
		whole=part if first else whole.merge(part);first=false
	return whole

## Flown at the lift's post with W held, in the game's own time, at the height of its boom,
## which was left turned to that side: it is out of the way before the load is there.
func past_the_chest_lift() -> bool:
	var lift: Node3D=game.equipment.get_equipment("chest_lift")
	var post: Vector3=lift.to_global(lift.boom.position)
	lift._turn_boom(PI);await frames(2)
	expect(lift.boom_yaw==PI and not lift._crane_near(),"with the load far off the chest lift's boom stays turned: %.2f"%lift.boom_yaw)
	var there: AABB=lift.boom.global_transform*MotionSweep.local_bounds(lift.boom.get_child(lift.boom.get_child_count()-1).shape)
	for solid in lift.boom.get_children():
		if solid is CollisionShape3D:there=there.merge(solid.global_transform*MotionSweep.local_bounds(solid.shape))
	var source: Vector3=ride.load_frame.origin
	if not await fly_legs([[Vector3(source.x,HIGH,source.z),"the rise"],[Vector3(post.x,HIGH,source.z),"the way west"],[Vector3(post.x,HIGH,17),"the way to the chest lift"],[Vector3(post.x,post.y+.5,17),"the way down beside it"]],"left_pauldron, by the chest lift: "):return false
	await board()
	game.player.rotation.y=0
	var stopped:=""
	game.scripted_controls[KEY_W]=true
	for tick in 900:
		await frames(1)
		if stopped.is_empty():stopped=ride.blocked_reason
		if ride.load_frame.origin.z<post.z+1.65 or not stopped.is_empty():break
	game.scripted_controls[KEY_W]=false;await frames(60)
	expect(stopped.is_empty() and load_bounds().intersects(there),"W held flies the load through where the boom was: "+stopped+" "+str(ride.load_frame.origin))
	expect(absf(lift.boom_yaw)<.05,"the boom has gone to its front: %.2f"%lift.boom_yaw)
	return true

func run() -> void:
	if not await start("pauldrons"):finish_as("CRANE_RIDE_PAULDRONS");return
	bind()
	var stand: Node = game.equipment.get_equipment("head_stand")
	var hoist: Node = game.equipment.get_equipment("head_hoist")
	ends_clear(["left_pauldron","right_pauldron"],"pauldrons",{})
	for side in [["left",-1.9],["right",-4.6]]:
		if not gantry_front("upper",true):break
		var source: Vector3=AssemblyRuntime.vec(crane.tasks[side[0]+"_pauldron"].source_pose.position)
		var by: Array[Vector2]=[Vector2(side[1],source.z),Vector2(side[1],LANE)]
		var told: Array[String]=[ROPES]
		if side[0]=="left":told.push_front("Go over the right pauldron carrier")
		if not await ride_route(side[0]+"_pauldron",NAN,Vector3.ZERO,HIGH,by,told,past_the_chest_lift if side[0]=="left" else Callable()):break
		var receiver=game.equipment.get_equipment(side[0]+"_pauldron_receiver")
		stages._fill(receiver.spec.owner,receiver.spec.retention_slots)
		expect(stand.base == null and hoist.bench == null,"The stand and bench wait for both covers")
		stages._fill(receiver.spec.owner,receiver.spec.closure_slots)
		for operation in receiver.spec.operations:
			var handle: Node3D=receiver.operation_nodes[operation.id].handle
			expect(handle.visible,side[0]+" "+operation.id+" has its handle")
			var error: String=receiver.request("release:"+operation.id)
			expect(error.is_empty(),side[0]+" "+operation.id+" lets go: "+error)
			expect(not handle.visible and not receiver.controls().any(func(entry):return entry.node==handle),side[0]+" "+operation.id+" leaves no handle hanging beside the arm")
	await frames(2)
	expect(stand.base != null and stand.base.collision_layer == PhysicsLayers.WORLD and hoist.bench != null and hoist.bench.collision_layer == PhysicsLayers.WORLD,"Both supports are solid after the second pauldron")
	game.manual_progress.refresh()
	var next: Dictionary = game.manual_progress.tracked()
	expect(next.get("owner")=="head_frame" and next.get("page")==0,"The manual opens at Head frame after releasing the restraints: "+str(next.get("title")))
	expect(game.model.assemblies.head_frame.parent.is_empty(),"The neck stays empty")
	finish_as("CRANE_RIDE_PAULDRONS")
