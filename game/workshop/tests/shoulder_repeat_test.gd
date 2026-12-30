extends "res://tests/shoulder_hang_test.gd"

func run() -> void:
	await prepare(0)
	for k in [1,2]:
		var state: Dictionary = mast.motor.HOME.duplicate()
		state.copy = k
		if k==1:mast.motor.restore(state)
		driver.stage_pose("vise",Vector3(18.45,.04,-2.04))
		await frames(3)
		expect(mast.motor.copy==k and mast.motor.count==0,"fresh block")
		if not await fit():break
		expect(mast.motor.offer() and mast.guide.lit.size()==2,"build or swap")
		if k==1:
			await reload_mast("bare block")
			if not await fit():break
			expect(not mast.motor.offer(),"continue the loose build")
			state.count = 109
			mast.motor.restore(state)
			await frames(3)
			for i in 3:
				if not await fit():break
			expect(mast.motor.hanging(),"manual repeat needs no first run")
			state.count = 1
			mast.motor.restore(state)
			await frames(3)
		if not await press(mast,"swap:motor","Finished motor","Swap"):break
		expect(mast.motor.hanging() and mast.motor.count==112,"finished copy")
		if not await hang_motor(k):break
	expect(mast.motor.done() and game.manual_progress.complete(),"three motors hung")
	if mast.motor.done():
		await reload_mast("three motors")
		for k in 3:
			var hang = mast.motor.hang
			expect(hang.stays[k].is_visible_in_tree(),"fixed eye restrained")
			for i in 112:
				var item = hang.sets[k][i]
				expect(item.visible and item.transform.is_equal_approx(hang.pose(k,i,0)) and item.name==mast.motor.rows[i].ids[k],item.name+" mounted")
	game.save.delete(game.save.path)
	finish("SHOULDER_REPEAT")
