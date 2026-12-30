extends "res://tests/arm_lines_test.gd"

func run() -> void:
	await section(0,18,"arm_shells")

func position_for_fit() -> void:
	var j = mast.job
	var slide: bool = j.held and j.supported(j.current()) and j.ops[j.step].verb=="Slide"
	if slide:
		await frames(2)
		expect(game.manual_cue_marker.pointed.is_equal_approx(j.slide_stand()),"clear aisle before Slide")
	await super.position_for_fit()
	if slide:
		expect(game.manual_cue_marker.pointed.is_equal_approx(j.entry().point),"seat from working aisle")
