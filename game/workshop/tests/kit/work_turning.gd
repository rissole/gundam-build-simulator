extends RefCounted
## Turns the work on a workbench as a player does: R held and the mouse
## (work_stands.gd). Every motion goes through the real input path.
const Stands = preload("res://scripts/work_stands.gd")
## A small pull of the mouse, in pixels.
const PULL = 16.0
var game: Node
var driver: RefCounted
var work: Node

func _init(workshop: Node, input: RefCounted) -> void:
	game = workshop
	driver = input
	work = game.equipment.get_equipment("work_stands")

func move(motion: Vector2, steps := 6) -> void:
	for step in steps:
		var event := InputEventMouseMotion.new()
		event.relative = motion/steps
		game.automation.send(event)
		await driver.frames(1)

## Looks from where the player stands until the work on `station` is under the crosshair.
func look_at_work(station: String) -> bool:
	var body: Node3D = game.bodies[work.work_on(station)]
	var box: AABB = body.global_transform*SolidHandling.bounds(body)
	var points: Array = [Vector3.ZERO,Vector3(0,.3,0),Vector3(.3,0,0),Vector3(-.3,0,0),Vector3(0,-.3,0)].map(func(offset):return box.get_center()+box.size*offset)
	# Hollow work: at its own pieces.
	points.append_array(SolidHandling.shapes(body).map(func(col):return col.global_position))
	for point in points:
		driver.look(point)
		await driver.frames(1)
		if work.aimed(true) == station:return true
	return false

## R held, the mouse moved, R let go.
func held(motion: Vector2) -> void:
	driver.key(KEY_R)
	await driver.frames(1)
	await move(motion)
	driver.key(KEY_R,false)
	await driver.frames(1)

## Turns the aimed work on `station` to `pose` (in the bench's frame) with R held: along, up or
## down, and along again. True when it got there.
func to(station: String, pose: Basis) -> bool:
	if work.aimed(true) != station:return false
	driver.key(KEY_R)
	await driver.frames(1)
	if game.desktop_input.turning() == station:
		var free: Variant = work.freedom(station)
		if free == Vector3.ZERO:
			var view: Basis = work._bench(station).inverse()*game.camera.global_basis.orthonormalized()
			var want: Basis = view.inverse()*pose*(work.stands[station].pose as Basis).inverse()*view
			var up := want.y
			var pitch := acos(clampf(up.y,-1,1))
			var last := atan2(up.x,up.z) if sin(pitch) > .0001 else 0.0
			var rest := Basis(Vector3.RIGHT,-pitch)*Basis(Vector3.UP,-last)*want
			await move(Vector2(atan2(rest.z.x,rest.z.z),0)/Stands.SPEED)
			await move(Vector2(0,pitch)/Stands.SPEED)
			await move(Vector2(last,0)/Stands.SPEED)
		elif free is Vector3:
			var turn: Quaternion = (pose*(work.stands[station].pose as Basis).inverse()).get_rotation_quaternion()
			var angle: float = 2.0*atan2(Vector3(turn.x,turn.y,turn.z).dot(free),turn.w)
			await move(work._pull(station,free,work._bench(station).inverse()*game.camera.global_basis.orthonormalized())*wrapf(angle,-PI,PI)/Stands.SPEED)
	driver.key(KEY_R,false)
	await driver.frames(2)
	return (work.stands[station].pose as Basis).get_rotation_quaternion().angle_to(pose.get_rotation_quaternion()) < .02

## Whether the connection `sid` on `owner` glows amber through the work that hides it.
func glows_through(owner: String, sid: String) -> bool:
	var cue: Node = game.manual_placement_guidance
	if game.model.slot_definition(owner,sid).has("assembly"):
		return cue.assembly_ghost.visible and cue.assembly_ghost.get_children().all(func(piece):return piece.material_override == cue.hidden_material) \
			and cue.assembly_ghost.global_position.distance_to(game.runtime.mount_pose(owner,sid,game.held_build()).origin) < .001
	var at: Transform3D = game.slot_pose(owner,sid)
	return cue.component_ghosts.any(func(ghost):return ghost.visible and ghost.material_override == cue.hidden_material and ghost.global_transform.is_equal_approx(at))

## Follow the suggested turn using the same R and mouse events as a player.
func brought(station: String) -> bool:
	var way: Dictionary = work.offer()
	if way.get("station","") != station:return false
	var axis: Vector3 = work._bench(station).inverse()*way.axis
	return await to(station,Basis(axis.normalized(),way.angle)*work.stands[station].pose)

## R held and the mouse taken the way the bent arrow points on the screen, a little at a time, until
## it goes. `flips` counts how often it turned right round between two looks; `gaps` how often it
## came back after it had gone; `beside` the looks with another arrow on the screen as well.
func along_arrow(station: String, most := 80) -> Dictionary:
	var cue: Node = game.manual_cue_marker
	var result := {"pulls":0,"flips":0,"gaps":0,"beside":0,"degrees":0,"trace":[]}
	var from: Basis = work.stands[station].pose
	var last := Vector2.ZERO
	driver.key(KEY_R)
	while result.pulls < most:
		await driver.frames(2)
		if not cue.arc.visible:
			var gone := 0
			while gone < 20 and not cue.arc.visible:
				await driver.frames(1)
				gone += 1
			if gone == 20:break
			result.gaps += 1
		if cue.marker.visible or cue.edge_arrow.visible:result.beside += 1
		# Where it is nearest to the player, as the near side of the work goes.
		var near := roundi(cue.ARC_POINTS*cue.ARC_LEAD)
		var way: Vector2 = (game.camera.unproject_position(cue.arc_line[near+1])-game.camera.unproject_position(cue.arc_line[near-1])).normalized()
		if way.dot(last) < -.5:result.flips += 1
		last = way
		result.trace.append("%d°"%roundi(rad_to_deg(way.angle())))
		await move(way*PULL,2)
		result.pulls += 1
	driver.key(KEY_R,false)
	await driver.frames(2)
	result.degrees = roundi(rad_to_deg(from.get_rotation_quaternion().angle_to((work.stands[station].pose as Basis).get_rotation_quaternion())))
	return result
