extends "res://tests/kit/harness.gd"
## Every 2D screen with the longest words the game has, at three window sizes:
## no text is cut off, leaves its panel or the screen, or lies on other text; only
## the theme's four sizes and three role faces occur (the sign face on the step
## panel's header alone); every character has a glyph in its face, so the web
## build needs no system font; no arrow or sign is typed where an icon is drawn;
## and words on a panel keep 4.5:1 contrast. The audit is first shown to fail.
const Style = preload("res://scripts/screen_style.gd")
const LoadingScreen = preload("res://scripts/loading_screen.gd")
const Stages = preload("res://scripts/build_stages.gd")
const SIZES = [13,15,18,26]
const FACES = ["res://assets/fonts/screen.tres","res://assets/fonts/strong.tres","res://assets/fonts/sign.tres"]
const TYPED = "⚠✓✔✗▸▾◂▴↻↺→←↑↓"
const WINDOWS = [Vector2i(1280,720),Vector2i(1440,900),Vector2i(1920,1080)]
const CANVAS = Rect2(0,0,1440,900)

var game: Node
var hud: CanvasLayer
var faults: Dictionary = {}
var audited := 0
var longest: Dictionary = {}

func _initialize() -> void:call_deferred("run")

func run() -> void:
	var began := Time.get_ticks_msec()
	game = await boot_workshop("foot")
	hud = game.hud
	# The HUD's own frame would clear the toast and rope status set below.
	hud.set_process(false)
	await frames(2,false)
	for centred in [[hud.crosshair,Vector2(720,450)],[hud.action_bar,Vector2(720,846)]]:
		var middle: Vector2 = centred[0].get_global_rect().get_center()
		expect(middle.distance_to(centred[1]) < 2.0,"centred at %s, got %s"%[centred[1],middle])
	await _can_fail()
	var pages := _pages()
	var strings := _strings()
	await _step_panel(pages)
	await _browser(pages)
	await _picker()
	for window in WINDOWS:
		root.size = window
		await frames(3,false)
		var scale: float = root.get_final_transform().get_scale().x
		expect(root.get_visible_rect().size == CANVAS.size and is_equal_approx(scale,window.y/900.0),"a %s window keeps the 1440x900 canvas, drawn at x%.2f"%[window,scale])
		await _longest_screens(strings,"%dx%d"%[window.x,window.y])
	root.size = WINDOWS[1]
	for key in longest:print("LONGEST ",key,": ",longest[key].text)
	for key in faults:print("FAULT ",key,"  [",faults[key],"]")
	expect(faults.is_empty(),"%d screen states: nothing cut off, overlapping, off its panel, in a fifth size, typed as a symbol or faint (%d faults)"%[audited,faults.size()])
	print("SECONDS ",(Time.get_ticks_msec()-began)/1000.0)
	var passed: bool = checks.all(func(check):return check.passed)
	print("SCREEN_TEXT_FIT ","PASS " if passed else "FAIL ",checks.size()," checks")
	game.free()
	quit(0 if passed else 1)

# ---- the audit ----

func _words(node: Node) -> String:
	if node is RichTextLabel:return node.get_parsed_text()
	return node.text

func _face(node: Control) -> Font:
	return node.get_theme_font("normal_font" if node is RichTextLabel else "font")

func _px(node: Control) -> int:
	return node.get_theme_font_size("normal_font_size" if node is RichTextLabel else "font_size")

func _collect(node: Node, into: Array) -> void:
	if (node is CanvasItem or node is CanvasLayer) and not node.visible:return
	if (node is Label or node is Button or node is RichTextLabel) and not _words(node).is_empty():into.append(node)
	for child in node.get_children():_collect(child,into)

## The part of a control on view: cut by the lists it scrolls in.
func _seen(node: Control) -> Rect2:
	var area := node.get_global_rect()
	var parent := node.get_parent()
	while parent is Control:
		if parent is ScrollContainer:area = area.intersection(parent.get_global_rect())
		parent = parent.get_parent()
	return area

func _width(node: Control, text: String) -> float:
	return _face(node).get_string_size(text,HORIZONTAL_ALIGNMENT_LEFT,-1,_px(node)).x

