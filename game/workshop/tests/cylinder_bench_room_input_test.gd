extends "res://tests/kit/core_bench_input.gd"
## Room for the next hip cylinder, by real input (F10, 2026-12-26: with four finished ones
## on the four benches, one glowed to be moved, and once it was in the hands nothing was
## lit). The place it first lay glows for it, a click sets it there, and the bench it left
## takes the cylinder the page is about. Then the same with its home full: the place that
## glows is on the clear floor in front, and it lies still there (2026-12-26: left to
## physics, about one place in forty on that floor swallowed it). Saved and loaded, the two
## set down stand where they stood; from a save that doesn't say where, each gets a clear
## place of its own (the load threw them about). Supplied: the finished cylinders, and what
## fills the home.
const Roundtrip = preload("res://tests/kit/save_roundtrip.gd")
var DONE := {"cyl_2":"bench_1_span","cyl_6":"bench_2_span","cyl_4":"bench_3_span","cyl_5":"bench_4_span"}

func _initialize() -> void:call_deferred("run")

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("hip_cylinders_a"))
	# Three finished cylinders end the left chapter, whichever they are. Here its three are its own, so
	# that it still wants one with the benches full of finished ones.
	for chapter in game.manual_progress._data.chapters:
		if chapter.id == "hip_cylinders_a":chapter.distinct = true
	for build in DONE:await supply(build,DONE[build],game.runtime.definition(build).manual.size())
	await frames(4)
	var left: String = await round_of("cyl_1","")
	if left.is_empty():return finish("CYLINDER_BENCH_ROOM_INPUT")
	await supply("cyl_1",left,game.runtime.definition("cyl_1").manual.size())
	DONE["cyl_1"] = left
	await round_of("cyl_3","its home is full")
	await after_a_load()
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
	var place: Transform3D = game.components.set_down_pose(moved)
	if not full.is_empty():
		var lies: AABB = place*SolidHandling.bounds(game.bodies[moved])
		expect(lies.position.y > 0 and lies.position.y < .05 and lies.size.y < .5 and not lies.intersects(home),full+": the place is on the floor, lying down: "+str(lies))
	await aim_set_down(moved)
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

func after_a_load() -> void:
	var path := "user://cylinder_bench_room_%d.json"%OS.get_process_id()
	var saved: Dictionary = game.save.snapshot()
	var stood := {}
	for build in game.builds:
		if game.components.stands_still(build):stood[build] = game.bodies[build].global_transform
	expect(stood.size() == 2 and saved.standing.size() == 2,"two were set down and stand still "+str(stood.keys()))
	for told in [true,false]:
		if not told:saved.erase("standing")
		expect(Roundtrip.Save.new(game,path).write(saved).is_empty(),"saved")
		var other: Node = await Roundtrip.boot_isolated(self,path)
		var loaded := {}
		for build in stood:loaded[build] = other.bodies[build].global_transform
		if told:expect(stood.keys().all(func(build):return lies_at(loaded[build],stood[build])),"loaded, they stand where they stood")
		await frames(120)
		for build in stood:
			var body: WorkshopPart = other.bodies[build]
			var box: AABB = body.global_transform*SolidHandling.bounds(body)
			expect(lies_at(body.global_transform,loaded[build]) and body.freeze,("" if told else "from a save without their places, ")+build+" stands still from the first moment: "+str(body.global_position-loaded[build].origin))
			expect(box.position.y > 0 and other.components._fits(SolidHandling.shapes(body),body.global_transform,other.components._others(build)),build+" is in nothing: "+str(box))
		other.get_parent().free()
	DirAccess.remove_absolute(path)

func lies_at(a: Transform3D, b: Transform3D) -> bool:return a.origin.distance_to(b.origin) < .004 and a.basis.is_equal_approx(b.basis)

func goals() -> Array:return game.manual_placement_guidance.placements().map(func(goal):return goal.get("station",goal.get("pickup",goal.get("sid","home "+str(goal.get("home",""))))))
