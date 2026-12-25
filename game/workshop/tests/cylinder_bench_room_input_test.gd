extends "res://tests/kit/core_bench_input.gd"
## Room for the next hip cylinder, by real input (F10, 2026-12-26: with four finished ones
## on the four benches, one glowed to be moved, and once it was in the hands nothing was
## lit). The place it first lay glows for it, a click sets it there, and the bench it left
## takes the cylinder the page is about. Supplied: the four finished cylinders.
const WANTED = "cyl_1"
const DONE = {"cyl_2":"bench_1_span","cyl_3":"bench_2_span","cyl_4":"bench_3_span","cyl_5":"bench_4_span"}

func _initialize() -> void:call_deferred("run")

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("hip_cylinders_a"))
	for build in DONE:await supply(build,DONE[build],game.runtime.definition(build).manual.size())
	await frames(4)
	var guidance: Node = game.manual_placement_guidance
	expect(str(game.manual_progress.tracked().owner) == WANTED and goals().size() == 1 and goals()[0] in DONE,"no bench is free: a finished cylinder glows "+str(goals()))
	var moved: String = goals()[0] if not goals().is_empty() else "cyl_3"
	var bench: String = DONE.get(moved,"")
	await take_home(moved)
	await frames(4)
	expect(goals() == ["home "+moved] and guidance.assembly_ghost.visible,moved+" in the hands: its place on the table glows "+str(goals()))
	expect(guidance.cue_marker.visible,"and the marker points there")
	var place: Transform3D = game.components.set_down_pose(moved) if game.components.has_method("set_down_pose") else game.bodies[WANTED].global_transform
	var middle_of: Vector3 = place*SolidHandling.bounds(game.bodies[moved]).get_center()
	await aim("on the floor in front of the table",middle_of,Vector3(middle_of.x-1.3,.025,middle_of.z))
	expect(game.player.is_on_floor() and target().get("action","") == "put:"+moved and key_line() == "Click Place","aimed at, its place takes it: "+str(target().get("action",target().get("type","")))+" "+shown().replace("\n"," | ")+" / "+key_line())
	expect(winder.rack_piece.visible and winder.rack_piece.material_override != null and winder.rack_piece.material_override.albedo_color.is_equal_approx(game.SNAP_READY_COLOR) and not guidance.assembly_ghost.visible,"the place turns green")
	click()
	await frames(40)
	expect(at(moved) == "loose" and game.held_build().is_empty() and game.bodies[moved].global_position.distance_to(place.origin) < .05,"a click sets it down there: "+at(moved)+" "+str(game.bodies[moved].global_position-place.origin)+" "+toast())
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
	finish("CYLINDER_BENCH_ROOM_INPUT")

func goals() -> Array:return game.manual_placement_guidance.placements().map(func(goal):return goal.get("station",goal.get("pickup",goal.get("sid","home "+str(goal.get("home",""))))))
