extends "res://tests/kit/harness.gd"
## Layout limits for any stage (tests/kit/layout_limits.gd's method): islands,
## narrow gaps and each gap's two sides. LAYOUT_STAGE picks the stage ("" is
## the fresh boot workshop_smoke_test measures); LAYOUT_DUMP, when set, names a
## JSON file for the walk-band rectangles, for top-down plans. Headless:
##   LAYOUT_STAGE=right_leg_build ./play.command --headless --script tools/layout_limits_report.gd
const Limits = preload("res://tests/kit/layout_limits.gd")

func _initialize() -> void:run.call_deferred()

func run() -> void:
	var stage: String = OS.get_environment("LAYOUT_STAGE")
	var game: Node = await boot_workshop(stage)
	await frames(4)
	var rects: Array = Limits.obstacles(game)
	var result: Dictionary = Limits.measure(rects)
	print("LAYOUT_LIMITS %s: %d islands, %d narrow gaps (%d obstacles)"%[stage if not stage.is_empty() else "fresh",result.islands,result.gaps.size(),rects.size()])
	for g in result.gaps:print("  %.2f m  %s | %s  at %s"%[g.d,g.a,g.b,str(g.at)])
	var path: String = OS.get_environment("LAYOUT_DUMP")
	if not path.is_empty():
		var file := FileAccess.open(path,FileAccess.WRITE)
		file.store_string(JSON.stringify({"stage":stage,"islands":result.islands,"gaps":result.gaps,"rects":rects.map(func(r):return {"rect":r.rect,"name":r.name,"body":r.body})}))
		file.close()
	game.free()
	quit(0)
