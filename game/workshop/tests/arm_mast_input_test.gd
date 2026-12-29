extends "res://tests/kit/rig_input_section.gd"
## Walk from the stage spawn. No staged stands or supplied machine travel.
var mast: Node

func approach(machine: Node, action: String, label: String) -> bool:
	var entry := control(machine,action)
	driver.look(entry.point)
	await frames(2)
	var eye: Vector3 = game.camera.global_position
	if not game.targeting.can_see(entry.point,entry.allowed,entry.allow_body_hit,.065,eye):
		print("OCCLUSION ",game.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(eye,entry.point,game.WORLD_MASK)))
	var aimed: bool = game.target.get("controller")==machine and game.target.get("action")==action
	expect(game.targeting.can_see(entry.point,entry.allowed,entry.allow_body_hit,.065,eye),label+" visible from "+str(eye)+" to "+str(entry.point))
	expect(aimed,label+" aimed "+action+" "+_said(prompt()))
	if aimed and prompt().key=="Hold E":
		expect(game.interaction_outline.focused==entry.node,label+" outlines the grip")
	return aimed

func walk_to(x: float, z: float) -> bool:
	game.set_process(false)
	var arrived: bool = await driver.walk(Vector3(x,0,z),120)
	game.set_process(true)
	if not arrived:
		for i in game.player.get_slide_collision_count():print("HIT ",game.player.get_slide_collision(i).get_collider())
	expect(arrived,"walk to "+str(Vector2(x,z))+" feet "+str(game.player.global_position))
	return arrived

func reload_mast(label: String, pulling := false) -> void:
	var before: Dictionary = mast.capture()
	expect(game.save.save_now()=="",label+" saved")
	if pulling:
		driver.key(KEY_S,false)
		await let_go()
		await frames(4)
		expect(mast.height==before.height and not mast.moving,"letting go brakes immediately")
	# Recreate the equipment to exercise optional registration during restore.
	mast.free()
	expect(game.save.load_saved(),label+" read")
	mast = game.equipment.get_equipment("arm_mast")
	game.save.place_player()
	await frames(3)
	expect(mast.capture()==before and not mast.moving and mast.rate==0,label+" restored and braked "+str(before))
	expect(is_equal_approx(mast.rig.head.position.y,mast.height) and is_equal_approx(mast.rig.weight.position.y,8.60-mast.height),label+" load and weight")

func haul_to(goal: float) -> void:
	var label := "haul to "+str(goal)
	if not await take(mast,"chain",label,"Haul"):return
	var code := KEY_S if goal>mast.height else KEY_W
	driver.key(code)
	# The real chain drives every stroke. Only the uninterrupted travel
	# between the press and the stop uses the shared travel helper.
	pace = 4
	await travel(560,func():return mast.height==goal or mast.blocked_reason!="")
	pace = 1
	await frames(5)
	driver.key(code,false)
	await let_go()
	expect(mast.height==goal and not mast.moving,label+" stopped "+str(mast.capture())+" "+mast.blocked_reason)
	var unions = mast.rig.carriage.get_node("OilUnions")
	expect(unions.global_transform.is_equal_approx(mast.rig.carriage.global_transform),"unions ride with both hoses")
	if goal in [3.0,4.5]:
		expect(mast.rig.carriage.find_child("Dog_L",true,false).rotation.x==0 and mast.rig.head.rotation.x==0,label+" dogs seated and upright")
		expect(is_equal_approx(mast.rig.carriage.find_child("Tip_Pin",true,false).position.z,.13),label+" tip pin home")

func obstruction() -> void:
	var obstacle := StaticBody3D.new()
	var col := CollisionShape3D.new()
	col.shape = BoxShape3D.new()
	col.shape.size = Vector3(.16,.12,.16)
	obstacle.add_child(col)
	game.add_child(obstacle)
	obstacle.global_position = mast.to_global(Vector3(0,1.65,.19))
	await frames(3)
	if await take(mast,"chain","obstacle","Haul"):
		driver.key(KEY_S)
		await frames(35)
		var held: float = mast.height
		expect(held>.99 and held<1.13 and not mast.moving and mast.blocked_reason!="" and mast.kit.parts.chain.lamp_state==-1,"head stops before the obstacle "+str(held)+" "+mast.blocked_reason)
		obstacle.free()
		await frames(5)
		expect(mast.height==held,"removing the obstruction needs a new pull")
		driver.key(KEY_S,false)
		await let_go()
	else:obstacle.free()

func check_lock(seen: Array) -> void:
	var head: Node = mast.rig.head
	var pin: float = head.find_child("Lock_Pin",true,false).position.y
	var hasp: float = absf(head.find_child("Hasp",true,false).rotation.y)
	var spread: float = absf(head.find_child("Jaw_R",true,false).rotation.y)
	var step := ""
	if spread>.01 and spread<1.38 and pin<-.373:step = "jaws"
	elif spread<.01 and hasp>.01 and hasp<3.47 and pin<-.373:step = "hasp"
	elif spread<.01 and hasp<.01 and pin>-.373 and pin<-.245:step = "pin"
	if step!="" and not seen.has(step):seen.append(step)

