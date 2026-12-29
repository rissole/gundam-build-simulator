extends "res://tests/kit/chamber_bench.gd"

func run() -> void:
	await begin()
	one_finish()
	await early_page()
	await test_catch()
	finish("CHAMBER_CATCH")

## The wedge ring's page opened first: it waits, lights nothing of its own, and the crane says
## what is missing with its place on the ring lit.
func early_page() -> void:
	game.manual_progress.pin(build,1)
	await frames(4)
	var wedge: String = latch.rings[build].wedge
	var crane: Node = game.equipment.get_equipment("service_crane")
	expect(game.manual_progress.status(build,1)=="locked" and not latch.ghost.visible and game.manual_control_guidance.asked_entries().is_empty() and (crane.task!=latch.rings[build].task or crane_marks()==0),"page 2 opened first waits and lights nothing: "+str([game.manual_progress.status(build,1),latch.ghost.visible,crane.task,crane_marks()]))
	expect(latch.start_error(wedge)==latch.UNFINISHED and _next_lit()=="BP-152","no wedge ring yet, and the catch pin's place is lit: "+latch.start_error(wedge)+" "+_next_lit())
	expect(latch.action_error("pull:"+build)=="Fit the pull knob" and _next_lit("pull:"+build)=="BP-152","nor a pull, with the same place lit: "+latch.action_error("pull:"+build))
	game.manual_progress.pin(build,0)
	await frames(4)

## Which piece's place the refusal lights: `asked` is a control, or "" for the wedge ring's trip.
func _next_lit(asked := "") -> String:
	var words: String = latch.start_error(latch.rings[build].wedge) if asked.is_empty() else latch.action_error(asked)
	var lit: Array = game.equipment.answer_controls(words)
	if lit.size()!=1 or lit[0].node!=game.assembly_node(build):return ""
	for key in latch.rings[build].groups:
		for sid in latch.rings[build].groups[key]:
			if lit[0].point.is_equal_approx(game.slot_pose(build,sid).origin):return key.get_slice("@",0)
	return ""

func test_catch() -> void:
	await pose_to(station,Basis(Vector3.UP,-3*PI/4))
	for group in ["BP-152","BP-153","BP-154","H-06016@catch","BP-155"]:
		if not await fit_group(group):return
	if not await stroke(false):return
	await round_trip(0)
	expect(latch.start_error(latch.rings[build].wedge)==latch.PULL,"the pull is asked for before the dowel")
	if not await fit_group("D-10030"):return
	# With the dowel in first the wedge ring's page opens before the pull.
	game.manual_progress.pin(build,1)
	await frames(4)
	expect(game.manual_progress.status(build,1)!="locked" and not latch.ghost.visible,"page 2 opens, with no level place while the catch is untried")
	var asked: Array = game.manual_control_guidance.asked_entries()
	expect(asked.size()==1 and asked[0].action=="pull:"+build,"the pull is lit instead: "+str(asked.map(func(entry):return entry.action)))
	game.manual_progress.pin(build,0)
	await frames(4)
	if not await stroke(true):return
	expect(page_done(build,0),"the tested catch and dowel finish the first page")
	game.manual_progress.pin(build,1)
	await frames(4)
	var wedge: String = latch.rings[build].wedge
	var state: Dictionary = latch.rings[build]
	expect(latch.start_error(wedge)==latch.LEVEL and not game.equipment.answer_controls(latch.LEVEL).is_empty(),"no pickup while the ring stands turned, and that names the ring")
	expect(guide_at("level",false),"the ring's level place shows")
	await aim("workbench, at the screw ring",middle(build),front(station))
	await turning.look_at_work(station)
	await frames(4)
	var cue: Node = game.manual_cue_marker
	expect(cue.arc.visible and not cue.marker.visible and not cue.edge_arrow.visible,"and the arc alone the way there")
	await turning.held(Vector2(60,0))
	expect(not state.made.has("level") and guide_at("level",false),"part way it is not level")
	await turning.to(station,Basis(Vector3.UP,-.2))
	expect(state.made.has("level") and work.stands[station].pose==Basis.IDENTITY and latch.start_error(wedge).is_empty(),"near enough it catches level, ready for the wedge ring")
	await frames(4)
	expect(not cue.arc.visible,"and the arc is gone")
	await turning.held(Vector2(60,80))
	expect(work.stands[station].pose==Basis.IDENTITY and work.freedom(station)==null,"caught, it holds still for the crane")
	var bad: Dictionary = latch.capture()
	bad[build].made.erase("pull")
	expect(not latch.validate(bad).is_empty(),"reject a level ring with an unproved catch")
	await round_trip(1)

## The ring still on its shelf and the one on the stand are one part in one finish.
func one_finish() -> void:
	var shelved: MeshInstance3D = game.bins["bp-151"].get_node("ShelfPart")
	var hung: MeshInstance3D = latch._mesh(build,"BP-151")
	expect(shelved.mesh==hung.mesh and shelved.material_override==null and hung.material_override==null and hung.get_active_material(0).resource_name=="K.Machined","the shelf shows the ring's own model in its own finish: "+str(hung.get_active_material(0)))
