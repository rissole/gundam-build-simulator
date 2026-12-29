extends "res://tests/arm_mast_input_test.gd"

func run() -> void:
	game = await boot_workshop()
	var error: String = await game.run_stage("arm_mast")
	expect(error.is_empty(),"arm mast starts "+error)
	if not error.is_empty():finish("ARM_CART_INPUT");return
	driver = PlayerDriver.new(game)
	mast = game.equipment.get_equipment("arm_mast")
	game.save.path = "res://verification/cart-%d.json"%OS.get_process_id()
	await frames(5)
	await refused(mast,"kit:jaws","Dock the cart","no ball",true)
	await walk_to(21.23,.43)
	await walk_to(17.74,.43)
	await roll_cart(KEY_W,8.0)
	await reload_mast("halfway")
	await roll_cart(KEY_W,mast.Cart.END)
	if not mast.cart.docked():finish("ARM_CART_INPUT");return
	await reload_mast("docked")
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
		mast.free()
		expect(game.save.load_saved(),"jaw restore")
		mast = game.equipment.get_equipment("arm_mast")
		game.save.place_player()
		expect(is_equal_approx(saved,mast.phase),"same jaw angle")
		await frames(45)
		expect(mast.phase==1,"jaws finish locking")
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
	await haul_to(3.0)
	expect(mast.cart.bone.transform==mast.rig.head.transform,"upright")
	await walk_to(21.19,-3.5)
	await walk_to(22,-1.72)
	await walk_to(23.29,-1.72)
	await roll_cart(KEY_S,0)
	expect(mast.cart.parked(),"back in bay")
	game.save.delete(game.save.path)
	finish("ARM_CART_INPUT")

func roll_cart(key: Key, goal: float) -> void:
	var cart = mast.cart
	if not await take(mast,"bar","cart","Push"):return
	driver.key(key)
	pace = 4
	await travel(560,func():return (cart.travel>=goal if key==KEY_W else cart.travel<=goal) or cart.reason!="")
	pace = 1
	driver.key(key,false)
	await let_go()
	var now: float = cart.travel
	expect(absf(now-goal)<.2,"rolled to "+str(goal)+" actual "+str(now)+" feet "+str(game.player.global_position))
	await frames(3)
	expect(cart.travel==now and cart.grip==0,"bar release brakes")
