extends "res://tests/arm_forearm_input_test.gd"
## Play continuously or resume a section from its predecessor's actual save.
## Coordinates here are (x, f) in the mast frame. All moves are key presses.
const SECTIONS = ["bone","fixtures","forearm","axles","hold","return"]
var folder := OS.get_environment("ARM_ROUTE_SAVES")

func run() -> void:
	var section := OS.get_environment("ARM_ROUTE_SECTION")
	var first := 0 if section=="" else SECTIONS.find(section)
	if first<0 or (section!="" and folder==""):
		expect(false,"named section needs a private save directory")
		finish("ARM_ROUTE")
		return
	var previous := {}
	if first==0:
		game = await boot_workshop()
		expect(await game.run_stage("arm_mast")=="","standalone")
	else:
		var path := folder.path_join(SECTIONS[first-1]+".json")
		var data = JSON.parse_string(FileAccess.get_file_as_string(path))
		if not data is Dictionary:
			expect(false,"missing preceding run")
			finish("ARM_ROUTE")
			return
		previous = data.equipment.arm_mast
		previous.swap = int(previous.swap)
		game = await boot_workshop("",8,{"save_path":path})
		expect(game.restored_save and game.player.global_position.distance_to(Vector3(data.player[0],data.player[1],data.player[2]))<.08,"resume where the walk stopped")
	driver = PlayerDriver.new(game)
	mast = game.equipment.get_equipment("arm_mast")
	if first>0:
		expect(mast!=null and mast.capture()==previous,"load the preceding mast and cart positions")
		if failed():finish("ARM_ROUTE");return
	await frames(4)
	physics_frame.connect(sweep)
	for i in range(first,SECTIONS.size() if section=="" else first+1):
		var part: String = SECTIONS[i]
		var page: Dictionary = game.manual_progress.tracked()
		expect(page.get("index")==[1,5,7,10,11,16][i],"start "+part+" on the saved page")
		if failed():break
		await call("_"+part)
		expect(driver.staging_poses.is_empty(),"walked "+part)
		var cue: String = ["insert0false","raise","catch_top","draw","straight","done"][i]
		expect(mast.guide.cue==cue,part+" ended at "+mast.guide.cue+" feet "+str(game.player.global_position))
		if failed():break
		if folder!="":
			game.save.path = folder.path_join(part+".json")
			expect(game.save.save_now()=="",part+" saved")
	physics_frame.disconnect(sweep)
	expect(crossings.is_empty(),"moving meshes clear the player "+str(crossings))
	finish("ARM_ROUTE")

func failed() -> bool:return checks.any(func(c):return not c.passed)

func path_to(points: Array) -> void:
	for p in points:
		if failed():return
		if not await walk_to(23.29-p[0],-4.78+p[1]):return

func _bone() -> void:
	await path_to([[2.17,.50],[2.17,2.88],[2.06,5.21],[5.55,5.21]])
	if failed():return
	await roll_cart(KEY_W,mast.Cart.END)
	await path_to([[1.29,2.88],[1.62,.50]])
	if failed() or not await take(mast,"jaws","ball","Close"):return
	await heave(440,24,17)
	await let_go()
	await travel(70,func():return mast.phase==1)
	await walk_to_chain()
	if failed():return
	await haul_to(3.0)
	await path_to([[2.1,.5],[2.17,2.85],[1.29,3.06],[0,3.06]])
	if not failed():await roll_cart(KEY_S,0)

func walk_to_chain() -> void:
	await path_to([[2.04,.5],[2.10,-2],[2.24,-1.90]])

func _fixtures() -> void:
	await exchange(false)

func _forearm() -> void:
	await path_to([[4.64,5.21],[2.06,5.21],[2.17,2.88]])
	await walk_to_chain()
	if failed():return
	await haul_to(4.5)
	await path_to([[2.1,.5],[2.17,2.85],[2.06,5.21],[5.55,5.21]])
	if failed():return
	await roll_cart(KEY_W,mast.Cart.END)
	await path_to([[.45,2.75]])
	if failed() or not await take(mast,"pump","pump","Pump"):return
	for i in 6:
		await heave(210,5)
		await heave(-210,5)
	await let_go()

