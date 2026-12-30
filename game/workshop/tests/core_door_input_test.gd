extends "res://tests/core_nose_input_test.gd"
## The last two pages, from the real end of the coil chapter.
var controls: Node

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("core_door"))
	saddles = game.equipment.get_equipment("core_saddles")
	controls = game.equipment.get_equipment("core_controls")
	var error := Stages.new(game).finish_door(62)
	expect(error.is_empty(),"the plate and lever reach the long hold "+error)
	if error.is_empty():await bench_test()
	finish("CORE_DOOR_INPUT")

func take_control(command: String, stands: Array) -> bool:
	await frames(8)
	var entries: Array = game.manual_control_guidance.asked_entries()
	var found: Array = entries.filter(func(entry):return entry.get("manual_command","")==command)
	expect(not found.is_empty(),command+" lights the handle "+controls._current()+" "+str(game.manual_progress.tracked().get("title")))
	if found.is_empty():return false
	stand = Vector3.ZERO
	var key: String = found[0].action
	var seen := await aim_from_floor(command,func():return found[0].point,func():return target().get("action")==key and game.automation.access_error().is_empty(),stands)
	expect(seen,command+" in reach")
	if not seen:return false
	driver.key(KEY_E)
	await frames(2)
	expect(controls.active==key,"E holds "+key)
	return controls.active==key

func move_hand(motion: Vector2) -> void:
	var event := InputEventMouseMotion.new()
	event.relative = motion
	game.automation.send(event)
	await frames(2)

func release_hand() -> void:
	driver.key(KEY_E,false)
	await frames(4)

func bench_test() -> void:
	var feet := [front("bench_1_span"),front("bench_1_span",.5),front("bench_1_span",-.5)]
	if not await take_control("throw",feet):return
	await move_hand(Vector2(90,0))
	await frames(18)
	await release_hand()
	await frames(35)
	expect(controls.lever.angle==0,"a short pull springs back")
	for command in ["throw","raise"]:
		if not await take_control(command,feet):return
		await move_hand(Vector2(260,0) if command=="throw" else Vector2(0,-250))
		await frames(133)
		await release_hand()
		expect(controls.lever.home==(command=="throw"),command+" reaches the stop")
	await carry_to_rig("door")
	if not filled(SHELL,"door"):return
	sweep()
	var rear := [Vector3(3.65,.04,15.25),Vector3(3.2,.04,15.65)]
	if not await take_control("hang",rear):return
	await move_hand(Vector2(0,-40))
	await release_hand()
	var gap: float = controls.hanging
	await saved("partly hung")
	expect(gap>0 and gap<.12 and is_equal_approx(gap,controls.hanging),"the push restores between stops")
	if not await take_control("hang",rear):return
	await move_hand(Vector2(0,-60))
	await release_hand()
	expect(controls.hanging==0 and page_done(SHELL,15),"door stays open on the hinge")

## The hinge travels straight toward the nose. Projecting the meshes onto
## the transverse axis bounds every intermediate point of that translation.
func sweep() -> void:
	var right := -INF
	var left := INF
	var count := 0
	for id in ["core_door","core_lead_1","core_lead_2","core_lead_3","core_lead_4","core_cap"]:
		var pieces: Array = game.runtime.visual_pieces(id)
		expect(not pieces.is_empty(),id+" has solids for the hanging path")
		for part in pieces:
			var mesh: Mesh = part.visual.mesh
			var pose: Transform3D = part.visual.global_transform
			if id=="core_door":count+=1
			for surface in mesh.get_surface_count():
				var points: PackedVector3Array = mesh.surface_get_arrays(surface)[Mesh.ARRAY_VERTEX]
				for point in points:
					var x: float = (pose*point).x
					if id=="core_door":right=maxf(right,x)
					else:left=minf(left,x)
	expect(count>=208 and left-right>.5,"all %d door pieces clear every lead throughout the push by %.3f m"%[count,left-right])
