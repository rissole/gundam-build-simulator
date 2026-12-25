extends RefCounted
## The power core's waiting rack, between the benches and the rig: 23 named places
## (workshop-layout.json core_rack, from tools/core_storage.py), one for each
## finished sub-assembly. The rack itself is layout solids; this puts builds on it.
##
## A build with a place has its home there: `home()` stands it in its place whenever
## components.place_at_home() would, so a new build, a loaded one and one that
## fell out of the world are all found on the rack. `put()` sets a carried or finished
## build down there. It stands still until the player takes it (E, as any build).
const Layout = preload("res://scripts/hangar_layout.gd")
const PlayerNames = preload("res://scripts/player_names.gd")

## {build id: {name, build, position (the middle of the place's floor), size, home_rotation_degrees}}.
static func places() -> Dictionary:
	var out := {}
	for place in Layout.layout().workshop.core_rack.places:out[place.build] = place
	return out

static func has(build: String) -> bool:
	return Layout.layout().workshop.core_rack.places.any(func(place):return place.build == build)

## Where a build stands in its place: middle of the pad, resting on it, whatever is fitted so far.
static func pose(game: Node, build: String) -> Transform3D:
	return stand(build,SolidHandling.bounds(game.bodies[build]))

## The same for something of `bounds` (in the build's frame) standing in that place.
static func stand(build: String, bounds: AABB) -> Transform3D:
	var place: Dictionary = places()[build]
	var basis := Basis.from_euler(AssemblyRuntime.vec(place.home_rotation_degrees)*PI/180.0)
	var box: AABB = Transform3D(basis,Vector3.ZERO)*bounds
	return Transform3D(basis,AssemblyRuntime.vec(place.position)-Vector3(box.get_center().x,box.position.y,box.get_center().z))

## Whether a build stands in its place now. A piece fitted where it stands (a stage jump)
## can change its lowest point: home() it again after.
static func holds(game: Node, build: String) -> bool:
	if not has(build) or not game.bodies.has(build):return false
	var assembly: Dictionary = game.model.assemblies[build]
	return assembly.parent.is_empty() and assembly.location == "loose" and game.bodies[build].freeze and game.bodies[build].global_position.distance_to(pose(game,build).origin) < .01

## Stands a loose build in its place. False when the rack has none for it.
static func home(game: Node, build: String) -> bool:
	if not has(build):return false
	var body: WorkshopPart = game.bodies[build]
	body.held = false
	body.gravity_scale = 1
	body.freeze_mode = RigidBody3D.FREEZE_MODE_STATIC
	body.freeze = true
	body.linear_velocity = Vector3.ZERO
	body.angular_velocity = Vector3.ZERO
	body.global_transform = pose(game,build)
	return true

## Sets a build down in its place from the player's hands, a bench or the floor.
## Returns the refusal, or "" when it stands there.
static func put(game: Node, build: String) -> String:
	if not has(build):return "Put the %s on a workbench." % PlayerNames.inline(PlayerNames.assembly(game.model,build))
	if game.model.assemblies[build].location != "loose":
		var error: String = game.model.move_assembly(build,"loose")
		if not error.is_empty():return error
	var body: WorkshopPart = game.bodies[build]
	if body.get_parent() != game:body.reparent(game)
	home(game,build)
	game.refresh_assembly_collision(build)
	return ""
