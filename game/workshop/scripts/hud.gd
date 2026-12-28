extends CanvasLayer
## Heads-up display: shared styling helpers, the aimed-object prompt, toasts,
## crosshair and FPS counter. The pocket bar (action_bar.gd), the step panel
## (manual_panel.gd) and the pause menu (pause_menu.gd) build into the same root;
## their nodes, state and methods stay reachable here under their original names.
const SLATE = Color("202d35")
const Icons = preload("res://scripts/screen_icons.gd")
const Refusal = preload("res://scripts/refusal.gd")
const BOLD = preload("res://assets/fonts/B612-Bold.ttf")
## The "no" icon in the aimed prompt: the tag's red, light enough for slate.
const REFUSED = Color("f07a6e")
const REFUSAL_ICON := 16
const QUIET_SECONDS := 5.0
const ManualBrowser = preload("res://scripts/manual_browser.gd")
const StagePicker = preload("res://scripts/stage_picker.gd")
const ActionBar = preload("res://scripts/action_bar.gd")
const ManualPanel = preload("res://scripts/manual_panel.gd")
const PauseMenu = preload("res://scripts/pause_menu.gd")
const RefusalTag = preload("res://scripts/refusal_tag.gd")
var game: Node
## Set while E acts on a target whose prompt offered no E: refusals stay silent.
var quiet_errors := false
var root: Control
var pocket_bar: ActionBar
var step_panel: ManualPanel
var pause_menu: PauseMenu
var target_label: Label
var target_panel: PanelContainer
var target_action: HBoxContainer
var target_key: PanelContainer
## What the aimed work on a workbench offers beside its own prompt (offer_work()).
var work_rows: Array[HBoxContainer] = []
var target_action_label: Label
## Why the aimed thing would refuse, beside the same small icon as the red tag.
var target_refusal: HBoxContainer
var target_refusal_label: Label
var target_anchor: Vector2
var target_layout_queued: bool = false
var quiet_label: Label
var quiet_panel: PanelContainer
## The red tag above the crosshair (refusal_tag.gd).
var refusal_tag: RefusalTag
## Whether the last thing said was a refusal: it stands on the red tag, and
## everything else in the quiet panel at the bottom.
var refused := false
## What the tag has to say, {"text", "left"}: the last refused press, and a reason nobody
## pressed for, which comes back when the press's is done. That one's "holds", if valid,
## says whether it still stands.
var _pressed := {}
var _told := {}
## _told as the menu found it: it waits there for the hall, and the menu's own stays in it.
var _waiting := {}
var _in_menu := false
## Seconds the quiet panel has left.
var _quiet_left := 0.0
## The last thing said, wherever it stands.
var toast_label: Label:
	get:
		return refusal_tag.label if refused else quiet_label
var toast_panel: Control:
	get:
		return refusal_tag if refused else quiet_panel
var stage_picker: Control
var crosshair: Label
var grip_ring: Control
var fps_label: Label
var fps_estimate: float = 0.0
var fps_refresh: float = 0.0
var browser: Control
## Seconds the last thing said has left; 0 takes everything said away.
var toast_time: float:
	get:
		return float(_said().get("left",0.0)) if refused else _quiet_left
	set(value):
		if value <= 0.0:
			_quiet_left = 0.0
			_pressed = {}
			_told = {}
			_show_said()
		elif not refused:_quiet_left = value
		elif not _said().is_empty():_said().left = value
var tone = Color("ffba32")
var muted = Color("b1bcc0")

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
var step_number: Label:
	get:
		return step_panel.step_number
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

func style(bg: Color = SLATE, border: Color = Color("a6bac322"), padding: int = 12) -> StyleBoxFlat:
	var s = StyleBoxFlat.new()
	s.bg_color = bg
	s.set_corner_radius_all(5)
	s.set_border_width_all(1)
	s.border_color = border
	s.content_margin_left = padding
	s.content_margin_right = padding
	s.content_margin_top = padding
	s.content_margin_bottom = padding
	return s

