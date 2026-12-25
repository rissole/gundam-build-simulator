extends CanvasLayer
const Style = preload("res://scripts/screen_style.gd")
## Riding the crane hook: W/S/A/D move the bridge and trolley relative to where
## the rider looks, Space/C raise and lower and the mouse looks freely. A drive
## mode: aim, prompts and manual cues stay live, and E operates the aimed
## platform switch (gantry, magnets) without leaving. E at nothing usable, E at
## Operate, Q or Esc leaves. The panel shows only a hold or refusal reason; the
## manual teaches the keys.
var ride: Node3D
## Declared to desktop_input: the world stays interactive under this modal.
var world_interactive := true
var is_open = false
var panel: PanelContainer
var reason: Label

func setup(controller: Node3D) -> void:
	ride = controller;layer = 40
	panel = PanelContainer.new();add_child(panel)
	panel.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	panel.offset_left = -270;panel.offset_right = 270;panel.offset_top = -76;panel.offset_bottom = -24
	panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	panel.grow_vertical = Control.GROW_DIRECTION_BEGIN
	var row = HBoxContainer.new();panel.add_child(row);row.add_theme_constant_override("separation",8)
	row.add_child(Style.warning_sign(&"Body"))
	reason = Label.new();row.add_child(reason);reason.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	reason.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	reason.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	reason.add_theme_color_override("font_color",Style.colour("amber"))
	panel.hide()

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
	_refresh()
	return ""

func shut() -> void:
	if not is_open:return
	is_open = false;panel.hide()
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
	var horizontal: Vector3 = forward.normalized()*ahead+right.normalized()*strafe
	if horizontal.length()>1:horizontal = horizontal.normalized()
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
