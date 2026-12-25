extends Control
## Full manual: chapters and steps on the left, the selected step on the right.
const Diagram = preload("res://scripts/manual_diagram.gd")
## Pixels between a story page's paragraphs (15 px text: about 0.9 of a line).
const STORY_GAP = 16
const Objectives = preload("res://scripts/manual_objectives.gd")
const Style = preload("res://scripts/screen_style.gd")
var hud: CanvasLayer
var card: PanelContainer
var chapters_scroll: ScrollContainer
var chapter_list: VBoxContainer
var detail_title: Label
var detail_goal: Label
var detail_heading: Label
var detail_box: VBoxContainer
var note_row: HBoxContainer
var note_label: Label
var track_button: Button
var detail_diagram: Control
## The figure frame: the step diagram, or a story page's picture.
var diagram_frame: PanelContainer
var story_image: TextureRect
var return_to_pause: bool = false
var _expanded: Dictionary = {}
var _visible: Array = []
var _selected: Dictionary = {}
var _selected_panel: Control
var _restore_scroll: int = 0

func _init(owner_hud: CanvasLayer) -> void:
	hud = owner_hud

func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	var dim = ColorRect.new()
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	dim.color = Style.colour("shade")
	dim.mouse_filter = Control.MOUSE_FILTER_STOP
	add_child(dim)
	var margin = MarginContainer.new()
	margin.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	for edge in ["left","right","top","bottom"]:margin.add_theme_constant_override("margin_"+edge,48)
	add_child(margin)
	card = PanelContainer.new()
	card.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	card.size_flags_vertical = Control.SIZE_EXPAND_FILL
	card.theme_type_variation = &"CardPanel"
	margin.add_child(card)
	var layout = VBoxContainer.new()
	layout.add_theme_constant_override("separation",14)
	layout.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	layout.size_flags_vertical = Control.SIZE_EXPAND_FILL
	card.add_child(layout)
	var heading = HBoxContainer.new()
	heading.add_theme_constant_override("separation",12)
	layout.add_child(heading)
	var title = hud.label("Manual",&"Title")
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	heading.add_child(title)
	var close_button = hud.shortcut_button("Close","Esc")
	close_button.flat = true
	close_button.focus_mode = Control.FOCUS_NONE
	close_button.pressed.connect(close_browser)
	heading.add_child(close_button)
	var split = HBoxContainer.new()
	split.size_flags_vertical = Control.SIZE_EXPAND_FILL
	split.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	split.add_theme_constant_override("separation",16)
	layout.add_child(split)
	var navigation = VBoxContainer.new()
	navigation.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	navigation.size_flags_vertical = Control.SIZE_EXPAND_FILL
	navigation.size_flags_stretch_ratio = 2.0
	navigation.add_theme_constant_override("separation",8)
	split.add_child(navigation)
	navigation.add_child(hud.label("CHAPTERS",&"Section"))
	chapters_scroll = ScrollContainer.new()
	chapters_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	chapters_scroll.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	chapters_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	navigation.add_child(chapters_scroll)
	chapter_list = VBoxContainer.new()
	chapter_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	chapter_list.add_theme_constant_override("separation",4)
	chapters_scroll.add_child(chapter_list)
	var divider = ColorRect.new()
	divider.color = Style.colour("border")
	divider.custom_minimum_size = Vector2(1,0)
	divider.size_flags_vertical = Control.SIZE_EXPAND_FILL
	divider.mouse_filter = Control.MOUSE_FILTER_IGNORE
	split.add_child(divider)
	var detail = VBoxContainer.new()
	detail.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	detail.size_flags_vertical = Control.SIZE_EXPAND_FILL
	detail.size_flags_stretch_ratio = 3.0
	detail.add_theme_constant_override("separation",8)
	split.add_child(detail)
	detail_title = hud.label("",&"Title")
	detail_title.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	detail.add_child(detail_title)
	# The goal is set apart from the rows by its secondary colour.
	detail_goal = hud.label("",&"Body","secondary")
	detail_goal.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	detail.add_child(detail_goal)
	detail_heading = hud.label("",&"Section")
	detail.add_child(detail_heading)
	var detail_scroll = ScrollContainer.new()
	detail_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	detail_scroll.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	detail_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	detail_scroll.custom_minimum_size.y = 80
	detail.add_child(detail_scroll)
	detail_box = VBoxContainer.new()
	detail_box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	detail_box.add_theme_constant_override("separation",4)
	detail_scroll.add_child(detail_box)
	note_row = HBoxContainer.new()
	note_row.add_theme_constant_override("separation",7)
	note_row.add_child(Style.warning_sign(&"Small"))
	note_label = hud.label("",&"Small","amber")
	note_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	note_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	note_row.add_child(note_label)
	detail.add_child(note_row)
	note_row.hide()
	var track_row = HBoxContainer.new()
	var track_spacer = Control.new()
	track_spacer.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	track_spacer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	track_row.add_child(track_spacer)
	track_button = hud.button("Track this step",true)
	track_button.custom_minimum_size = Vector2(180,40)
	track_button.pressed.connect(track_selected)
	track_row.add_child(track_button)
	detail.add_child(track_row)
	var frame = PanelContainer.new()
	frame.size_flags_vertical = Control.SIZE_EXPAND_FILL
	frame.custom_minimum_size.y = 200
	frame.theme_type_variation = &"FramePanel"
	detail.add_child(frame)
	diagram_frame = frame
	detail_diagram = Diagram.new()
	detail_diagram.custom_minimum_size = Vector2(0,180)
	detail_diagram.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	detail_diagram.size_flags_vertical = Control.SIZE_EXPAND_FILL
	frame.add_child(detail_diagram)
	story_image = TextureRect.new()
	story_image.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	story_image.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	story_image.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	story_image.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	story_image.size_flags_vertical = Control.SIZE_EXPAND_FILL
	story_image.mouse_filter = Control.MOUSE_FILTER_IGNORE
	story_image.hide()
	frame.add_child(story_image)
	focus_mode = Control.FOCUS_ALL
	hide()

