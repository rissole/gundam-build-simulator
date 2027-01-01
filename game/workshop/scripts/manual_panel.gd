extends RefCounted
## Step panel: the tracked manual step at the top right (title, step, goal,
## objectives or body text, control note, diagram) and which manual and page the
## HUD reports. Built into the HUD's root; the HUD forwards the panel's nodes,
## manual_id, page, open_manual, manual_title and diagram_entries here.
const Diagram = preload("res://scripts/manual_diagram.gd")
const ManualObjectives = preload("res://scripts/manual_objectives.gd")
const ProgressStrip = preload("res://scripts/progress_strip.gd")
var hud: CanvasLayer
var game: Node:
	get:
		return hud.game
var manual: PanelContainer
var page_title: Label
var page_body: Label
var body_scroll: ScrollContainer
var step_number: Label
## One segment for each step of the chapter (progress_strip.gd).
var strip: ProgressStrip
## The step the strip shows, and its rows that were already right when it first came up:
## no work of the player's.
var _strip_step: Array = []
var _given: Array = []
## Those rows for every page seen so far, {"owner#page": [rows]}. The save keeps them, as
## after a load the player's own machine work stands just as right.
var given: Dictionary = {}
var goal_count: Label
var goal_label: Label
var goal_rule: ColorRect
var objective_rows: VBoxContainer
var note_row: HBoxContainer
var note_label: Label
var diagram_rule: ColorRect
var diagram: Control
var _panel_signature: String = ""
var manual_id: String = "foot"
var pages: Dictionary = {}
var page: int:
	get:
		return pages.get(manual_id,0)
	set(value):
		pages[manual_id] = value

func _init(owner_hud: CanvasLayer) -> void:
	hud = owner_hud

func build(root: Control) -> void:
	manual = hud.panel_at(root,Vector2(1,0),Rect2(-416,24,392,0))
	manual.add_theme_stylebox_override("panel",hud.style(hud.SLATE,Color("a6bac344"),12))
	var column = VBoxContainer.new()
	column.add_theme_constant_override("separation",6)
	manual.add_child(column)
	var header := HBoxContainer.new()
	header.add_theme_constant_override("separation",12)
	column.add_child(header)
	page_title = hud.label("",12,hud.muted)
	page_title.add_theme_font_override("font",hud.BOLD)
	page_title.uppercase = true
	page_title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	page_title.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	header.add_child(page_title)
	step_number = hud.label("",12,hud.muted)
	step_number.add_theme_font_override("font",hud.BOLD)
	step_number.vertical_alignment = VERTICAL_ALIGNMENT_TOP
	header.add_child(step_number)
	strip = ProgressStrip.new()
	column.add_child(strip)
	var goal_row := HBoxContainer.new()
	column.add_child(goal_row)
	goal_label = hud.label("",20)
	goal_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	goal_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	goal_row.add_child(goal_label)
	goal_count = hud.label("",15,hud.tone)
	goal_row.add_child(goal_count)
	goal_rule = _rule()
	column.add_child(goal_rule)
	objective_rows = VBoxContainer.new()
	objective_rows.add_theme_constant_override("separation",6)
	column.add_child(objective_rows)
	page_body = hud.label("",15,Color("eeeae1"))
	page_body.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	page_body.custom_minimum_size.x = 300
	page_body.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	body_scroll = ScrollContainer.new()
	body_scroll.custom_minimum_size = Vector2(0,0)
	body_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	body_scroll.mouse_filter = Control.MOUSE_FILTER_IGNORE
	body_scroll.add_child(page_body)
	column.add_child(body_scroll)
	body_scroll.hide()
	note_row = HBoxContainer.new()
	note_row.add_theme_constant_override("separation",6)
	note_row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	note_row.add_child(hud.Icons.make("warning",hud.tone))
	note_label = hud.label("",12,Color("ffc24a"))
	note_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	note_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	note_row.add_child(note_label)
	column.add_child(note_row)
	note_row.hide()
	diagram_rule = _rule()
	column.add_child(diagram_rule)
	diagram = Diagram.new()
	diagram.custom_minimum_size = Vector2(300,205)
	diagram.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	column.add_child(diagram)
	var footer = HBoxContainer.new()
	footer.add_theme_constant_override("separation",8)
	footer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var spacer = Control.new()
	spacer.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	spacer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	footer.add_child(spacer)
	footer.add_child(hud.hint_row(["M"],"Manual",12))
	footer.add_child(hud.hint_row(["Tab"],"Hide panel",12))
	column.add_child(footer)