func _cut(node: Control) -> String:
	if node is Button:
		var needs: Vector2 = node.get_combined_minimum_size()
		return "button needs %s, has %s"%[needs,node.size] if needs.x > node.size.x+1 or needs.y > node.size.y+1 else ""
	if node is RichTextLabel:
		if node.get_content_width() > node.size.x+1 or node.get_content_height() > node.size.y+1:
			return "needs %dx%d, has %s"%[node.get_content_width(),node.get_content_height(),node.size]
		return ""
	var wraps: bool = node.autowrap_mode != TextServer.AUTOWRAP_OFF
	for line in node.text.split("\n"):
		for run_of in (line.split(" ") if wraps else PackedStringArray([line])):
			if _width(node,run_of) > node.size.x+1:return "\"%s\" is %d wide in %d"%[run_of,_width(node,run_of),node.size.x]
	var tall: float = node.get_line_count()*node.get_line_height()
	return "%d lines need %d, has %d"%[node.get_line_count(),tall,node.size.y] if tall > node.size.y+2 else ""

## Outside its panel or the screen; a scrolled list may run on below.
func _outside(node: Control) -> String:
	var area := node.get_global_rect()
	var scrolls := false
	var parent := node.get_parent()
	while parent is Control:
		var box: Rect2 = parent.get_global_rect().grow(1.0)
		if parent is ScrollContainer:
			scrolls = true
			if area.position.x < box.position.x or area.end.x > box.end.x:return "wider than its list: %s in %s"%[area,box]
		elif (parent is PanelContainer or parent is Button or parent.clip_contents) and not (scrolls and parent.get_parent() is ScrollContainer):
			if not box.encloses(area) and not scrolls:return "leaves its %s: %s in %s"%[parent.get_class(),area,box]
		parent = parent.get_parent()
	if not scrolls and not CANVAS.grow(1.0).encloses(area):return "off the screen: %s"%area
	return ""

func _luminance(colour: Color) -> float:
	var linear := colour.srgb_to_linear()
	return .2126*linear.r+.7152*linear.g+.0722*linear.b

## The fill behind a control's words, or null when it lies on the world.
func _ground(node: Control) -> Variant:
	var at: Node = node
	while at is Control:
		var box: StyleBox = null
		if at is Button:box = at.get_theme_stylebox("disabled" if at.disabled else "normal")
		elif at is PanelContainer:box = at.get_theme_stylebox("panel")
		if box is StyleBoxFlat and box.draw_center and box.bg_color.a > .5:return box.bg_color
		at = at.get_parent()
	return null

func _faint(node: Control) -> String:
	var ground: Variant = _ground(node)
	if ground == null:return ""
	var name := "font_color"
	if node is RichTextLabel:name = "default_color"
	elif node is Button and node.disabled:name = "font_disabled_color"
	var ink: Color = node.get_theme_color(name)
	var light := _luminance(ink)
	var dark := _luminance(ground)
	var ratio := (maxf(light,dark)+.05)/(minf(light,dark)+.05)
	return "contrast %.2f"%ratio if ratio < 4.5 else ""

## Every fault of the words shown under `top`.
func _faults_of(top: Node) -> Array:
	var found: Array = []
	var nodes: Array = []
	_collect(top,nodes)
	var areas: Array = []
	for node in nodes:
		var words := _words(node)
		var said := func(fault: String):found.append("%s: \"%s\""%[fault,words.left(70).replace("\n"," | ")])
		var cut := _cut(node)
		if not cut.is_empty():said.call(cut)
		var out := _outside(node)
		if not out.is_empty():said.call(out)
		if not _px(node) in SIZES:said.call("size %d"%_px(node))
		var face := _face(node)
		if not face.resource_path in FACES:said.call("face "+face.resource_path)
		if face.resource_path == FACES[2] and node != hud.chapter_line:said.call("the sign face outside the step header")
		for letter in words:
			if TYPED.contains(letter):said.call("typed "+letter)
			elif letter != "\n" and not face.has_char(letter.unicode_at(0)):said.call("no glyph for U+%04X"%letter.unicode_at(0))
		var faint := _faint(node)
		if not faint.is_empty():said.call(faint)
		var area := _seen(node)
		if area.has_area():areas.append([area.grow(-1.0),words])
	for i in areas.size():
		for j in range(i+1,areas.size()):
			if areas[i][0].intersects(areas[j][0]):found.append("overlap: \"%s\" on \"%s\""%[str(areas[i][1]).left(40),str(areas[j][1]).left(40)])
	return found

