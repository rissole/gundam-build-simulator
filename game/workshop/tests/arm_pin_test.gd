extends "res://tests/arm_ram_repeat_test.gd"

func pin_centres() -> void:
	var j = mast.job
	var extensions := []
	for i in 2:
		var top: Vector3 = j.rows[46*i+8].mesh.global_transform*j.HEAD
		var low: Vector3 = j.rows[46*i+41].mesh.global_transform*j.EYE
		var upper: Vector3 = mast.cart.bone.global_transform*(j.HEAD-Vector3.RIGHT*.64*i)
		var lower: Vector3 = j.links.global_transform*(j.EYE-Vector3.RIGHT*.64*i)
		expect(upper.distance_to(top)<.00001 and lower.distance_to(low)<.00001,"both eyes stay on pins")
		var axis: Vector3 = j.rows[46*i+5].mesh.global_basis*(j.EYE-j.HEAD).normalized()
		expect(axis.dot((low-top).normalized())>.99999,"rod in bore")
		extensions.append(top.distance_to(low))
	expect(absf(extensions[0]-extensions[1])<.00001 and extensions[0]>1.18 and extensions[0]<1.904,"equal stroke")

func run() -> void:
	await second()
	if await press(mast,"swap:ram","second ram","Swap"):
		expect(mast.job.step==51,"block sockets still loose")
		while mast.job.step<62:
			if mast.job.step>=54:
				expect(mast.job.straps.all(func(t):return t.visible),"supported through pin locks")
			if not await fit(mast.job.step in [53,54,58]):break
	expect(mast.job.step==62 and mast.guide.cue=="done","four pins locked")
	if mast.job.step==62:
		await stand(1.65,.35)
		pin_centres()
		for sense in [-1,1]:
			if not await take(mast,"elbow","dry trial","Turn"):break
			for i in 6:
				await turn(mast,"elbow",sense*.5,24)
				pin_centres()
			await let_go()
			if sense<0:
				expect(mast.job.bend>.04,"wheel drives both rods")
				await reload_mast("dry bend")
				pin_centres()
		expect(mast.job.bend<.005,"back to straight")
	game.save.delete(game.save.path)
	finish("ARM_PIN")