func manual_name(id: String) -> String:
	if id=="arm_mast":
		var mast = game.manual_progress.standalone()
		return game.manual_progress._machine_chapter(mast).title
	return "FA-01 · Foot" if id == "foot" else game.build_label(id)

func manual_title() -> String:
	return manual_name(manual_id)

func page_total() -> int:
	if manual_id=="arm_mast":return game.manual_progress._order.size()
	return game.model.definitions.assemblies[game.model.assemblies[manual_id].definition].manual.size()

func open_manual(id: String, at_page: int = -1) -> void:
	if not game.model.assemblies.has(id):
		return
	manual_id = id
	body_scroll.scroll_vertical = 0
	if at_page >= 0:
		page = at_page
	page = clampi(page,0,page_total()-1)
	hud.panel_hidden = false
	hud.refresh()

func on_progress_updated() -> void:
	follow_tracked_step()
	refresh_step_panel()
	if hud.browser.visible:
		hud.browser._rebuild_keep_scroll()

## The panel shows while the player holds a manual with something to show, and
## Tab has not hidden it. The orientation manual folds away once it is finished.
func shown(step: Dictionary) -> bool:
	if hud.panel_hidden or game.manual_progress == null:return not hud.panel_hidden
	if step.is_empty():
		if game.manual_progress.standalone()!=null:return false
		# The current manual ends with a loose finger on its shelf.
		# No whole robot is assembled by that last step.
		var order: Array = game.manual_progress._order
		if not order.is_empty() and order.back().owner=="arm_finger" and game.manual_progress.complete():return false
	var held: String = game.manual_progress.owned()
	return held == "robot" or (held == "orientation" and not step.is_empty())

func _tracked_step() -> Dictionary:
	if game == null or game.manual_progress == null:
		return {}
	var step = game.manual_progress.tracked()
	return step if step is Dictionary else {}

## The panel always shows the tracked step: point manual_id and page at it.
func follow_tracked_step() -> void:
	var step := _tracked_step()
	if step.is_empty():
		return
	manual_id = str(step.owner)
	page = int(step.page)

func _rule() -> ColorRect:
	var line = ColorRect.new()
	line.color = Color("a6bac333")
	line.custom_minimum_size = Vector2(0,1)
	line.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return line

func _free_children(node: Node) -> void:
	for child in node.get_children():
		node.remove_child(child)
		child.free()

func _tick_box(state: String) -> Control:
	var mark := Control.new()
	mark.custom_minimum_size = Vector2(18,18)
	mark.mouse_filter = Control.MOUSE_FILTER_IGNORE
	mark.draw.connect(func():
		var y := mark.size.y/2
		if state == "done":
			mark.draw_polyline(PackedVector2Array([Vector2(4,y),Vector2(8,y+4),Vector2(15,y-5)]),hud.muted,2,true)
		elif state == "current":
			mark.draw_rect(Rect2(0,0,3,mark.size.y),hud.tone)
			mark.draw_line(Vector2(7,y),Vector2(17,y),Color.WHITE,1.5,true)
			mark.draw_polyline(PackedVector2Array([Vector2(13,y-4),Vector2(17,y),Vector2(13,y+4)]),Color.WHITE,1.5,true)
	)
	return mark

## Whether a line names a part number or a quantity that isn't said yet.
static var _figures: RegEx = RegEx.create_from_string("[A-Z]+-[A-Z0-9-]+|[0-9]+")
static func _adds(line: String, said: String) -> bool:
	var known := _figures.search_all(said).map(func(found):return found.get_string())
	return _figures.search_all(line).any(func(found):return found.get_string() not in known)

