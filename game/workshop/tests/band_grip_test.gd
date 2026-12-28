extends "res://tests/kit/band_bench.gd"

func run() -> void:
	await begin()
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
