extends CanvasLayer
## Heads-up display: shared styling helpers, the aimed-object prompt, toasts,
## crosshair and FPS counter. The pocket bar (action_bar.gd), the step panel
## (manual_panel.gd) and the pause menu (pause_menu.gd) build into the same root;
## their nodes, state and methods stay reachable here under their original names.
const ManualBrowser = preload("res://scripts/manual_browser.gd")
const StagePicker = preload("res://scripts/stage_picker.gd")
const ActionBar = preload("res://scripts/action_bar.gd")
const ManualPanel = preload("res://scripts/manual_panel.gd")
const PauseMenu = preload("res://scripts/pause_menu.gd")
const Style = preload("res://scripts/screen_style.gd")
const PromptText = preload("res://scripts/prompt_text.gd")
## The widest a prompt's or a toast's words run before they wrap.
const PROMPT_WIDTH = 320.0
const TOAST_WIDTH = 460.0
var game: Node
## Set while E acts on a target whose prompt offered no E: refusals stay silent.
var quiet_errors := false
var root: Control
var pocket_bar: ActionBar
var step_panel: ManualPanel
var pause_menu: PauseMenu
var target_label: PromptText
var target_panel: PanelContainer
var target_action: HBoxContainer
var target_key: PanelContainer
var target_action_label: Label
var target_anchor: Vector2
var target_layout_queued: bool = false
var toast_label: Label
var toast_panel: PanelContainer
var toast_sign: Control
## Toast, rope status and carried item, stacked upward from the pocket bar.
var bottom_stack: VBoxContainer
var stage_picker: Control
var crosshair: Label
var grip_ring: Control
var fps_label: Label
var fps_estimate: float = 0.0
var fps_refresh: float = 0.0
var browser: Control
var toast_time: float = 0.0

# Pocket bar (action_bar.gd).
var action_bar: HBoxContainer:
	get:
		return pocket_bar.action_bar
var action_slots: Array[Dictionary]:
	get:
		return pocket_bar.action_slots

## Tab hid the step panel.
var panel_hidden := false
# Step panel and tracked manual page (manual_panel.gd).
var manual: PanelContainer:
	get:
		return step_panel.manual
var page_title: Label:
	get:
		return step_panel.page_title
var page_body: Label:
	get:
		return step_panel.page_body
var body_scroll: ScrollContainer:
	get:
		return step_panel.body_scroll
var chapter_line: Label:
	get:
		return step_panel.chapter_line
var goal_label: Label:
	get:
		return step_panel.goal_label
var objective_rows: VBoxContainer:
	get:
		return step_panel.objective_rows
var diagram: Control:
	get:
		return step_panel.diagram
var manual_id: String:
	get:
		return step_panel.manual_id
	set(value):
		step_panel.manual_id = value
var page: int:
	get:
		return step_panel.page
	set(value):
		step_panel.page = value

# Pause menu (pause_menu.gd).
var pause_panel: Control:
	get:
		return pause_menu.pause_panel
	set(value):
		pause_menu.pause_panel = value

func _init() -> void:
	pocket_bar = ActionBar.new(self)
	step_panel = ManualPanel.new(self)
	pause_menu = PauseMenu.new(self)

## A label in one of the theme's roles (Title, Heading, Body, Strong, Small,
## Section, Key, Header), optionally in one of its named colours.
func label(text: String, role: StringName = &"Body", colour: String = "") -> Label:
	var node = Label.new()
	node.text = text
	node.theme_type_variation = role
	if not colour.is_empty():node.add_theme_color_override("font_color",Style.colour(colour))
	node.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return node

func panel_at(parent: Control, anchor: Vector2, rect: Rect2, variation: StringName = &"") -> PanelContainer:
	var panel = PanelContainer.new()
	parent.add_child(panel)
	panel.anchor_left = anchor.x
	panel.anchor_right = anchor.x
	panel.anchor_top = anchor.y
	panel.anchor_bottom = anchor.y
	panel.offset_left = rect.position.x
	panel.offset_top = rect.position.y
	panel.offset_right = rect.end.x
	panel.offset_bottom = rect.end.y
	panel.theme_type_variation = variation
	panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return panel

