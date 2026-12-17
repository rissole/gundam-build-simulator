extends Control
## Stage picker: where to start, as a template picker. Options on the left, a preview
## of the selected one on the right. Opens on a launch without --stage and from the
## pause menu's Reset to stage. Stages come from assets/build-stages.json, the same
## data ./play.command --stage lists.
const Stages = preload("res://scripts/build_stages.gd")
const Diagram = preload("res://scripts/stage_diagram.gd")
const Save = preload("res://scripts/workshop_save.gd")
var hud: CanvasLayer
## Opened on load (Esc plays what is loaded) rather than from the pause menu (Esc goes back).
var on_launch: bool = false
## {kind: "loaded" | "saved" | "stage", id, title, panel}. "loaded" is what this
## launch already loaded; "saved" reloads the save from a stage run.
var rows: Array[Dictionary] = []
var selected: int = -1
## First press on a destructive start shows the warning; the second starts.
var confirming: bool = false
var heading_title: Label
var heading_intro: Label
var list_scroll: ScrollContainer
var list: VBoxContainer
var preview_title: Label
var preview_meta: Label
var diagram_column: VBoxContainer
var diagram: Control
var sections: VBoxContainer
var do_text: Label
var test_text: Label
var plain_text: Label
var note_row: HBoxContainer
var note_label: Label
var start_button: Button
var escape_hint: HBoxContainer

func _init(owner_hud: CanvasLayer) -> void:
	hud = owner_hud

func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	var dim = ColorRect.new()
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	dim.color = Color(0.02,0.05,0.08,0.78)
	dim.mouse_filter = Control.MOUSE_FILTER_STOP
	add_child(dim)
	var center = CenterContainer.new()
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(center)
	var card = PanelContainer.new()
	card.custom_minimum_size = Vector2(1120,690)
	card.add_theme_stylebox_override("panel",hud.style(Color("101b23"),Color("a6bac344"),22))
	center.add_child(card)
	var layout = VBoxContainer.new()
	layout.add_theme_constant_override("separation",16)
	card.add_child(layout)
	var heading = VBoxContainer.new()
	heading.add_theme_constant_override("separation",4)
	layout.add_child(heading)
	heading_title = hud.label("",27)
	heading.add_child(heading_title)
	heading_intro = hud.label("",14,hud.muted)
	heading_intro.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	heading.add_child(heading_intro)
	var split = HBoxContainer.new()
	split.size_flags_vertical = Control.SIZE_EXPAND_FILL
	split.add_theme_constant_override("separation",18)
	layout.add_child(split)
	list_scroll = ScrollContainer.new()
	list_scroll.custom_minimum_size.x = 330
	list_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	list_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	split.add_child(list_scroll)
	list = VBoxContainer.new()
	list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	list.add_theme_constant_override("separation",2)
	list_scroll.add_child(list)
	var divider = ColorRect.new()
	divider.color = Color("a6bac333")
	divider.custom_minimum_size = Vector2(1,0)
	divider.mouse_filter = Control.MOUSE_FILTER_IGNORE
	split.add_child(divider)
	split.add_child(_make_preview())
	var footer = HBoxContainer.new()
	footer.alignment = BoxContainer.ALIGNMENT_CENTER
	footer.add_theme_constant_override("separation",18)
	footer.add_child(hud.hint_row(["↑","↓"],"Choose",12))
	footer.add_child(hud.hint_row(["Enter"],"Start",12))
	escape_hint = hud.hint_row(["Esc"],"Back",12)
	footer.add_child(escape_hint)
	layout.add_child(footer)
	focus_mode = Control.FOCUS_ALL
	hide()

