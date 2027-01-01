extends "res://tests/kit/stage_section.gd"
## The shopping list met in the middle of things (manual_list.gd; review, 2027-01-01): every pocket full of leftovers,
## and a crane trip begun while it is open. What a machine or a captive seat holds isn't ticked as fetched.
const LEFTOVERS := ["bp-service","bp-strut-keeper","bp-hinge-keeper","bp-strut-pin","bp-hinge-pin","pd-bolt-long","pd-bolt-short","sh-bolt","sh-pin","h-12030"]
var list: RefCounted

func run() -> void:
	if await start("chest"):
		list=game.manual_progress.list
		for kind in LEFTOVERS:game.model.stock_pocket(kind)
		expect(not game.model.pockets.has(""),"supplied: every pocket holds leftovers: %s"%[game.model.pockets])
		await shop()
		await full_pockets()
		await trip_begun()
	var passed: bool=checks.size()>1 and checks.all(func(check):return check.passed)
	print("MANUAL_LIST_CHEST ","PASS " if passed else "FAIL ",checks.size()," checks")
	quit(0 if passed else 1)

func shop() -> void:
	list.on=true;game.manual_progress.refresh();game.manual_progress.updated.emit();await frames(6)
func lit() -> Array:return game.manual_placement_guidance.sources.map(func(source):return source.get("bin",source.get("bench","")))
func header() -> String:return game.hud.step_panel.step_number.text
func controls() -> int:return game.manual_control_guidance._cued.size()

func full_pockets() -> void:
	var kinds: Array=list.missing();var presses:=0
	expect(kinds.size()>1 and header()=="PARTS","the chapter opens with its parts: %s"%[kinds])
	expect(lit().size()==kinds.size() and kinds.all(func(kind):return kind in lit()),"every drawer glows with the pockets full: %s"%[lit()])
	# E at a drawer, pressed at whichever glows first.
	while not list.missing().is_empty() and presses<kinds.size()*3:
		game.components.collect(lit()[0]);presses+=1;await frames(4)
	expect(presses==kinds.size() and kinds.all(func(kind):return game.model.pockets.has(kind)),"one press a drawer, and none puts back another on the list: %d for %d"%[presses,kinds.size()])
	expect(header().begins_with("STEP 1 OF") and controls()>0,"then the first step shows and its control glows: %s, %d"%[header(),controls()])
	var captive: Array=game.model.items.values().filter(func(item):return str(item.location).begins_with("support:captive"))
	expect(captive.size()>0 and captive.all(func(item):return not list._fetched(str(item.location))),"%d parts in captive seats aren't the player's"%captive.size())

func trip_begun() -> void:
	game.model.clear_pocket();await shop()
	expect(header()=="PARTS" and controls()==0,"a stack put back opens the list again: "+header())
	var error: String=stages._carry("chest_base","chest_lift_bed","crane_rigging");await shop()
	expect(error.is_empty() and game.model.assemblies.chest_base.location=="support:crane_rigging","supplied: the chest hangs from the crane "+error)
	expect(header().begins_with("STEP 1 OF") and controls()>0 and lit().is_empty(),"its trip ends the list, and the crane's control glows: %s, %d, %s"%[header(),controls(),lit()])
