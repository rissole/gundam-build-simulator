extends "res://tests/rear_up_ride_test.gd"
## Both finished knee cylinders carried into the leg (author_knee_cylinders.py). Supplied: the
## leg rear up with its four knee brackets on, and each cylinder built on a workbench
## (knee_cylinder_bench_test does that by hand). By real input from the walkways at LOW: up the
## stair with the cylinder in both hands, dropped into its brackets, then both eye pins, their
## keepers, washers and bolts. Pinned at neither end or one, it holds the leg where it is.
const FIT={"outer":["knee_1","r"],"inner":["knee_2","l"]}
const HARDWARE=[["pin","lg-p95280"],["keeper","lg-k95"],["washer","w-12"],["bolt","h-12030"]]

func run() -> void:
	await cylinders()
	finish_as("KNEE_CYLINDER_FIT")

func cylinders() -> void:
	if not await start("left_leg_build"):return
	bind();driver=PlayerDriver.new(game);pace=4
	if not dock(carrier) or not await supplied(["shin","fork","spar"]):return
	var error: String=stages._transfer(CRADLE)
	stages._fill(LEG,game.model.definitions.assemblies[LEG].slots.keys().filter(func(sid):return sid.begins_with(CRADLE+"/") or sid.contains("er_bracket") or sid.contains("_manifold")))
	if error.is_empty():error=stages._park()
	for side in ["gallery_l","gallery_r"]:
		if error.is_empty():error=stages.gallery_to(rail,side,1)
	expect(error.is_empty() and rail.roll_deg==180 and crane.secured(),"supplied: the leg rear up, its knee brackets on: "+error)
	if not error.is_empty():return
	for side in FIT:
		var first: String=game.model.fit_first(game.model.slot_definition(LEG,game.model.next_connection(LEG,side+"_cylinder/upper_bolt")))
		expect(first=="Fit the %s knee cylinder first."%side,side+": what closes the knee asks for the cylinder by name: "+first)
		asked_for(FIT[side][0])
		if not await fitted_by_hand(side):return
		if side=="outer":
			wrong_side_first()
			stages._fill(LEG,["outer_hoses"])
			expect(stages._join_couplings(LEG).is_empty(),"supplied: the outer hoses, which go on before the other cylinder")
	expect(rail.action_error("roll-").is_empty(),"with every eye pinned the leg may turn: "+rail.action_error("roll-"))
	expect(opened()=="left_leg: Thigh pipes","the thigh's pipes, hoses and harness come next: "+opened())
	stages._fill(LEG,stages.THIGH_RUNS)
	error=stages._join_couplings(LEG)
	expect(error.is_empty() and opened()=="leg_engine_1: Rod guide","the calf engine follows the hoses")
	if error.is_empty():error=stages._bench_engine()
	if error.is_empty():error=stages._fit_engines()
	expect(error.is_empty() and opened()=="left_leg: Front calf stays" and asks("inner_cylinder")=="done" and asks("outer_front_stay")=="fit","only now are the front calf stays next: %s %s"%[opened(),asks("outer_front_stay")])
	stages._fill(LEG,stages._slots(LEG,["outer_front_stay","inner_front_stay"]))
	error=stages.turn_front_up(rail)
	expect(error.is_empty() and opened()=="left_leg: Hose ends and sensor leads","front up again, the hose ends are next: %s %s"%[error,opened()])
	error=stages._join_couplings(LEG)
	expect(error.is_empty() and opened()=="left_leg: Thigh stays","supplied, the leg front up again, the thigh stays follow with the walkways still LOW: %s %s"%[error,opened()])
	inner_shell_first()

## The page the manual has open by itself.
func opened() -> String:
	game.manual_progress.refresh()
	var step: Dictionary=game.manual_progress.tracked()
	return "" if step.is_empty() else "%s: %s"%[step.owner,game.runtime.definition(str(step.owner)).manual[int(step.page)].title]

## The leg already lies ready for the pages that come after, and still the
## manual opens the next cylinder's first page and cues its bare rod.
func asked_for(build: String) -> void:
	expect(opened()==build+": Rod seal and gland",build+": the manual opens its first page: "+opened())
	expect(game.manual_placement_guidance.placements()==[{"pickup":build,"build":build}],build+": its bare rod is cued: "+str(game.manual_placement_guidance.placements()))

## Out of order: had the first cylinder gone in the inner brackets, the manual
## goes on to building the second, not to a page with no cylinder to hang. Only
## what the manual reads is swapped, and put back before a frame passes.
func wrong_side_first() -> void:
	var on: Dictionary=game.model.assemblies[LEG].slots;var kept:=on.duplicate()
	for sid in kept:
		if sid.get_slice("/",0)=="outer_cylinder":on[sid.replace("outer","inner")]=kept[sid];on[sid]=""
	asked_for("knee_2")
	for sid in kept:on[sid]=kept[sid]
	game.manual_progress.refresh()

