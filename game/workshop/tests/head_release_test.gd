extends "res://tests/kit/harness.gd"

func _initialize() -> void:call_deferred("run")

func run() -> void:
	var game := await boot_workshop()
	var stages = preload("res://scripts/build_stages.gd").new(game)
	var sequence: Array = stages.stages()
	expect(sequence.slice(sequence.find("head_eye"),sequence.find("head_range")+1)==["head_eye","head_arms","head_range"],"Head arms connects eye and finder")
	var chapters: Array = game.manual_progress._data.chapters
	var arms: Dictionary = chapters.filter(func(c):return c.id=="head_arms")[0]
	expect(arms.steps.size()==20 and arms.after==["head_eye"] and chapters.filter(func(c):return c.id=="head_range")[0].after==["head_arms"],"Twenty pages before Range finder")
	var frame: Dictionary = game.runtime.definition("head_frame")
	expect(frame.manual.size()==42 and frame.manual.back().title=="Brow arms" and frame.milestones.ready.size()==frame.slots.size(),"Brow arms finishes the stand")
	expect(frame.manual[36].goal=="Push both side beams in.","Side beams names both moving parts")
	expect(frame.manual[40].goal=="Wind in the ring posts and fit the seats.","Ring posts only asks for turns on the posts")
	var data: Dictionary = game.save.snapshot()
	var old: Dictionary = data.model
	for page in frame.manual.slice(22):
		for uid in page.slots:
			old.items.erase(uid)
			old.assemblies.head_frame.slots.erase(uid)
	var path := "user://head-release-%d.json"%OS.get_process_id()
	var Save = preload("res://scripts/workshop_save.gd")
	var slot = Save.new(game,path)
	expect(slot.write(data).is_empty() and slot.load_saved(),"A Keepers save gains all head stock")
	Save.delete(path)
	expect(game.bins.has("hd-571") and game.bins.has("hd-591-l") and not game.bins.has("hd-578-r"),"Arm shelves and supported side beams")
	expect(game.model.integrity_errors().is_empty(),"Head inventory restored once")
	game.free()
	var passed := checks.all(func(check):return check.passed)
	print("HEAD_RELEASE ","PASS " if passed else "FAIL ",checks.size()," checks")
	quit(0 if passed else 1)
