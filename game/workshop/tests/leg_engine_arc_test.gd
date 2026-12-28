extends "res://tests/kit/leg_engine_bench.gd"
## The manual's turn arc on the calf engine. From the way step "Needles" leaves the engine, half
## round, the player takes each page's part and only follows the arc, a little of the mouse with R held
## at a time, until its place is in sight. Half built, these places lie behind the engine's middle but
## open towards the bell, so the arc has to go by where the work leaves them open. "Throttle rod" is
## worked from the way the engine is hung: the bell's end faces the player.
## Page -> its places tried.
const PLACES = {"Throttle rod":["LG-607__EA001","LG-608__EA001"],"Spring and plug":["LG-620__EA001"],"Carbon lining":["LG-625__EA001","LG-627__EA001"],"Bell on":["LG-645__EA001"]}
const PULL = .3
## Half a turn in pulls, and a few to settle.
const MOST = 14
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
			expect(moved.get(sid,0) > 0 or title == "Throttle rod",sid+": out of sight until the arc was followed, %d pulls"%moved.get(sid,0))
			# One of its kind may come into sight first.
			var there: String = target().get("sid","")
			click()
			await frames(3)
			expect(filled(BUILD,there),sid+": a click fits the part once the arc brings its seat into view")
	finish("LEG_ENGINE_ARC")

## Follows the arc from the half-turned position, or as the engine is hung.
func followed(sid: String, as_hung: bool) -> void:
	var cue: Node = game.manual_placement_guidance
	var mid: Vector3 = game.stations[SPAN].global_position
	driver.stage_pose("in front of "+str(bench.title),Vector3(mid.x,.025,float(bench.z1)+.6))
	await frames(3)
	# From a little short of or past half a turn a click still brings it round.
	for offset in [] if as_hung else OFFSETS:
		work.set_pose(SPAN,Basis(Vector3.UP,offset))
		await frames(2)
		var found: Dictionary = work.place(BUILD,sid)
		var way: Dictionary = work.way_round(SPAN,[found])
		if way.is_empty():
			expect(work.seen(found),sid+": near the half turn it is in sight or a turn shows it, %.2f"%offset)
			continue
		var turned := Quaternion(way.axis,way.angle)
		expect(work._shows(game.bodies[BUILD],found,mid,game.camera.global_position-mid,turned),sid+": and that turn does, %.2f by %.2f"%[offset,way.angle])
	work.set_pose(SPAN,Basis.IDENTITY if as_hung else Basis(Vector3.UP,PI))
	await frames(2)
	var left := INF
	for pull in MOST+1:
		driver.look(game.components.slot_point(BUILD,sid))
		await bring_carried()
		# Let a fresh arc settle. After each pull wait for its sightline check.
		await frames(20 if pull == 0 else 7)
		if aimed("component","sid",sid) or target().get("compatible",false) and not target().get("discovery_only",false):
			moved[sid] = pull
			return
		var way: Dictionary = cue.turn_way
		if way.is_empty():break
		expect(cue.cue_marker.arc.visible != work.attended(SPAN),sid+": the arrow shows the way until the engine is aimed at")
		expect(float(way.angle) < left+.2,"%s: each pull along the arc brings it nearer: %.2f after %.2f"%[sid,way.angle,left])
		left = way.angle
		# Looking for the target again wrote the prompt afresh: a frame puts the keys back.
		await frames(1)
		if not work.offer().is_empty():expect(key_line() == "Click Bring round",sid+": a click is offered for it too: "+shown().replace("\n"," | ")+" / "+key_line())
		await turning.look_at_work(SPAN)
		var view: Basis = game.camera.global_basis
		await turning.held(Vector2((way.axis as Vector3).dot(view.y),(way.axis as Vector3).dot(view.x))*minf(PULL,left)/work.SPEED)
	expect(false,"%s: following the arc brings its place into sight, %.2f left: %s %s"%[sid,left,told(),cue.turn_way])