func label(text: String, font_size: int, color: Color = Color("f6f2e7")) -> Label:
	var node = Label.new()
	node.text = text
	node.add_theme_font_size_override("font_size",font_size)
	node.add_theme_color_override("font_color",color)
	if font_size >= 20:node.add_theme_font_override("font",BOLD)
	node.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return node

func panel_at(parent: Control, anchor: Vector2, rect: Rect2) -> PanelContainer:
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
	panel.add_theme_stylebox_override("panel",style())
	panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return panel

func keycap(key: String, font_size: int = 12) -> PanelContainer:
	var cap = PanelContainer.new()
	cap.mouse_filter = Control.MOUSE_FILTER_IGNORE
	cap.custom_minimum_size = Vector2(20,21)
	var surface = style(Color("f0ecdf"),Color("60767d99"),3)
	surface.border_width_bottom = 2
	surface.content_margin_left = 5
	surface.content_margin_right = 5
	surface.content_margin_top = 1
	surface.content_margin_bottom = 2
	cap.add_theme_stylebox_override("panel",surface)
	if key in ["up","down"]:
		cap.add_child(Icons.make(key,Color("14232c"),14))
		return cap
	var glyph = label(key,font_size,Color("14232c"))
	glyph.add_theme_font_override("font",BOLD)
	glyph.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	cap.add_child(glyph)
	return cap

func hint_row(keys: Array, caption: String, font_size: int = 12) -> HBoxContainer:
	var row = HBoxContainer.new()
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_theme_constant_override("separation",4)
	for key in keys:
		# A prefixed token is connective prose, never part of the key icon.
		row.add_child(label(key.substr(1),font_size,muted) if key.begins_with("~") else keycap(key,font_size))
	if not caption.is_empty():
		var description = label(caption,font_size,muted)
		description.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		row.add_child(description)
	return row

func shortcut_button(caption: String, key: String, primary: bool = false) -> Button:
	var node = button("",primary)
	var row = hint_row([key],caption,12)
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
	pocket_bar.build(root)
	target_panel = panel_at(root,Vector2.ZERO,Rect2(0,0,260,0))
	target_panel.add_theme_stylebox_override("panel",style(SLATE,Color("a6bac322"),10))
	var target_content = VBoxContainer.new()
	target_content.add_theme_constant_override("separation",5)
	target_panel.add_child(target_content)
	target_label = label("",20)
	target_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	target_content.add_child(target_label)
	target_action = HBoxContainer.new()
	target_action.add_theme_constant_override("separation",7)
	target_content.add_child(target_action)
	target_key = keycap("E",15)
	target_action.add_child(target_key)
	target_action_label = label("",15)
	target_action_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	target_action_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	target_action.add_child(target_action_label)
	target_refusal = HBoxContainer.new()
	target_refusal.add_theme_constant_override("separation",7)
	target_content.add_child(target_refusal)
	target_refusal.add_child(Icons.make("no",REFUSED,REFUSAL_ICON))
	target_refusal_label = label("",15,Color("eeeae1"))
	target_refusal_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	target_refusal_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	target_refusal.add_child(target_refusal_label)
	# The label keeps the whole prompt, and draws the name without the reason.
	target_label.visible_characters_behavior = TextServer.VC_CHARS_BEFORE_SHAPING
	work_rows = [_key_row(target_content,"Click","Bring round"),_key_row(target_content,"R","Turn"),_key_row(target_content,"R","Let go")]
	target_panel.hide()
	crosshair = label("+",15,Color("dcebe7a6"))
	root.add_child(crosshair)
	crosshair.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	crosshair.grow_horizontal = Control.GROW_DIRECTION_BOTH
	crosshair.grow_vertical = Control.GROW_DIRECTION_BOTH
	crosshair.reset_size()
	grip_ring = preload("res://scripts/grip_ring.gd").new()
	root.add_child(grip_ring)
	quiet_panel = panel_at(root,Vector2(0.5,1),Rect2(-250,-180,500,0))
	quiet_panel.add_theme_stylebox_override("panel",style(SLATE,Color("a6bac322"),8))
	quiet_label = label("",15)
	quiet_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	quiet_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	quiet_panel.add_child(quiet_label)
	quiet_panel.hide()
	pause_menu.build(root)
	_make_fps_counter()
	browser = ManualBrowser.new(self)
	root.add_child(browser)
	stage_picker = StagePicker.new(self)
	root.add_child(stage_picker)
	# Last, so a refusal also shows over the menus.
	refusal_tag = RefusalTag.new()
	root.add_child(refusal_tag)
	if game.manual_progress != null:
		game.manual_progress.updated.connect(step_panel.on_progress_updated)