func _audit(top: Node, where: String) -> void:
	audited += 1
	for fault in _faults_of(top):
		if not faults.has(fault):faults[fault] = where

func _note(key: String, size: float, text: String) -> void:
	if not longest.has(key) or size > longest[key].size:longest[key] = {"size":size,"text":text}

func _can_fail() -> void:
	var box := Control.new();hud.root.add_child(box)
	var narrow: Label = hud.label("Outer forefoot rail")
	narrow.clip_text = true;box.add_child(narrow);narrow.size = Vector2(40,20)
	var typed: Label = hud.label("Start here →");typed.add_theme_font_size_override("font_size",11)
	box.add_child(typed);typed.position = Vector2(10,4)
	var wide: Label = hud.label("Off the screen");box.add_child(wide);wide.position = Vector2(1400,400)
	await frames(2,false)
	var found := _faults_of(box)
	for kind in ["is ","typed →","size 11","off the screen","overlap"]:
		expect(found.any(func(fault):return fault.contains(kind)),"the audit catches a fault: "+kind.strip_edges())
	box.free()

# ---- the words ----

## Every page of every book, whichever is held.
func _pages() -> Array:
	var progress: RefCounted = game.manual_progress
	var pages: Array = []
	for chapter in progress._data.chapters + [progress._data.get("reference",{})]:
		for entry in chapter.get("steps",[]):
			var step: Dictionary = progress._make_step(entry)
			if step.is_empty():continue
			step.chapter = {"id":str(chapter.get("id","reference")),"title":str(chapter.get("title",progress.reference_title()))}
			step.index = 99;step.count = 99
			pages.append(step)
	return pages

## The longest refusals and notices: every sentence a script or asset writes,
## its blanks filled with the longest part name.
func _strings() -> Dictionary:
	var names: Array = game.model.definitions.parts.keys().map(func(kind):return game.components.title(kind))
	for id in game.model.assemblies:names.append(game.build_label(id))
	names.sort_custom(func(a,b):return Style.width(a,&"Heading") > Style.width(b,&"Heading"))
	var sentences: Array = []
	var literal := RegEx.create_from_string("\"([A-Z][^\"\\\\\\n]{20,}[.?])\"")
	for file in DirAccess.get_files_at("res://scripts"):
		if not file.ends_with(".gd"):continue
		for found in literal.search_all(FileAccess.get_file_as_string("res://scripts/"+file)):
			sentences.append(found.get_string(1))
	var authored := RegEx.create_from_string("\"(?:state_refusal|error|message)\": *\"([^\"]{20,})\"")
	for file in DirAccess.get_files_at("res://assets"):
		if not file.ends_with(".json"):continue
		for found in authored.search_all(FileAccess.get_file_as_string("res://assets/"+file)):
			sentences.append(found.get_string(1))
	sentences = sentences.map(func(text: String):return text.replace("%s",names[0]).replace("%d","999").replace("{}",names[0]))
	sentences.sort_custom(func(a,b):return a.length() > b.length())
	return {"name":names[0],"sentences":sentences.slice(0,3)}

# ---- the screens ----

func _step_panel(pages: Array) -> void:
	var panel: RefCounted = hud.step_panel
	for step in pages:
		panel._fill_step_panel(step)
		hud.manual.visible = true
		hud.diagram.visible = bool(step.definition.get("figure",true));panel.diagram_rule.visible = hud.diagram.visible
		# Its warning, whichever objective it waits for.
		var note: Variant = step.definition.get("note")
		panel.note_row.visible = note is Dictionary
		if note is Dictionary:panel.note_label.text = str(note.get("text",""))
		await process_frame
		hud.manual.reset_size()
		await process_frame
		var where := "step panel %s %d %s"%[step.owner,step.page,step.title]
		_audit(hud.manual,where)
		var area: Rect2 = hud.manual.get_global_rect()
		_note("step panel height",area.size.y,"%d of 900 px, %s"%[area.size.y,where])
		if area.end.y > 900 or area.intersects(hud.action_bar.get_global_rect()):
			faults["step panel reaches %d, over the pocket bar or screen edge"%area.end.y] = where

