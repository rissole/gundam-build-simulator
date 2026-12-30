extends "res://tests/arm_joint_test.gd"

func run() -> void:
	await start_job("arm_rams")
	var s: Dictionary = mast.capture()
	s.job.step = 26
	mast.apply(s)
	await frames(4)
	var j = mast.job
	expect(j.rows[5].mesh.global_transform.is_equal_approx(j.bench()),"ram rests on bench before hooking")
	await position_for_fit()
	if await press(mast,"fit","hook"):
		await stand(1.31,-.78)
		if await approach(mast,"fit","stand in the new crossing"):
			driver.key(KEY_E)
			await frames(3)
			motion(Vector2.UP*530)
			await travel(340,func():return j.blocked or j.step!=26)
			await let_go()
			expect(j.blocked and mast.action_error("fit")=="Path blocked","brakes before player")
			var brake: float = j.stroke
			await frames(8)
			expect(brake==j.stroke and brake>.3 and brake<.75,"braked on crossing")
			await position_for_fit()
			expect(not j.blocked,"clear to resume")
			if await approach(mast,"fit","resume from clear stance"):
				driver.key(KEY_E)
				await frames(3)
				motion(Vector2.UP*530)
				await travel(300,func():return j.step!=26)
				await let_go()
	expect(j.step==27 and j.stays[0].visible,"mast carries inner ram")
	game.save.delete(game.save.path)
	finish("ARM_RAM_GUARD")