## A key on a cap. An arrow key shows the drawn arrow.
func keycap(key: String) -> PanelContainer:
	var cap = PanelContainer.new()
	cap.theme_type_variation = &"KeyPanel"
	cap.mouse_filter = Control.MOUSE_FILTER_IGNORE
	cap.custom_minimum_size = Vector2(22,22)
	cap.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var arrow: bool = Style.ARROWS.has(key)
	var glyph = label("" if arrow else key,&"Key")
	glyph.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	glyph.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	cap.add_child(glyph)
	if arrow:cap.add_child(Style.icon_rect(Style.ARROWS[key],14,"ink"))
	return cap

func hint_row(keys: Array, caption: String) -> HBoxContainer:
	var row = HBoxContainer.new()
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_theme_constant_override("separation",4)
	for key in keys:
		# A prefixed token is connective prose, never part of the key icon.
		row.add_child(label(key.substr(1),&"Small","secondary") if key.begins_with("~") else keycap(key))
	if not caption.is_empty():
		var description = label(caption,&"Small","secondary")
		description.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		row.add_child(description)
	return row

func shortcut_button(caption: String, key: String, primary: bool = false) -> Button:
	var node = button("",primary)
	var row = hint_row([key],caption)
	row.get_child(row.get_child_count()-1).add_theme_color_override("font_color",Style.colour("ink" if primary else "text"))
	row.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	row.grow_horizontal = Control.GROW_DIRECTION_BOTH
	row.grow_vertical = Control.GROW_DIRECTION_BOTH
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	node.add_child(row)
	var content_size = row.get_combined_minimum_size()
	row.position = -content_size*0.5
	row.size = content_size
	node.custom_minimum_size.x = content_size.x+22
	return node

func _ready() -> void:
	root = Control.new()
	root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(root)
	manual_id = game.config.parent.id
	step_panel.build(root)
	_make_bottom_stack()
	pocket_bar.build(root)
	target_panel = panel_at(root,Vector2.ZERO,Rect2(0,0,260,0),&"PromptPanel")
	var target_content = VBoxContainer.new()
	target_content.add_theme_constant_override("separation",7)
	target_panel.add_child(target_content)
	target_label = PromptText.new()
	target_content.add_child(target_label)
	target_action = HBoxContainer.new()
	target_action.add_theme_constant_override("separation",8)
	target_content.add_child(target_action)
	target_key = keycap("E")
	target_key.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	target_action.add_child(target_key)
	target_action_label = label("")
	target_action_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	target_action_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	target_action.add_child(target_action_label)
	target_panel.hide()
	crosshair = label("+",&"Heading")
	crosshair.modulate.a = .65
	root.add_child(crosshair)
	crosshair.set_anchors_preset(Control.PRESET_CENTER)
	crosshair.grow_horizontal = Control.GROW_DIRECTION_BOTH
	crosshair.grow_vertical = Control.GROW_DIRECTION_BOTH
	for side in [SIDE_LEFT,SIDE_TOP,SIDE_RIGHT,SIDE_BOTTOM]:crosshair.set_offset(side,0)
	grip_ring = preload("res://scripts/grip_ring.gd").new()
	root.add_child(grip_ring)
	_make_toast()
	pause_menu.build(root)
	_make_fps_counter()
	browser = ManualBrowser.new(self)
	root.add_child(browser)
	stage_picker = StagePicker.new(self)
	root.add_child(stage_picker)
	if game.manual_progress != null:
		game.manual_progress.updated.connect(step_panel.on_progress_updated)

func _make_bottom_stack() -> void:
	bottom_stack = VBoxContainer.new()
	bottom_stack.mouse_filter = Control.MOUSE_FILTER_IGNORE
	bottom_stack.alignment = BoxContainer.ALIGNMENT_END
	bottom_stack.add_theme_constant_override("separation",6)
	root.add_child(bottom_stack)
	bottom_stack.anchor_left = 0.5
	bottom_stack.anchor_right = 0.5
	bottom_stack.anchor_top = 1
	bottom_stack.anchor_bottom = 1
	bottom_stack.offset_left = -310
	bottom_stack.offset_right = 310
	# Above the pocket bar and its marker arrow; a taller stack grows upward.
	bottom_stack.offset_top = -108
	bottom_stack.offset_bottom = -108
	bottom_stack.grow_vertical = Control.GROW_DIRECTION_BEGIN

