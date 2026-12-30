extends "res://tests/arm_mast_input_test.gd"

func run() -> void:
	var resume := OS.get_environment("MAST_RESUME")
	if resume!="":
		await cold_start(resume)
		finish("ARM_CART_INPUT")
		return
	game = await boot_workshop()
	var error: String = await game.run_stage("arm_mast")
	expect(error.is_empty(),"arm mast starts "+error)
	if not error.is_empty():finish("ARM_CART_INPUT");return
	driver = PlayerDriver.new(game)
	mast = game.equipment.get_equipment("arm_mast")
	game.save.path = "res://verification/cart-%d.json"%OS.get_process_id()
	await frames(5)
	var limits = preload("res://tests/kit/layout_limits.gd")
	var floor_check = limits.check(game)
	expect(floor_check[0],floor_check[1])
	cued(mast.cart.bar,"dock")
	await refused(mast,"kit:jaws","Dock the cart","no ball",true)
	await walk_to(21.12,-4.28)
	await walk_to(21.12,-1.9)
	await walk_to(21.23,.43)
	await walk_to(17.74,.43)
	await barrier()
	await first_lift()
	if not mast.cart.docked():finish("ARM_CART_INPUT");return
	await walk_to(21.19,-4.28)
	await walk_to(21.12,-1.93)
	await walk_to(22,-1.72)
	await walk_to(23.29,-1.72)
	cued(mast.cart.bar,"return")
	await roll_cart(KEY_S,0)
	expect(mast.cart.parked(),"back in bay")
	cued(mast.guide.pieces[0],"insert0false")
	game.save.delete(game.save.path)
	finish("ARM_CART_INPUT")

func first_lift() -> void:
	await roll_cart(KEY_W,8.0)
	await reload_mast("halfway")
	await roll_cart(KEY_W,mast.Cart.END)
	if not mast.cart.docked():return
	await reload_mast("docked")
	for hook in mast.cart.hooks:expect(is_zero_approx(hook.rotation.x),"hook in window")
	for part in ["Rear_Trestle","Foot_Trestle"]:
		var trestle = mast.cart.trestles.find_child(part,true,false)
		var box: AABB = trestle.global_transform*trestle.mesh.get_aabb()
		var plate = mast.cart.bone.find_child("AR-153*" if part=="Rear_Trestle" else "AR-159*",true,false)
		var contact: AABB = plate.global_transform*plate.mesh.get_aabb()
		expect(absf(contact.position.y-box.end.y)<.001 and contact.position.z<box.end.z and contact.end.z>box.position.z,"actual mesh contact "+part)
	cued(mast.kit.parts.jaws.grip,"jaws")
	expect(mast.cart.bone.global_position.distance_to(mast.rig.head.global_position)<.001,"ball centred in the bell")
	await refused(mast,"kit:bar","Close the jaws","loaded",true)
	await walk_to(22.0,-1.90)
	await walk_to(21.67,-4.28)
	if await take(mast,"jaws","ball","Close"):
		await heave(440,24,17)
		await let_go()
		await travel(40,func():return mast.phase>=.45)
		expect(mast.phase>.35 and mast.phase<.8,"jaws partway "+str(mast.phase))
		var saved: float = mast.phase
		expect(game.save.save_now()=="","jaw save")
		keep("jaws")
		mast.free()
		expect(game.save.load_saved(),"jaw restore")
		mast = game.equipment.get_equipment("arm_mast")
		game.save.place_player()
		expect(is_equal_approx(saved,mast.phase),"same jaw angle")
		await frames(45)
		expect(mast.phase==1,"jaws finish locking")
	cued(mast.kit.parts.chain.grip,"lift")
	await walk_to(21.25,-4.28)
	await walk_to(21.19,-6.78)
	await walk_to(21.05,-6.68)
	if await take(mast,"chain","raise","Haul"):
		driver.key(KEY_S)
		pace = 4
		await travel(200,func():return mast.height>=2)
		pace = 1
		expect(mast.height>=2 and mast.height<2.2,"halfway "+str(mast.height)+" "+mast.blocked_reason)
		await reload_mast("bone midair",true)
	expect(mast.kit_error("jaws",-1)!="","load locks jaws")
	expect(mast.cart.error()=="Lift the bone","cart remains locked")
	await haul_to(3.0)
	expect(mast.cart.bone.transform==mast.rig.head.transform,"upright")