func move_handle(id: String, x: float, f: float) -> void:
	await path_to([[x,f]])
	if failed() or not check_step(id) or not await take(mast,id,id):return
	var walking := id in ["draw","home"]
	var key := KEY_S if id=="draw" else KEY_W
	if walking:
		driver.look(game.camera.global_position+Vector3.FORWARD*5)
		driver.key(key)
	else:
		var axis: Vector3 = mast.global_basis*mast.trip.handles[id].axis
		driver.look(game.camera.global_position+axis*6-game.camera.global_basis.z*.5)
	pace = 2 if walking else 4
	await travel(100,func():return mast.trip.held=="" or mast.trip.reason!="")
	pace = 1
	if walking:driver.key(key,false)
	await let_go()
	expect(mast.trip.step!=id,id+" reaches stop "+str(mast.trip.progress)+" "+mast.trip.reason)

func crank(id: String, x: float, f: float, turns: int) -> void:
	await path_to([[x,f]])
	if failed() or not check_step(id):return
	var wheel: String = mast.trip.wheel()
	if not await take(mast,wheel,id,"Turn"):return
	for i in absi(turns):
		await turn(mast,wheel,signi(turns),16)
		if mast.trip.step!=id:break
	await let_go()
	expect(mast.trip.step!=id,id+" reaches stop "+str(mast.trip.progress))

func _axles() -> void:
	for end in ["top","low"]:
		await path_to([[-1.2,2.7]])
		await move_handle("catch_"+end,-1.30,1.28)
		await path_to([[-1.2,2.7],[1.24,2.7],[1.2,1.1],[1.95,.2]])
		await move_handle("screw_"+end,1.95,-.80)
		await path_to([[1.95,.2]])
		await crank("press_"+end,2.25,.38,5)
		if end=="top":await path_to([[1.2,.5],[1.2,2.7]])

func _hold() -> void:
	await move_handle("draw",1.30,.10)
	await move_handle("close_R",1.55,.36)
	await path_to([[1.2,1.1],[1.2,2.7],[-1.2,2.7]])
	await move_handle("close_L",-1.55,.36)
	await path_to([[-1.2,2.7],[1.2,2.7],[1.3,1.95]])
	if failed() or not await press(mast,"release","release","Lower"):return
	pace = 4
	await travel(120,func():return mast.trip.step=="bend")
	pace = 1
	await crank("bend",1.65,.35,2)
	await crank("level",1.65,.35,-2)
	await path_to([[1.2,1.2],[1.2,2.48],[0,2.48]])
	if not failed():await roll_cart(KEY_S,0)

func _return() -> void:
	await path_to([[2.06,5.1],[2.17,2.85],[2.17,.5]])
	await crank("straight",1.65,.35,7)
	await move_handle("pin_R",1.55,0)
	await move_handle("open_R",1.40,.8)
	await path_to([[1.15,1.8],[-1.15,1.8]])
	await move_handle("pin_L",-1.55,.36)
	await move_handle("open_L",-1.40,.8)
	await path_to([[-1.15,1.8],[1.15,1.8]])
	await move_handle("home",1.78,.95)

# Sample the actual walk, including the bar turns, folding supports, wheels,
# pins, and both loads. Ignore stationary scenery and the destination ghost.
var moving_meshes := []
var previous_pose := {}
var crossings := {}
var vertices := {}

func sweep() -> void:
	if moving_meshes.is_empty():
		for mesh in mast.find_children("*","MeshInstance3D",true,false):
			if mesh.mesh and not mast.guide.goal.is_ancestor_of(mesh) and not mast.guide.arrows.is_ancestor_of(mesh):moving_meshes.append(mesh)
	var body: CollisionShape3D = game.player_collision
	var capsule: CapsuleShape3D = body.shape
	var dy := Vector3.UP*(capsule.height*.5-capsule.radius)
	var a := body.global_position-dy
	var b := body.global_position+dy
	for mesh in moving_meshes:
		if not is_instance_valid(mesh) or not mesh.is_visible_in_tree():continue
		var at: Transform3D = mesh.global_transform
		var was = previous_pose.get(mesh)
		previous_pose[mesh] = at
		if was==null or at.is_equal_approx(was) or crossings.has(mesh.name):continue
		var bounds: AABB = at*mesh.mesh.get_aabb()
		if bounds.grow(capsule.radius).intersects_segment(a,b)==null:continue
		if not vertices.has(mesh.mesh):
			var points := PackedVector3Array()
			for i in mesh.mesh.get_surface_count():
				points.append_array(mesh.mesh.surface_get_arrays(i)[Mesh.ARRAY_VERTEX])
			vertices[mesh.mesh] = points
		for v in vertices[mesh.mesh]:
			var pt: Vector3 = at*v
			if pt.distance_to(Geometry3D.get_closest_point_to_segment(pt,a,b))<capsule.radius:
				crossings[mesh.name] = [mast.guide.cue,pt,game.player.global_position]
				break