func _make_toast() -> void:
	toast_panel = PanelContainer.new()
	toast_panel.theme_type_variation = &"PromptPanel"
	toast_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	toast_panel.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	bottom_stack.add_child(toast_panel)
	bottom_stack.move_child(toast_panel,0)
	var row = HBoxContainer.new()
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_theme_constant_override("separation",8)
	toast_panel.add_child(row)
	toast_sign = Style.warning_sign(&"Body")
	row.add_child(toast_sign)
	toast_label = label("")
	toast_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	toast_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	row.add_child(toast_label)
	toast_panel.hide()

func _make_fps_counter() -> void:
	fps_label = label("— FPS",&"Small")
	# It lies on the world, not on a panel: an outline keeps it legible.
	fps_label.add_theme_color_override("font_outline_color",Color.BLACK)
	fps_label.add_theme_constant_override("outline_size",4)
	fps_label.position = Vector2(4,1)
	fps_label.z_index = 10
	# A developer's figure: exported (player) builds don't show it.
	fps_label.visible = OS.is_debug_build()
	root.add_child(fps_label)

## While E turns a wheel, the ring at `point` replaces the crosshair; a
## negative point puts the crosshair back.
func show_grip(point: Vector2) -> void:
	if grip_ring == null:return
	grip_ring.visible = point.x >= 0
	crosshair.visible = not grip_ring.visible
	if grip_ring.visible:grip_ring.position = point-grip_ring.size/2

func present_target(text: String, action_key: String = "", action_label: String = "", screen_point: Vector2 = Vector2(-1,-1), valid: bool = false) -> void:
	var words: float = target_label.show_text(text,valid,PROMPT_WIDTH)
	target_action_label.text = action_label
	target_panel.visible = not game.desktop_input.world_blocked() and (not text.is_empty() or not action_label.is_empty())
	if not target_panel.visible:return
	target_label.visible = not text.is_empty()
	target_action.visible = not action_label.is_empty()
	target_key.visible = not action_key.is_empty()
	target_key.get_child(0).text = action_key
	var key_room: float = target_key.get_combined_minimum_size().x+8 if target_key.visible else 0.0
	if not action_label.is_empty():
		words = maxf(words,Style.width(action_label,&"Body")+key_room)
	var content_width = clampf(words,110,PROMPT_WIDTH)
	target_label.fit(content_width)
	target_action_label.size = Vector2(content_width-key_room,0)
	var around: float = target_panel.get_theme_stylebox("panel").get_minimum_size().x
	target_panel.custom_minimum_size.x = content_width+around
	target_panel.size = Vector2(content_width+around,0)
	target_anchor = screen_point
	# Wrapped labels update container minima during layout. Fit after that update
	# so a new, longer prompt never keeps the previous text's height or bounds.
	if not target_layout_queued:
		target_layout_queued = true
		_fit_target.call_deferred()

func _fit_target() -> void:
	target_layout_queued = false
	if not target_panel.visible:return
	target_panel.reset_size()
	var bounds = root.get_rect().size
	var anchor = target_anchor if target_anchor.x >= 0 and target_anchor.y >= 0 else bounds*0.5
	var point = anchor+Vector2(24,18)
	var panel_size = target_panel.get_combined_minimum_size()
	var lowest: float = bounds.y-150.0
	if bottom_stack != null:
		# Clear of the toast, rope status and carried item below.
		for below in bottom_stack.get_children():
			var area: Rect2 = below.get_global_rect()
			if below.visible and point.x < area.end.x and point.x+panel_size.x > area.position.x:lowest = minf(lowest,area.position.y-8.0)
	point.y = clampf(point.y,16.0,maxf(16.0,lowest-panel_size.y))
	var right_edge = bounds.x-16.0
	# Keep the object prompt out of the reader, even when the object is near it.
	if manual.visible and manual.get_parent() == root and point.y < manual.get_global_rect().end.y and point.y+panel_size.y > manual.global_position.y:
		right_edge = minf(right_edge,manual.global_position.x-12.0)
	# Labelled equipment keys need their neighbours visible while one is aimed.
	var target_node: Node = game.target.get("node")
	if is_instance_valid(target_node) and target_node.has_meta("control_bank"):
		var bank: Node = target_node.get_meta("control_bank")
		var left = anchor.x;var right = anchor.x
		for face in bank.get_meta("button_faces",[]):
			if not is_instance_valid(face) or face.global_position.distance_to(target_node.global_position)>1.8:continue
			var box: AABB = face.get_aabb()
			for index in range(8):
				var corner: Vector3 = face.global_transform*box.get_endpoint(index)
				if game.camera.is_position_behind(corner):continue
				var projected: Vector2 = game.camera.unproject_position(corner)
				left = minf(left,projected.x);right = maxf(right,projected.x)
		point.x = left-panel_size.x-24
		if point.x<16 and right+24+panel_size.x<=right_edge:point.x = right+24
	if point.x+panel_size.x > right_edge:point.x = anchor.x-panel_size.x-24.0
	point.x = clampf(point.x,16.0,maxf(16.0,right_edge-panel_size.x))
	target_panel.position = point

