extends "res://tests/kit/stage_section.gd"
## The shopping list of work that stands on a rig (manual_list.gd): it asks for nothing the hands would have to put
## down on the floor (user, 2027-01-01: "undo it"). With the pockets filled, one hand part glows, with its step.
var list: RefCounted

func run() -> void:
	if await start("foot"):
		list=game.manual_progress.list
		list.on=true;game.manual_progress.refresh();game.manual_progress.updated.emit();await frames(6)
		await fetch()
	var passed: bool=checks.size()>1 and checks.all(func(check):return check.passed)
	print("MANUAL_LIST_FOOT ","PASS " if passed else "FAIL ",checks.size()," checks")
	quit(0 if passed else 1)

func by_hand(kinds: Array) -> Array:return kinds.filter(func(kind):return game.model.definitions.parts[kind].carry_class!="pocket")
func lit() -> Array:return game.manual_placement_guidance.sources.map(func(source):return source.get("bin",""))

func fetch() -> void:
	var kinds: Array=list.rows().map(func(row):return row.kind)
	expect(kinds.size()>1 and lit()==kinds and by_hand(kinds).is_empty(),"the list is pocket parts alone, and their drawers glow: %s, %s"%[kinds,lit()])
	for row in list.rows():
		while game.model.count_at(row.kind,"pocket")<row.need:
			if int(game.model.stock_pocket(row.kind).get("taken",0))<=0:break
	await frames(6)
	expect(list.rows().is_empty() and game.hud.step_panel.step_number.text.begins_with("STEP 1 OF"),"the first step shows: "+game.hud.step_panel.step_number.text)
	var hand:=by_hand(lit())
	expect(hand.size()==1,"one part for the hands glows: %s"%[lit()])
	if hand.is_empty():return
	game.components.collect(hand[0]);await frames(6)
	expect(by_hand(lit()).is_empty() and not game.manual_placement_guidance.placements().is_empty(),"in the hands, its place on the work glows and no other shelf: %s"%[lit()])