func _make_fps_counter() -> void:
	fps_label = label("— FPS",12,Color.WHITE)
	fps_label.add_theme_color_override("font_shadow_color",Color.TRANSPARENT)
	fps_label.add_theme_constant_override("shadow_offset_y",0)
	fps_label.add_theme_color_override("font_outline_color",Color.BLACK)
	fps_label.add_theme_constant_override("outline_size",4)
	fps_label.position = Vector2(4,1)
	fps_label.z_index = 10
	root.add_child(fps_label)

## While E turns a wheel, the ring at `point` replaces the crosshair; a
## negative point puts the crosshair back.
func show_grip(point: Vector2) -> void:
	if grip_ring == null:return
	grip_ring.visible = point.x >= 0
	crosshair.visible = not grip_ring.visible
	if grip_ring.visible:grip_ring.position = point-grip_ring.size/2

func present_target(text: String, action_key: String = "", action_label: String = "", screen_point: Vector2 = Vector2(-1,-1), valid: bool = false) -> void:
	target_label.text = text
	target_action_label.text = action_label
	target_panel.visible = not game.desktop_input.world_blocked() and (not text.is_empty() or not action_label.is_empty())
	if not target_panel.visible:return
	var reason: String = "" if valid else game.targeting.refusal
	var title := text.trim_suffix(reason).trim_suffix("\n")
	target_label.visible = not title.is_empty()
	target_label.visible_characters = title.length()
	target_refusal.visible = not reason.is_empty()
	target_refusal_label.text = reason
	target_action.visible = not action_label.is_empty()
	target_key.visible = not action_key.is_empty()
	target_key.get_child(0).text = action_key
	target_action_label.add_theme_color_override("font_color",Color("f6f2e7") if valid else Color("eeeae1"))
	var width: float = 0.0
	for line in title.split("\n"):
		width = maxf(width,target_label.get_theme_font("font").get_string_size(line,HORIZONTAL_ALIGNMENT_LEFT,-1,target_label.get_theme_font_size("font_size")).x)
	if not action_label.is_empty():
		width = maxf(width,target_action_label.get_theme_font("font").get_string_size(action_label,HORIZONTAL_ALIGNMENT_LEFT,-1,target_action_label.get_theme_font_size("font_size")).x+target_key.get_combined_minimum_size().x+7)
	if not reason.is_empty():
		width = maxf(width,target_refusal_label.get_theme_font("font").get_string_size(reason,HORIZONTAL_ALIGNMENT_LEFT,-1,target_refusal_label.get_theme_font_size("font_size")).x+REFUSAL_ICON+8)
	var content_width = clampf(width,110,300)
	target_label.custom_minimum_size.x = content_width
	target_label.size = Vector2(content_width,0)
	target_refusal_label.size = Vector2(content_width-REFUSAL_ICON-7,0)
	target_action_label.size = Vector2(content_width-target_key.get_combined_minimum_size().x-7,0)
	target_panel.custom_minimum_size.x = content_width+20
	target_panel.size = Vector2(content_width+20,0)
	target_anchor = screen_point
	# Wrapped labels update container minima during layout. Fit after that update
	# so a new, longer prompt never keeps the previous text's height or bounds.
	if not target_layout_queued:
		target_layout_queued = true
		_fit_target.call_deferred()