func button(text: String, primary: bool = false) -> Button:
	var node = Button.new()
	node.text = text
	if primary:node.theme_type_variation = &"PrimaryButton"
	node.custom_minimum_size.y = 40
	node.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	return node

## Marks a button that goes on to something with the drawn arrow after its words.
func forward(node: Button, shown: bool = true) -> void:
	node.icon = Style.icon("arrow-right",16) if shown else null
	node.icon_alignment = HORIZONTAL_ALIGNMENT_RIGHT

## Session status in the pause menu; also after a stage loads.
func refresh_session_status() -> void:
	pause_menu.refresh_session_status()

## A refused Save & quit or window close keeps the game paused here with the reason.
func show_save_error(error: String) -> void:
	pause_menu.show_save_error(error)

func show_pause(value: bool) -> void:
	pause_panel.visible = value
	pocket_bar.on_pause_changed(value)
	if value:
		target_panel.hide()
		toast_panel.hide()
	pause_menu.on_pause_changed(value)

func refresh() -> void:
	if game == null:
		return
	if game.manual_progress != null:
		step_panel.follow_tracked_step()
	pocket_bar.refresh()
	step_panel.refresh_step_panel()
	game.components.update_service_view()

func manual_name(id: String) -> String:
	return step_panel.manual_name(id)

func manual_title() -> String:
	return step_panel.manual_title()

func page_total() -> int:
	return step_panel.page_total()

func open_manual(id: String, at_page: int = -1) -> void:
	step_panel.open_manual(id,at_page)

func diagram_entries(owner: String, page_index: int) -> Array:
	return step_panel.diagram_entries(owner,page_index)

func _refresh_step_panel() -> void:
	step_panel.refresh_step_panel()

## Tab hides the step panel; showing a manual page brings it back.
func toggle_panel() -> void:
	panel_hidden = not panel_hidden
	step_panel.refresh_step_panel()

func handle_manual_browser_input(event: InputEvent) -> bool:
	if browser == null:return false
	if event is InputEventKey and event.pressed and not event.echo:
		# No manual in hand, nothing to open.
		if event.physical_keycode == KEY_M and game.manual_progress != null and game.manual_progress.owned() == "none":return true
		if event.physical_keycode == KEY_M:
			if browser.visible:browser.close_browser()
			elif not game.paused:browser.open_browser()
			return true
		if browser.visible:
			match event.physical_keycode:
				KEY_ESCAPE, KEY_TAB:browser.close_browser()
				KEY_UP:browser.move_selection(-1)
				KEY_DOWN:browser.move_selection(1)
				KEY_ENTER, KEY_KP_ENTER:browser.track_selected()
			return true
	return browser.visible

func toast(text: String, success: bool = false) -> void:
	if quiet_errors and not success:return
	toast_label.text = text
	toast_label.add_theme_color_override("font_color",Style.colour("ready" if success else "amber"))
	toast_label.custom_minimum_size.x = minf(Style.width(text,&"Body")+2.0,TOAST_WIDTH)
	toast_sign.visible = not success
	toast_panel.reset_size()
	toast_time = 5.0
	var guidance = game.get("manual_control_guidance")
	if not success and is_instance_valid(guidance):guidance.heed(text)

func _process(delta: float) -> void:
	pocket_bar.update_rope()
	# Frame-time average with a short memory, redrawn ten times a second.
	# Engine.get_frames_per_second() only publishes once per second.
	if delta > 0.0:
		var instant: float = 1.0/delta
		var weight: float = clampf(delta/0.12,0.0,1.0)
		fps_estimate = instant if fps_estimate <= 0.0 else lerpf(fps_estimate,instant,weight)
		fps_refresh += delta
		if fps_refresh >= 0.1:
			fps_refresh = 0.0
			fps_label.text = "%.1f FPS" % fps_estimate
	if game.paused:return
	toast_time = maxf(0.0,toast_time-delta)
	toast_panel.visible = toast_time > 0.0 and not toast_label.text.is_empty()
