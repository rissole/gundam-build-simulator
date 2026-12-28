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
	if open != ["chamber"]:return await super.fitted(open,title)
	var was: Basis = work.stands[SPAN].pose
	await pose_to(SPAN,Basis(Vector3.UP,PI)*was)
	await in_front(game.components.slot_point(BUILD,"chamber"),.75)
	await caught_up(game.bodies[game.held_build()])
	var way: Dictionary = work.offer()
	expect(not way.is_empty() and key_line() == "Click Bring round" and game.manual_cue_marker.arc.visible,"the seat for the chamber in both hands faces away: a click is offered and the arc shows the way: "+told()+" "+key_line())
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
	expect(not work.offer().is_empty() and game.hud.work_rows[0].is_visible_in_tree() and game.manual_cue_marker.arc.visible,"the hand knob faces away: empty hands are offered the click and the arc shows the way: "+told())
	expect(await turning.brought(SPAN) and work.controls_on(SPAN).any(work.seen),"the click brings the hand knob round")
	var done := await super.knob_turned(move,title)
	await pose_to(SPAN,was)
	return done

func in_front(point: Vector3, back: float) -> void:
	var mid: Vector3 = game.stations[SPAN].global_position
	await aim("by "+str(bench.title),point,Vector3(mid.x,.025,float(bench.z1)+back))
	await frames(20)
