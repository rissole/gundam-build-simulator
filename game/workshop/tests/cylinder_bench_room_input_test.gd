extends "res://tests/kit/core_bench_input.gd"
## Room for the next hip cylinder, by real input (F10, 2026-12-26: with four finished ones
## on the four benches, one glowed to be moved, and once it was in the hands nothing was
## lit). The place it first lay glows for it, a click sets it there, and the bench it left
## takes the cylinder the page is about. Then the same with its home full: the place that
## glows is on the clear floor in front, and it lies still there (2026-12-26: left to
## physics, about one place in forty on that floor swallowed it). Supplied: the finished
## cylinders, and what fills the home.
var DONE := {"cyl_2":"bench_1_span","cyl_6":"bench_2_span","cyl_4":"bench_3_span","cyl_5":"bench_4_span"}

func _initialize() -> void:call_deferred("run")

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("hip_cylinders_a"))
	for build in DONE:await supply(build,DONE[build],game.runtime.definition(build).manual.size())
	await frames(4)
	var left: String = await round_of("cyl_1","")
	if left.is_empty():return finish("CYLINDER_BENCH_ROOM_INPUT")
	await supply("cyl_1",left,game.runtime.definition("cyl_1").manual.size())
	DONE["cyl_1"] = left
	await round_of("cyl_3","its home is full")
	finish("CYLINDER_BENCH_ROOM_INPUT")

## One more cylinder's turn, the benches full. Returns the bench it got.
func round_of(WANTED: String, full: String) -> String:
	await frames(4)
	var guidance: Node = game.manual_placement_guidance
	expect(str(game.manual_progress.tracked().owner) == WANTED and goals().size() == 1 and goals()[0] in DONE,"no bench is free: a finished cylinder glows "+str(goals()))
	var moved: String = goals()[0] if not goals().is_empty() else "cyl_2"
	var bench: String = DONE.get(moved,"")
	var home: AABB = game.components.home_pose(moved)*SolidHandling.bounds(game.bodies[moved])
	if not full.is_empty():
		var block := StaticBody3D.new();block.collision_layer = PhysicsLayers.WORLD;game.add_child(block)
		game.box(block,Vector3.ZERO,home.size+Vector3(.7,.7,.7),game.material(Color.GRAY),true)
		for body in block.find_children("*","StaticBody3D",true,false):body.collision_layer = PhysicsLayers.WORLD
		block.global_position = home.get_center()
		await frames(4)
	await take_home(moved)
	await frames(4)
	expect(goals() == ["home "+moved] and guidance.assembly_ghost.visible,moved+" in the hands: its place on the table glows "+str(goals()))
	expect(guidance.cue_marker.visible,"and the marker points there")
	var place: Transform3D = game.components.set_down_pose(moved) if game.components.has_method("set_down_pose") else game.bodies[WANTED].global_transform
	var middle_of: Vector3 = place*SolidHandling.bounds(game.bodies[moved]).get_center()
	if not full.is_empty():
		var lies: AABB = place*SolidHandling.bounds(game.bodies[moved])
		expect(lies.position.y > 0 and lies.position.y < .05 and lies.size.y < .5 and not lies.intersects(home),full+": the place is on the floor, lying down: "+str(lies))
	for away in [Vector3(-1.3,0,0),Vector3(1.3,0,0),Vector3(0,0,1.3),Vector3(0,0,-1.3)]:
		await aim("on the floor in front of the place",middle_of,Vector3(middle_of.x+away.x,.025,middle_of.z+away.z))
		if target().get("action","") == "put:"+moved and key_line() == "Click Place":break
	expect(game.player.is_on_floor() and target().get("action","") == "put:"+moved and key_line() == "Click Place","aimed at, its place takes it: "+str(target().get("action",target().get("type","")))+" "+shown().replace("\n"," | ")+" / "+key_line())
	expect(winder.rack_piece.visible and winder.rack_piece.material_override != null and winder.rack_piece.material_override.albedo_color.is_equal_approx(game.SNAP_READY_COLOR) and not guidance.assembly_ghost.visible,"the place turns green")
	click()
	await frames(120)
	expect(at(moved) == "loose" and game.held_build().is_empty() and game.bodies[moved].global_position.distance_to(place.origin) < .005 and game.bodies[moved].global_basis.is_equal_approx(place.basis),"a click sets it down there, where it stays: "+at(moved)+" "+str(game.bodies[moved].global_position-place.origin)+" "+toast())
	expect(goals() == [WANTED],"then the next cylinder glows "+str(goals()))
	await take_home(WANTED)
	await frames(4)
	expect(goals() == [bench],"and the bench the other left "+str(goals()))
	var stand: Vector3 = game.stations[bench].global_position
	await aim("at the front of the bench",stand,Vector3(stand.x,.025,float(World.benches().filter(func(spec):return spec.get("span",{}).get("id","") == bench)[0].z1)+.7))
	await caught_up(game.bodies[WANTED])
	click()
	await frames(4)
	expect(at(WANTED) == "station:"+bench,"where a click hangs it: "+at(WANTED)+" "+toast())
	return bench if at(WANTED) == "station:"+bench else ""

func goals() -> Array:return game.manual_placement_guidance.placements().map(func(goal):return goal.get("station",goal.get("pickup",goal.get("sid","home "+str(goal.get("home",""))))))
