extends "res://tests/kit/crane_ride_check.gd"
## The top frame's crane trips by real input: both band floors from the front end of rack A, the upper one first, each
## onto its ledges between front and rear rib. What lies behind them on the rack comes away with the pair there or gone.
const BASE := "chest_base"
## West of the left lift, the platform south of the hook clear of the closed gantry.
const ROUND_Z := 17.0

func run() -> void:
	if not await start("chest_frame"):finish_as("CHEST_FRAME_CRANE_INPUT");return
	bind()
	for trip in ["band_floor_1","band_floor_2"]:await fly(trip)
	finish_as("CHEST_FRAME_CRANE_INPUT")

## The green plates of the next trip lie on its load, and a player on the hall's floor before the rack sees it there.
func seen(trip: String) -> void:
	var keep: String=crane.task;crane._select_route(trip)
	var uid: String=crane.tasks[trip].load_uid;var body: Node3D=crane.load_body
	expect(ride.marks.poses().size()==crane.required_ends,"%s has a glowing plate for each magnet: %d"%[uid,ride.marks.poses().size()])
	crane._select_route(keep)
	var at: Vector3=shown_at(body);var from: Array=[]
	# Sample both edges of the aisle. Include the narrow opening at the end of
	# rack A, keeping the three views at least 22.5 degrees apart.
	for radius in [1.6,1.25,1.95]:
		if from.size()>=3:break
		for turn in range(0,32,2)+range(1,32,2):
			if from.any(func(other):return absi(wrapi(turn-other,-16,16))<2):continue
			var feet: Vector3=Vector3(at.x,.05,at.z)+Vector3.BACK.rotated(Vector3.UP,turn*TAU/32)*radius
			var stands:=PhysicsShapeQueryParameters3D.new();stands.shape=CapsuleShape3D.new();stands.shape.radius=.3;stands.shape.height=1.7;stands.collision_mask=PhysicsLayers.WORLD
			stands.transform=Transform3D(Basis.IDENTITY,feet+Vector3.UP*.95)
			var space: PhysicsDirectSpaceState3D=game.get_world_3d().direct_space_state
			if not space.intersect_shape(stands,1).is_empty() or space.intersect_ray(PhysicsRayQueryParameters3D.create(feet+Vector3.UP*.2,feet+Vector3.DOWN*.2,PhysicsLayers.WORLD)).is_empty():continue
			await PlayerDriver.new(game).stage_aim("before "+uid,at,feet)
			var hit: Dictionary=space.intersect_ray(PhysicsRayQueryParameters3D.create(game.camera.global_position,at,0xFFFFFFFF,[game.player.get_rid()]))
			if not hit.is_empty() and (hit.collider==body or body.is_ancestor_of(hit.collider)):from.append(turn)
	expect(from.size()>=3,"it is in sight from the floor beside it: %d stands"%from.size())

func shown_at(body: Node3D) -> Vector3:return body.global_position

func fly(trip: String) -> void:
	expect(crane.next_trip()==trip and crane._ready_error(trip).is_empty(),"the crane goes for it next: "+crane.next_trip()+" "+crane._ready_error(trip))
	await seen(trip)
	ends_clear([trip],BASE);ways_clear([trip],BASE)
	if not await ride_route(trip,ROUND_Z):return
	expect(game.model.assemblies[BASE].slots[crane.tasks[trip].load_uid]==crane.tasks[trip].load_uid,trip+" is in its place")
