extends "res://tests/service_block_input_test.gd"
## Pages of the left leg whose part goes on from a leg rig walkway: the light sends the player
## to the shelf first and to the walkway's lever only once everything the trip takes is in hand,
## for the lever is up the stair and HIGH leaves no way down but back (2026-12-25: "Feed manifold"
## lit the lever first, and lit it again once the player had come down for the part). Real E at
## each lit shelf, the stair climbed and the lever thrown with the part in the hands.

func run() -> void:
	await fetched_first()
	finish_as("WALKWAY_FETCH_INPUT")

func fetched_first() -> void:
	if not await start("left_leg_build"):return
	bind();driver=PlayerDriver.new(game);pace=4
	if not dock(carrier) or not await supplied(["shin","fork","spar"]):return
	if not await followed("service_block",["l","r"],1):return
	if not empty_hands():return
	stages._fill(LEG,stages._slots(LEG,SERVICES))
	var error: String=stages._transfer(CRADLE)
	if error.is_empty():error=stages._park()
	stages._fill(LEG,game.model.definitions.assemblies[LEG].slots.keys().filter(func(sid):return sid.contains("upper_bracket")))
	for side in ["gallery_l","gallery_r"]:
		if error.is_empty():error=stages.gallery_to(rail,side,1)
	expect(error.is_empty() and rail.roll_deg==180,"supplied: the leg rear up with its engine cradle, both walkways LOW: "+error)
	if not error.is_empty():return
	for page in [["knee_manifold","l"],["outer_lower_bracket","r"],["feed_manifold","r"],["inner_lower_bracket","l"]]:
		# The outer hoses on its page go onto the outer knee cylinder, the manual's pages before it.
		if page[0]=="feed_manifold":
			error=stages._bench_build("knee_1","the knee cylinder")
			if error.is_empty():error=stages._mount_cylinder("knee_1",LEG,"outer_cylinder")
			stages._fill(LEG,stages._slots(LEG,["outer_cylinder"]).slice(1))
			expect(error.is_empty() and filled("outer_cylinder/upper_bolt"),"supplied: the outer knee cylinder: "+error)
		if not await followed(page[0],[page[1]],2):return
		# Up there the light goes on to the part's place; the seat itself is manifold_input_test's.
		expect(asks(page[0])=="fit" and guidance().placements().any(func(goal):return goal.get("sid","")==page[0]),"%s: ridden up with it, its place is lit: %s"%[page[0],asks(page[0])])
		if not empty_hands():return
		await frames(3)
		var lit:=lights()
		expect(lit.levers.is_empty() and accepts(page[0]) in lit.shelves,"%s: up there without it, the light is on its shelf: %s"%[page[0],lit])
		error=stages.gallery_to(rail,"gallery_"+page[1],1);await frames(2)
		lit=lights()
		expect(error.is_empty() and lit.levers.is_empty() and accepts(page[0]) in lit.shelves,"%s: and stays there once the player is down again: %s %s"%[page[0],lit,error])
		stages._fill(LEG,game.model.definitions.assemblies[LEG].slots.keys().filter(func(sid):return sid==page[0] or sid.begins_with(page[0]+"/") or (page[0]=="knee_manifold" and sid.begins_with("engine_cradle/"))))

## The page followed by its light alone, from empty hands to its walkways moved to `notch`.
func followed(sid: String, sides: Array, notch: int) -> bool:
	game.manual_progress.pin(LEG,game.runtime.definition(LEG).manual.find_custom(func(page):return sid in page.get("slots",[])));await frames(3)
	var command: String="gallery_%s:%s"%[sides[0],["stow","low","high"][notch]]
	var lit:=lights()
	expect(asks(sid)==command and lit.levers.is_empty() and accepts(sid) in lit.shelves,"%s: with empty hands the light is on its shelf, not on a lever up the stair: %s"%[sid,lit])
	expect(marked().begins_with("Fit") and guidance().leading_objective(-1)>=0,"%s: and the manual marks the part's row: %s"%[sid,marked()])
	for trip in 8:
		var found: Array=guidance().pickup_sources()
		if found.is_empty():break
		var kind: String=found[0].bin;var had:=carried_now(kind)
		await fetched(kind)
		if carried_now(kind)==had:expect(false,"E at the lit shelf takes the %s: %s"%[kind,game.hud.target_label.text]);return false
	expect(not game.model.held_item().is_empty() and game.model.items[game.model.held_item()].kind==accepts(sid),"%s: it is in the hands"%sid)
	for side in sides:
		lit=lights()
		expect(lit.shelves.is_empty() and lit.levers==["leg_rail kit:walkway_"+side],"%s: all in hand, the light goes to the walkway's lever: %s"%[sid,lit])
		expect("walkway" in marked().to_lower(),"%s: and the manual marks the lever's row: %s"%[sid,marked()])
		var lever: Vector3=rail.kit.stand("walkway_"+side)
		if not await up_stair(side,Vector3(lever.x,0,lever.z)) or not await throw_walkway(side,notch,sid+" in the hands"):return false
	return true

func carried_now(kind: String) -> int:return game.model.count_at(kind,"pocket")+int(not game.model.held_item().is_empty() and game.model.items[game.model.held_item()].kind==kind)
func marked() -> String:
	for row in game.hud.step_panel.objective_rows.get_children():
		if row.get_meta("objective_kind","")=="current":return str(row.get_meta("objective_text",""))
	return ""
func guidance() -> Node:return game.manual_placement_guidance
func accepts(sid: String) -> String:return str(game.model.slot_definition(LEG,sid).accepts)

func fetched(kind: String) -> void:
	var bin: Node3D=game.bins[kind];var point: Vector3=game.storage.aim_point(bin)
	driver.stage_pose(kind,Vector3(point.x,.01,point.z)+bin.global_basis.z*1.25);await frames(2)
	driver.look(point);await frames(3);driver.tap(KEY_E);await frames(4)

func empty_hands() -> bool:
	game.components.drop(true)
	for kind in game.model.pockets.duplicate():
		while not str(kind).is_empty() and not game.model.find_item(kind,"pocket").is_empty():game.model.transfer(kind,"pocket","bin")
	for uid in game.loose.keys():
		if game.model.items[uid].location=="loose":game.model.set_item_location(uid,"bin");game.loose[uid].queue_free();game.loose.erase(uid)
	return game.model.held_item().is_empty()
