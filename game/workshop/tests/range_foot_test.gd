extends "res://tests/eye_bench_test.gd"

func run() -> void:
	await section(0,0)

func section(first: int, last: int) -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("head_range"))
	expect(game.equipment.get_equipment("eye_drive").stored(),"Eye on its deck at the range finder boundary")
	station = game.manual_placement_guidance._free_station("head_range")
	work_on("head_range")
	latch = game.equipment.get_equipment("range_drive")
	await frames(4)
	if first==0:
		expect(game.model.assemblies.chest_base.parent=="pelvis","The supplied chest has left the lift for the waist: "+at("chest_base"))
		expect(game.model.assemblies.cockpit_frame.parent=="chest_base","The cockpit has left the track in the chest: "+at("cockpit_frame"))
		driver.stage_pose("Clear of the hoist lane",Vector3(-9.95,0,-6.25))
		await frames(4)
		check_head_lane()
	if first>0:await supply_bench_pages(first)
	elif not await hung(build):
		finish("RANGE")
		return
	for i in range(first,last+1):
		if not await fit_pages(i,i):break
		if i==(first+last)/2:await reload_page(i)
	finish("RANGE")

func reload_page(i: int) -> void:
	game.save.path = path
	expect(game.save.save_now().is_empty(),"Save "+pages()[i].title)
	game.free()
	await frames(1)
	adopt(instantiate_workshop(self,{"save_path":path}))
	await frames(8)
	game.set_paused(false)
	latch = game.equipment.get_equipment("range_drive")
	expect(game.restored_save and page_done(build,i),"Restore "+pages()[i].title)
	if i==10:
		expect(latch.stored(),"Shelf survives reload")
		var point := middle(build)
		await aim("aisle six",point,Vector3(point.x-1.25,.025,point.z))
		driver.tap(KEY_E)
		await frames(4)
		expect(at(build)=="held","Take the finder back from its shelf "+told())
	preload("res://scripts/workshop_save.gd").delete(path)

func tried(command: String) -> bool:
	if command=="shelve":
		await frames(4)
		var angle: float = latch.phase
		await frames(4)
		expect(latch.phase!=angle,"Prism turns with the mast upright")
		if not await grasped():return false
		var destination: Variant = game.components.set_down_pose(build)
		if destination==null:
			expect(false,"No shelf place for finder")
			return false
		var point: Vector3 = destination*SolidHandling.bounds(game.bodies[build]).get_center()
		await aim("opposite the eye",point,Vector3(point.x-1.25,.025,point.z))
		await frames(3)
		expect(aimed("equipment","action","put:"+build),"Lit shelf takes the finder "+told())
		click()
		await frames(4)
		expect(latch.stored() and work.work_on(station)=="","Finder on the open deck and stand free "+toast())
		return latch.stored()
	if command=="unlock":await pose_to(station,Basis(Vector3.UP,-PI/2))
	if command=="lower_mast":check_swing()
	if command=="seat":await pose_to(station,Basis.IDENTITY)
	if command in ["aim","spin"]:
		await pose_to(station,Basis.IDENTITY if command=="aim" else Basis(Vector3.RIGHT,-2.2))
		if not await at_hand(command):return false
		expect(latch.arrows.visible and latch.card.visible,"Card and turn arrows before "+command)
		if command=="aim":
			check_board()
			expect(latch.spot.position.x<-.06,"The spot starts outside the ring")
		driver.click()
		await frames(2)
		for tick in 40:
			var motion := InputEventMouseMotion.new()
			motion.relative = arrow_way().rotated(tick*PI/12)*8
			game.automation.send(motion)
			await frames(1)
			if latch.amount>=1:break
		if command=="aim":
			expect(is_zero_approx(latch.spot.position.x) and latch.spot.material_override.emission.g>.8 and latch.lamp.material_override.emission.g>.8,"Centred on green")
		else:expect(is_equal_approx(latch.spot.position.x,.02),"Prism brings the spot back around")
		await let_go()
		expect(latch.made.has(command),command+" by hand")
		return latch.made.has(command)
	await frames(4)
	if not await at_hand(command):return false
	expect(latch.arrows.visible,command+" direction before touching")
	if command in ["press","raise","raise_mast"]:
		await drag_axis(4)
		await let_go()
		expect(not latch.made.has(command) and is_zero_approx(latch.amount),"Partial "+command+" returns")
		if not await at_hand(command):return false
	await drag_axis(12)
	expect(latch.amount>=1 and latch.arrows.visible,command+" reaches stop")
	check_solids()
	await let_go()
	expect(latch.made.has(command),command+" by hand")
	return latch.made.has(command)

func drag_axis(ticks: int) -> void:
	driver.click()
	await frames(2)
	for tick in ticks:
		var motion := InputEventMouseMotion.new()
		motion.relative = arrow_way()*9
		game.automation.send(motion)
		await frames(1)

