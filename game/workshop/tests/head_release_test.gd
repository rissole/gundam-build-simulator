extends "res://tests/kit/harness.gd"

func _initialize() -> void:call_deferred("run")

func run() -> void:
	var game := await boot_workshop("",8,{"include_head_arms":false})
	var stages = preload("res://scripts/build_stages.gd").new(game)
	var sequence: Array = stages.stages()
	expect("head_arms" not in sequence and sequence[sequence.find("head_eye")+1]=="head_range","Range finder follows the eye")
	var chapters: Array = game.manual_progress._data.chapters
	expect(chapters.all(func(c):return c.id!="head_arms") and chapters.filter(func(c):return c.id=="head_range")[0].after==["head_eye"],"The manual skips the top")
	var frame: Dictionary = game.runtime.definition("head_frame")
	expect(frame.manual.size()==22 and frame.milestones.ready==frame.milestones.signals and frame.strokes.keys().back()=="draw","The stand finishes at Keepers")
	var absent := []
	var stock = preload("res://scripts/core_parts.gd")
	for page in stock.data(stock.EYE).order.slice(38,49):
		for uid in page.slots:
			if game.model.items.has(uid) or frame.slots.has(uid):absent.append(uid)
	expect(absent.is_empty() and not game.bins.has("hd-571") and not game.bins.has("hd-541") and game.bins.has("hd-514"),"Only released head stock stands in the hall "+str(absent.slice(0,3)))
	game.free()
	var passed := checks.all(func(c):return c.passed)
	print("HEAD_RELEASE ","PASS " if passed else "FAIL ",checks.size()," checks")
	quit(0 if passed else 1)
