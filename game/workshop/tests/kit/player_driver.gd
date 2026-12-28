extends RefCounted
## Real desktop input driver. Movement never sets player transforms. Tests that
## isolate a connection may declare an explicit staging pose instead of a route.
var game: Node
var staging_poses: Array[Dictionary] = []
const LOOK_SENSITIVITY = 0.0022

func _init(workshop: Node) -> void:
	game = workshop

func frames(count: int = 3) -> void:
	for tick in range(count):await game.get_tree().physics_frame

func key(code: Key, pressed: bool = true, shift: bool = false) -> void:
	var event = InputEventKey.new()
	event.physical_keycode = code;event.pressed = pressed;event.shift_pressed = shift
	game.automation.send(event)

func tap(code: Key, shift: bool = false) -> void:
	key(code,true,shift);key(code,false,shift)

func click(button: MouseButton = MOUSE_BUTTON_LEFT, ctrl: bool = false, pressed: bool = true) -> void:
	var event = InputEventMouseButton.new()
	event.button_index = button;event.ctrl_pressed = ctrl;event.pressed = pressed
	game.automation.send(event)

## One wheel event, out (down) or in. `factor` is its size in notches as the engine gives it:
## 1 or more for a mouse, 0.03 a pixel for a trackpad in the browser.
func wheel(out: bool, factor: float = 1.0) -> void:
	for pressed in [true,false]:
		var event = InputEventMouseButton.new()
		event.button_index = MOUSE_BUTTON_WHEEL_DOWN if out else MOUSE_BUTTON_WHEEL_UP
		event.factor = factor;event.pressed = pressed
		game.automation.send(event)

## One two-finger scroll event of a Mac's trackpad on the desktop, 0.03 a pixel, down positive.
func pan(down: float, across: float = 0.0) -> void:
	var event = InputEventPanGesture.new()
	event.delta = Vector2(across,down)
	game.automation.send(event)

## One pinch event of a Mac's trackpad on the desktop: above 1, the fingers move apart.
func pinch(factor: float) -> void:
	var event = InputEventMagnifyGesture.new()
	event.factor = factor
	game.automation.send(event)

## Press a mouse button, move the mouse by `motion` in `steps` frames, release:
## a drag on an aimed drag control (left) or the aimed workpiece (right).
func drag(motion: Vector2, steps: int = 12, button: MouseButton = MOUSE_BUTTON_LEFT) -> void:
	click(button)
	await frames(1)
	for step in range(steps):
		var event = InputEventMouseMotion.new()
		event.relative = motion/steps
		game.automation.send(event)
		await frames(1)
	click(button,false,false)
	await frames(1)

## Mouse motion around a circle on screen, `turns` times (negative:
## anticlockwise), as a player circles the mouse to turn a held handwheel.
## Screen y points down, so a positive turn is clockwise as the player sees it.
## It starts at screen angle `start` (-PI/2: the top), where the hand is now.
func circle(turns: float, radius_px: float = 90.0, steps_per_turn: int = 24, start: float = -PI/2) -> void:
	var steps: int = maxi(1,roundi(absf(turns)*steps_per_turn))
	var last := Vector2(cos(start),sin(start))*radius_px
	for step in range(1,steps+1):
		var angle: float = start+signf(turns)*TAU*absf(turns)*step/steps
		var at := Vector2(cos(angle),sin(angle))*radius_px
		var event = InputEventMouseMotion.new()
		event.relative = at-last;last = at
		game.automation.send(event)
		await frames(1)

func look(point: Vector3) -> void:
	var direction = point-game.camera.global_position
	var yaw = atan2(-direction.x,-direction.z)
	var pitch = atan2(direction.y,Vector2(direction.x,direction.z).length())
	look_angles(yaw,pitch)
	game.automation.refresh_target()

func look_angles(yaw: float, pitch: float = 0.0) -> void:
	# Some geometry fixtures rotate the camera locally. Aim from its actual world
	# direction so later ordinary mouse motion accounts for that existing pose.
	for correction in range(3):
		var forward: Vector3 = -game.camera.global_basis.z
		var current_yaw = atan2(-forward.x,-forward.z)
		var current_pitch = atan2(forward.y,Vector2(forward.x,forward.z).length())
		var delta_yaw = wrapf(yaw-current_yaw,-PI,PI)
		var delta_pitch = current_pitch-clampf(pitch,-1.35,1.35)
		if absf(delta_yaw)+absf(delta_pitch)<0.000001:break
		var event = InputEventMouseMotion.new()
		event.relative = Vector2(-delta_yaw,delta_pitch)/LOOK_SENSITIVITY
		game.automation.send(event)

func walk(point: Vector3, max_ticks: int = 1600, tolerance: float = .09, settle_frames: int = 10) -> bool:
	var arrived = false
	for tick in range(max_ticks):
		var offset = point-game.player.global_position;offset.y = 0
		if offset.length() < tolerance:arrived = true;break
		look_angles(atan2(-offset.x,-offset.z))
		# Pressed once and held, as a player does: the game works out the aim again on
		# every press, which costs more than the step does.
		if tick == 0:key(KEY_W)
		await frames(1)
	key(KEY_W,false);await frames(settle_frames)
	if not arrived:print("PLAYER_ROUTE feet=",game.player.global_position," destination=",point)
	return arrived and game.player.is_on_floor()

func stage_pose(label: String, feet: Vector3, yaw: float = NAN) -> void:
	if label.is_empty():
		push_error("A player teleport needs an explicit staging label.")
		return
	staging_poses.append({"label":label,"feet":[feet.x,feet.y,feet.z]})
	game.automation.place_player(feet,yaw)

func stage_aim(label: String, point: Vector3, feet: Vector3, settle_frames: int = 5) -> void:
	stage_pose(label,feet)
	look(point)
	await frames(settle_frames)
	game.automation.refresh_target()

## Where a player who walked onto the crane teleporter stands: its middle, or
## `out` metres from there toward its open side.
static func on_pad(crane: Node, out: float = 0.0) -> Vector3:
	return crane.teleporter.to_global(Vector3(0,.14 if out < .5 else .02,out))

func aim_at_teleporter(settle_frames: int = 4) -> void:
	var crane: Node = game.equipment.get_equipment("service_crane")
	stage_pose("on the crane teleporter",on_pad(crane))
	await frames(settle_frames)
	look(crane.console_hand.global_position)

## The crane teleporter as the player uses it: stood on, its button aimed at, E.
## It puts them on the crane platform. Returns its refusal, if any.
func teleport_to_crane() -> String:
	var crane: Node = game.equipment.get_equipment("service_crane")
	await aim_at_teleporter()
	var error: String = crane.action_error("ride:teleport")
	await press_teleporter()
	return error

## E at the teleporter's button, already aimed at.
func press_teleporter() -> void:
	tap(KEY_E);await sent()

## Until the teleporter's press has shown and sent the player, or been refused.
func sent() -> void:
	var crane: Node = game.equipment.get_equipment("service_crane")
	await frames(2)
	for tick in 60:
		if crane.sending <= 0:break
		await frames(1)
	await frames(3)

func select_kind(kind: String) -> bool:
	var index: int = game.model.pocket_for(kind)
	if index < 0:return false
	tap([KEY_1,KEY_2,KEY_3,KEY_4,KEY_5,KEY_6,KEY_7,KEY_8,KEY_9,KEY_0][index])
	return true