func _input(event: InputEvent) -> void:
	if not visible or hud.game.automated_test:return
	if event is InputEventKey and event.pressed and not event.echo:
		if hud.handle_manual_browser_input(event):get_viewport().set_input_as_handled()

func open_browser() -> void:
	if visible:return
	return_to_pause = hud.game.paused
	hud.game.set_paused(true)
	hud.pause_panel.hide()
	var progress = hud.game.manual_progress
	progress.refresh()
	var step: Dictionary = progress.tracked()
	_expanded.clear()
	if step.is_empty():_selected = {}
	else:
		_expanded[str(step.chapter.id)] = true
		_remember(step)
	_rebuild()
	_show_detail()
	show()
	grab_focus()

## Opens the held book at its first story page (the booklet's Welcome page).
func open_story() -> void:
	open_browser()
	var first: Dictionary = hud.game.manual_progress.first_story()
	if first.is_empty():return
	# Every story page is open, so the arrows read them in order into the steps.
	for chapter in hud.game.manual_progress.contents():
		if not chapter.has("story"):continue
		_expanded[str(chapter.id)] = true
		if str(chapter.id) != str(first.chapter):continue
		var page: Dictionary = chapter.story[int(first.page)]
		_remember({"story":true,"chapter":str(chapter.id),"page":int(first.page),"title":str(page.get("title","")),"definition":page})
	_rebuild()
	_show_detail()

func open_procedure(step: Dictionary) -> void:
	if not visible:open_browser()
	_expanded[str(step.chapter.id)]=true
	_remember(step);_rebuild();_show_detail()

func close_browser() -> void:
	if not visible:return
	hide()
	hud.game.set_paused(return_to_pause)
	hud.root.move_child(hud.pause_panel,-1)
	hud.root.move_child(self,-1)

func selected_step() -> Dictionary:
	return {"owner":str(_selected.get("owner","")),"page":int(_selected.get("page",-1)),"reference":bool(_selected.get("reference",false)),
		"story":bool(_selected.get("story",false)),"chapter":str(_selected.get("chapter","")),"title":str(_selected.get("title",""))}