func _browser(pages: Array) -> void:
	var browser: Control = hud.browser
	browser.open_browser()
	for chapter in game.manual_progress.contents():browser._expanded[str(chapter.id)] = true
	browser._expanded["reference"] = true
	browser._rebuild();browser._show_detail()
	await frames(2,false)
	_audit(browser,"manual list")
	var shown: Array = pages.duplicate()
	for chapter in game.manual_progress._data.chapters:
		var index := 0
		for page in chapter.get("story",[]):
			shown.append({"story":true,"chapter":chapter.id,"page":index,"title":page.get("title",""),"definition":page});index += 1
	for step in shown:
		browser._remember(step)
		browser._show_detail()
		var note: Variant = step.definition.get("note")
		if note is Dictionary and not step.has("story"):
			browser.note_row.visible = true;browser.note_label.text = str(note.get("text",""))
		await process_frame
		var where := "manual %s %s %s"%[step.get("owner",step.get("chapter","")),step.page,step.title]
		# The list was audited once; its column holds still.
		_audit(browser.detail_title.get_parent(),where)
		var card: Rect2 = browser.card.get_global_rect()
		if not CANVAS.encloses(card):faults["manual card %s leaves the screen"%card] = where
		_note("manual objectives",step.definition.get("objectives",[]).size(),"%d, %s"%[step.definition.get("objectives",[]).size(),where])
		_note("manual title",Style.width(str(step.title),&"Title"),"%d of %d px, %s"%[Style.width(str(step.title),&"Title"),browser.detail_title.size.x,where])
	browser.close_browser()

func _picker() -> void:
	var picker: Control = hud.stage_picker
	for launch in [true,false]:
		picker.open_picker(launch)
		for index in picker.rows.size():
			picker.select(index)
			await frames(2,false)
			_audit(picker,"stage picker "+picker.rows[index].title)
		if not launch:
			picker.confirming = true;picker._show_preview()
			await frames(2,false)
			_audit(picker,"stage picker asking to discard")
		picker.close_picker()
	game.set_paused(false)
	for stage in Stages.DATA.stages:
		_note("stage title",Style.width(stage.title,&"Body"),"%d of %d px list, \"%s\""%[Style.width(stage.title,&"Body"),picker.LIST_WIDTH,stage.title])
		_note("stage words",stage.you_do.length(),"%d letters, %s"%[stage.you_do.length(),stage.title])

## The screens that hold one longest case each.
func _longest_screens(strings: Dictionary, window: String) -> void:
	var name: String = strings.name
	var refusal: String = strings.sentences[0]
	# The prompt: a name with its action, then with a refusal, at the screen's
	# middle, beside the step panel and low down.
	for anchor in [Vector2(720,450),Vector2(1400,200),Vector2(720,880)]:
		for case in [["%s\n99 available"%name,"Hold E","Carry",true],["%s\nUnfinished"%name,"W A S D","Carry",true],["%s\n%s"%[name,refusal],"","",false],[refusal,"","",false]]:
			hud.present_target(case[0],case[1],case[2],anchor,case[3])
			await frames(3,false)
			_audit(hud.target_panel,window+" prompt")
			var area: Rect2 = hud.target_panel.get_global_rect()
			if not CANVAS.encloses(area):faults["prompt %s leaves the screen"%area] = window
			if area.intersects(hud.manual.get_global_rect()):faults["prompt %s lies on the step panel %s"%[area,hud.manual.get_global_rect()]] = window
			_note("prompt",area.size.y,"%s px, \"%s\""%[area.size,str(case[0]).replace("\n"," | ")])
	hud.target_panel.hide()
	await _bottom(strings,window)
	await _pause(strings,window)
	await _drives(strings,window)
	var loading := LoadingScreen.new(game,"screen-text-test",["a","b"],{})
	await frames(2,false)
	_audit(loading.layer,window+" loading")
	loading.layer.free()

