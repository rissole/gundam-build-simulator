extends "res://tests/kit/leg_engine_bench.gd"
## The manual's turn arc on the calf engine. From the way step "Needles" leaves the engine, half
## round, the player takes each page's part and only follows the arc, a drag of the stand's TURN at a
## time, until its place is in sight. Half built, these places lie behind the engine's middle but
## open towards the bell, so the arc has to go by where the work leaves them open. After a load the
## engine is the other way round: the bell's end faces the player ("Throttle rod").
## Page -> its places tried.
const PLACES = {"Throttle rod":["LG-607__EA001","LG-608__EA001"],"Spring and plug":["LG-620__EA001"],"Carbon lining":["LG-625__EA001","LG-627__EA001"],"Bell on":["LG-645__EA001"]}
const DRAG = .3
## Half a turn in drags, and one to settle.
const MOST = 11
## Injectors facing away, or a little short or long of that half turn.
const OFFSETS = [PI-.25,-PI+.25]

func run() -> void:
	await begin()
	var all := steps();var titles: Array = all.map(func(step):return step.definition.title)
	var built := 0
	for title in PLACES:
		var page := titles.find(title)
		await supply_pages(all.slice(built,page),[])
		built = page
		game.manual_progress.pin(BUILD,all[page].page)
		for sid in PLACES[title]:
			var before: Array = all[page].definition.slots.slice(0,all[page].definition.slots.find(sid))
			var error: String = "" if before.is_empty() else Stages.new(game).fill_whole(BUILD,before)
			expect(error.is_empty(),"setup: before "+sid+" "+error)
			game.refresh_assembly_collision(BUILD)
			await frames(2)
			# The page's small parts are in the pockets: until they are, the cue is at their drawers.
			for other in all[page].definition.slots:
				var kind := str(game.model.slot_definition(BUILD,other).get("accepts",""))
				if not kind.is_empty() and game.model.definitions.parts[kind].carry_class == "pocket" and game.model.pocket_for(kind) < 0:game.components.collect(kind)
			if not await taken(sid):continue
			await followed(sid,title == "Throttle rod")
			expect(moved.get(sid,0) > 0,sid+": out of sight until the arc was followed, %d drags"%moved.get(sid,0))
			click()
			await frames(3)
			expect(filled(BUILD,sid),sid+": a click fits the part once the arc brings its seat into view")
	finish("LEG_ENGINE_ARC")

## Follow the arc from the saved or half-turned position while standing at the TURN dial.
func followed(sid: String, loaded: bool) -> void:
	var cue: Node = game.manual_placement_guidance
	var dial: Node3D = work.turn_control(SPAN).node
	var feet := Vector3(dial.global_position.x,.025,float(bench.z1)+.6)
	var ways: Array = []
	driver.stage_pose("in front of "+str(bench.title),feet)
	await frames(3)
	# Check both sides of a half turn at the real bench. Keep the full input run
	# for the nominal position, without paying the settle delay on every variant.
	for offset in [] if loaded else OFFSETS:
		work.spans[SPAN].turn = offset;work.spans[SPAN].tilt = 0.0
		work._pose(SPAN)
		await frames(2)
		var point: Vector3 = game.components.slot_point(BUILD,sid)
		var way: Dictionary = game.targeting.turn_needed(BUILD,sid,point)
		expect(not way.is_empty() and way.by == "turn" or game.targeting.can_see(point,game.components.receiving_bodies(BUILD,sid),false,game.components.sight_depth(BUILD,sid)),sid+": near the half turn either TURN brings it round or the seat is in sight, %.2f"%offset)
	var left := 0.0 if loaded else PI
	work.spans[SPAN].turn = left;work.spans[SPAN].tilt = 0.0
	work._pose(SPAN)
	await frames(2)
	for drag in MOST+1:
		driver.look(game.components.slot_point(BUILD,sid))
		await bring_carried()
		# Let a fresh arc settle. After each drag wait for its sightline check.
		await frames(20 if drag == 0 else 7)
		if aimed("component","sid",sid):
			moved[sid] = maxi(moved.get(sid,0),ways.size())
			expect(ways.all(func(way):return way == ways[0]),"%s from %.2f: the arc keeps to one way round: %s"%[sid,left,ways])
			return
		if cue.turn_station != SPAN or not cue.cue_marker.arc.visible or cue.turn_controls() != [work.turn_control(SPAN)]:
			ways.append("no arc by the TURN dial: "+told());break
		ways.append(cue.turn_sign)
		if target().get("sid","") == sid:expect("Turn the stand" in shown(),sid+": its prompt says so too: "+shown().replace("\n"," | "))
		driver.look(dial.global_position)
		await driver.drag(Vector2(cue.turn_sign*DRAG/Stands.SENSITIVITY,0),3)
	expect(false,"%s from %.2f: following the arc brings its place into sight: %s, then %.2f %s"%[sid,left,ways,work.spans[SPAN].turn,told()])
