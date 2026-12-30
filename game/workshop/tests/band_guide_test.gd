extends "res://tests/kit/band_bench.gd"
## Both bands on their long holds. Stop halfway through the first stroke,
## turn the bench, save and resume, and work the other handle out of order.

func run() -> void:
	await begin()
	for owner in [SECOND,BAND]:
		work_on(owner)
		await supply_pages_before(4)
	game.manual_progress.pin(BAND,4)
	await frames(3)
	# The start is across the room. The stop waits for a reachable grip.
	expect(handle.ghost.requested() and not handle.ghost.visible,"the first stop stays dark out of reach")
	if await swing(true,true,true,0):await resume_stroke()
	finish("BAND_GUIDE")

func resume_stroke() -> void:
	var fraction: float = handle.bands[BAND].at
	await roll(true)
	await round_trip(true)
	await frames(3)
	var first: Dictionary = handle.bands[BAND]
	expect(is_equal_approx(first.at,fraction) and first.made.is_empty() and guide_at(BAND,true,false),"reload the partial angle and its unfinished open cue")
	var handle_rail: String = first.spec.groups["BP-309"][0]
	var moved: Transform3D = first.poses[handle_rail]
	expect(is_equal_approx(moved.basis.get_rotation_quaternion().get_angle(),deg_to_rad(155)*fraction) and handle._mesh(BAND,handle_rail).transform.is_equal_approx(moved*game.runtime.local_slot_pose(BAND,handle_rail,false)),"reload the physical rail at the saved angle")
	# The other grip can really be turned with the first page still tracked.
	var first_feet: Vector3 = game.player.global_position
	work_on(SECOND)
	if not await swing(true,false,false,1):return
	expect(not handle.ghost.visible and handle.ghost.requested() and handle.guided==BAND and handle.stop==1.0,"the other bench keeps the first destination pending and dark")
	var other_feet: Vector3 = game.player.global_position
	await aim("return to the first band",game.stations[game.runtime.definition(BAND).only_station].global_position,first_feet)
	expect(guide_at(BAND,true,false),"the first stop returns at its saved angle before any new drag")
	await aim("return to the second band",game.stations[station].global_position,other_feet)
	expect(first.at==fraction and first.made.is_empty() and handle.bands[SECOND].made.has("open"),"opening the other band out of order leaves the first stroke alone")
	game.manual_progress.pin(SECOND,4)
	await frames(3)
	await roll(false)
	if not await swing(false,false,true,0):return
	if not await fit_pages(4,4):return
	await pinned(game,SECOND)
	work_on(BAND)
	game.manual_progress.pin(BAND,4)
	await frames(3)
	if not await swing(true,false,true,1):return
	if not await swing(false,false,true,0):return
	expect(game.model.milestone(SECOND,"ready") and first.made.has("shut"),"the first grip can finish the restored stroke without disturbing the pinned second band")

func roll(opening: bool) -> void:
	var ghost: Node3D = handle.ghost
	var body: Node3D = game.bodies[build]
	expect(guide_at(build,opening,false),build+" starts with the matching stop")
	if ghost.get_child_count()!=6:return
	var before := body.global_transform
	var targets := []
	for part in ghost.get_children():targets.append(before.affine_inverse()*part.global_transform)
	await turn(Vector2(PI/2,0))
	await frames(3)
	var after := body.global_transform
	expect(game.player.is_on_floor() and not before.is_equal_approx(after) and guide_at(build,opening,false),build+" rolls on the axle with the same active cue")
	for i in targets.size():
		expect(ghost.get_child(i).global_transform.is_equal_approx(after*targets[i]),build+" target follows the tilt "+str(i))