func roll_cart(key: Key, goal: float) -> void:
	var cart = mast.cart
	if not await take(mast,"bar","cart","Pull" if key==KEY_S else "Push"):return
	driver.key(key)
	pace = 4
	var bench = mast.get_node("HandBench")
	var present := [true]
	await travel(560,func():return (cart.travel>=goal if key==KEY_W else cart.travel<=goal) or cart.reason!="",
		func(_ticks):present[0] = present[0] and bench.is_visible_in_tree() and bench.body.collision_layer!=0)
	expect(present[0],"bench stays on the floor")
	pace = 1
	driver.key(key,false)
	await let_go()
	var now: float = cart.travel
	expect(absf(now-goal)<.2,"rolled to "+str(goal)+" actual "+str(now)+" feet "+str(game.player.global_position))
	await frames(3)
	expect(cart.travel==now and cart.grip==0,"bar release brakes")
	for wheel in cart.wheels:
		expect(absf(angle_difference(wheel[1].rotation.x,cart.roll))<.001 or absf(sin(wheel[1].rotation.x)-sin(cart.roll))<.001,"wheel follows travel")

func cued(node: Node, key: String) -> void:
	var g = mast.guide
	expect(game.manual_cue_marker.pointed is Vector3,"arrow present "+key)
	expect(g.active==node and g.cue==key and g.goal.is_visible_in_tree()==g.held and g.goal.get_child_count()>0 and (g.lit.is_empty() if g.held else g.lit.any(func(mesh):return mesh.material_overlay==g.amber and (node==mesh or node.is_ancestor_of(mesh)))),"lit grip and destination "+key)

# Save copies only for the separate fresh-process pass. A normal run
# always uses the private PID slot and deletes it at the end.
const STOPS = ["halfway","docked","jaws","bone midair","trestles out","V only"]

func reload_mast(label: String, pulling := false) -> void:
	if OS.get_environment("MAST_CAPTURE")=="1":
		expect(game.save.save_now()=="","snapshot for launch")
		keep(label)
	await super(label,pulling)

func keep(label: String) -> void:
	if OS.get_environment("MAST_CAPTURE")!="1":return
	expect(DirAccess.copy_absolute(game.save.path,"res://verification/mast-launch-"+label+".json")==OK,"kept "+label)

func cold_start(label: String) -> void:
	expect(label in STOPS,"named interruption")
	if label not in STOPS:return
	var path := "res://verification/mast-launch-"+label+".json"
	expect(FileAccess.file_exists(path),"launch copy present")
	if not FileAccess.file_exists(path):return
	var data = JSON.parse_string(FileAccess.get_file_as_string(path))
	game = await boot_workshop("",8,{"save_path":path})
	mast = game.equipment.get_equipment("arm_mast")
	expect(game.restored_save and mast!=null,"startup restored the mast "+label)
	if mast==null:return
	var saved: Dictionary = data.equipment.arm_mast
	var state: Dictionary = mast.capture()
	if label=="jaws":
		expect(state.phase>=saved.phase and state.closed,"locking resumed")
		saved.phase = state.phase
	saved.swap = int(saved.swap)
	expect(state==saved and mast.cart.grip==0 and mast.rate==0,"startup state "+str(state))
	var feet := Vector3(data.player[0],data.player[1],data.player[2])
	expect(game.player.global_position.distance_to(feet)<.08,"player restored at "+str(feet))
	expect(not mast.guide.goal.visible and mast.guide.lit.size()>0 and mast.guide.active!=null,"next step lit after launch")
	expect(not game.runtime.node("right_arm").visible,"old stand still stowed")

func barrier() -> void:
	var wall := StaticBody3D.new()
	var col := CollisionShape3D.new()
	col.shape = BoxShape3D.new()
	col.shape.size = Vector3(.08,1.5,1.3)
	wall.add_child(col)
	game.add_child(wall)
	wall.global_position = Vector3(17.02,.75,-1.46)
	await frames(3)
	if await take(mast,"bar","obstructed","Push"):
		driver.key(KEY_W)
		await travel(45,func():return mast.cart.reason!="")
		driver.key(KEY_W,false)
		expect(mast.cart.reason!="" and mast.cart.travel>0 and mast.cart.travel<.22,"wall stops cart")
		await let_go()
	wall.free()
	await frames(2)