func diagram_entries(owner: String, page_index: int) -> Array:
	var entries: Array = []
	var views: Array = []
	if game == null or not game.model.assemblies.has(owner):
		return [entries,views]
	var definition: Dictionary = game.components.definition(owner)
	var steps = definition.get("manual",[])
	if not steps is Array or page_index < 0 or page_index >= steps.size() or not steps[page_index] is Dictionary:
		return [entries,views]
	var step: Dictionary = steps[page_index]
	var assembly: Dictionary = game.model.assemblies[owner]
	views = step.get("diagram_views",[]) if step.get("diagram_views") is Array else []
	var slots: Array = step.get("slots",[]) if step.get("slots") is Array else []
	if step.get("view","") == "overview":
		for sid in slots:
			if not assembly.slots.has(sid):
				continue
			var slot: Dictionary = game.model.slot_definition(owner,sid)
			if slot.has("assembly"):
				entries.append({"source":slot.pose_source,"highlight":true,"installed":not assembly.slots[sid].is_empty()})
	else:
		var component_view: bool = step.get("view","") == "components"
		var display_slots: Array = slots.duplicate() if not definition.has("root_slot") or component_view else definition.slots.keys()
		if component_view and definition.has("root_slot"):
			display_slots.push_front(definition.root_slot)
		for sid in display_slots:
			if not definition.slots.has(sid) or not assembly.slots.has(sid):
				continue
			var spec: Dictionary = definition.slots[sid]
			# Logical children have no manufactured root mesh. Authored views may
			# supply a connection-scale display source; never assume a part here.
			if spec.has("assembly") and not spec.has("pose_source"):
				continue
			# When a step prepares or lists the build, its own root is what the
			# player fetches and hangs: it draws in its shelf material, not as context.
			var shelf_root: bool = sid == definition.get("root_slot","") and (component_view or step.get("view","") == "prepare")
			entries.append({"source":spec.pose_source,"highlight":slots.has(sid),"installed":not assembly.slots[sid].is_empty(),"own_material":shelf_root})
	var context: Array = step.get("context_sources",definition.get("context_sources",[]))
	if not context is Array:
		context = []
	for uid in context:
		entries.append({"source":uid,"highlight":false,"installed":true,"faint":true})
	return [entries,views]

func _step_signature(step: Dictionary) -> String:
	if step.is_empty():
		return "complete" if game.manual_progress.complete() else "blocked"
	var owner := str(step.owner)
	var page_index := int(step.page)
	var definition: Dictionary = step.definition if step.get("definition") is Dictionary else {}
	var parts: PackedStringArray = []
	parts.append(owner)
	parts.append(str(page_index))
	parts.append(str(step.get("title","")))
	parts.append(str(step.get("index",0)))
	parts.append(str(step.get("count",0)))
	parts.append(str(definition.get("goal","")))
	parts.append(str(definition.get("body","")))
	var state: Dictionary = game.manual_progress.evaluation(owner,page_index)
	var objectives: Array = definition.get("objectives",[]) if definition.get("objectives") is Array else []
	parts.append(str(objectives.size()))
	for i in objectives.size():
		var objective = objectives[i]
		parts.append(ManualObjectives.text(game,owner,objective) if objective is Dictionary else "")
		var ticked := false
		if state.get("ticked") is Array and i < state.ticked.size():
			ticked = bool(state.ticked[i])
		var count := ""
		if state.get("counts") is Array and i < state.counts.size():
			count = str(state.counts[i])
		parts.append("1" if ticked else "0")
		parts.append(count)
		parts.append(str(_leading(state)))
	var note = definition.get("note",null)
	if note is Dictionary:
		parts.append(str(note.get("at",-1)))
		parts.append(str(note.get("text","")))
	parts.append(str(diagram_entries(owner,page_index)))
	return "|".join(parts)

## The row marked as the one to do now: the one the workshop's light is on.
func _leading(state: Dictionary) -> int:
	var placement = game.get("manual_placement_guidance")
	var current := int(state.get("current",-1))
	return placement.leading_objective(current) if is_instance_valid(placement) else current

## Redraws the panel only when the tracked step's content or progress changed.
func refresh_step_panel() -> void:
	if diagram == null:
		return
	var step := _tracked_step()
	manual.visible = shown(step)
	# A page may have no figure (the movement step: its keys are on the rows).
	var list: Array = game.manual_progress.list.rows()
	var show_figure := not step.is_empty() and list.is_empty() and bool(step.definition.get("figure",true))
	diagram.visible = show_figure
	if diagram_rule != null:
		diagram_rule.visible = show_figure
	var signature := _step_signature(step)+str(game.staging)+str(list)
	if signature == _panel_signature:
		return
	_panel_signature = signature
	_fill_step_panel(step)

