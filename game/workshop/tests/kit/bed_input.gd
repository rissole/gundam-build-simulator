extends "res://tests/kit/core_bench_input.gd"
## A build on a bed the player walks round (the core's rig, the chest lift): each piece
## fetched and put in by real input, from the first floor that sees its place.
const RoundTrip = preload("res://tests/kit/save_roundtrip.gd")
## Where the player last stood with a clear view: tried first.
var stand: Vector3

## The floors round the bed, nearest the point first.
func floors(_point: Vector3) -> Array:return []

## What the manual lights now.
func cue() -> Dictionary:
	await frames(3)
	return {"work":game.manual_placement_guidance.current_objective(game.manual_progress.tracked()).get("command",""),
		"fetch":game.manual_placement_guidance.pickup_sources(),"place":game.manual_placement_guidance.placements()}

## From `places`, or the floors round the bed.
func aim_from_floor(label: String, point: Callable, seen: Callable, places: Array = []) -> bool:
	if stand != Vector3.ZERO:
		await aim(label,point.call(),stand)
		if seen.call():return true
	var told := {}
	for feet in clear_first(point.call(),places if not places.is_empty() else floors(point.call())):
		var probe := PhysicsShapeQueryParameters3D.new()
		probe.shape = CapsuleShape3D.new();probe.shape.radius = .3;probe.shape.height = 1.7
		probe.transform = Transform3D(Basis.IDENTITY,feet+Vector3.UP*.95);probe.collision_mask = PhysicsLayers.WORLD
		if not game.get_world_3d().direct_space_state.intersect_shape(probe,1).is_empty():continue
		await aim(label,point.call(),feet)
		if seen.call():stand = feet;return true
		var said: String = shown().replace("\n"," / ") if not shown().is_empty() else str(target().get("sid",target().get("action","nothing")))
		if not told.has(said):told[said] = feet
	print("never seen ",label," at ",point.call(),": ",told)
	return false

## The same places, those with a clear line from the eyes first: standing at one takes a quarter of a second, asking
## a ray nothing. The others are still tried after them.
func clear_first(point: Vector3, places: Array) -> Array:
	var space: PhysicsDirectSpaceState3D = game.get_world_3d().direct_space_state
	var clear := func(feet: Vector3) -> bool:
		var ray := PhysicsRayQueryParameters3D.create(feet+Vector3.UP*1.6,point)
		ray.exclude = [game.player.get_rid()]
		var hit := space.intersect_ray(ray)
		return feet.distance_to(point) < 3.0 and (hit.is_empty() or hit.position.distance_to(point) < .12)
	return places.filter(clear)+places.filter(func(feet):return not clear.call(feet))

## Fetches a piece, sees its place glow, aims at it from the floor and clicks it in.
func put(build: String, sid: String) -> void:
	var kind: String = game.model.slot_definition(build,sid).accepts
	var held: String = game.model.held_item()
	if held.is_empty() or game.model.items[held].kind != kind:
		if not await fetch(kind):return
	var here := func(row):return row.get("owner","") == build and row.get("sid","") == sid
	var lit := await cue()
	# The manual turns to a new page by itself, in its own time: 3 s at most.
	for wait in 60:
		if lit.place.any(here):break
		lit = await cue()
	expect(lit.place.any(here),sid+": its place glows with the part in hand "+str(lit.place).left(160))
	var seen := await aim_from_floor("round the bed, at "+sid,func():return game.components.slot_point(build,sid),func():
		var found := target()
		return found.get("type","") == "component" and found.get("owner","") == build and found.get("sid","") == sid and game.automation.access_error().is_empty())
	expect(seen,sid+": in sight and in reach from the floor round the bed "+shown())
	if not seen:return
	expect(game.ghost.visible and game.ghost_material.albedo_color.is_equal_approx(game.SNAP_READY_COLOR),sid+": its ghost is green")
	click();await frames(3)
	expect(filled(build,sid),sid+": a click fits it "+toast())

## A save made now, loaded into a fresh workshop: nothing differs. Returns what else `check`
## says of the twin.
func saves(what: String, check := Callable()) -> void:
	var path := "user://bed-input-%d.json"%OS.get_process_id()
	var error: String = RoundTrip.Save.new(game,path).write(game.save.snapshot())
	expect(error.is_empty(),what+" saves: "+error)
	if not error.is_empty():return
	var twin: Node = await RoundTrip.boot_isolated(self,path)
	var differs: Array[String] = RoundTrip.differences(RoundTrip.state(game),RoundTrip.state(twin))
	expect(differs.is_empty() and (not check.is_valid() or check.call(twin)),what+" loads as it was: "+str(differs).left(400))
	twin.get_parent().free();DirAccess.remove_absolute(path)
