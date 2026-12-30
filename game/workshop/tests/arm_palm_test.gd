extends "res://tests/arm_joint_test.gd"

func exercise(stage: String, first: int, end: int, saves: Array) -> void:
	await start_job(stage)
	game.save.path = "user://hand-%d.json"%OS.get_process_id()
	if first:
		var state: Dictionary = mast.capture()
		state.job.step = first
		mast.apply(state)
	await frames(3)
	while mast.job.step<end:
		if not await fit(mast.job.step in saves):break
	expect(mast.job.step==end,"end of run")
	game.save.delete(game.save.path)
	finish(stage.to_upper())

func position_for_fit() -> void:
	var p: Vector3 = mast.job.entry().point
	var feet := Vector3(18.45,.04,p.z+.24)
	if p.x>21:feet = Vector3(23.29+(-1.16 if p.x<23.29 else 1.16),.04,p.z+.13)
	if p.z>.8 and p.x<22.5:feet = Vector3(minf(p.x,21.94),.04,1.01)
	driver.stage_pose("hand",feet)
	await frames(4)

func fit(resume: bool) -> bool:
	var j = mast.job
	if j.book() in ["arm_grip","arm_fingers"] and j.transferring():
		if not await hang_digit(j):return false
	if j.book()=="arm_palm":
		var m = j.bench.model
		if j.step in [0,1]:
			var plate = j.rows[0].mesh
			var edge: Vector3 = plate.global_transform*Vector3(.2,-5.812,.55)
			var seat: Vector3 = m.parts.Shoe_621_R.to_global(Vector3.UP*.012)
			expect(seat.distance_to(edge)<.0001,"plate on moving shoe")
		if j.step in range(16,21):
			for i in range(42,46):
				var face: Vector3 = j.rows[i].mesh.global_transform*Vector3(.06,-6.448,.42-.28*(i-42))
				var plug: Node3D = m.parts["Plug_628_"+str(i-41)]
				expect(plug.global_position.distance_to(face)<.0001,"plug in pocket "+str(i))
	return await super.fit(resume)

func run() -> void:
	await exercise("arm_palm",0,28,[2,16,21,27])

# Local gesture case. Isolate the two stops of the hoist here. The aisle
# drive is checked separately with the actual wheels, bar and driver.
func hang_digit(j: Node) -> bool:
	var h: Node = j.hoist
	var parked: Dictionary = h.capture()
	var pick: Transform3D = j.pickup()
	parked.at = [pick.origin.x+h.data.reach,pick.origin.z,PI/2]
	parked.height = pick.origin.y+j.depth()
	h.apply(parked)
	driver.stage_pose("strap",Vector3(21.82,.04,1.01))
	await frames(4)
	if not await press(mast,"fit","strap","Hook on"):return false
	expect(j.attached() and j.strap.visible and not j.held,"the hook takes the load")
	expect(mast.action_error("fit")=="Align the hook","no seating across the aisle")
	var at: Dictionary = h.capture()
	var goal: Vector3 = j.hook_target()
	at.at = [goal.x,goal.z+h.data.reach,0.0]
	at.height = j.carry_height()+.01
	h.apply(at)
	expect(j.pulling() and mast.action_error("fit")=="Pull the bench","no drop over empty floor")
	var out: Dictionary = j.bench.capture()
	out.away = 2.3
	j.bench.apply(out)
	await frames(3)
	for k in 101:
		var rise: float = (goal.y-at.height)*k/100.
		var load_pose: Transform3D = j.load_at(h.global_transform,rise)
		var line: Vector3 = h.hook()+Vector3.UP*rise-load_pose.origin
		expect(absf(line.length()-j.depth())<.00001,"constant sling length")
		expect(h._depth(h.global_transform,rise)==0,"clear descent "+str(k))
		expect(line.angle_to(Vector3.UP)<deg_to_rad(2),"plumb on descent "+str(k))
	at.height = goal.y+.042
	h.apply(at)
	expect(mast.action_error("fit")=="Lower the hook","still above the fixture")
	driver.stage_pose("valve",Vector3(goal.x-.30,.04,goal.z+2.48))
	await frames(4)
	if not await approach(h,"lower","lower at the fixture"):return false
	driver.key(KEY_E)
	await frames(2)
	motion(Vector2.LEFT*340)
	await travel(140,func():return j.drop_room()<=0)
	await let_go()
	expect(j.drop_room()<=.002 and j.rigging==j.SLUNG,"down and still hooked")
	driver.stage_pose("fixture",Vector3(24.4,.04,3.22))
	await frames(4)
	if not await press(mast,"fit","free hook","Unhook"):return false
	expect(j.rigging==j.LOADED and not j.strap.visible and not j.held,"slide holds the digit")
	expect(mast.action_error("fit")=="Back the hoist away","keep slide still under hook")
	at.at[1] += 1.2
	h.apply(at)
	await frames(3)
	driver.stage_pose("slide",Vector3(24.38,.04,4.12))
	await frames(4)
	if not await approach(mast,"fit","slide to fixture"):return false
	expect(game.camera.is_position_in_frustum(j.saddle.global_position),"pads in view")
	for piece in j.lift_frames:
		expect(game.camera.is_position_in_frustum(piece.node.global_transform*piece.node.get_aabb().get_center()),"load in view")
	driver.key(KEY_E)
	await frames(2)
	for k in 26:
		motion(j.direction_for_seat()*74)
		await frames(1)
		if j.rigging!=j.LOADED:break
	await let_go()
	expect(j.rigging==j.FREE and j.rolling(),"push loaded bench before feeding")
	out = j.bench.capture()
	out.away = 1.15
	j.bench.apply(out)
	await frames(3)
	var piece: Dictionary = j.lift_frames[0]
	expect(piece.node.global_transform.is_equal_approx(j.receive.translated(Vector3.BACK*1.15)*piece.pose),"digit rides the bench")
	out.away = 0.
	j.bench.apply(out)
	h.apply(parked)
	await frames(3)
	return j.rigging==j.FREE and not j.rolling()