## The rig still holds the leg by its hip and foot clamps, as the outer calf shell's page
## wants, but the inner shell comes first (review 2026-12-25: the manual skipped it). Only
## the pages before it are filled in, and emptied again before a frame passes.
func inner_shell_first() -> void:
	var on: Dictionary=game.model.assemblies[LEG].slots;var kept:=on.duplicate()
	var pages: Array=game.runtime.definition(LEG).manual;var titles: Array=pages.map(func(page):return page.title)
	for page in pages.slice(titles.find("Thigh stays"),titles.find("Deliver the Inner calf shell")):
		for sid in page.slots:on[sid]="supplied"
	expect(rail.release==5 and rail.headstock==1 and opened()=="left_leg: Deliver the Inner calf shell","the leg still out of its clamps, the inner calf shell follows the calf stays: "+opened())
	# Pinned, the outer shell's page is the one in progress, its rig rows ticked.
	var outer:=titles.find("Deliver the Outer calf shell")
	game.manual_progress.pinned={"authored":LEG,"page":outer}
	expect(opened()=="left_leg: Deliver the Outer calf shell" and game.manual_progress.status(LEG,outer)=="in_progress","pinned, the outer calf shell's page is in progress: %s %s"%[opened(),game.manual_progress.status(LEG,outer)])
	game.manual_progress.pinned={}
	for sid in kept:on[sid]=kept[sid]
	game.manual_progress.refresh()

func fitted_by_hand(side: String) -> bool:
	var build: String=FIT[side][0];var hung: String=side+"_cylinder"
	var error: String=stages._bench_build(build,"the knee cylinder")
	expect(opened()=="left_leg: %s knee cylinder"%side.capitalize() and asks(hung)=="fit",side+": once built, its page opens and asks for the cylinder, the leg and walkways already there: %s %s"%[opened(),asks(hung)])
	if error.is_empty():error=game.model.move_assembly(build,"held")
	expect(error.is_empty(),side+": supplied, a finished cylinder in both hands: "+error)
	if not error.is_empty():return false
	var stand: Vector3=rail.kit.stand("walkway_"+FIT[side][1])
	var middle: Vector3=game.mount_point(hung,LEG,build)
	var at:=Vector3(stand.x,0,middle.z)
	game.bodies[build].held=true
	game.bodies[build].reparent(game)
	if not await up_stair(FIT[side][1],at):return false
	expect(on_deck(FIT[side][1],1.5),side+": carried up onto the walkway: "+str(game.player.global_position))
	var here: Vector3=game.player.global_position
	var near:=places_near(middle);near.sort_custom(func(a,b):return a.distance_to(here)<b.distance_to(here))
	print("KNEE_SEAT %s: %d places on the walkway reach the seat"%[side,near.size()])
	expect(near.size()>40,side+": many places on the walkway reach the seat: %d"%near.size())
	if near.is_empty() or not await walked(near[mini(12,near.size()-1)],200):return false
	var up: Vector3=game.player.global_position
	driver.look(middle);await frames(40)
	var before: String="%s %s"%[game.target.get("type",""),game.automation.access_error()]
	expect(game.target.get("mount","")==hung and game.automation.access_error().is_empty(),side+": its brackets take it from the walkway at LOW: "+before)
	driver.click();await frames(4)
	expect(str(game.model.assemblies[LEG].slots[hung])==build,side+": a click drops it in: "+str(game.hud.target_label.text))
	if not filled(hung):return false
	var held: String="Pin the %s knee cylinder before moving the leg."%side
	expect(rail.action_error("roll-")==held and rail.action_error("lift-")==held,side+": unpinned, it holds the leg where it is: "+rail.action_error("roll-"))
	if side=="inner":
		driver.tap(KEY_Z);await frames(4)
		expect(not filled(hung) and str(game.model.assemblies[build].location).begins_with("station:"),side+": Z takes it out again, back to a free bench: "+str(game.model.assemblies[build].location))
		error=stages._mount_cylinder(build,LEG,hung)
		expect(error.is_empty(),side+": supplied, dropped in again: "+error)
	scene=await looked(NEAR)
	driver.stage_pose("back on the walkway",up);await frames(4)
	for end in ["upper","lower"]:
		for part in HARDWARE:
			var sid: String="%s/%s_%s"%[hung,end,part[0]]
			game.model.stock_pocket(part[1]);driver.select_kind(part[1]);await frames(2)
			if not await walked_fit(sid,10):return false
		if end=="upper":
			expect(rail.action_error("roll-")==held,side+": nor with one eye pinned: "+rail.action_error("roll-"))
			if side=="outer":await saved([1,1],func(loaded):return str(loaded.model.assemblies[LEG].slots[hung])==build and loaded.model.assemblies[build].parent==LEG and not str(loaded.model.assemblies[LEG].slots[hung+"/upper_bolt"]).is_empty() and str(loaded.model.assemblies[LEG].slots[hung+"/lower_pin"]).is_empty(),"one eye pinned")
	if side=="outer":return true
	# Newest first, back to the bare eye; then the cylinder itself goes back to a bench.
	for sid in game.model.assemblies[LEG].history.map(func(step):return str(step.slot)).filter(func(sid):return sid.begins_with(hung)).slice(-1):
		driver.look(game.components.slot_point(LEG,sid));await frames(3)
		driver.tap(KEY_Z);await frames(3)
		expect(not filled(sid),side+": Z takes the newest piece off again: "+sid)
		game.model.stock_pocket("h-12030");driver.select_kind("h-12030");await frames(2)
		if not await walked_fit(sid,10):return false
	return true
