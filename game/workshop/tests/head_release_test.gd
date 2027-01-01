extends "res://tests/kit/harness.gd"

const Stages = preload("res://scripts/build_stages.gd")
const Recipes = preload("res://tests/kit/stage_recipes.gd")

func _initialize() -> void:call_deferred("run")

func run() -> void:
	var game := await boot_workshop()
	var stages = Stages.new(game)
	var sequence: Array = stages.stages()
	expect(sequence.slice(sequence.find("head_eye"),sequence.find("head_range")+1)==["head_eye","head_arms","head_range"],"Head arms connects eye and finder")
	var chapters := {}
	for entry in game.manual_progress._data.chapters:chapters[entry.id] = entry
	var arms: Dictionary = chapters.head_arms
	expect(arms.steps.size()==20 and arms.after==["head_eye"] and chapters.head_range.after==["head_arms"],"Twenty pages before Range finder")
	var frame: Dictionary = game.runtime.definition("head_frame")
	expect(frame.manual[41].title=="Brow arms" and frame.manual[51].title=="Brow" and frame.manual[64].title=="Mast up","Brow arms, skull and mast boundaries")
	var order := ["head_range","head_skull","head_second","head_bridge","head_power","head_face","head_crest","arm_finger"]
	expect(sequence.slice(sequence.find("head_range"),sequence.find("arm_finger")+1)==order,"Power, face and crest finish the head before the finger")
	for i in range(1,order.size()):
		var chapter: Dictionary = chapters[order[i]]
		expect(chapter.after==[order[i-1]],chapter.title+" follows "+order[i-1])
	var next := 0
	for id in Stages.HEAD_PAGES:
		var span: Vector2i = Stages.HEAD_PAGES[id]
		var steps: Array = chapters[id].steps
		var matches := span.x==next
		for step in steps:
			matches = matches and step[0]=="head_frame" and int(step[1])==next
			next += 1
		expect(matches and next==span.y,id+" supplies exactly its chapter")
	expect(next==frame.manual.size() and frame.manual.back().title=="Yoke" and frame.milestones.ready.size()==frame.slots.size(),"The yoke ends the head build with every seat accounted for")
	expect(frame.manual[Recipes.head_page("head_power_p3")].title=="Power","Head power save starts at the plug test")
	expect(chapters.head_skull.steps.size()==10,"Ten skull pages")
	expect(frame.manual[36].goal=="Push both side beams in.","Side beams names both moving parts")
	expect(frame.manual[40].goal=="Wind in the ring posts and fit the seats.","Ring posts only asks for turns on the posts")
	expect(game.bins.has("hd-571") and game.bins.has("hd-591-l") and not game.bins.has("hd-578-r"),"Arm shelves and supported side beams")
	expect(game.model.integrity_errors().is_empty(),"Head inventory intact")
	game.free()
	var passed := checks.all(func(check):return check.passed)
	print("HEAD_RELEASE ","PASS " if passed else "FAIL ",checks.size()," checks")
	quit(0 if passed else 1)
