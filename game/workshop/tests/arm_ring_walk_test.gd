extends "res://tests/arm_ring_post_test.gd"

func walk(flank: int, interrupt: bool) -> bool:
	var w = mast.ring.walk
	var n: int = mast.ring.step
	var back := n==72
	var key := KEY_S if back else KEY_W
	driver.stage_pose("grip",w.feet(w.angle,flank)+Vector3.UP*.04)
	await frames(4)
	if not await take(mast,"walk","bar"):return false
	var wrong := KEY_W if back else KEY_S
	driver.key(wrong)
	await frames(4)
	expect(w.reason=="Other way" and w.speed==0,"stop refuses wrong way")
	driver.key(wrong,false)
	driver.key(key)
	if interrupt:
		await frames(110)
		driver.key(key,false)
		await let_go()
		expect(w.angle>0 and w.angle<60,"part way "+str(w.angle)+" "+w.reason)
		await reload_mast("capstan")
		w = mast.ring.walk
		if not await take(mast,"walk","bar again"):return false
		driver.key(key)
	await travel(300,func():return mast.ring.step!=n or w.reason=="Path blocked")
	driver.key(key,false)
	await let_go()
	expect(mast.ring.step==n+1,"walk stop "+str(w.angle)+" feet "+str(game.player.global_position))
	return mast.ring.step==n+1

func run() -> void:
	await prepare_ring(45)
	while mast.ring.step<70:
		if not await fit():break
	expect(mast.ring.step==70,"rim closed and bar inserted")
	if mast.ring.step==70:
		for side in [1,-1]:
			if side==-1:mast.ring.restore({"step":70,"held":false,"angle":-20.0,"stroke":0.0})
			if not await walk(side,side==1):break
			if not await fit():break
			if not await walk(side,false):break
			expect(mast.ring.rows[16].mesh.transform.is_equal_approx(mast.cart.bone.global_transform),"peg down")
	if mast.ring.step==73:
		await fit()
		expect(mast.ring.walk.bar.global_transform.is_equal_approx(mast.ring.walk.hook),"bar on hook")
	expect(mast.ring.step==74,"both walks complete")
	game.save.delete(game.save.path)
	finish("ARM_RING_WALK")
