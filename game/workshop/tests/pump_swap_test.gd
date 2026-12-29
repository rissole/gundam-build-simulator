extends "res://tests/kit/pump_bench.gd"
## The finished copy, then what E is worth on finished work: nothing where its bench keeps it for a
## later step, and a carry where the next step wants it.
const PITCH = "pitch"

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
			await kept()
			await carried()
			await round_trip()
	finish("PUMP_SWAP")

## A pump stays on its stand for the engine: E is neither offered nor refused.
func kept() -> void:
	await aim("workbench, at the finished pump",middle(SECOND),front(station))
	var seen: Dictionary = target()
	var prompt := key_line()
	driver.tap(KEY_E)
	await frames(4)
	expect(str(seen.get("build",""))==SECOND and prompt.is_empty() and toast().is_empty() and at(SECOND)=="station:"+station,
		"a finished pump offers no carry and stays: %s '%s' %s"%[seen.get("build",""),prompt,toast()])

## The pitch actuator goes on to the foot: finished on stand C, E still takes it.
func carried() -> void:
	var error: String = game.automation.suspend_at_station(PITCH,"prep3")
	if error.is_empty():error = Stages.new(game).fill_whole(PITCH)
	await frames(5)
	expect(error.is_empty() and game.build_finished(PITCH),"finish a pitch actuator on a workbench: "+error)
	if not game.build_finished(PITCH):return
	await aim("workbench, at the finished pitch actuator",middle(PITCH),front("prep3"))
	var seen: Dictionary = target()
	var prompt := key_line()
	driver.tap(KEY_E)
	await frames(6)
	expect(str(seen.get("build",""))==PITCH and prompt=="E Carry" and at(PITCH)=="held","a finished pitch actuator offers its carry and comes along: %s '%s' %s %s"%[seen.get("build",""),prompt,at(PITCH),toast()])
	expect(game.automation.suspend_at_station(PITCH,"prep3").is_empty(),"and hangs there again")
	await frames(6)
