extends "res://tests/kit/leg_engine_bench.gd"
## Use the real bins, pockets, workbench and controls. Supply only the
## pages before the one under test. The crane has its own ridden case.
const FIRST = "booster_ring_1"
const SECOND = "booster_ring_2"
const Target = preload("res://scripts/rig_target.gd")
var latch: Node

func begin() -> void:
	started = Time.get_ticks_msec()
	adopt_ring(await boot_workshop("foot"))
	work_on(FIRST)
	await hang_ring()

func adopt_ring(workshop: Node) -> void:
	adopt(workshop)
	latch = game.equipment.get_equipment("ring_catch")
	for chapter in game.manual_progress._data.chapters:
		if chapter.id=="booster_rings":chapter.after=[]

func work_on(id: String) -> void:
	build = id
	station = game.runtime.definition(id).only_station
	bench = bench_of(station)

func hang_ring() -> void:
	var error: String = game.automation.suspend_at_station(build,station)
	expect(error.is_empty(),build+" on "+station+": "+error)
	game.manual_progress.pin(build,0)
	await frames(4)
	expect(latch.rings[build].support.is_visible_in_tree(),build+" held by its stand")

## The stand has no body, so a click passes it: nothing of it may hide what the player is sent to.
func seen_past_stand(point: Vector3, label: String) -> void:
	var eye: Vector3 = game.camera.global_position
	var hidden := []
	for piece: MeshInstance3D in latch.rings[build].support.get_children():
		var to_piece: Transform3D = piece.global_transform.affine_inverse()
		var hit: Dictionary = piece.mesh.generate_triangle_mesh().intersect_segment(to_piece*eye,to_piece*point)
		if not hit.is_empty() and (piece.global_transform*hit.position).distance_to(point)>.02:hidden.append("%s %.3f before it"%[piece.name,(piece.global_transform*hit.position).distance_to(point)])
	expect(hidden.is_empty(),label+" shows past the stand: "+", ".join(hidden))

func round_trip(page: int) -> void:
	var filename := "user://chamber-%d.json"%OS.get_process_id()
	game.save.path = filename
	var error: String = game.save.save_now()
	var before: Dictionary = latch.capture()
	var loaded: Node = await Roundtrip.boot_isolated(self,filename)
	var after: Dictionary = loaded.equipment.get_equipment("ring_catch").capture()
	expect(error.is_empty() and loaded.restored_save,"reload the rings: "+error)
	for id in [FIRST,SECOND]:
		var a: Dictionary = game.model.assemblies[id]
		var b: Dictionary = loaded.model.assemblies[id]
		expect(a.location==b.location and a.slots==b.slots,id+" keeps all pieces fitted")
		expect(before[id].made==after[id].made,id+" same test stops")
		expect(is_equal_approx(before[id].stroke,after[id].stroke),id+" restores the knob")
	var turned: Basis = loaded.equipment.get_equipment("work_stands").stands[station].pose
	expect(turned.is_equal_approx(work.stands[station].pose),"hangs there as it was turned: "+str(turned.get_euler()))
	game.free()
	adopt_ring(loaded)
	game.manual_progress.pin(build,page)
	preload("res://scripts/workshop_save.gd").delete(filename)
	await frames(3)

func fit_group(group: String) -> bool:
	var open: Array = latch.rings[build].groups[group].duplicate()
	while not open.is_empty():
		if not await taken(open[0]):return false
		var sid := await fitted(open,group)
		if sid.is_empty():return false
		seen_past_stand(game.components.slot_point(build,sid),sid)
		open.erase(sid)
	return true

func guide_at(command: String, ready: bool) -> bool:
	var color: Color = latch.ghost.material.get_shader_parameter("glow_color")
	return latch.ghost.is_visible_in_tree() and game.manual_control_guidance.objective.get("command","")==command and game.manual_progress.tracked().owner==build and color.is_equal_approx(Target.GHOST_READY_COLOR if ready else Target.GHOST_COLOR)

## Pulls the catch knob by hand from the floor: all the way, or part way, which proves nothing.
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
	seen_past_stand(latch._entries(build,"pull")[0].point,"the knob")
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

## All four from the front of the bench: what the ring hides, holding R brings round. The aim may
## meet another open place before the one meant, as good as it. With `save_after` screws in, the
## bench is saved and loaded, and the rest goes on from there.
func drive_screws(save_after := 0) -> bool:
	var open: Array = latch.rings[build].groups["H-12035@track"].duplicate()
	var brought := 0
	while not open.is_empty():
		var sid: String = open[0]
		if not await taken(sid):return false
		for x in [0.0,-.4,.4]:
			await aim("workbench, at the screw's place",game.components.slot_point(build,sid),front(station,x))
			if not _open_place(open) and work.offer().get("sid","") in open:
				if await turning.brought(station):brought += 1
				await aim("workbench, at the screw's place",game.components.slot_point(build,sid),front(station,x))
			if _open_place(open):break
		var place := str(target().get("sid",""))
		expect(_open_place(open) and game.player.is_on_floor(),"reachable screw "+sid+": "+told())
		if not _open_place(open):return false
		seen_past_stand(game.components.slot_point(build,place),place)
		click()
		await frames(3)
		expect(filled(build,place) and work.stands[station].pose.y==Vector3.UP,"seat "+place+": "+toast())
		if not filled(build,place):return false
		open.erase(place)
		if 4-open.size()!=save_after:continue
		await round_trip(1)
		expect(open.all(func(id):return not filled(build,id)) and work.freedom(station)==Vector3.UP and not page_done(build,1),"loaded with %d of the four screws in, the ring still only spins"%save_after)
	expect(brought>0,"holding R brings the far screws' places round")
	return true

func _open_place(open: Array) -> bool:return open.any(func(sid):return aimed("component","sid",sid))