func move_selection(direction: int) -> void:
	if _visible.is_empty():return
	var index := -1
	for i in _visible.size():
		if _same(_visible[i],_selected):
			index = i
			break
	if index < 0:index = 0 if direction >= 0 else _visible.size()-1
	else:index = clampi(index+direction,0,_visible.size()-1)
	_remember(_visible[index])
	_restyle()
	_show_detail()

func track_selected() -> void:
	if _selected.is_empty() or bool(_selected.get("reference",false)) or bool(_selected.get("story",false)):return
	var owner := str(_selected.owner)
	var at := int(_selected.page)
	var state: String = hud.game.manual_progress.status(owner,at)
	if state == "done" or state.is_empty():return
	var current: Dictionary = hud.game.manual_progress.tracked()
	if not current.is_empty() and str(current.owner) == owner and int(current.page) == at:return
	hud.game.manual_progress.pin(owner,at)
	hud.refresh()
	_rebuild()
	_show_detail()

func _remember(row: Dictionary) -> void:
	_selected = {"owner":str(row.get("owner","")),"page":int(row.get("page",-1)),"reference":bool(row.get("reference",false)),"title":str(row.get("title","")),"definition":row.get("definition",{}),
		"story":bool(row.get("story",false)),"chapter":str(row.get("chapter","")) if bool(row.get("story",false)) else ""}

func _same(a: Dictionary, b: Dictionary) -> bool:
	return str(a.get("owner","")) == str(b.get("owner","")) and int(a.get("page",-1)) == int(b.get("page",-2)) and bool(a.get("reference",false)) == bool(b.get("reference",false)) \
		and bool(a.get("story",false)) == bool(b.get("story",false)) \
		and (not bool(a.get("story",false)) or str(a.get("chapter","")) == str(b.get("chapter","")))

func _is_tracked(row: Dictionary) -> bool:
	if bool(row.get("reference",false)) or bool(row.get("story",false)):return false
	var step: Dictionary = hud.game.manual_progress.tracked()
	return not step.is_empty() and str(step.get("owner","")) == str(row.get("owner","")) and int(step.get("page",-1)) == int(row.get("page",-2))

func _rebuild() -> void:
	_visible.clear()
	_selected_panel = null
	for child in chapter_list.get_children():
		chapter_list.remove_child(child)
		child.free()
	var progress = hud.game.manual_progress
	for chapter in progress.contents():
		if not chapter is Dictionary:continue
		if chapter.has("story"):
			var story_id := str(chapter.id)
			_add_chapter(story_id,str(chapter.title),[],bool(_expanded.get(story_id,false)))
			if bool(_expanded.get(story_id,false)):
				for index in chapter.story.size():_add_story(story_id,index,chapter.story[index])
			continue
		var steps: Array = chapter.get("steps",[]) if chapter.get("steps") is Array else []
		if steps.is_empty():continue
		var id := str(chapter.get("id",""))
		_add_chapter(id,str(chapter.get("title","")),_chapter_pill(chapter),bool(_expanded.get(id,false)))
		if bool(_expanded.get(id,false)):
			for step in steps:_add_step(step,false)
	var reference: Array = progress.reference_steps()
	if not reference.is_empty():
		var open: bool = bool(_expanded.get("reference",false))
		_add_chapter("reference",progress.reference_title(),[],open)
		if open:
			for step in reference:_add_step(step,true)
	_restyle()

func _rebuild_keep_scroll() -> void:
	var scroll := _restore_scroll
	_rebuild()
	chapters_scroll.scroll_vertical = scroll

## ["lock"] or the chapter's done count, and whether every step of it is done.
func _chapter_pill(chapter: Dictionary) -> Array:
	var progress = hud.game.manual_progress
	var counts: Vector2i = progress.chapter_progress(chapter)
	var steps: Array = chapter.get("steps",[]) if chapter.get("steps") is Array else []
	var first_locked := false
	if not steps.is_empty() and steps[0] is Dictionary:
		first_locked = progress.status(str(steps[0].get("owner","")),int(steps[0].get("page",-1))) == "locked"
	var done: bool = counts.y > 0 and counts.x == counts.y
	if not done and first_locked and counts.x == 0:return ["lock",false]
	return ["%d/%d"%[counts.x,counts.y],done]

