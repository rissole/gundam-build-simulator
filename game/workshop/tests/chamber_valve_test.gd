extends "res://tests/chamber_injector_test.gd"
## The first chamber's main valve by real input. On the low bed the spindle goes across the bore, the
## disc is screwed to it and a hand swings it open: let go half way it stays there, edge-on it is done.
## An unopened valve isn't taken on the chamber. Then the round seal on the fuel elbow, the valve
## over it, the staple and the actuator with its two screws, from the floor round the low bed.
const VALVE := "booster_valve_1"
const SEAL := "OR-068__BP001"
var valve: Node

func opened() -> Node:return await boot_workshop("booster_valve")

func work_on(id: String) -> void:
	super(id)
	if id != VALVE:return
	station = "chamber_bed_pipe_1"
	bench.z1 = NORTH-1.4

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await opened())
	machine = game.equipment.get_equipment("chamber_build")
	valve = game.equipment.get_equipment("chamber_valve")
	if await on_the_bed() and await screwed() and await swung() and await on_the_chamber():
		expect(game.model.milestone(FIRST,"valved") and tracked() == [FIRST,11],"the first chamber is built up to its valve: "+str(tracked()))
		await kept("the first chamber with its main valve")
	expect(game.model.integrity_errors().is_empty(),"every piece is in one place: "+str(game.model.integrity_errors()))
	finish("CHAMBER_VALVE")

## The valve's body from its shelf to the bed, where it stands upright on the deck.
func on_the_bed() -> bool:
	expect(tracked() == [VALVE,0],"the manual asks for the valve: "+str(tracked()))
	expect(game.manual_placement_guidance.placements().any(func(place):return place.get("pickup","") == VALVE),"its body is lit on its shelf")
	if not await hung(VALVE):return false
	var foot := INF
	for child in game.bodies[VALVE].get_children():
		if child is MeshInstance3D:
			for corner in child.mesh.get_faces():foot = minf(foot,(child.global_transform*corner).y)
	expect(foot > .2995 and foot < .3035 and game.bodies[VALVE].global_basis.y.y > .999,"it stands upright on the bed's deck: %.4f"%foot)
	return true

func screwed() -> bool:
	for objective in game.runtime.definition(VALVE).manual[0].objectives:
		if objective.op != "fit":continue
		var open: Array = objective.slots.duplicate()
		while not open.is_empty():
			if not await taken(open[0]):return false
			var sid := await placed(open)
			if sid.is_empty():return false
			open.erase(sid)
	expect(valve.controls().size() == 1 and not page_done(VALVE,0),"the disc is screwed on and still to be swung open")
	return true

func disc() -> MeshInstance3D:return valve._mesh(VALVE,valve.valves[VALVE].spec.disc)

func at_disc(label: String) -> bool:
	await aim("beside the low bed, at the valve's disc",valve.controls()[0].point,Vector3(game.stations[station].global_position.x,.025,NORTH-.45))
	expect(aimed("equipment","action","open:"+VALVE) and key_line() == "Drag Open",label+": "+told()+" '"+key_line()+"'")
	return aimed("equipment","action","open:"+VALVE)

## Light comes through the bore: a line along it meets neither disc nor spindle.
func seen_through() -> bool:
	var frame: Transform3D = game.runtime.node(VALVE).global_transform
	# Off the disc's middle, where its triangles meet and a line slips between them.
	var side: Vector3 = Vector3(.012,0,.018)
	for along in [side,-side]:
		var from: Vector3 = frame*(valve._pivot(VALVE)+along+Vector3.UP*.1);var to: Vector3 = frame*(valve._pivot(VALVE)+along-Vector3.UP*.1)
		var into: Transform3D = disc().global_transform.affine_inverse()
		if not disc().mesh.generate_triangle_mesh().intersect_segment(into*from,into*to).is_empty():return false
	return true

func pull(to: float) -> void:
	driver.click();await frames(1)
	for tick in 80:
		if absf(valve.valves[VALVE].open) >= to:break
		var event := InputEventMouseMotion.new()
		event.relative = Vector2(0,8)
		game.automation.send(event)
		await frames(1)

func swung() -> bool:
	expect(not seen_through(),"shut, the disc fills the bore")
	await unopened()
	if not await at_disc("the disc is offered"):return false
	expect(valve.ghost.is_visible_in_tree() and valve.ghost.material.get_shader_parameter("glow_color").is_equal_approx(Target.GHOST_COLOR),"and shows edge-on where it goes")
	await hands_full("the disc")
	var heads: Array = valve.arrows.ghost.get_children()
	expect(valve.arrows.ghost.is_visible_in_tree() and heads.size() == 3 and heads[0].global_basis.x.y > 0.0 and heads[2].global_position.y > heads[0].global_position.y,"arrowheads go up out of the bore before the hand starts: %d"%heads.size())
	await pull(.5)
	expect(not valve.arrows.ghost.visible,"and are gone once it moves")
	driver.click(MOUSE_BUTTON_LEFT,false,false);await frames(4)
	var half: float = absf(valve.valves[VALVE].open)
	expect(half > .4 and half < .7 and not page_done(VALVE,0) and valve.controls().size() == 1,"let go half way, it stays there: %.2f"%half)
	await kept("the disc half open")
	if not await at_disc("half open it is offered again"):return false
	await pull(1.0)
	expect(valve.ghost.material.get_shader_parameter("glow_color").is_equal_approx(Target.GHOST_READY_COLOR) and not page_done(VALVE,0),"edge-on it is green before it is let go")
	expect(valve.validate(valve.capture()).is_empty() and valve.capture()[VALVE].made == {"open":true},"a save made now has it open")
	driver.click(MOUSE_BUTTON_LEFT,false,false);await frames(6)
	expect(page_done(VALVE,0) and valve.controls().is_empty() and seen_through(),"let go edge-on, it is done and light comes through")
	return page_done(VALVE,0)

## Shut, it is refused at the elbow, and goes back on the bed.
func unopened() -> void:
	expect(game.equipment.placement_error(FIRST,"valve").is_empty(),"with empty hands nothing is refused")
	if not await grasped():return
	expect(game.equipment.placement_error(FIRST,"valve") == "Open the valve disc","unopened it is refused: "+game.equipment.placement_error(FIRST,"valve"))
	build = VALVE
	expect(await set_on_bench(),"and the bed takes it back")

func on_the_chamber() -> bool:
	expect(tracked() == [FIRST,10],"the manual goes on to the fuel elbow: "+str(tracked()))
	build = FIRST
	if not await taken(SEAL) or (await placed([SEAL])).is_empty():return false
	build = VALVE
	if not await grasped():return false
	await frames(6)
	expect(game.manual_placement_guidance.assembly_ghost.is_visible_in_tree(),"in the hands its place on the elbow glows")
	if not await seated(VALVE,"valve",10):return false
	return await fits(10)
