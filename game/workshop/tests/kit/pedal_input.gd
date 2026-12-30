extends "res://tests/kit/leg_engine_bench.gd"
const Tray = preload("res://scripts/pedal_bench.gd")
var tray: Node

func begin() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("cockpit_pedals"))
	tray = game.equipment.get_equipment("pedal_bench")
	await frames(10)

func work_on(id: String) -> void:
	build = id
	station = game.runtime.definition(id).only_station
	bench = bench_of(station)

func hung(id := Tray.AIR) -> bool:
	work_on(id)
	var drawer: Node3D = game.components.drawer_of(id)
	var cue = game.manual_placement_guidance
	cue.update()
	if drawer == null:
		expect(build_glows(),id+" shelf glows")
		return await super(id)
	expect(cue.source_outlines.any(func(o):return lit(o,drawer)),id+" drawer glows")
	var point: Vector3 = drawer.global_transform*Vector3(0,.02,.27)
	var feet: Vector3 = point+drawer.global_basis.z*1.2
	await aim(id,point,Vector3(feet.x,.025,feet.z))
	expect(aimed("assembly","build",id),id+" in drawer: "+told()+" "+shown())
	driver.tap(KEY_E)
	await frames(4)
	expect(at(id) == "held","E takes "+id+": "+at(id)+" "+toast())
	return at(id) == "held" and await set_on_bench()

func build_glows() -> bool:
	var cue = game.manual_placement_guidance
	return cue.assembly_ghost.get_children().any(func(node):return node.is_visible_in_tree() and node.material_override == cue.material)

func set_on_bench() -> bool:
	game.manual_placement_guidance.update()
	expect(build_glows(),station+" stand glows")
	return await super()

func carried_over(sid: String) -> bool:
	# After fitting the sectors the player still aims at the pedal pair.
	# Check the pickup contour, then look aside to check the manual glow too.
	if game.target.get("type")=="assembly" and game.target.get("build")==sid:
		expect(lit(game.interaction_outline,game.bodies[sid]) or lit(work.outline,game.bodies[sid]),sid+" outlined under the aim")
		driver.look_angles(PI/2,0)
		await frames(4)
	game.manual_placement_guidance.update()
	expect(build_glows(),sid+" build glows")
	work_on(sid)
	var held := await grasped()
	work_on(Tray.BASE)
	return held

func pages(first: int, last: int) -> bool:
	var chapter: Dictionary = game.manual_progress.chapters().filter(func(c):return c.id == "cockpit_pedals")[0]
	for step in chapter.steps.slice(first-1,last):
		game.manual_progress.pin(step.owner,step.page)
		await frames(3)
		print("PEDAL ",step.title)
		if not await page_built(step):return false
		expect(page_done(step.owner,step.page),step.title+" complete")
	return true

func knob_turned(command: String, title: String) -> bool:
	if command=="rack":return await carry_finished("pedal_rack",Vector3.LEFT*1.35)
	var entries: Array = tray.controls()
	expect(entries.size() == 1 and entries[0].action == command,title+" offers "+command)
	if entries.is_empty():return false
	if command=="push":
		check_full_hands(tray,command)
		await frames(4)
	var entry: Dictionary = entries[0]
	await aim(command,entry.point,front(station))
	expect(aimed("equipment","action",command),command+" at bench: "+told()+" "+shown())
	await frames(3)
	expect(tray.ghost.is_visible_in_tree() and game.manual_control_guidance.outlines.any(func(o):return lit(o,entry.node)),command+" control and ghost")
	expect(tray.hand_arrows!=null and tray.hand_arrows.is_visible_in_tree() and tray.hand_arrows.get_child_count()==3,"direction shown before "+command)
	driver.click()
	await frames(1)
	for tick in 14:
		var event := InputEventMouseMotion.new()
		event.relative = (Vector2.RIGHT if command=="turn" else Vector2.DOWN)*10
		game.automation.send(event)
		await frames(1)
		if tick == 6 and command in ["push","slow"]:expect(tray.plume.is_visible_in_tree(),"air leaving the vent")
		if tick == 6:expect(tray.travel > 0 and tray.travel < 1 and glow(false),command+" moving with ghost "+str([tray.travel,tray.demand,tray.grip,game.desktop_input.dragging()]))
	if command=="slow":
		expect(tray.travel < .6,"second stroke metered")
		await frames(78)
	expect(glow(true),command+" reaches green at the stop: "+str(tray.travel))
	driver.click(MOUSE_BUTTON_LEFT,false,false)
	await frames(5)
	expect(tray.made.has(command),command+" worked")
	return tray.made.has(command)