func taken(sid: String) -> bool:
	if sid.begins_with("HD-698"):await pose_to(station,Basis(Vector3.RIGHT,-2.2))
	if sid.begins_with("HD-695"):await pose_to(station,Basis(Vector3.RIGHT,.95))
	if sid.begins_with("L-06020") and latch.made.has("seat"):await pose_to(station,Basis(Vector3.RIGHT,-PI/2))
	if sid.begins_with("OR-1502"):await pose_to(station,Basis.IDENTITY)
	if sid.begins_with("HD-687"):await pose_to(station,Basis(Vector3.RIGHT,-2.2))
	if sid.begins_with("HD-620"):await pose_to(station,Basis.IDENTITY)
	if sid.begins_with("HD-626"):await pose_to(station,Basis(Vector3.RIGHT,-2.2))
	if sid.begins_with("HD-667"):await pose_to(station,Basis(Vector3.UP,-PI/3 if sid.ends_with("001") else PI/3))
	if sid.begins_with("HD-665-R"):await pose_to(station,Basis.IDENTITY)
	if sid.begins_with("HD-668"):await pose_to(station,Basis(Vector3.UP,PI/2))
	if sid.begins_with("R-10"):await pose_to(station,Basis(Vector3.UP,-PI/2))
	if sid.begins_with("HD-673"):await pose_to(station,Basis.IDENTITY)
	if sid.begins_with("L-06006"):await pose_to(station,Basis(Vector3.UP,PI))
	return await super(sid)

## A turn of the stand preserves distance from its centre. For each corner the
## squared distance through the hinge arc is constant + A cos(t) + B sin(t).
## Check both stops and the interior maximum, including the housing and screws.
func check_swing() -> void:
	var hold: Transform3D = game.station_hold(build)
	var radius: float = game.stations[station].get_meta("work_radius")
	var center: Vector3 = hold.basis.inverse()*hold.origin+latch.pivot
	var reach := 0.0
	for node in game.bodies[build].get_children():
		if not node is MeshInstance3D or not node.has_meta("slot_id"):continue
		var box: AABB = node.get_aabb()
		for corner in 8:
			var arm: Vector3 = node.transform*box.get_endpoint(corner)-latch.pivot
			var peak := atan2(center.z*arm.y-center.y*arm.z,center.y*arm.y+center.z*arm.z)
			for angle in [0.0,clampf(peak,0,PI/2),PI/2]:
				reach = maxf(reach,(center+arm.rotated(Vector3.RIGHT,angle)).length())
	expect(reach<=radius,"Full swing stays within the stand at any bench turn: "+str(reach))

## The usual 900p view in range-aim. Use the smaller angular diameter
## at the actual distance, including the viewing angle of the flat spot.
func check_board() -> void:
	var centre: Vector3 = game.stations[station].global_position
	var eye := centre+Vector3(-.4,.17,1.35)
	var spot: MeshInstance3D = latch.spot
	var sight := eye-spot.global_position
	var normal := spot.global_basis.y.normalized()
	var diameter: float = spot.mesh.radius*2*spot.global_basis.x.length()
	var pixels := 450.0*diameter*sight.normalized().dot(normal)/(sight.length()*tan(deg_to_rad(35)))
	expect(pixels>=15,"Upright aiming spot at 900p: "+str(pixels))
	for node in latch.card.get_children():
		if not node is MeshInstance3D:continue
		var box: AABB = node.global_transform*node.get_aabb()
		var nearest := centre.clamp(box.position,box.end)
		expect(nearest.distance_to(centre)>game.stations[station].get_meta("work_radius"),"Target clears every turn")

func check_head_lane() -> void:
	# The frame now reaches into the former straight run at x = -7.
	var hoist = game.equipment.get_equipment("floor_hoist")
	var blocked := []
	for cm in range(100,801):
		if hoist._depth(Transform3D(Basis.IDENTITY,Vector3(-7.5,0,cm*.01)))>0:blocked.append(cm)
	expect(blocked.is_empty(),"Empty hoist clears the finished head at x = -7.5, blocked cm "+str(blocked.slice(0,3)))
	# The bench comes up on floor where racks stood before.
	var bench: StaticBody3D = game.equipment.get_equipment("head_hoist").bench
	var space: PhysicsDirectSpaceState3D = game.get_world_3d().direct_space_state
	var within := {}
	for col in bench.find_children("*","CollisionShape3D",false,false):
		if col.disabled or not col.shape is BoxShape3D:continue
		var query := PhysicsShapeQueryParameters3D.new();query.shape = BoxShape3D.new();query.shape.size = (col.shape.size-Vector3.ONE*.02).max(Vector3.ONE*.005)
		query.transform = col.global_transform;query.collision_mask = PhysicsLayers.WORLD;query.exclude = [bench.get_rid()]
		for hit in space.intersect_shape(query,16):
			if hit.collider.global_position.y > -.5 and hit.collider.has_meta("player_name"):within[str(hit.collider.get_meta("player_name"))] = true
	expect(within.is_empty(),"The head's bench stands in nothing: "+str(within.keys()))
