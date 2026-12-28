extends "res://tests/kit/chamber_bench.gd"

func run() -> void:
	await begin()
	await test_catch()
	finish("CHAMBER_CATCH")

func test_catch() -> void:
	await pose_to(station,Basis(Vector3.UP,-3*PI/4))
	for group in ["BP-152","BP-153","BP-154","H-06016@catch","BP-155"]:
		if not await fit_group(group):return
	if not await stroke(false):return
	await round_trip(0)
	if not await stroke(true):return
	if not await fit_group("D-10030"):return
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

func stroke(full: bool) -> bool:
	var state: Dictionary = latch.rings[build]
	expect(guide_at("pull",false),"the catch has an amber pull target")
	var selected := false
	for x in [0.0,-.35,.35,-.7,.7]:
		var entries: Array = latch._entries(build,"pull")
		if entries.is_empty():break
		await aim("knob",entries[0].point,front(station,x))
		if aimed("equipment","action","pull:"+build):selected=true;break
	expect(selected and game.player.is_on_floor(),"pull the catch from the floor: "+told()+" "+shown())
	if not selected:return false
	var pin: MeshInstance3D = latch._mesh(build,"BP-152")
	var spring: MeshInstance3D = latch._mesh(build,"BP-153")
	var rest := pin.position
	driver.click()
	await frames(1)
	var event := InputEventMouseMotion.new()
	var axis: Vector3 = game.runtime.node(build).global_basis*latch.OUT
	var view: Basis = game.camera.global_basis
	var toward := Vector2(axis.dot(view.x),-axis.dot(view.y))
	event.relative = (toward.normalized() if toward.length()>.25 else Vector2.DOWN)*(58.0 if full else 24.0)
	game.automation.send(event)
	await frames(2)
	expect(guide_at("pull",full),"green at full stroke only")
	expect(not state.made.has("pull"),"wait for release")
	expect(is_equal_approx(pin.position.distance_to(rest),.0135 if full else .00675) and spring.basis.determinant()<.8,"the spring compresses under the pin")
	driver.click(MOUSE_BUTTON_LEFT,false,false)
	await frames(12)
	expect(pin.position.is_equal_approx(rest) and is_equal_approx(spring.basis.determinant(),1.0),"spring and catch return")
	expect(state.made.has("pull")==full,"only a full pull proves the catch")
	return state.made.has("pull")==full
