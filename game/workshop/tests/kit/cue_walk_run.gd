extends "res://tests/kit/stage_section.gd"
## Runs the cue walk (cue_walk.gd) over CUE_STAGES (comma-separated stage ids, in
## build order) and prints its table (CUE), its faults (NOCUE) and what it never
## reached (SKIPPED pages, MISSED objectives). Not a suite yet: packet F10.
const Walk=preload("res://tests/kit/cue_walk.gd")
func run() -> void:
	var names: Array=Array(OS.get_environment("CUE_STAGES").split(","))
	var t:=Time.get_ticks_msec()
	await start(names[0])
	print("BOOT ",Time.get_ticks_msec()-t)
	var walk=Walk.new(game);stages.observer=walk
	var from: Dictionary=walk.states()
	for stage in names:
		t=Time.get_ticks_msec()
		var error: String=stages.complete(stage)
		print("STAGE ",stage," ",error," ",Time.get_ticks_msec()-t," ms")
		await frames(3)
	walk.sync()
	print("SKIPPED ",", ".join(walk.skipped(from)));print("MISSED ",", ".join(walk.missed()))
	for line in walk.table():print(line)
	for line in walk.faults:print("NOCUE ",line)
	print("CLOCK ",walk.clock)
	quit()
