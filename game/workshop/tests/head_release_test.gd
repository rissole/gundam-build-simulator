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
	expect(frame.manual.size()==65 and frame.manual[41].title=="Brow arms" and frame.manual[51].title=="Brow" and frame.manual.back().title=="Mast up" and frame.milestones.ready.size()==frame.slots.size(),"Brow finishes the skull")
	expect(sequence.slice(sequence.find("head_range"),sequence.find("arm_finger")+1)==["head_range","head_skull","head_second","head_bridge","arm_finger"],"Skull follows the finder")
	var skull: Dictionary = chapters.filter(func(c):return c.id=="head_skull")[0]
	expect(skull.steps.size()==10 and skull.after==["head_range"],"Ten skull pages")
	expect(frame.manual[36].goal=="Push both side beams in.","Side beams names both moving parts")
	expect(frame.manual[40].goal=="Wind in the ring posts and fit the seats.","Ring posts only asks for turns on the posts")
	expect(game.bins.has("hd-571") and game.bins.has("hd-591-l") and not game.bins.has("hd-578-r"),"Arm shelves and supported side beams")
	expect(game.model.integrity_errors().is_empty(),"Head inventory intact")
	game.free()
	var passed := checks.all(func(check):return check.passed)
	print("HEAD_RELEASE ","PASS " if passed else "FAIL ",checks.size()," checks")
	quit(0 if passed else 1)
