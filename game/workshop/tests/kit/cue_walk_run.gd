extends "res://tests/kit/stage_section.gd"
## Runs the manual walk (manual_walk.gd) over CUE_STAGES (comma-separated stage ids),
## each from its own staged save, and prints its table (CUE) and faults (NOCUE).
const Walk=preload("res://tests/kit/manual_walk.gd")
func run() -> void:
	for stage in OS.get_environment("CUE_STAGES").split(","):
		await start(stage)
		var t:=Time.get_ticks_msec()
		var walk=Walk.new(game)
		await walk.walk(stage)
		for line in walk.table():print(line)
		for line in walk.faults:print("NOCUE ",line)
		print("STAGE ",stage," pages ",walk._steps().size()," objectives ",walk.rows.size()," faults ",walk.faults.size()," ",Time.get_ticks_msec()-t," ms")
		game.free();game=null
	quit()
