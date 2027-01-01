extends "res://tests/kit/stage_section.gd"
## The shopping list of work that stands on a rig, with no workbench to bring parts to (manual_list.gd; review,
## 2027-01-01): a hand part taken from its shelf has somewhere to go, and a washer a captive seat holds isn't ticked.
var list: RefCounted

func run() -> void:
	if await start("foot"):
		list=game.manual_progress.list
		list.on=true;game.manual_progress.refresh();game.manual_progress.updated.emit();await frames(6)
		await carry()
	var passed: bool=checks.size()>1 and checks.all(func(check):return check.passed)
	print("MANUAL_LIST_FOOT ","PASS " if passed else "FAIL ",checks.size()," checks")
	quit(0 if passed else 1)

func lit() -> Array:return game.manual_placement_guidance.sources
func row_of(kind: String) -> Dictionary:
	for row in list.rows():
		if row.kind==kind:return row
	return {}

func carry() -> void:
	var step: Dictionary=game.manual_progress.tracked()
	expect(game.manual_placement_guidance.work_station(game.model.top_level(step.owner)).is_empty(),"the work has no workbench")
	for row in list.rows():
		if list._pocket(row.kind):game.components.collect(row.kind)
	await frames(6)
	var bulky: Array=list.missing()
	expect(bulky.size()>1 and bulky.size()<=list.HANDS and lit().size()==bulky.size(),"the hand parts are left, and glow: %s"%[bulky])
	for kind in bulky:
		while row_of(kind).get("have",0)<row_of(kind).get("need",0):
			game.components.collect(kind);await frames(6)
			if list.rows().is_empty():break
			var place: Dictionary=list.place_of(kind);var at: Vector3=game.components.slot_point(place.owner,place.sid)
			expect(row_of(kind).held and lit().size()==1 and lit()[0].point.is_equal_approx(at),kind+" in the hands: its place on the work is where to bring it: %s"%[lit().map(func(source):return source.get("bench",""))])
			expect(game.manual_cue_marker.visible and str(game.manual_cue_marker.pointed).length()>0,"and the arrow leads there: %s"%[game.manual_cue_marker.pointed])
			game.components.drop();await frames(6)
	if not game.model.held_item().is_empty():game.components.drop();await frames(6)
	expect(list.rows().is_empty() and game.hud.step_panel.step_number.text.begins_with("STEP 1 OF"),"all down by the work, the first step shows: "+game.hud.step_panel.step_number.text)
	var next: Array=lit().map(func(source):return source.get("loose",source.get("bin","")))
	expect(next.size()>0 and lit()[0].has("loose"),"and the first part glows where it was put down: %s"%[next])
