extends "res://tests/kit/band_bench.gd"
## Walk WB1 from the strap shelf to Workbench 1 while the first pinned band
## stands on Workbench 2. No staging along the way or moving the load by hand.

func run() -> void:
	await begin()
	await supply_pages_before(5)
	work_on(SECOND)
	await carry()
	finish("BAND_CARRY")

func carry() -> void:
	var bin: Node3D = game.bins["bp-301"]
	await aim("end shelf of aisle 2",game.storage.aim_point(bin),Vector3(6.125,.025,-19.58))
	expect(aimed("assembly","build",SECOND),"aim at the remaining bare strap "+told())
	driver.tap(KEY_E)
	await frames(6)
	if at(SECOND)!="held":
		expect(false,"lift the strap for the walk "+toast())
		return
	var body: WorkshopPart = game.bodies[SECOND]
	var dest: Vector3 = game.stations[station].global_position
	for leg in [Vector3(6.125,0,.50),Vector3(17.32,0,.50),Vector3(17.32,0,5.02),Vector3(17.62,0,5.02),
		Vector3(17.62,0,6.55),Vector3(dest.x,0,6.55)]:
		if not await driver.walk(leg,530,.08,4):
			expect(false,"walk to "+str(leg)+", reached "+str(game.player.global_position)+" "+toast())
			return
		await caught_up(body)
		expect(at(SECOND)=="held" and body.global_position.distance_to(body.carry_target)<.04,
			"carry at "+str(leg)+" strap "+str(body.global_position)+" target "+str(body.carry_target)+" "+toast())
	driver.look(dest)
	await caught_up(body)
	expect(aimed("prep","station",station),"aim at the empty long hold "+told())
	click()
	await frames(3)
	expect(at(SECOND)=="station:"+station and at(BAND)=="station:bench_2_span","arrive at both supports "+told()+" "+toast())
	# Choosing to build the second copy uses the last loose strap, and
	# thereafter no finished copy is offered over the player's partial work.
	var other: String = game.runtime.definition(SECOND).manual[0].slots[0]
	if await taken(other):
		var fitted_sid := await fitted([other],"Eight shoes")
		expect(fitted_sid==other and not handle._offer(SECOND) and game.model.count_at("bp-301","bin")==0,"fit the fourth strap by hand and retire Swap")