## Ten full pockets, the carried strip, the rope status and a toast at once.
func _bottom(strings: Dictionary, window: String) -> void:
	var parts: Dictionary = game.model.definitions.parts
	var kinds: Array = parts.keys()
	kinds.sort_custom(func(a,b):return Style.width(str(parts[a].family),&"Small") > Style.width(str(parts[b].family),&"Small"))
	var chosen: Array = kinds.slice(0,5)
	kinds.sort_custom(func(a,b):return Style.width(str(parts[a].get("variant_label","")),&"Small") > Style.width(str(parts[b].get("variant_label","")),&"Small"))
	chosen.append_array(kinds.slice(0,5))
	var pockets: Array = game.model.pockets.duplicate()
	for i in 10:game.model.pockets[i] = chosen[i]
	var bar: RefCounted = hud.pocket_bar
	bar.refresh()
	for slot in bar.action_slots:slot.count.text = "×999"
	bar.mark(chosen[3])
	bar.carry_label.text = "Carrying "+strings.name
	bar.carry_panel.show()
	Style.write(bar.rope_label,"Rope · hanging · 99.9 m · ducking under davit\nSpace ↑ / C ↓ (hold: faster) · WASD swing / hold into surface to brace")
	bar.rope_panel.show()
	for connector in [false,true]:
		bar.set_down_hint.visible = not connector;bar.connector_hints.visible = connector
		hud.toast(strings.sentences[1],connector)
		hud.toast_panel.show()
		await frames(3,false)
		_audit(bar.action_bar,window+" pockets")
		_audit(hud.bottom_stack,window+" toast, rope and carried item")
		var stack: Array = hud.bottom_stack.get_children().map(func(child):return child.get_global_rect())
		for area in stack:
			if not CANVAS.encloses(area):faults["bottom strip %s leaves the screen"%area] = window
			if area.intersects(hud.manual.get_global_rect()):faults["bottom strip %s lies on the step panel"%area] = window
			if area.intersects(hud.action_bar.get_global_rect()):faults["bottom strip %s lies on the pocket bar"%area] = window
	_note("toast",hud.toast_panel.size.y,"%s px, \"%s\""%[hud.toast_panel.size,hud.toast_label.text])
	_note("pocket number",Style.width(str(parts[chosen[0]].family),&"Small"),"%d px, its card %d, bar %d, %s"%[Style.width(str(parts[chosen[0]].family),&"Small"),bar.action_slots[0].card.size.x,hud.action_bar.size.x,parts[chosen[0]].family])
	_note("carried name",bar.carry_panel.size.y,"%s px strip, \"%s\""%[bar.carry_panel.size,bar.carry_label.text])
	bar.carry_panel.hide();bar.rope_panel.hide();hud.toast_panel.hide();hud.toast_time = 0.0
	for i in 10:game.model.pockets[i] = pockets[i]
	bar.mark("");bar.refresh()

## The menu with every button at its longest, then each question it asks.
func _pause(strings: Dictionary, window: String) -> void:
	var menu: RefCounted = hud.pause_menu
	game.set_paused(true)
	for button in [menu.save_button,menu.save_quit_button,menu.quit_button]:button.visible = true
	menu.restart_button.text = "Confirm new workshop";menu.quit_button.text = "Quit without saving"
	menu.resume_button.text = "Start building"
	menu.session_label.text = "Unsaved changes · Save overwrites your workshop.\nNot saved: %s\n%s"%[strings.sentences[0],strings.sentences[2]]
	for warning in [false,true]:
		menu._tint_session(warning)
		await frames(3,false)
		_audit(menu.pause_panel,window+" pause menu")
		var card: Rect2 = menu.pause_card.get_global_rect()
		if not CANVAS.encloses(card):faults["pause card %s leaves the screen"%card] = window
		_note("pause card",card.size.y,"%s px"%card.size)
	game.set_paused(false)

## The two drive modes' strips, each holding a refusal.
func _drives(strings: Dictionary, window: String) -> void:
	var platform: Node = game.equipment.get_equipment("mobile_platform")
	platform.blocked_reason = strings.sentences[2]
	var drive: CanvasLayer = platform.drive_controls
	drive._refresh();drive.panel.show()
	var ride: CanvasLayer = game.equipment.get_equipment("service_crane").ride.controls_ui
	ride.reason.text = strings.sentences[2]
	for panel in [[drive,"platform drive"],[ride,"crane ride"]]:
		panel[0].panel.show()
		await frames(4,false)
		_audit(panel[0],window+" "+panel[1])
		var area: Rect2 = panel[0].panel.get_global_rect()
		if not CANVAS.encloses(area):faults["%s strip %s leaves the screen"%[panel[1],area]] = window
		_note(panel[1],area.size.y,"%s px"%area.size)
		panel[0].panel.hide()
	platform.blocked_reason = ""
