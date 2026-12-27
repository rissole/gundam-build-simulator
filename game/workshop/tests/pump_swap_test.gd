extends "res://tests/kit/pump_bench.gd"

func run() -> void:
	await begin()
	await supply_before(14)
	if await hung(SECOND):
		var entries: Array = drive._entries(SECOND,"swap")
		expect(entries.size()==1,"offer the finished second pump")
		if not entries.is_empty():
			await aim("finished copy",entries[0].point,front(station))
			expect(aimed("equipment","action","swap:"+SECOND),"aim at the offered pump: "+told()+" "+shown())
			driver.tap(KEY_E)
			await frames(6)
			expect(game.model.milestone(SECOND,"ready") and game.model.integrity_errors().is_empty(),"swap consumes the second kit once: "+toast())
			await round_trip()
	finish("PUMP_SWAP")