## The chapter's steps on the strip, the tracked one as far on as its rows say.
func _show_progress(step: Dictionary) -> void:
	strip.visible = not step.is_empty()
	if step.is_empty():
		_strip_step = []
		return
	var progress: RefCounted = game.manual_progress
	var chapter: Dictionary = step.get("chapter",{})
	var at: Array = [str(step.owner),int(step.page)]
	var state: Dictionary = progress.evaluation(at[0],at[1])
	var finished: bool = not _strip_step.is_empty() and progress.status(_strip_step[0],_strip_step[1]) == "done"
	if at != _strip_step:
		# While a stage is prepared, no page is the player's yet.
		_strip_step = [] if game.staging else at
		_given = _given_rows("%s#%d"%at,step.definition,state)
	var done: Array = []
	for other in chapter.get("steps",[]):
		# Ahead of the player, a machine that happens to stand right is no work done.
		var counts: bool = done.size() < int(step.get("index",1)) or ManualObjectives.takes_parts(other.definition)
		done.append(counts and progress.status(str(other.owner),int(other.page)) == "done")
	if done.is_empty():
		for i in int(step.get("count",1)):done.append(i+1 < int(step.get("index",1)))
	strip.show_step({"chapter":str(chapter.get("id","")),"index":int(step.get("index",1))-1,"done":done,
		"fill":ManualObjectives.fraction(game,at[0],step.definition,state,_given)},finished)

func _given_rows(key: String, definition: Dictionary, state: Dictionary) -> Array:
	var right: Array = ManualObjectives.already_right(definition,state)
	if game.staging:return right
	# Seen before: what has come undone since is work again, and nothing is given later.
	if given.has(key):right = right.filter(func(row):return row in given[key])
	if definition.get("objectives",[]).any(func(row):return bool(row.get("hide_when_met",false))):given[key] = right
	return right

