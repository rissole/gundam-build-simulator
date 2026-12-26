extends "res://tests/kit/bed_input.gd"
## The hand-built pages of the chest's base, by real input from the floor round the raised
## chest lift: every piece from its shelf or drawer into its place. What the crane, the
## hoist and the trolley bring is supplied here; their own tests bring it.
const BASE := "chest_base"
const BED := "chest_lift_bed"
## Pages this test builds by hand.
var pages := ["Key blocks","Key block screws","Dovetail screws","Shear keys"]

func _initialize() -> void:call_deferred("run")

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("chest_base"))
	expect(game.model.transfer_supported_assembly(BASE,at(BASE).trim_prefix("support:"),BED).is_empty(),"the first beam lies on the lift")
	var manual: Array = game.runtime.definition(BASE).manual
	var first := manual.find_custom(func(page):return page.title in pages)
	var last := manual.map(func(page):return page.title).rfind_custom(func(title):return title in pages)
	# Build the earlier pages in a single update. All the hardware and target
	# checks in this section still go through normal input.
	var supplied: Array = []
	for page in first:supplied.append_array(manual[page].slots)
	if not supplied.is_empty():Staging.fill(game,BASE,supplied);await frames(6)
	for page in range(first,last+1):
		if manual[page].title not in pages:
			if not manual[page].slots.is_empty():Staging.fill(game,BASE,manual[page].slots);await frames(6)
			continue
		for sid in manual[page].slots:
			if game.components.mover(BASE,sid) != null:Staging.fill(game,BASE,[sid]);await frames(6)
			else:await put(BASE,sid)
			if not filled(BASE,sid):finish(named());return
		expect(page_done(BASE,page),manual[page].title+" is done")
	await undone()
	finish(named())

func named() -> String:return "CHEST_BASE_HAND_INPUT"

## Z takes the last piece off again, and it goes back in.
func undone() -> void:
	var last: String = game.model.assemblies[BASE].history.back().slot
	# Built to its end it has no open connection to aim at: then the base itself offers Z.
	var whole: bool = game.model.milestone(BASE,"ready")
	expect(await aim_from_floor("round the lift, at the last piece",func():return game.components.slot_point(BASE,last),func():return key_line().contains("Z Undo") if whole else target().get("owner","") == BASE),"the last piece offers Z "+shown()+" "+key_line())
	driver.tap(KEY_Z);await frames(4)
	expect(not filled(BASE,last),"Z takes it off: "+toast())
	await put(BASE,last)

## A ring of standing places round the lift's frame, nearest the point first.
func floors(point: Vector3) -> Array:
	var found: Array = []
	var middle: Vector3 = game.equipment.get_equipment("chest_lift").global_position
	# Straight in front of it too, as one stands before a window.
	for out in [.45,.7,1.0]:
		for x in [-1.03-out,-.8,-.4,0.0,.4,.8,1.03+out,point.x-middle.x]:
			for z in [-.75-out,-.5,-.25,0.0,.25,.5,.75+out,point.z-middle.z]:
				if absf(x) > 1.03 or absf(z) > .75:found.append(Vector3(middle.x+x,.05,middle.z+z))
	found.sort_custom(func(a,b):return a.distance_squared_to(point) < b.distance_squared_to(point))
	return found
