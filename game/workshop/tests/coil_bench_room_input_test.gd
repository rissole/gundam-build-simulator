extends "res://tests/kit/core_bench_input.gd"
## Room on the workbenches, by real input (F10, 2026-12-25: with the benches in use
## the coil's strip and the last lead lit nothing, or a stand in the locked
## orientation room). A coil's strip needs its bench's other stand: the cap there
## glows, then its place on the waiting rack, then the strip's shelf. With every
## stand taken, a finished build glows before the last lead, then the stand it leaves.
const COIL = "core_coil_1"
const CAP = "core_cap"
const LAST = "core_lead_4"
const OTHERS = {"prep3":"core_coil_1","prep":"core_coil_2","prep2":"core_coil_3","prep4":"core_coil_4","prep7":"core_lead_1","prep8":"core_lead_2","prep9":"core_lead_3","prep10":"core_cap"}

func _initialize() -> void:call_deferred("run")

func run() -> void:
	await begin()
	for station in ["prep5","prep6"]:expect(not game.stations[station].is_visible_in_tree() and not game.station_accepts(station,COIL),station+" is in the locked room and takes nothing")
	await reel_stand()
	await full_benches()
	finish("COIL_BENCH_ROOM_INPUT")

func reel_stand() -> void:
	await supply(CAP,"prep4",1)
	await supply(COIL,"prep3",2)
	await lit(CAP,"the strip's reel needs its stand")
	await lift(CAP)
	await set_on_rack(CAP)
	await frames(4)
	var sources: Array = game.manual_placement_guidance.sources
	expect(sources.size() == 1 and sources[0].get("bin","") == "pc-307","then the strip's shelf glows "+str(goals()))
	await fit(COIL,page_slots(COIL,2)[0])

func full_benches() -> void:
	winder._set_turns(COIL,"inner",winder.TURNS)
	for station in OTHERS:await supply(OTHERS[station],station,game.runtime.definition(OTHERS[station]).manual.size())
	expect(OTHERS.values().all(func(build):return winder.finished(build)) and str(game.manual_progress.tracked().owner) == LAST,"setup: eight finished builds on the eight stands, the last lead still to hang")
	await frames(4)
	var first: String = goals()[0]
	expect(first in OTHERS.values(),"a build on a stand is asked for first: "+first)
	await lit(first,"no stand is free")
	var station := at(first).trim_prefix("station:")
	await lift(first)
	await set_on_rack(first)
	await lit(LAST,"a stand is free")
	await take_home(LAST)
	expect(goals() == [station],"the lead in hand: the freed stand glows "+str(goals()))
	await hang(LAST,station)

func goals() -> Array:return game.manual_placement_guidance.placements().map(func(goal):return goal.get("station",goal.get("pickup",goal.get("sid",""))))

## `build` glows where it is, and nothing else.
func lit(build: String, why: String) -> void:
	await frames(4)
	var guidance: Node = game.manual_placement_guidance
	var shown_builds: Array = guidance.sources.map(func(found):return found.get("pickup",found.get("bin",""))) if not guidance.sources.is_empty() else goals()
	expect(shown_builds == [build] and (guidance.assembly_ghost.visible or target().get("build","") == build),"%s: %s glows %s"%[why,build,str(shown_builds)])