func _make_preview() -> Control:
	var preview = VBoxContainer.new()
	preview.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	preview.add_theme_constant_override("separation",6)
	preview_title = hud.label("",26)
	preview_title.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	preview.add_child(preview_title)
	preview_meta = hud.label("",12,hud.tone)
	preview.add_child(preview_meta)
	var body = HBoxContainer.new()
	body.size_flags_vertical = Control.SIZE_EXPAND_FILL
	body.add_theme_constant_override("separation",24)
	preview.add_child(body)
	diagram_column = VBoxContainer.new()
	diagram_column.add_theme_constant_override("separation",8)
	body.add_child(diagram_column)
	var frame = PanelContainer.new()
	frame.add_theme_stylebox_override("panel",hud.style(Color("0c161d"),Color("a6bac344"),12))
	diagram_column.add_child(frame)
	diagram = Diagram.new()
	diagram.custom_minimum_size = Vector2(200,280)
	frame.add_child(diagram)
	var legend = HBoxContainer.new()
	legend.alignment = BoxContainer.ALIGNMENT_CENTER
	legend.add_theme_constant_override("separation",10)
	for key in [[Diagram.DONE,"Done"],[Diagram.ACTIVE,"This stage"],[Color(Diagram.LATER,0.4),"Later"]]:
		var swatch = ColorRect.new()
		swatch.color = key[0]
		swatch.custom_minimum_size = Vector2(10,10)
		swatch.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		swatch.mouse_filter = Control.MOUSE_FILTER_IGNORE
		legend.add_child(swatch)
		legend.add_child(hud.label(key[1],12,hud.muted))
	diagram_column.add_child(legend)
	sections = VBoxContainer.new()
	sections.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sections.add_theme_constant_override("separation",6)
	body.add_child(sections)
	do_text = _section("YOU'LL DO")
	test_text = _section("WHAT TO TEST")
	plain_text = hud.label("",15,Color("e0e7e7"))
	plain_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	plain_text.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sections.add_child(plain_text)
	note_row = HBoxContainer.new()
	note_row.add_theme_constant_override("separation",6)
	var warning = hud.label("⚠",14,Color("e8b46b"))
	warning.add_theme_color_override("font_shadow_color",Color.TRANSPARENT)
	note_row.add_child(warning)
	note_label = hud.label("",13,Color("ffd2a0"))
	note_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	note_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	note_row.add_child(note_label)
	preview.add_child(note_row)
	var bottom = HBoxContainer.new()
	bottom.add_theme_constant_override("separation",12)
	preview.add_child(bottom)
	var push_right = Control.new()
	push_right.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	push_right.mouse_filter = Control.MOUSE_FILTER_IGNORE
	bottom.add_child(push_right)
	start_button = hud.button("",true)
	start_button.custom_minimum_size.x = 230
	start_button.pressed.connect(activate)
	bottom.add_child(start_button)
	return preview

func _section(title: String) -> Label:
	var heading = hud.label(title,12,hud.tone)
	sections.add_child(heading)
	var text = hud.label("",15,Color("e0e7e7"))
	text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	text.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sections.add_child(text)
	var gap = Control.new()
	gap.custom_minimum_size.y = 6
	gap.mouse_filter = Control.MOUSE_FILTER_IGNORE
	sections.add_child(gap)
	return text

func _input(event: InputEvent) -> void:
	if not visible or hud.game.automated_test:return
	if event is InputEventKey and event.pressed:
		handle_key(event.physical_keycode)
		get_viewport().set_input_as_handled()

## Keys while open; every other key is swallowed so play stays paused.
func handle_key(key: int) -> void:
	match key:
		KEY_UP:move_selection(-1)
		KEY_DOWN:move_selection(1)
		KEY_ENTER, KEY_KP_ENTER:activate()
		KEY_ESCAPE:close_picker()

## On load (`launch`), the first row is what was just loaded; from the pause menu,
## the current stage run is selected.
func open_picker(launch: bool) -> void:
	on_launch = launch
	hud.game.set_paused(true)
	hud.pause_panel.hide()
	heading_title.text = "Where do you want to start?" if launch else "Reset to a stage"
	heading_intro.text = ("Carry on with your own build, or jump to any stage. " if launch else "Start again from any point in the build. ")+"Go straight to the part you want to test."
	_build_rows()
	var current: int = rows.find_custom(func(row):return row.kind == "stage" and row.id == hud.game.start_stage)
	select(0 if launch or current < 0 else current)
	(escape_hint.get_child(escape_hint.get_child_count()-1) as Label).text = rows[0].title if launch else "Back"
	show()
	hud.root.move_child(self,-1)
	grab_focus()

## Esc: on load, play what is loaded; from the pause menu, return to it.
func close_picker() -> void:
	if not visible:return
	hide()
	confirming = false
	hud.game.set_paused(not on_launch)

func select(index: int) -> void:
	if index < 0 or index >= rows.size():return
	selected = index
	confirming = false
	for i in rows.size():rows[i].panel.add_theme_stylebox_override("panel",_row_style(i == selected))
	list_scroll.ensure_control_visible.call_deferred(rows[selected].panel)
	_show_preview()

func move_selection(direction: int) -> void:
	select(clampi(selected+direction,0,rows.size()-1))

## Starts the selected row. A start that discards unsaved changes asks twice.
func activate() -> void:
	if selected < 0:return
	var row: Dictionary = rows[selected]
	if row.kind == "loaded":
		close_picker()
		return
	if needs_confirmation() and not confirming:
		confirming = true
		_show_preview()
		return
	hide()
	hud.game.start_from("" if row.kind == "saved" else str(row.id))

func needs_confirmation() -> bool:
	var save = hud.game.get("save")
	return not on_launch and save != null and save.enabled() and save.unsaved()