func _fill_step_panel(step: Dictionary) -> void:
	_free_children(objective_rows)
	goal_count.hide()
	_show_progress(step)
	if step.is_empty():
		step_number.hide()
		step_number.text = ""
		var complete: bool = game.manual_progress.complete()
		page_title.add_theme_font_size_override("font_size",20)
		page_title.text = "Robot structure complete" if complete else "Assembly work remains"
		goal_label.visible = not complete
		goal_label.text = "Open the manual (M) to review unfinished steps." if not complete else ""
		goal_rule.visible = false
		objective_rows.visible = false
		body_scroll.visible = false
		note_row.visible = false
		return
	step_number.show()
	var list: Array = game.manual_progress.list.rows()
	if not list.is_empty():
		_fill_list(str(step.chapter.title),list)
		return
	var definition: Dictionary = step.definition if step.get("definition") is Dictionary else {}
	var objectives: Array = definition.get("objectives",[]) if definition.get("objectives") is Array else []
	var has_objectives := not objectives.is_empty()
	step_number.text = "STEP %d OF %d"%[int(step.get("index",1)),int(step.get("count",1))]
	page_title.text = str(step.get("title",""))
	var goal := str(definition.get("goal","")) if has_objectives or definition.has("cues") else ""
	page_title.add_theme_font_size_override("font_size",20 if goal.is_empty() else 12)
	goal_label.visible = not goal.is_empty()
	goal_label.text = goal
	var owner := str(step.owner)
	var page_index := int(step.page)
	var state: Dictionary = game.manual_progress.evaluation(owner,page_index)
	var current := _leading(state)
	# On a one-action page the goal is the instruction, with any live count beside
	# it. Its row stays when it names a part number or a quantity the goal doesn't.
	var said := goal+" "+page_title.text
	var single: bool = objectives.size()==1 and not goal.is_empty() and objectives[0] is Dictionary and not _adds(ManualObjectives.text(game,owner,objectives[0]),said)
	if single and not state.get("counts",[]).is_empty():
		goal_count.text = str(state.counts[0])
		goal_count.visible = not goal_count.text.is_empty()
	body_scroll.visible = not has_objectives and not definition.has("cues")
	var procedure: Dictionary = game.manual_progress.procedure(owner,page_index)
	if has_objectives and not single:
		# A met `hide_when_met` row hides only while this step is in progress.
		var live: bool = game.manual_progress.status(owner,page_index) == "in_progress" and state.get("ticked") is Array
		var indices := ManualObjectives.display_indices(definition,procedure,state.ticked if live else [])
		var groups := ManualObjectives.grouped_rows(game,owner,objectives,indices,state.get("ticked",[]),current)
		for i in indices:
			if groups.has(i) and groups[i].is_empty():continue
			var objective = objectives[i]
			if not objective is Dictionary:
				continue
			var ticked := false
			if state.get("ticked") is Array and i < state.ticked.size():
				ticked = bool(state.ticked[i])
			var count := ""
			if state.get("counts") is Array and i < state.counts.size():
				count = str(state.counts[i])
			var group: Dictionary = groups.get(i,{})
			if not group.is_empty():
				ticked = group.met==group.total
				count = "%d/%d"%[group.met,group.total]
			var kind := "done" if ticked else ("current" if group.get("current",i==current) else "pending")
			var row = HBoxContainer.new()
			row.add_theme_constant_override("separation",8)
			row.alignment = BoxContainer.ALIGNMENT_CENTER
			row.mouse_filter = Control.MOUSE_FILTER_IGNORE
			row.add_child(_tick_box(kind))
			var text: String = group.text if not group.is_empty() else ManualObjectives.text(game,owner,objective)
			said += " "+text
			var color: Color = hud.muted if ticked else Color("f6f2e7")
			var text_label = hud.label(text,15,color)
			if kind == "current":text_label.add_theme_font_override("font",hud.BOLD)
			text_label.name = "text"
			text_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			text_label.custom_minimum_size.x = 160
			text_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			row.add_child(text_label)
			row.set_meta("objective_text",text)
			row.set_meta("objective_count",count)
			row.set_meta("objective_kind",kind)
			if not count.is_empty():
				var count_label = hud.label(count,12,hud.tone if kind == "current" else hud.muted)
				count_label.name = "count"
				count_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
				row.add_child(count_label)
			objective_rows.add_child(row)
	elif not has_objectives:
		page_body.text = str(definition.get("body",""))
		var height := page_body.get_combined_minimum_size().y
		body_scroll.custom_minimum_size.y = minf(maxf(height,1.0),260.0)
	if procedure.get("repeat",false):
		var link = hud.button(procedure.label)
		link.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		link.custom_minimum_size.x = 160
		link.pressed.connect(func(): hud.browser.open_procedure(procedure.step))
		objective_rows.add_child(link)
	objective_rows.visible = objective_rows.get_child_count()>0
	goal_rule.visible = objective_rows.visible or body_scroll.visible
	var control_note := ManualObjectives.note(definition,current)
	note_row.visible = not control_note.is_empty()
	if note_row.visible:
		note_label.text = control_note
	var packed: Array = diagram_entries(owner,page_index)
	var captions: bool = packed[1].any(func(view):return _adds(str(view.title),said))
	diagram.show_parts(game,packed[0],packed[1],{"captions":captions})

## The parts to fetch before the chapter's next steps (manual_list.gd): a picture and a count of each.
func _fill_list(title: String, list: Array) -> void:
	step_number.text = "PARTS"
	page_title.add_theme_font_size_override("font_size",20)
	page_title.text = title
	for node in [goal_label,body_scroll,note_row]:node.visible = false
	goal_rule.visible = true
	objective_rows.visible = true
	var cards := GridContainer.new()
	cards.name = "PartsList"
	cards.columns = 5
	cards.add_theme_constant_override("h_separation",6)
	cards.add_theme_constant_override("v_separation",8)
	objective_rows.add_child(cards)
	for row in list:
		var all: bool = row.have >= row.need
		var card := VBoxContainer.new()
		card.add_theme_constant_override("separation",2)
		card.set_meta("part",row)
		var picture := TextureRect.new()
		picture.texture = game.storage.picture(row.kind)
		picture.custom_minimum_size = Vector2(66,50)
		picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		picture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		picture.modulate.a = .4 if all else 1.0
		card.add_child(picture)
		if all:
			var tick := _tick_box("done")
			tick.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
			card.add_child(tick)
		else:
			var count: Label = hud.label("%d/%d"%[row.have,row.need],15,hud.tone if row.have > 0 else Color("f6f2e7"))
			count.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			card.add_child(count)
		cards.add_child(card)
