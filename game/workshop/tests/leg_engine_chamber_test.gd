extends "res://tests/kit/leg_engine_bench.gd"
## The calf engine's chamber, by hand: sealed on the next bench, carried over, pinned all round with
## the engine rolled by hand; the throat opened by the knob and shut by its spring; the retaining ring.
## The chamber's seat and the hand knob are first turned away: a click brings each round.
func run() -> void:
	await begin()
	saved_after = "Open and shut"
	await build_pages("Chamber seal","Retaining ring")
	finish("LEG_ENGINE_CHAMBER")

func fitted(open: Array, title: String) -> String:
	if open.size() == 12:await knob_keeps_its_press()
	if open != ["chamber"]:return await super.fitted(open,title)
	var was: Basis = work.stands[SPAN].pose
	await pose_to(SPAN,Basis(Vector3.UP,PI)*was)
	await in_front(game.components.slot_point(BUILD,"chamber"),.75)
	await caught_up(game.bodies[game.held_build()])
	var way: Dictionary = work.offer()
	expect(not way.is_empty() and key_line() == "Click Bring round" and not game.manual_cue_marker.arc.visible and turning.glows_through(BUILD,"chamber"),"the seat for the chamber in both hands faces away: a click is offered and the seat glows through the engine: "+told()+" "+key_line())
	expect(await turning.brought(SPAN) and not filled(BUILD,"chamber") and work.seen(work.place(BUILD,"chamber",game.held_build())),"the click brings the seat round and keeps the chamber in hand")
	var sid := await super.fitted(open,title)
	await pose_to(SPAN,was)
	return sid

func knob_turned(move: String, title: String) -> bool:
	if move != "throttle":return await super.knob_turned(move,title)
	var was: Basis = work.stands[SPAN].pose
	for away in [Basis(Vector3.RIGHT,PI),Basis(Vector3.RIGHT,-PI/2),Basis(Vector3.UP,PI),Basis(Vector3.RIGHT,PI/2)]:
		await pose_to(SPAN,away*was)
		await in_front(game.stations[SPAN].global_position,.6)
		await turning.look_at_work(SPAN)
		await frames(20)
		if not work.offer().is_empty():break
	expect(not work.offer().is_empty() and game.hud.work_rows[0].is_visible_in_tree() and not game.manual_cue_marker.arc.visible,"the hand knob faces away: empty hands are offered the click, with no arrow round the engine: "+told())
	expect(game.manual_control_guidance.outlines.any(func(outline):return is_instance_valid(outline.focused)) and game.manual_control_guidance.marked != null,"and it glows through the engine under the manual's arrow: %s, %s"%[game.manual_control_guidance.visible_controls,game.interaction_outline.focused])
	expect(await turning.brought(SPAN) and work.controls_on(SPAN).any(work.seen),"the click brings the hand knob round")
	var done := await super.knob_turned(move,title)
	await pose_to(SPAN,was)
	return done

## With pins in hand whose holes the engine hides, a press on the knob in sight takes the knob.
func knob_keeps_its_press() -> void:
	var was: Basis = work.stands[SPAN].pose
	var entry := func():return crank().controls().filter(func(each):return each.action == "crank:"+BUILD)[0]
	var pins: Array = game.model.assemblies[BUILD].slots.keys().filter(func(sid):return str(sid).begins_with("D-12025") and not filled(BUILD,sid))
	await in_front(game.stations[SPAN].global_position,.6)
	var found := false
	for step in 24:
		work.set_pose(SPAN,Basis(Vector3.RIGHT,(step%12)*TAU/12)*Basis(Vector3.UP,PI*(step/12))*was)
		var knob: Dictionary = entry.call()
		if game.camera.global_position.distance_to(knob.point) < game.REACH-.1 and game.targeting.can_see(knob.point,knob.allowed) and pins.all(func(sid):return not work.seen(work.place(BUILD,sid))):
			found = true
			break
	expect(found,"setup: the knob is in sight and no pin hole is")
	driver.look(entry.call().point)
	await frames(12)
	expect(aimed("equipment","action","crank:"+BUILD) and work.offer().is_empty(),"the knob has the crosshair, pins in hand: "+told())
	var before: Basis = work.stands[SPAN].pose
	driver.click(MOUSE_BUTTON_LEFT)
	await frames(2)
	expect(game.desktop_input.dragged().get("action","") == "crank:"+BUILD,"a press takes the knob")
	driver.click(MOUSE_BUTTON_LEFT,false,false)
	await frames(2)
	expect(work.stands[SPAN].pose.is_equal_approx(before),"and the engine stays as it was")
	work.set_pose(SPAN,was)
	await frames(2)

func in_front(point: Vector3, back: float) -> void:
	var mid: Vector3 = game.stations[SPAN].global_position
	await aim("by "+str(bench.title),point,Vector3(mid.x,.025,float(bench.z1)+back))
	await frames(20)