func _build_rows() -> void:
	rows.clear()
	for child in list.get_children():
		list.remove_child(child)
		child.free()
	var game = hud.game
	var save = game.get("save")
	var saving: bool = save != null and save.enabled()
	if on_launch:
		_add_label("YOUR WORKSHOP")
		_add_row("loaded","","Continue your workshop" if game.restored_save else "New workshop",0,false)
	elif saving and not game.start_stage.is_empty() and FileAccess.file_exists(save.path):
		_add_label("YOUR WORKSHOP")
		_add_row("saved","","Load saved workshop",0,false)
	var group := ""
	for i in Stages.DATA.stages.size():
		var stage: Dictionary = Stages.DATA.stages[i]
		if stage.group != group:
			group = stage.group
			_add_label(Stages.group_title(group).to_upper())
		_add_row("stage",str(stage.id),str(stage.title),i+1,stage.id == game.start_stage)

func _add_label(text: String) -> void:
	var label = hud.label(text,12,hud.tone)
	var space = MarginContainer.new()
	space.add_theme_constant_override("margin_top",0 if list.get_child_count() == 0 else 12)
	space.add_theme_constant_override("margin_bottom",4)
	space.add_theme_constant_override("margin_left",10)
	space.mouse_filter = Control.MOUSE_FILTER_IGNORE
	space.add_child(label)
	list.add_child(space)

func _add_row(kind: String, id: String, title: String, number: int, current: bool) -> void:
	var row = PanelContainer.new()
	row.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	var line = HBoxContainer.new()
	line.add_theme_constant_override("separation",8)
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_child(line)
	var badge = hud.label("%02d"%number if number > 0 else "↺",13,hud.muted)
	badge.custom_minimum_size.x = 24
	line.add_child(badge)
	var name = hud.label(title,15)
	name.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	name.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	line.add_child(name)
	if current:line.add_child(hud.label("current",12,hud.tone))
	var index: int = rows.size()
	rows.append({"kind":kind,"id":id,"title":title,"panel":row})
	row.gui_input.connect(_row_input.bind(index))
	list.add_child(row)

func _row_input(event: InputEvent, index: int) -> void:
	if not (event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT):return
	rows[index].panel.accept_event()
	if index != selected:select(index)
	if event.double_click:activate()

func _row_style(chosen: bool) -> StyleBoxFlat:
	var box: StyleBoxFlat = hud.style(Color("1b343c") if chosen else Color("101b2300"),hud.tone if chosen else Color("a6bac300"),8)
	if chosen:
		box.set_border_width_all(0)
		box.border_width_left = 3
	return box

func _show_preview() -> void:
	var row: Dictionary = rows[selected]
	var game = hud.game
	var stage: Dictionary = Stages.info(row.id) if row.kind == "stage" else {}
	var save = game.get("save")
	var saving: bool = save != null and save.enabled()
	preview_title.text = row.title
	var plain := ""
	match row.kind:
		"stage":
			var number: int = Stages.ALL.find(row.id)+1
			preview_meta.text = "STAGE %d OF %d · %s"%[number,Stages.ALL.size(),Stages.group_title(stage.group).to_upper()]
			do_text.text = stage.you_do
			test_text.text = stage.test
			start_button.text = "Start here    →"
		"loaded":
			preview_meta.text = "YOUR SAVED BUILD" if game.restored_save else "FROM THE BEGINNING"
			plain = "Pick up where you saved." if game.restored_save else "Start from the very beginning: build the left foot's heel pads, then the rest of the robot in order. This is your own build; Save keeps it."
			if saving and not Save.notice.is_empty():plain += "\n\n"+Save.notice
			start_button.text = ("Continue" if game.restored_save else "Start building")+"    →"
		"saved":
			preview_meta.text = "YOUR SAVED BUILD"
			plain = "Leave this stage run and go back to the workshop you last saved."
			start_button.text = "Load saved workshop    →"
	var fresh: bool = row.kind == "loaded" and not game.restored_save
	diagram_column.visible = row.kind == "stage" or fresh
	diagram.show_stage(row.id if row.kind == "stage" else "foot")
	# A stage shows its three sections; the other rows show one paragraph.
	var show_plain: bool = not plain.is_empty()
	for child in sections.get_children():child.visible = (child == plain_text) == show_plain
	plain_text.text = plain
	note_row.visible = confirming
	if confirming:
		note_label.text = "You have build changes since your last save. "+("Starting here" if row.kind == "stage" else "Loading")+" discards them; your saved workshop is kept. Press again to confirm, or Esc to go back."
		start_button.text = "Discard changes and "+("start here" if row.kind == "stage" else "load")
