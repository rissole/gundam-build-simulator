extends "res://tests/chamber_swap_test.gd"
## The second chamber's own stage as it loads: the first chamber stands finished, and the second
## flare is lit and arrowed to from where the player starts, with nothing in the hands. The first
## throat ring picked up takes the light to its groove; put down, it goes back. Then E swaps.

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("booster_chamber_second"))
	await frames(20)
	expect(lit() == SECOND and game.model.milestone(FIRST,"ready"),"the stage starts on the second chamber: "+lit())
	var flare: Node3D = game.assembly_node(SECOND)
	var marker: Node = game.manual_cue_marker
	expect(marker.marker.visible or marker.edge_arrow.visible,"an arrow shows the way to it")
	expect(marker.pointed is Vector3 and (marker.pointed-game.assembly_node(SECOND).global_position).slide(Vector3.UP).length() < .6,"and points at it: "+str(marker.pointed))
	driver.look(flare.global_position)
	await frames(6)
	expect(swap_lit(),"the second flare glows when it is looked at from there: "+str(game.manual_control_guidance.visible_controls))
	build = SECOND
	if await taken(RING%2):
		await frames(10)
		expect(not swap_lit() and ring_place_drawn(),"with its throat ring in the hands the groove is lit instead: "+str(game.manual_placement_guidance.placements()))
		driver.look_angles(PI,0.0)
		await frames(20)
		driver.tap(KEY_Q);await frames(20)
		driver.look(flare.global_position)
		await frames(6)
		expect(swap_lit(),"with the ring put down the flare is lit again: "+str(game.manual_control_guidance.visible_controls))
	await at_swap()
	expect(aimed("equipment","action","swap:"+SECOND) and key_line() == "E Swap","E is offered there: %s '%s'"%[told(),key_line()])
	driver.tap(KEY_E);await frames(6)
	expect(game.model.milestone(SECOND,"ready") and lit() == "booster_fuel_plug_1","E swaps in the finished chamber, and the manual goes on: %s '%s'"%[lit(),toast()])
	finish("CHAMBER_FINISHED")

## The throat ring's groove glows, whatever else the page still wants fetched.
func ring_place_drawn() -> bool:
	return game.manual_placement_guidance.component_ghosts.any(func(ghost):return ghost.is_visible_in_tree() and ghost.global_position.distance_to(game.slot_pose(SECOND,RING%2).origin) < .001)

func swap_lit() -> bool:return game.assembly_node(SECOND) in game.manual_control_guidance.visible_controls