## Under the aimed prompt, or alone: a click brings the step's place on the work round, R takes
## the work in hand and, tapped, lets go of it.
func offer_work(brings: bool, turns: bool, lets_go: bool) -> void:
	work_rows[0].visible = brings
	work_rows[1].visible = turns
	work_rows[2].visible = lets_go
	if not brings and not turns and not lets_go:return
	if not target_panel.visible:
		target_label.hide();target_action.hide();target_refusal.hide()
		target_panel.custom_minimum_size.x = 0
		target_anchor = Vector2(-1,-1)
		target_panel.show()
	if not target_layout_queued:
		target_layout_queued = true
		_fit_target.call_deferred()

func _key_row(parent: Control, key: String, action: String) -> HBoxContainer:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation",7)
	row.add_child(keycap(key,15))
	row.add_child(label(action,15))
	parent.add_child(row)
	row.hide()
	return row

func _fit_target() -> void:
	target_layout_queued = false
	if not target_panel.visible:return
	target_panel.reset_size()
	var bounds = root.get_rect().size
	var anchor = target_anchor if target_anchor.x >= 0 and target_anchor.y >= 0 else bounds*0.5
	var point = anchor+Vector2(24,18)
	var panel_size = target_panel.get_combined_minimum_size()
	point.y = clampf(point.y,16.0,maxf(16.0,bounds.y-150.0-panel_size.y))
	var right_edge = bounds.x-16.0
	# Keep the object prompt out of the reader, even when the object is near it.
	if manual.visible and manual.get_parent() == root and point.y < manual.get_global_rect().end.y and point.y+panel_size.y > manual.global_position.y:
		right_edge = minf(right_edge,manual.global_position.x-12.0)
	# Labelled equipment keys need their neighbours visible while one is aimed.
	# Untyped: what the last press took may be gone by now.
	var target_node = game.target.get("node")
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
	node.custom_minimum_size.y = 42
	node.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	node.add_theme_font_size_override("font_size",15)
	node.add_theme_color_override("font_color",Color("f6f2e7"))
	node.add_theme_color_override("font_hover_color",Color("f6f2e7"))
	node.add_theme_color_override("font_focus_color",Color("f6f2e7"))
	node.add_theme_color_override("font_pressed_color",Color("f6f2e7"))
	node.add_theme_stylebox_override("normal",style(Color("514534") if primary else Color("17283280"),Color("ffba3280") if primary else Color("a6bac338"),11))
	node.add_theme_stylebox_override("hover",style(Color("665137") if primary else Color("334c55b3"),Color("ffba3299"),11))
	node.add_theme_stylebox_override("pressed",style(Color("42382d") if primary else Color("12232b99"),tone,11))
	node.add_theme_stylebox_override("focus",style(Color(0,0,0,0),Color("eef9e9"),11))
	return node

## Session status in the pause menu; also after a stage loads.
func refresh_session_status() -> void:
	pause_menu.refresh_session_status()

## A refused Save & quit or window close keeps the game paused here with the reason.
func show_save_error(error: String) -> void:
	pause_menu.show_save_error(error)

func show_pause(value: bool) -> void:
	pause_panel.visible = value
	pocket_bar.on_pause_changed(value)
	# A red tag belongs to the hall or to the menu it came up in.
	if value != _in_menu:
		_in_menu = value
		_pressed = {}
		var kept := _waiting
		_waiting = _told if value else {}
		_told = {} if value else kept
		refused = not _told.is_empty()
		_show_said()
	if value:
		target_panel.hide()
		quiet_panel.hide()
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