func _add_chapter(id: String, title: String, pill: Array, open: bool) -> void:
	var row = PanelContainer.new()
	row.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	row.theme_type_variation = &"RowPanel"
	var line = HBoxContainer.new()
	line.add_theme_constant_override("separation",8)
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_child(line)
	line.add_child(Style.beside(Style.icon_rect("chevron-down" if open else "chevron-right",14,"secondary"),&"Strong"))
	line.add_child(_wrapped(title,&"Strong"))
	if not pill.is_empty():line.add_child(_pill(pill[0],pill[1]))
	row.gui_input.connect(_chapter_clicked.bind(id,row))
	chapter_list.add_child(row)

## A list row under a chapter: indent, guide line, then the row panel.
func _list_line(row: PanelContainer) -> HBoxContainer:
	var line = HBoxContainer.new()
	line.add_theme_constant_override("separation",8)
	line.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var indent = Control.new()
	indent.custom_minimum_size = Vector2(14,0)
	indent.mouse_filter = Control.MOUSE_FILTER_IGNORE
	line.add_child(indent)
	var guide = ColorRect.new()
	guide.color = Style.colour("border")
	guide.custom_minimum_size = Vector2(2,0)
	guide.size_flags_vertical = Control.SIZE_EXPAND_FILL
	guide.mouse_filter = Control.MOUSE_FILTER_IGNORE
	line.add_child(guide)
	row.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	row.theme_type_variation = &"RowPanel"
	line.add_child(row)
	return line

func _wrapped(text: String, role: StringName, tint: String = "") -> Label:
	var node = hud.label(text,role,tint)
	node.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	node.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return node

func _add_step(step: Dictionary, reference: bool) -> void:
	var data := {"owner":str(step.get("owner","")),"page":int(step.get("page",-1)),"reference":reference,"title":str(step.get("title","")),"definition":step.get("definition",{})}
	var row = PanelContainer.new()
	var content = HBoxContainer.new()
	content.add_theme_constant_override("separation",8)
	content.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_child(content)
	if not reference:
		var state: String = hud.game.manual_progress.status(data.owner,data.page)
		content.add_child(_circle(state))
		var words = VBoxContainer.new()
		words.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		words.mouse_filter = Control.MOUSE_FILTER_IGNORE
		words.add_child(_wrapped(data.title,&"Body"))
		words.add_child(hud.label(_status_word(state),&"Small","secondary"))
		content.add_child(words)
		if _is_tracked(data):
			var here = HBoxContainer.new()
			here.add_theme_constant_override("separation",4)
			here.mouse_filter = Control.MOUSE_FILTER_IGNORE
			here.add_child(Style.icon_rect("chevron-right",13,"amber"))
			var here_words = hud.label("You are here",&"Small","amber")
			here_words.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
			here.add_child(here_words)
			content.add_child(here)
	else:
		content.add_child(_wrapped(data.title,&"Body"))
	var index := _visible.size()
	data.panel = row
	_visible.append(data)
	row.gui_input.connect(_step_clicked.bind(index,row))
	chapter_list.add_child(_list_line(row))

## A story page row: read, never tracked, so no status circle.
func _add_story(chapter_id: String, index: int, page: Dictionary) -> void:
	var data := {"story":true,"chapter":chapter_id,"page":index,"owner":"","title":str(page.get("title","")),"definition":page}
	var row = PanelContainer.new()
	var title = _wrapped(data.title,&"Body")
	title.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_child(title)
	var row_index := _visible.size()
	data.panel = row
	_visible.append(data)
	row.gui_input.connect(_step_clicked.bind(row_index,row))
	chapter_list.add_child(_list_line(row))

