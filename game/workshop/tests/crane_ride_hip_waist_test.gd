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
	rack_contacts()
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

# Probe the actual rack bodies on the two diagonal approaches, plus the
# cradle's inboard trunnion. The outer ends of the rays are in open air.
func rack_contacts() -> void:
	var space: PhysicsDirectSpaceState3D = game.player.get_world_3d().direct_space_state
	for row in [
		["hip_bearing","PV-300__001",Vector3(.8,-.072,.8),Vector3(.45,-.072,.45),.73],
		["hip_yaw","PV-310__001",Vector3(.709,.059,-.8),Vector3(.709,.059,-.45),.554],
		["hip_lean","PV-320__001",Vector3(.629,0,-.3),Vector3(.629,0,0),.102]]:
		var spec: Dictionary = crane.tasks[row[0]]
		var origin := AssemblyRuntime.vec(spec.source_pose.position)
		var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(origin+row[2],origin+row[3]))
		var at: Vector3 = hit.get("position",origin)-origin
		var distance := Vector2(at.x,at.z).length() if row[0]=="hip_bearing" else -at.z
		expect(absf(distance-row[4]) < .01,row[0]+" rack contact at "+str(at))
		var load_mesh: MeshInstance3D = game._mesh(row[1])
		var surface := TriangleMesh.new()
		surface.create_from_faces(load_mesh.mesh.get_faces())
		load_mesh.free()
		for key in spec.magnetic_points:
			var centre := AssemblyRuntime.vec(spec.magnetic_points[key])
			var top := surface.intersect_ray(centre+Vector3.UP,Vector3.DOWN)
			expect(top and absf(centre.y-.045-top.position.y) < .001,key+" magnet rests on load")
