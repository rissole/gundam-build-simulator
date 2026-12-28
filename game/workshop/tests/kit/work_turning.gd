extends RefCounted
## Turns the work on a workbench as a player does: R held, or the right button, and the mouse
## (work_stands.gd). Every motion goes through the real input path.
const Stands = preload("res://scripts/work_stands.gd")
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

## R held past a tap, the mouse moved, R let go.
func held(motion: Vector2) -> void:
	driver.key(KEY_R)
	await driver.frames(18)
	await move(motion)
	driver.key(KEY_R,false)
	await driver.frames(1)

## Turns the aimed work on `station` to `pose` (in the bench's frame) with R held: along, up or
## down, and along again. True when it got there.
func to(station: String, pose: Basis) -> bool:
	if work.aimed(true) != station:return false
	driver.key(KEY_R)
	await driver.frames(18)
	if game.desktop_input.turning() == station:
		var free: Variant = work.freedom(station)
		if free == Vector3.ZERO:
			var view: Basis = game.camera.global_basis.orthonormalized()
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
			await move(work._pull(station,free,game.camera.global_basis.orthonormalized())*wrapf(angle,-PI,PI)/Stands.SPEED)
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

func click() -> void:
	driver.click()
	driver.click(MOUSE_BUTTON_LEFT,false,false)

## A click that brings a place round, waited for. False when nothing moved.
func brought(station: String) -> bool:
	click()
	if (work.stands[station].bring as Dictionary).is_empty():return false
	for tick in 60:
		await driver.frames(1)
		if (work.stands[station].bring as Dictionary).is_empty():break
	await driver.frames(2)
	return true