func _chapter_clicked(event: InputEvent, id: String, row: Control) -> void:
	if not (event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT):return
	row.accept_event()
	_expanded[id] = not bool(_expanded.get(id,false))
	_restore_scroll = chapters_scroll.scroll_vertical
	call_deferred("_rebuild_keep_scroll")

func _step_clicked(event: InputEvent, index: int, row: Control) -> void:
	if not (event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT):return
	if index < 0 or index >= _visible.size():return
	_remember(_visible[index])
	_restyle()
	_show_detail()
	row.accept_event()

func _restyle() -> void:
	_selected_panel = null
	for row in _visible:
		var panel: PanelContainer = row.panel
		var tracked := _is_tracked(row)
		var selected := _same(row,_selected)
		panel.theme_type_variation = _step_style(selected,tracked)
		if selected:_selected_panel = panel
	_show_selected_panel.call_deferred()

## The tracked step keeps its amber edge; the selected row is raised.
func _step_style(selected: bool, tracked: bool) -> StringName:
	if tracked:return &"RowTracked" if selected else &"RowHere"
	return &"RowSelected" if selected else &"RowPanel"

func _show_detail() -> void:
	for child in detail_box.get_children():
		detail_box.remove_child(child)
		child.free()
	if _selected.is_empty():
		detail_title.text = ""
		detail_goal.visible = false
		detail_heading.visible = false
		note_row.visible = false
		track_button.visible = false
		return
	var definition: Dictionary = _selected.definition if _selected.get("definition") is Dictionary else {}
	detail_title.text = str(_selected.get("title",""))
	if bool(_selected.get("story",false)):
		_show_story(definition)
		return
	detail_box.add_theme_constant_override("separation",4)
	detail_diagram.show()
	story_image.hide()
	diagram_frame.visible = bool(definition.get("figure",true))
	var goal := str(definition.get("goal",""))
	detail_goal.visible = not goal.is_empty()
	detail_goal.text = goal
	var objectives: Array = definition.get("objectives",[]) if definition.get("objectives") is Array else []
	var owner := str(_selected.owner)
	var at := int(_selected.page)
	var state: Dictionary = {} if bool(_selected.get("reference",false)) else hud.game.manual_progress.evaluation(owner,at)
	var current := int(state.get("current",-1))
	# Only a started step has a live objective; locked/ready pages show all as pending.
	var live: bool = not bool(_selected.get("reference",false)) and hud.game.manual_progress.status(owner,at) == "in_progress"
	if not live:current = -1
	if objectives.is_empty():
		detail_heading.visible = false
		var body = hud.label(str(definition.get("body","")))
		body.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		body.custom_minimum_size.x = 360
		body.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		detail_box.add_child(body)
	else:
		detail_heading.visible = true
		# A met `hide_when_met` row hides only on the step in progress; previews
		# and finished steps list every row, numbered as authored.
		var indices=Objectives.display_indices(definition,hud.game.manual_progress.procedure(owner,at),state.get("ticked",[]) if live and state.get("ticked") is Array else [])
		detail_heading.visible=not indices.is_empty()
		detail_heading.text = "OBJECTIVES (%d)"%indices.size()
		for i in indices:
			var objective = objectives[i]
			if not objective is Dictionary:continue
			var ticked := false
			if state.get("ticked") is Array and i < state.ticked.size():ticked = bool(state.ticked[i])
			var kind := "done" if ticked else ("current" if i == current else "ready")
			var word := "Done" if ticked else ("In progress" if i == current else "Pending")
			var row = PanelContainer.new()
			row.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			row.theme_type_variation = &"RowChosen" if kind == "current" else &"RowPanel"
			var line = HBoxContainer.new()
			line.add_theme_constant_override("separation",8)
			line.mouse_filter = Control.MOUSE_FILTER_IGNORE
			row.add_child(line)
			var tint: String = "dim" if ticked else ("text" if kind == "current" else "secondary")
			# Numbered as shown: a hidden objective leaves no gap.
			var number = hud.label("%d."%(indices.find(i)+1),&"Body",tint)
			number.custom_minimum_size.x = 24
			number.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
			line.add_child(number)
			line.add_child(Style.beside(_circle(kind),&"Body"))
			var text = _wrapped(Objectives.text(hud.game,owner,objective),&"Body",tint)
			text.custom_minimum_size.x = 180
			line.add_child(text)
			var status = hud.label(word,&"Small","amber" if kind == "current" else ("dim" if ticked else "secondary"))
			status.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
			status.custom_minimum_size.y = Style.line(&"Body")
			status.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
			line.add_child(status)
			detail_box.add_child(row)
	var procedure: Dictionary=hud.game.manual_progress.procedure(owner,at)
	if procedure.get("repeat",false):
		var link=hud.button(procedure.label)
		link.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		link.pressed.connect(func():open_procedure(procedure.step))
		detail_box.add_child(link)
	var control_note := Objectives.note(definition,current)
	note_row.visible = not control_note.is_empty()
	if note_row.visible:note_label.text = control_note
	var reference := bool(_selected.get("reference",false))
	var step_state: String = "" if reference else hud.game.manual_progress.status(owner,at)
	var tracking := _is_tracked(_selected)
	track_button.visible = not reference and step_state != "done" and not step_state.is_empty()
	track_button.disabled = tracking
	track_button.text = "Tracking" if tracking else "Track this step"
	var packed: Array = hud.diagram_entries(owner,at)
	detail_diagram.show_parts(hud.game,packed[0],packed[1])

