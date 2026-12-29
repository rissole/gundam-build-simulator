extends "res://tests/kit/band_bench.gd"

func run() -> void:
	await begin()
	await grips_from_beside()
	work_on(BAND)
	await supply_pages_before(3)
	expect(handle.controls().is_empty(),"the handle cannot turn before both grips are secured")
	if await fit_pages(3,3):
		game.manual_progress.pin(BAND,4)
		await frames(3)
		await prove_handle()
	finish("BAND_GRIP")

func prove_handle() -> void:
	var spec: Dictionary = handle.bands[BAND].spec
	var pin: String = spec.groups["BP-312"][0]
	expect(not handle.placement_error(BAND,pin).is_empty(),"test the unpinned band before fastening")
	if not await taken(pin):return
	await early_pin(pin,handle.UNTRIED)
	if not await swing(true):return
	var state: Dictionary = handle.bands[BAND]
	var pivot := AssemblyRuntime.vec(spec.pivot)
	var rail: Transform3D = state.poses[spec.groups["BP-309"][0]]
	var support: Transform3D = state.poses[spec.groups["BP-303"][0]]
	expect((rail*pivot).distance_to(support*pivot)<.0001 and absf(rad_to_deg(rail.basis.get_rotation_quaternion().get_angle())-155)<.01,"the handle turns 155 degrees on its moving pivot")
	for sid in spec.groups["BP-301"]:
		var strip: MeshInstance3D = handle._mesh(BAND,sid)
		expect(strip.has_meta("moving_solids") and strip.get_blend_shape_value(0)>.999,"the spring strip follows the open hinge pins "+sid)
	await early_pin(pin,handle.OPEN)
	expect(not handle.placement_error(BAND,pin).is_empty(),"the pin cannot enter the open rails")
	var batch: Node = game.bodies[BAND].get_meta("assembly_render_group")
	expect(batch.groups.is_empty(),"the straps and grips can move independently")
	await round_trip()
	if not await swing(false):return
	if not await fit_pages(4,4):return
	expect(game.model.milestone(BAND,"ready"),"all 53 parts are secured")
	await pinned(game,BAND)
	expect(not handle.action_error("swing:"+BAND).is_empty() and not handle.busy_reason("build:"+BAND).is_empty(),"the pin holds the handle, and the bench holds the band")

func early_pin(pin: String, reason: String) -> void:
	var point: Vector3 = game.components.slot_point(BAND,pin)
	await aim("at the safety pin",point,Vector3(point.x,.025,float(bench.z1)+.6))
	expect(aimed("component","sid",pin) and shown().contains(reason),"explain the early pin: "+told()+" "+shown())
	click()
	await frames(2)
	expect(not filled(BAND,pin) and not game.equipment.refusal_controls(reason).is_empty(),"leave the pin free and show the grip: "+toast())

## The other band's grips from beside its bench: with their places behind the band there is always an
## arrow, and where the player is sent to step, they can walk and stand, and a grip's place shows or
## holding R brings it round. With one of the two in sight they are sent to aim at that one.
func grips_from_beside() -> void:
	work_on(SECOND)
	await supply_pages_before(3)
	var page: Dictionary = game.runtime.definition(SECOND).manual[3]
	var grips: Array = page.slots.filter(func(sid):return str(sid).begins_with("BP-311"))
	Stages.new(game)._fill(SECOND,page.slots.slice(0,page.slots.find(grips[0])))
	game.refresh_assembly_collision(SECOND)
	game.manual_progress.pin(SECOND,3)
	if not await taken(grips[0]):return
	var mid: Vector3 = game.stations[station].global_position
	var cue: Node = game.manual_cue_marker
	var stepped := 0;var closer := 0;var other := 0
	for x in [1.15,1.9,-1.15,-1.9]:
		# On the right the rest of the page is still in its drawers, and those have the arrow.
		if x < 0:
			for sid in page.slots:
				if filled(SECOND,sid) or sid in grips:continue
				var kind := str(game.model.slot_definition(SECOND,sid).accepts)
				while game.model.count_at(kind,"pocket") < page.slots.filter(func(each):return not filled(SECOND,each) and game.model.slot_definition(SECOND,each).accepts == kind).size():game.components.collect(kind)
			driver.select_kind("bp-311")
			await frames(2)
		for turned_by in [0.0,PI/2,PI]:
			for at_place in [false,true]:
				work.set_pose(station,Basis(Vector3.RIGHT,turned_by))
				var label := "%.2f along, rolled %d, at %s"%[x,roundi(rad_to_deg(turned_by)),"the grip's place" if at_place else "the band"]
				await driver.stage_aim("beside "+str(bench.title),game.components.slot_point(SECOND,grips[0]),Vector3(mid.x+x,.025,float(bench.z1)+.45))
				if not at_place:await turning.look_at_work(station)
				await frames(24)
				expect(cue.marker.visible or cue.edge_arrow.visible or cue.arc.visible,label+": an arrow shows: "+told()+" "+shown())
				var said: String = game.targeting.refusal
				var seen: Array = grips.filter(func(sid):return work.seen(work.place(SECOND,sid)))
				if said == "Aim at the glow" and not seen.is_empty():
					other += 1
					expect(seen.any(func(sid):return glows(sid)),label+": the grip's place in sight glows")
					expect(not game.manual_placement_guidance.sources.is_empty() or seen.any(func(sid):return cue.pointed is Vector3 and cue.pointed.distance_to(game.components.slot_point(SECOND,sid)) < .002),label+": and has the arrow: %s"%cue.pointed)
				if not said in ["Step along the bench","Get closer"] or not seen.is_empty():continue
				var spot: Variant = work.shown_instead().get("spot")
				expect(spot is Vector3 and cue.pointed == spot,label+": \"%s\", and the arrow says which way: %s"%[said,spot])
				if not spot is Vector3:continue
				if said == "Get closer":closer += 1
				else:stepped += 1
				expect(stands_at(spot),label+": they fit there: %s"%spot)
				expect(await driver.walk(spot),label+": they can walk there: %s, %s"%[spot,game.player.global_position])
				driver.look(game.components.slot_point(SECOND,grips[0]))
				await frames(12)
				expect(grips.any(func(sid):return aimed("component","sid",sid)) or not work.offer().is_empty(),label+": and there a grip fits or holding R brings one round: "+told()+" "+shown())
	expect(stepped >= 2 and closer >= 1 and other >= 1,"steps %d, steps closer %d, the other grip %d"%[stepped,closer,other])

## The player's own body, on the floor at `feet`, touches nothing.
func stands_at(feet: Vector3) -> bool:
	var query := PhysicsShapeQueryParameters3D.new()
	query.shape = game.player_collision.shape
	query.transform.origin = Vector3(feet.x,game.player_collision.position.y+.05,feet.z)
	query.collision_mask = game.player.collision_mask
	query.exclude = [game.player.get_rid()]
	return game.get_world_3d().direct_space_state.intersect_shape(query,1).is_empty()

func glows(sid: String) -> bool:
	var at: Transform3D = game.slot_pose(SECOND,sid)
	return ([game.ghost]+game.manual_placement_guidance.component_ghosts).any(func(ghost):return ghost.visible and ghost.global_transform.is_equal_approx(at))