func run() -> void:
	game = await boot_workshop()
	var error: String = await game.run_stage("arm_mast")
	expect(error.is_empty(),"standalone stage starts "+error)
	if not error.is_empty():finish("ARM_MAST_INPUT");return
	driver = PlayerDriver.new(game)
	mast = game.equipment.get_equipment("arm_mast")
	game.save.path = "res://verification/mast-%d.json"%OS.get_process_id()
	await frames(6)
	expect(mast!=null and not game.runtime.node("right_arm").visible and game.runtime.node("right_arm").collision_layer==0 and game.runtime.node("arm_cassette").visible,"only the mast in the bay")
	expect(mast.rig.find_children("*","MeshInstance3D",true,false).all(func(node):return node.mesh.get_surface_count()==1),"one surface per mast mesh")
	expect(not game.leg_layout.blockout.groups.right_arm_store.visible and game.leg_layout.blockout.group_pieces.right_arm_store.all(func(piece):return piece.body.collision_layer==0),"right arm store out of play")
	var legacy: Dictionary = mast.HOME.duplicate()
	legacy.empty = true
	mast.apply(legacy)
	await reload_mast("open")
	if await take(mast,"jaws","short pull","Close"):
		await heave(90,10,10)
		await let_go()
		await frames(25)
		expect(mast.phase==0 and mast.kit.live.jaws.p==0,"short stroke springs back")
	if await take(mast,"jaws","close","Close"):
		var seen := []
		await heave(440,24,84,func():check_lock(seen))
		expect(seen==["jaws","hasp","pin"],"jaw closing order "+str(seen))
		await let_go()
		expect(mast.phase==1 and mast.kit.parts.jaws.lamp_state==1,"locked "+str(mast.capture())+" "+mast.blocked_reason)
	await walk_to(21.25,-4.28)
	await walk_to(21.19,-6.78)
	await walk_to(21.05,-6.68)
	for id in ["up","down"]:
		var cap: Vector3 = mast.to_local(mast.kit.grip_point(id))
		for z in [-6.68,-6.78]:
			var eye: Vector3 = mast.to_local(Vector3(21.05,1.63,z))
			var fraction := (1.696-eye.x)/(cap.x-eye.x)
			var sight := eye.lerp(cap,fraction)
			expect(minf(absf(sight.z-1.512),absf(sight.z-1.798))>.022+.09*fraction,"both strands clear "+id+" at "+str(z)+" "+str(sight))
	await refused(mast,"kit:up","Plug both oil hoses in first.","up",true)
	await refused(mast,"kit:down","Haul the arm to the top first.","down",true)
	await obstruction()
	if await take(mast,"chain","raise","Haul"):
		driver.key(KEY_S)
		var link_y: float = mast.rig.chain_buffer[7]
		var feet: Vector3 = game.player.position
		pace = 4
		await travel(150)
		pace = 1
		expect(game.player.position.distance_to(feet)<.01,"haul stands still "+str(game.player.position-feet))
		expect(mast.rig.chain_buffer[7]<link_y and is_equal_approx(mast.rig.chain_buffer[7],mast.rig.weight.position.y+.798),"first link follows the weight")
		expect(absf(mast.rig.tower.find_child("Sheave_R",true,false).rotation.x)>.01 and mast.kit.own.chain.wheel.rotation.z!=0,"both wheels turn")
		expect(mast.height>1.90 and mast.height<2.95 and mast.moving and mast.rig.head.rotation.x>0 and mast.rig.head.rotation.x<PI/2,"tip during haul "+str(mast.height))
		await reload_mast("mid pull",true)
	await haul_to(3.0)
	await reload_mast("first notch")
	await haul_to(4.5)
	await haul_to(7.8)
	await reload_mast("top")
	await haul_to(4.5)
	await haul_to(3.0)
	await haul_to(.99)
	await walk_to(21.18,-4.28)
	await walk_to(21.67,-4.28)
	if await take(mast,"jaws","unlock","Open"):
		var seen := []
		await heave(-440,24,84,func():check_lock(seen))
		expect(seen==["pin","hasp","jaws"],"jaw opening order "+str(seen))
		await let_go()
		expect(mast.phase==0 and mast.kit.parts.jaws.lamp_state==0,"pin out, jaws open")
	await walk_to(21.25,-4.28)
	await walk_to(21.19,-6.78)
	await refused(mast,"kit:chain","Close the jaw handle first.","open jaws",true)
	await walk_to(21.19,-4.28)
	await walk_to(21.19,-3.5)
	await walk_to(24.92,-3.5)
	await walk_to(24.92,-4.81)
	await walk_to(24.54,-5.90)
	expect(absf(game.player.position.y-.51)<.03,"walked up the step")
	for entry in mast.controls():
		var eye: Vector3 = game.camera.global_position
		print("STEP ",entry.kit_id," distance ",eye.distance_to(entry.point)," visible ",game.targeting.can_see(entry.point,entry.allowed,entry.allow_body_hit,.065,eye))
	await walk_to(24.92,-4.81)
	await walk_to(24.92,-3.5)
	expect(game.player.position.y<.08,"walked off the step")
	game.save.delete(game.save.path)
	finish("ARM_MAST_INPUT")
