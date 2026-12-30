extends "res://tests/arm_ring_post_test.gd"

func run() -> void:
	await prepare_ring(120)
	while mast.ring.step<140:
		if not await fit():break
	expect(mast.ring.step==140 and mast.guide.cue=="raise","five locks and edge")
	if mast.ring.step==140:
		driver.stage_pose("chain",mast.STAND)
		await frames(4)
		if await take(mast,"chain","chain","Haul"):
			driver.key(KEY_S)
			await travel(180,func():return mast.height>3.37 or mast.blocked_reason!="")
			expect(mast.height>3.37 and mast.height<4.5,"lift partway "+mast.blocked_reason)
			await reload_mast("lift",true)
			await haul_to(4.5)
			await reload_mast("raised")
			expect(game.manual_progress.complete() and mast.height==4.5,"lower bone height")
			for i in 120:
				var r: Dictionary = mast.ring.rows[i]
				expect(r.mesh.is_visible_in_tree() and r.mesh.transform.is_equal_approx(mast.cart.bone.global_transform),r.uid+" on mast")
			for k in 3:
				var h = mast.motor.hang
				expect(h.stays[k].visible and h.sets[k][0].transform.is_equal_approx(h.pose(k,0,0)),"motor up")
	game.save.delete(game.save.path)
	finish("ARM_RING_CAP")
