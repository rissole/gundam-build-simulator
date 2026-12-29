extends "res://tests/kit/core_bench_input.gd"
## A hip cylinder set down out of the way, by real input (2026-12-26 review): it comes down
## when the part it stood on is taken, a place something has come into passes its glow on
## instead of the click setting the cylinder down elsewhere, and only what moves a build or
## a part makes the game look for room again (four finished ones on the benches cost every
## washer pocketed a quarter of a second). Supplied: the cylinders on the benches, the part
## on the shelf, the crate on the floor and what the taps on drawers do.
const DONE := {"cyl_6":"bench_2_span","cyl_4":"bench_3_span","cyl_5":"bench_4_span"}

func _initialize() -> void:call_deferred("run")

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("hip_cylinders_a"))
	# Three finished cylinders end the left chapter, whichever they are. Here its three are its own, so
	# that it still wants one with the benches full of finished ones.
	for chapter in game.manual_progress._data.chapters:
		if chapter.id == "hip_cylinders_a":chapter.distinct = true
	for build in DONE:await supply(build,DONE[build],game.runtime.definition(build).manual.size())
	# The page is about one already begun, off the bench, so the bare one is what must go.
	await supply("cyl_1","bench_1_span",1)
	await take_home("cyl_1")
	var aside: String = game.components.put_home("cyl_1")
	expect(aside.is_empty() and at("cyl_1") == "loose","setup: a cylinder begun lies on its shelf "+aside)
	var error: String = game.automation.suspend_at_station("cyl_2","bench_1_span")
	expect(error.is_empty(),"setup: a bare cylinder on the first bench "+error)
	await stood_on_a_part("cyl_2")
	await supply("cyl_1","bench_1_span",game.runtime.definition("cyl_1").manual.size())
	await no_look_for_a_washer()
	await something_comes_into_the_place()
	finish("CYLINDER_SET_DOWN_INPUT")

func stood_on_a_part(build: String) -> void:
	var components: Node = game.components
	var bare: AABB = components.home_pose(build)*SolidHandling.bounds(game.bodies[build])
	var part: WorkshopPart = lay_part(Vector3(bare.get_center().x,bare.position.y,bare.get_center().z))
	if part == null:return
	await frames(60)
	expect(goals() == [build],"no bench is free: the bare cylinder glows "+str(goals()))
	await take_home(build)
	await frames(4)
	var place: Transform3D = await aim_set_down(build)
	var high: float = place.origin.y-components.home_pose(build).origin.y
	click()
	await frames(20)
	expect(at(build) == "loose" and game.bodies[build].global_position.distance_to(place.origin) < .005 and high > .02,"set down on the part on its shelf, %.3f m up"%high)
	components.collect(part.kind,false,part.uid)
	await frames(2)
	expect(components.held_body == part,"the part is taken")
	await frames(40)
	var low: float = (game.bodies[build].global_transform*SolidHandling.bounds(game.bodies[build])).position.y-bare.position.y
	expect(at(build) == "loose" and absf(low) < .005 and components.stands_still(build),"the cylinder has come down on to the shelf: %.3f m above it"%low)
	components.drop(true)
	await frames(4)

## A loose part 2 to 5 cm high lying at `at`.
func lay_part(at: Vector3) -> WorkshopPart:
	for kind in game.model.definitions.parts:
		if game.model.definitions.parts[kind].carry_class == "pocket":continue
		var uid: String = game.model.find_item(kind,"bin")
		if uid.is_empty():continue
		game._spawn_loose(uid)
		var part: WorkshopPart = game.loose[uid]
		var box: AABB = SolidHandling.bounds(part)
		if box.size.y > .02 and box.size.y < .055 and maxf(box.size.x,box.size.z) < .35:
			game.model.set_item_location(uid,"loose")
			part.global_position = at-box.get_center()+Vector3.UP*(box.size.y/2+.003)
			game.model.changed.emit()
			return part
		game.loose.erase(uid);part.free()
	expect(false,"setup: no part is low enough")
	return null

func no_look_for_a_washer() -> void:
	var small := ""
	for kind in game.model.definitions.parts:
		if game.model.definitions.parts[kind].carry_class == "pocket" and not game.model.find_item(kind,"bin").is_empty():small = kind;break
	await frames(4)
	expect(goals().size() == 1 and goals()[0] != "cyl_3" and game.components._set_down.size() >= 4,"all four benches are looked at: "+str(goals()))
	var looks: int = game.components.looks
	for turn in 3:
		game.components.collect(small)
		await frames(3)
	expect(game.model.count_at(small,"pocket") >= 3 and game.components.looks == looks,"three of %s pocketed: %d more looks for room"%[small,game.components.looks-looks])

func something_comes_into_the_place() -> void:
	var moved: String = goals()[0]
	var looks: int = game.components.looks
	await take_home(moved)
	await frames(4)
	expect(game.components.looks > looks,"a cylinder in the hands is looked at again")
	var first: Transform3D = await aim_set_down(moved)
	var crate := StaticBody3D.new();crate.collision_layer = PhysicsLayers.WORLD
	var solid := CollisionShape3D.new();solid.shape = BoxShape3D.new();solid.shape.size = Vector3(.3,.3,.3)
	crate.add_child(solid);game.add_child(crate)
	crate.global_position = first*SolidHandling.bounds(game.bodies[moved]).get_center()
	await frames(4)
	expect(winder.rack_piece.visible and winder.rack_piece.global_transform.is_equal_approx(first) and key_line() == "Click Place","nothing has told the glow yet: "+key_line())
	click()
	await frames(4)
	var second: Transform3D = game.components.set_down_pose(moved)
	expect(at(moved) == "held" and second.origin.distance_to(first.origin) > .1,"the cylinder stays in the hands and the glow has moved: "+at(moved)+" "+str(second.origin-first.origin))
	await aim_set_down(moved)
	expect(winder.rack_piece.visible and winder.rack_piece.global_transform.is_equal_approx(second),"the new place is the green one")
	click()
	await frames(60)
	expect(at(moved) == "loose" and game.bodies[moved].global_position.distance_to(second.origin) < .005,"the next click sets it down there: "+str(game.bodies[moved].global_position-second.origin)+" "+toast())

func goals() -> Array:return game.manual_placement_guidance.placements().map(func(goal):return goal.get("pickup",goal.get("station",goal.get("sid","home "+str(goal.get("home",""))))))
