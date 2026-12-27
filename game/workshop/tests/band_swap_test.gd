extends "res://tests/kit/band_bench.gd"

func run() -> void:
	await begin()
	await supply_pages_before(5)
	if await hung(SECOND):
		var choices: Array = handle.controls().filter(func(entry):return entry.action=="swap:"+SECOND)
		expect(choices.size()==1,"offer the finished band on its bare strap")
		if not choices.is_empty():
			var point: Vector3 = choices[0].point
			await aim("finished copy",point,Vector3(point.x,.025,float(bench.z1)+.65))
			expect(aimed("equipment","action","swap:"+SECOND),"aim at the offered copy "+told()+" "+shown())
			driver.tap(KEY_E)
			await frames(3)
			expect(game.model.milestone(SECOND,"ready") and game.model.integrity_errors().is_empty(),"the swap consumes the second kit once "+toast())
			await round_trip()
	finish("BAND_SWAP")
