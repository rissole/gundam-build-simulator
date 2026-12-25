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
	if not dock(carrier) or not supplied(["shin","fork","spar"]):return
	var error: String=stages._transfer(CRADLE)
	stages._fill(LEG,game.model.definitions.assemblies[LEG].slots.keys().filter(func(sid):return sid.begins_with(CRADLE+"/") or sid.contains("er_bracket")))
	if error.is_empty():error=stages._park()
	for side in ["gallery_l","gallery_r"]:
		if error.is_empty():error=stages.gallery_to(rail,side,1)
	expect(error.is_empty() and rail.roll_deg==180 and crane.secured(),"supplied: the leg rear up, its knee brackets on: "+error)
	if not error.is_empty():return
	for side in FIT:
		var first: String=game.model.fit_first(game.model.slot_definition(LEG,game.model.next_connection(LEG,side+"_cylinder/upper_bolt")))
		expect(first=="Fit the %s knee cylinder first."%side,side+": what closes the knee asks for the cylinder by name: "+first)
		asked_for(FIT[side][0],side)
		if side=="inner" and not await half_built(FIT[side][0]):return
		if not await fitted_by_hand(side):return
	expect(rail.action_error("roll-").is_empty(),"with every eye pinned the leg may turn: "+rail.action_error("roll-"))
	expect(asks("inner_cylinder")=="done" and asks("outer_front_stay")=="fit","the front calf stays are next: "+asks("outer_front_stay"))

## The bench pages come before the page that hangs the cylinder, though the leg
## already lies ready for it, and the first one cues the bare rod.
func asked_for(build: String, side: String) -> void:
	game.manual_progress.refresh()
	var titles: Array=game.model.definitions.assemblies[LEG].manual.map(func(page):return page.title)
	var hang: int=titles.find(side.capitalize()+" knee cylinder")
	expect(game.manual_progress.status(build,0)=="ready" and game.manual_progress.status(LEG,hang)=="ready",build+": built before it hangs: %s %s"%[game.manual_progress.status(build,0),game.manual_progress.status(LEG,hang)])
	game.manual_progress.pin(build,0)
	expect(game.manual_placement_guidance.placements()==[{"pickup":build,"build":build}],build+": its bare rod is cued: "+str(game.manual_placement_guidance.placements()))
	game.manual_progress.unpin()

## Left half built on its bench, it is there again after a load.
func half_built(build: String) -> bool:
	var stands=game.equipment.get_equipment("work_stands");var span:="bench_1_span"
	expect(game.automation.suspend_at_station(build,span).is_empty(),build+": supplied, its rod on a bench")
	game.automation.fill(build,20)
	expect(stands.action_error("turn:prep")=="Tilt the knee cylinder instead.","its TURN dial says what to do: "+stands.action_error("turn:prep"))
	var on: Array=game.model.assemblies[build].slots.values().filter(func(uid):return not str(uid).is_empty())
	await saved([1,1],func(loaded):
		var there: Dictionary=loaded.model.assemblies[build]
		return there.location=="station:"+span and there.slots.values().filter(func(uid):return not str(uid).is_empty())==on,"half a cylinder on the bench")
	expect(on.size()==21,build+": the rod and 20 pieces: %d"%on.size())
	return true

func fitted_by_hand(side: String) -> bool:
	var build: String=FIT[side][0];var hung: String=side+"_cylinder"
	var error: String=stages._bench_build(build,"the knee cylinder")
	expect(asks(hung)=="fit",side+": once built, its page asks for the cylinder, the leg and walkways already there: "+asks(hung))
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
