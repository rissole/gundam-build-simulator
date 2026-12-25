extends CanvasLayer
const Style = preload("res://scripts/screen_style.gd")
## One onboard operating mode: vehicle steering, free look and held height keys.
## A drive mode like the crane ride: aim, prompts and cues stay live and E
## operates an aimed control; E at nothing usable, E at Operate, Q or Esc leaves.
var platform: Node3D
## Declared to desktop_input: the world stays interactive under this modal.
var world_interactive := true
var is_open = false
var panel: PanelContainer
## The keys, their arrows drawn; above them `reason` while the platform waits.
var hint: RichTextLabel
var reason: Label
var reason_row: HBoxContainer

func setup(controller: Node3D) -> void:
	platform = controller;layer = 40
	panel = PanelContainer.new();add_child(panel)
	panel.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	panel.offset_left = -270;panel.offset_right = 270;panel.offset_top = -100;panel.offset_bottom = -24
	panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	panel.grow_vertical = Control.GROW_DIRECTION_BEGIN
	var column = VBoxContainer.new();panel.add_child(column);column.add_theme_constant_override("separation",6)
	reason_row = HBoxContainer.new();column.add_child(reason_row);reason_row.add_theme_constant_override("separation",8)
	reason_row.alignment = BoxContainer.ALIGNMENT_CENTER
	reason_row.add_child(Style.warning_sign(&"Body"))
	reason = Label.new();reason_row.add_child(reason)
	reason.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART;reason.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	reason.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	reason.add_theme_color_override("font_color",Style.colour("amber"))
	reason_row.hide()
	hint = Style.rich();column.add_child(hint);hint.autowrap_mode = TextServer.AUTOWRAP_OFF
	hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	panel.hide()

func open() -> String:
	var error: String = platform.operate_access_error()
	if not error.is_empty():return error
	is_open = true;panel.show()
	platform.game.desktop_input.push_modal(self)
	platform.game.scripted_controls.clear();platform.game.jump_requested = false
	platform.game.player.velocity.x = 0;platform.game.player.velocity.z = 0
	platform.game.player.global_rotation.y = platform.global_rotation.y
	platform.game.camera.rotation.x = 0
	platform.halt()
	platform.game.hud.target_panel.hide()
	platform.game.desktop_input.capture_mouse(true)
	_refresh()
	return ""

func shut() -> void:
	if not is_open:return
	is_open = false;panel.hide()
	platform.game.desktop_input.pop_modal(self)
	platform.game.scripted_controls.clear()
	platform.halt()

func physics(delta: float) -> void:
	if platform.game.paused or platform.rider()==null:
		shut();return
	var input = platform.game.player_controller
	var direction = Vector2(float(input.movement_pressed(KEY_D))-float(input.movement_pressed(KEY_A)),float(input.movement_pressed(KEY_S))-float(input.movement_pressed(KEY_W)))
	var vertical = float(input.movement_pressed(KEY_SPACE))-float(input.movement_pressed(KEY_C))
	if not is_zero_approx(vertical):platform.lift(vertical,delta)
	else:
		if platform.mode=="height":platform.lift(0,0)
		platform.drive(direction,delta)
	_refresh()

func _refresh() -> void:
	var keys := "W/S drive · A/D steer · Space ↑ · C ↓\nMouse to look · Release keys to brake · E leave"
	if not platform.blocked_reason.is_empty():keys = "W/S drive · A/D steer · Space ↑ · C ↓ · E leave"
	Style.write(hint,keys)
	reason.text = platform.blocked_reason
	reason_row.visible = not reason.text.is_empty()

func handle_modal_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion:
		platform.game.player_controller.look(event.relative)
	if not event is InputEventKey:return
	if platform.game.automated_test:platform.game.scripted_controls[event.physical_keycode] = event.pressed
	if not event.pressed or event.echo:return
	if event.physical_keycode in [KEY_E,KEY_Q,KEY_ESCAPE]:
		shut()
		if event.physical_keycode==KEY_ESCAPE:platform.game.set_paused(true)

func _notification(what: int) -> void:
	if what==NOTIFICATION_APPLICATION_FOCUS_OUT and is_open:shut()