## A refused press shows its reason on the red tag, and shakes it. A click acts on the thing
## aimed at, so its reason is the one the prompt already shows, if any; a press for something
## else, Q's drop, gives its own. A success stands in the quiet panel, and leaves a reason
## nobody pressed for where it is.
func toast(text: String, success: bool = false) -> void:
	if not success:
		if quiet_errors:return
		var prompted: bool = game.desktop_input.clicking and target_panel.visible and target_refusal.visible
		var reason: String = target_refusal_label.text if prompted else _led(text)
		var sent: Dictionary = game.targeting.refusal_way if prompted else Refusal.way(reason)
		var up := RefusalTag.seconds(reason,false)
		if _told.get("text","") == reason:
			_told.left = maxf(_told.left,up)
			_pressed = {}
		else:_pressed = {"text":reason,"left":up}
		_refuse(reason,true,sent)
		return
	refused = false
	_pressed = {}
	_show_said()
	quiet_label.text = text
	_quiet_left = QUIET_SECONDS

## A refusal nobody just pressed for (a machine held by something in its way, a failed save, a
## stage that couldn't start): the same tag without the shake, up long enough to read, or until
## `holds` says that the reason is gone. A machine clears its reason as soon as its control is
## let go, with the obstacle still there, so that is no sign of it.
func tell(reason: String, holds: Callable = Callable()) -> void:
	reason = _led(reason)
	_told = {"text":reason,"left":RefusalTag.seconds(reason,true),"holds":holds}
	_pressed = {}
	_refuse(reason,false,Refusal.way(reason))

## The reason as the player should read it: one that names a control names one that goes now.
func _led(reason: String) -> String:
	return game.equipment.lead(reason) if game.get("equipment") is EquipmentRegistry else reason

## `sent` is the control that this very answer sends the player to, {} for none (refusal.gd).
func _refuse(reason: String, shake: bool, sent: Dictionary) -> void:
	refused = true
	_quiet_left = 0.0
	quiet_panel.hide()
	_show_said(shake)
	var guidance = game.get("manual_control_guidance")
	if not is_instance_valid(guidance):return
	Refusal.show(reason,sent)
	guidance.heed(reason)

## What the tag says now, {} for nothing.
func _said() -> Dictionary:return _told if _pressed.is_empty() else _pressed

func _show_said(shake: bool = false) -> void:
	var said := _said()
	# Said again while it shows, it stands where it is.
	if not said.is_empty() and (shake or not refusal_tag.visible or refusal_tag.label.text != said.text):
		refusal_tag.say(said.text,root.size,_aimed_boxes(),game.paused,shake)
	refusal_tag.visible = not said.is_empty()

func _step_said(delta: float) -> void:
	if not _told.is_empty() and _told.holds.is_valid() and not _told.holds.call():
		if _pressed.is_empty():_told.left = minf(_told.left,RefusalTag.FADE)
		else:_told = {}
	var said := _said()
	if said.is_empty():
		refusal_tag.hide()
		return
	said.left -= delta
	refusal_tag.step(delta,said.left)
	if said.left > 0.0:return
	if is_same(said,_pressed):_pressed = {}
	else:_told = {}
	_show_said()

## Where the ghost, the thing aimed at, its prompt and the manual's arrow stand on the screen.
func _aimed_boxes() -> Array[Rect2]:
	var boxes: Array[Rect2] = []
	if game.paused:return boxes
	if target_panel.visible:boxes.append(target_panel.get_rect())
	var cue = game.get("manual_cue_marker")
	if is_instance_valid(cue) and cue.marker.visible:boxes.append(cue.marker.covers())
	var aimed = game.target.get("node")
	for shown in [game.ghost,aimed]:
		if not is_instance_valid(shown) or not shown is MeshInstance3D or shown.mesh == null or not shown.is_visible_in_tree():continue
		var solid: AABB = shown.mesh.get_aabb()
		var box := Rect2()
		for index in 8:
			var corner: Vector3 = shown.global_transform*solid.get_endpoint(index)
			if game.camera.is_position_behind(corner):
				box = Rect2(Vector2.ZERO,root.size)
				break
			var at: Vector2 = game.camera.unproject_position(corner)
			box = Rect2(at,Vector2.ZERO) if index == 0 else box.expand(at)
		boxes.append(box)
	return boxes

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
	_step_said(delta)
	if game.paused:return
	_quiet_left = maxf(0.0,_quiet_left-delta)
	quiet_panel.visible = _quiet_left > 0.0