## A story page: its paragraphs, and its picture in the figure frame. The picture
## is left out (no frame) until its image exists.
func _show_story(page: Dictionary) -> void:
	detail_goal.visible = false
	detail_heading.visible = false
	note_row.visible = false
	track_button.visible = false
	# Prose reads in paragraphs: about a line between them (step rows keep 4 px).
	detail_box.add_theme_constant_override("separation",STORY_GAP)
	for text in page.get("paragraphs",[]):
		var paragraph = hud.label(hud.game.manual_progress.story_text(str(text)))
		paragraph.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		paragraph.custom_minimum_size.x = 360
		paragraph.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		detail_box.add_child(paragraph)
	var path := str(page.get("image",""))
	var picture: Texture2D = load(path) if not path.is_empty() and ResourceLoader.exists(path) else null
	story_image.texture = picture
	story_image.visible = picture != null
	detail_diagram.hide()
	diagram_frame.visible = picture != null

func _status_word(state: String) -> String:
	match state:
		"done":return "Done"
		"in_progress":return "In progress"
		"ready":return "Ready to start"
		"locked":return "Locked"
		_:return ""

func _pill(text: String, done: bool) -> Control:
	var pill = PanelContainer.new()
	pill.mouse_filter = Control.MOUSE_FILTER_IGNORE
	pill.theme_type_variation = &"PillPanel"
	pill.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var line = HBoxContainer.new()
	line.add_theme_constant_override("separation",4)
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	pill.add_child(line)
	if text == "lock":
		line.add_child(Style.beside(Style.icon_rect("lock",13,"secondary"),&"Small"))
	else:
		line.add_child(hud.label(text,&"Small","secondary"))
		if done:line.add_child(Style.icon_rect("tick",13,"ready"))
	return pill

## A step's or objective's state: ticked, the one in hand (amber), locked, or not yet.
func _circle(kind: String) -> Control:
	var holder = CenterContainer.new()
	holder.custom_minimum_size = Vector2(18,18)
	holder.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var marks: Array = []
	match kind:
		"done":marks = [Style.dot(16,"dim"),Style.icon_rect("tick",12,"ink")]
		"current","in_progress":marks = [Style.dot(16,"","amber"),Style.dot(6,"amber")]
		"locked":marks = [Style.dot(18,"inset"),Style.icon_rect("lock",13,"secondary")]
		_:marks = [Style.dot(14,"","secondary")]
	for mark in marks:holder.add_child(mark)
	return holder

## Deferred, so the list can be rebuilt first: scroll only to a row that is still there.
func _show_selected_panel() -> void:
	if is_instance_valid(_selected_panel) and chapters_scroll.is_ancestor_of(_selected_panel):
		chapters_scroll.ensure_control_visible(_selected_panel)