func glow(ready: bool) -> bool:
	var color: Color = tray.ghost.material.get_shader_parameter("glow_color")
	return tray.ghost.is_visible_in_tree() and color.is_equal_approx(Tray.Target.GHOST_READY_COLOR if ready else Tray.Target.GHOST_COLOR)

func supplied_to(n: int) -> void:
	var stages := Stages.new(game)
	var chapter: Dictionary = game.manual_progress.chapters().filter(func(c):return c.id == "cockpit_pedals")[0]
	for step in chapter.steps.slice(0,n):
		work_on(step.owner)
		if at(build) == "loose":expect(stages._on_stand(build).is_empty(),"setup "+build)
		for obj in step.definition.objectives:
			if obj.op=="operate":tray.work(build,obj.command)
			if obj.op=="seat":expect(stages._mount_cylinder(obj.slot,build,obj.slot).is_empty(),"setup "+obj.slot)
		if not step.definition.slots.is_empty():stages._fill(build,step.definition.slots)
		game.refresh_assembly_collision(build)
	await frames(32)

## Inspect the actual material and visible mesh copies.
func click() -> void:
	game._update_target()
	expect(game.ghost.is_visible_in_tree() and game.ghost_material.albedo_color == game.SNAP_READY_COLOR,
		"green preview "+told())
	super()

func lit(outline: Node, node: Node) -> bool:
	return outline.focused == node and outline.copies.values().any(func(pair):return pair.outline.is_visible_in_tree() and pair.outline.material_override != null)

func taken(sid: String) -> bool:
	var cue = game.manual_placement_guidance
	var kind: String = game.model.slot_definition(build,sid).accepts
	if game.model.pocket_for(kind) < 0:
		cue.update()
		var bin = game.bins[kind]
		if bin.has_node("ShelfPart"):bin = bin.get_node("ShelfPart")
		expect(cue.source_outlines.any(func(outline):return lit(outline,bin)) or lit(game.interaction_outline,bin),
			kind+" drawer or shelf glows")
	return await super(sid)

func fitted(open: Array, title: String) -> String:
	var cue = game.manual_placement_guidance
	cue.update()
	# After a screw, the next hole may be behind the sensor. Check the
	# through-work material there, then the ordinary glow from in front.
	if open.size()==1 and turning.glows_through(build,open[0]):
		var destination: Dictionary = work.place(build,open[0])
		expect(not work.seen(destination),"through-work glow belongs to a hidden hole "+str(open[0]))
		await aim("in front of the connection",destination.point,front(station,destination.point.x-game.stations[station].global_position.x))
		await frames(4)
		expect(work.seen(destination),"the connection is visible from in front "+str(open[0]))
		cue.update()
	var visible: bool = cue.assembly_ghost.is_visible_in_tree() or cue.component_ghosts.any(func(g):return g.is_visible_in_tree() and g.material_override == cue.material)
	expect(visible or game.ghost.is_visible_in_tree(),str(open[0])+" destination glows")
	if title == "Pedal sectors" and open.size()==2:
		var a: Vector3 = game.components.slot_point(build,open[0])
		var b: Vector3 = game.components.slot_point(build,open[1])
		expect(is_equal_approx(a.distance_to(b),.142),"either end of one hub")
		return await super([open[1]],title)
	return await super(open,title)
