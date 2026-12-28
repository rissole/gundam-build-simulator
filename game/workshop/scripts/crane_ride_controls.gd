extends CanvasLayer
## Riding the crane hook: W/S/A/D move the bridge and trolley relative to where
## the rider looks, Space/C raise and lower and the mouse looks freely. A drive
## mode: aim, prompts and manual cues stay live, and E operates the aimed
## platform switch (gantry, magnets) without leaving. E at nothing usable, E at
## Operate, Q or Esc leaves. The panel shows only a hold or refusal reason; key
## caps (crane_keys.gd) teach each key until it has been used.
const Keys = preload("res://scripts/crane_keys.gd")
var ride: Node3D
## Declared to desktop_input: the world stays interactive under this modal.
var world_interactive := true
var is_open = false
var panel: PanelContainer
var reason: Label
## Made on the first ride: the HUD, whose caps it uses, comes after the crane.
var keys: Keys
## Where the used keys are kept. A player's launch only, as the save is; tests name their own.
var keys_path := ""
## The hook a tick ago, and the way each key held then drives it.
var _hook_was := Vector3.ZERO
var _held := {}

func setup(controller: Node3D) -> void:
	ride = controller;layer = 40
	panel = PanelContainer.new();add_child(panel)
	panel.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	panel.offset_left = -270;panel.offset_right = 270;panel.offset_top = -76;panel.offset_bottom = -24
	panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	reason = Label.new();panel.add_child(reason);reason.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	reason.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	reason.add_theme_font_size_override("font_size",15)
	panel.hide()
	if not ride.game.automated_test and ride.game.is_inside_tree() and ride.game.get_tree().get_script() == null:keys_path = Keys.PATH

func open() -> String:
	var error: String = ride.operate_error()
	if not error.is_empty():return error
	is_open = true
	var game: Node = ride.game
	game.desktop_input.push_modal(self)
	game.scripted_controls.clear();game.jump_requested = false
	game.player.velocity.x = 0;game.player.velocity.z = 0
	ride.halt()
	ride.take_over()
	game.desktop_input.capture_mouse(true)
	if keys == null and is_instance_valid(game.get("hud")):
		keys = Keys.new();add_child(keys);keys.setup(game.hud,keys_path)
	if keys != null:keys.begin()
	_held = {}
	_refresh()
	return ""

func shut() -> void:
	if not is_open:return
	is_open = false;panel.hide()
	if keys != null:keys.hide()
	ride.game.desktop_input.pop_modal(self)
	ride.game.scripted_controls.clear()
	ride.halt()

## Input in the rider's view: forward is where the camera faces, flattened.
func physics(delta: float) -> void:
	var game: Node = ride.game
	if game.paused or ride.rider()==null:
		shut();return
	var input = game.player_controller
	var strafe = float(input.movement_pressed(KEY_D))-float(input.movement_pressed(KEY_A))
	var ahead = float(input.movement_pressed(KEY_W))-float(input.movement_pressed(KEY_S))
	var vertical = float(input.movement_pressed(KEY_SPACE))-float(input.movement_pressed(KEY_C))
	var forward: Vector3 = -game.player.global_basis.z;forward.y = 0
	var right: Vector3 = game.player.global_basis.x;right.y = 0
	forward = forward.normalized();right = right.normalized()
	var horizontal: Vector3 = forward*ahead+right*strafe
	if horizontal.length()>1:horizontal = horizontal.normalized()
	# What last tick's keys did: the crane's own motions run after this.
	var hook: Vector3 = ride.crane._beam_pose().origin
	if keys != null:keys.carried(hook-_hook_was,_held)
	_hook_was = hook;_held = {}
	var ways := {KEY_W:forward,KEY_S:-forward,KEY_D:right,KEY_A:-right,KEY_SPACE:Vector3.UP,KEY_C:Vector3.DOWN}
	for code in ways:
		if input.movement_pressed(code):_held[code] = ways[code]
	ride.drive(Vector3(horizontal.x,vertical,horizontal.z),delta)
	_refresh()

func _refresh() -> void:
	reason.text = ride.blocked_reason
	panel.visible = is_open and not reason.text.is_empty()

func handle_modal_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion:
		ride.game.player_controller.look(event.relative)
	if not event is InputEventKey:return
	if ride.game.automated_test:ride.game.scripted_controls[event.physical_keycode] = event.pressed
	if not event.pressed or event.echo:return
	if event.physical_keycode in [KEY_E,KEY_Q,KEY_ESCAPE]:
		shut()
		if event.physical_keycode==KEY_ESCAPE:ride.game.set_paused(true)

func _notification(what: int) -> void:
	if what==NOTIFICATION_APPLICATION_FOCUS_OUT and is_open:shut()
