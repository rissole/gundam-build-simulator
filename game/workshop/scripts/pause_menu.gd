extends RefCounted
## Pause and session menu: controls reference, session status and the Resume,
## Reset to stage, Restart, Save, Save & quit and Quit buttons. Built into the
## HUD's root; the HUD forwards pause_panel, show_pause, refresh_session_status
## and show_save_error here.
var hud: CanvasLayer
var pause_panel: Control
var pause_card: PanelContainer
var pause_title: Label
var pause_intro: Label
var resume_button: Button
var restart_button: Button
var stage_button: Button
var save_button: Button
var save_quit_button: Button
var quit_button: Button
var session_label: Label
var entered: bool = false
var confirm_restart: bool = false
var confirm_quit: bool = false
## Result of the last Save press or refused save, shown until the menu closes.
var save_message: String = ""

func _init(owner_hud: CanvasLayer) -> void:
	hud = owner_hud

func _control_group(title: String, rows: Array) -> PanelContainer:
	var panel = PanelContainer.new()
	panel.add_theme_stylebox_override("panel",hud.style(Color("15242c"),Color("a6bac322"),14))
	panel.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var col = VBoxContainer.new()
	col.add_theme_constant_override("separation",8)
	panel.add_child(col)
	col.add_child(hud.label(title,15,hud.tone))
	for row in rows:
		var line = HBoxContainer.new()
		line.add_theme_constant_override("separation",10)
		col.add_child(line)
		var keys = hud.hint_row(row[0],"",12)
		keys.custom_minimum_size.x = 158
		line.add_child(keys)
		var desc = hud.label(row[1],13)
		desc.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		line.add_child(desc)
	return panel

func build(root: Control) -> void:
	pause_panel = Control.new()
	root.add_child(pause_panel)
	pause_panel.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var center = CenterContainer.new()
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	pause_panel.add_child(center)
	pause_card = PanelContainer.new()
	pause_card.custom_minimum_size.x = 1000
	pause_card.add_theme_stylebox_override("panel",hud.style(Color("101b23"),Color("a6bac344"),24))
	center.add_child(pause_card)
	var col = VBoxContainer.new()
	col.add_theme_constant_override("separation",18)
	pause_card.add_child(col)
	var header = HBoxContainer.new()
	col.add_child(header)
	var heading = VBoxContainer.new()
	heading.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	header.add_child(heading)
	pause_title = hud.label("Your workshop",30)
	heading.add_child(pause_title)
	pause_intro = hud.label(hud.game.INTRO,15,hud.muted)
	pause_intro.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	heading.add_child(pause_intro)
	resume_button = hud.button("Start building    →",true)
	resume_button.custom_minimum_size.x = 200
	resume_button.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	resume_button.pressed.connect(func(): hud.game.set_paused(false))
	header.add_child(resume_button)
	var grid = GridContainer.new()
	grid.columns = 2
	grid.add_theme_constant_override("h_separation",14)
	grid.add_theme_constant_override("v_separation",14)
	col.add_child(grid)
	grid.add_child(_control_group("Move & inspect",[
		[["W","A","S","D"],"Walk / pump rope swing"],[["~Mouse"],"Look around"],[["~Hold","Shift"],"Walk faster"],
		[["Space"],"Jump / rope up"],[["Ctrl"],"Crouch / stand · hold: rope down"],[["~Mouse wheel"],"Zoom in / out"]]))
	grid.add_child(_control_group("Parts & pockets",[
		[["E"],"Stock / carry / operate equipment"],[["1","~–","0"],"Select pocket"],
		[["Q"],"Unclip rope / set down component"],[["B"],"Clear selected pocket"]]))
	grid.add_child(_control_group("Build & rotate",[
		[["LMB"],"Attach at the preview"],[["~Drag","LMB"],"Stand controls · Turn / Tilt"],
		[["~Double-click","LMB"],"Reset one stand axis"],		[["Z"],"Undo (aimed build, else the current step's)"]]))
	grid.add_child(_control_group("Manual & menu",[
		[["M","~Manual ·","Tab"],"Hide panel"],[["Esc"],"Pause / resume"]]))
	session_label = hud.label("",13,hud.muted)
	session_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	session_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	col.add_child(session_label)
	var footer = HBoxContainer.new()
	footer.add_theme_constant_override("separation",12)
	col.add_child(footer)
	var spacer = Control.new()
	spacer.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	footer.add_child(spacer)
	stage_button = hud.button("Reset to stage…")
	stage_button.pressed.connect(func(): hud.stage_picker.open_picker(false))
	footer.add_child(stage_button)
	# Left of the spacer: a way into the build, apart from save and quit.
	footer.move_child(stage_button,0)
	restart_button = hud.button("Restart build")
	restart_button.pressed.connect(_restart_clicked)
	footer.add_child(restart_button)
	save_button = hud.button("Save")
	save_button.pressed.connect(_save_clicked)
	footer.add_child(save_button)
	save_quit_button = hud.button("Save & quit")
	save_quit_button.pressed.connect(func(): hud.game.save_and_quit())
	footer.add_child(save_quit_button)
	quit_button = hud.button("Quit")
	quit_button.pressed.connect(_quit_clicked)
	footer.add_child(quit_button)
	refresh_session_status()

## Whether this launch keeps the workshop save (never in tests or tools).
func _saving() -> bool:
	var slot = hud.game.get("save")
	return slot != null and slot.enabled()

## Whether Restart deletes the save for a fresh workshop. A --stage launch
## restarts from its stage and keeps the save.
func _restart_is_new_workshop() -> bool:
	return _saving() and String(hud.game.get("start_stage")).is_empty()

## Player launches save from this menu or on closing the window; --stage launches
## restart from their stage.
func refresh_session_status() -> void:
	if session_label == null:
		return
	var game = hud.game
	var saving: bool = _saving()
	var fresh: bool = _restart_is_new_workshop()
	if confirm_restart:
		restart_button.text = "Confirm new workshop" if fresh else "Confirm restart"
	else:
		restart_button.text = "New workshop" if fresh else "Restart build"
	save_button.visible = saving
	# A browser tab cannot quit; leaving is closing the tab.
	var web: bool = OS.has_feature("web")
	save_quit_button.visible = saving and not web
	quit_button.visible = not web
	quit_button.text = ("Confirm quit" if confirm_quit else "Quit without saving") if saving else "Quit"
	resume_button.text = "Resume    →" if entered else "Start building    →"
	if confirm_restart or confirm_quit:
		return
	var status: String = "Robot workshop · this launch is not saved.\nRestart begins again from this launch's starting point."
	if saving and not fresh:
		status = "Robot workshop · stage launch: "+("unsaved changes since the stage started or your last save." if game.save.unsaved() else "no build changes since the stage started or your last save.")+" Save overwrites your saved workshop; closing the window saves only if you changed the build. Restart begins again from this stage."
	elif saving:
		status = "Robot workshop · "+("unsaved changes since your last save." if game.save.unsaved() else "no build changes since your last save.")+(" Closing the tab does not save." if OS.has_feature("web") else " Closing the window saves.")
	var notice: String = game.Save.notice if saving else ""
	var lines: Array = [status]
	for line in [save_message,notice,game.stage_notice]:
		if not line.is_empty():
			lines.append(line)
	session_label.text = "\n".join(lines)

func _save_clicked() -> void:
	var error: String = hud.game.save.save_now()
	confirm_quit = false
	save_message = "Saved, with your position." if error.is_empty() else "Not saved: "+error
	refresh_session_status()

## A refused Save & quit or window close keeps the game paused here with the reason.
func show_save_error(error: String) -> void:
	save_message = "Not saved: "+error+" Quit without saving leaves anyway."
	refresh_session_status()

func _quit_clicked() -> void:
	if not _saving() or confirm_quit or not hud.game.save.unsaved():
		hud.game.get_tree().quit()
		return
	confirm_quit = true
	confirm_restart = false
	refresh_session_status()
	session_label.text = "Quit without saving? Build changes since your last save are lost.\nResume to keep playing."

func _restart_clicked() -> void:
	var fresh: bool = _restart_is_new_workshop()
	if confirm_restart:
		confirm_restart = false
		if fresh:
			hud.game.new_workshop()
		else:
			hud.game.reset_demo()
		refresh_session_status()
	else:
		confirm_restart = true
		confirm_quit = false
		refresh_session_status()
		session_label.text = "Start a new workshop? This deletes your saved build.\nResume to keep it." if fresh else "Restart this build from the beginning?\nResume to keep your progress."

## Menu half of HUD.show_pause: clears pending confirmations and focuses Resume.
## The HUD shows the panel and hides the in-play widgets.
func on_pause_changed(value: bool) -> void:
	confirm_restart = false
	confirm_quit = false
	if not value:
		save_message = ""
	refresh_session_status()
	pause_title.text = "Paused" if entered else "Your workshop"
	if value:
		resume_button.grab_focus()
	else:
		entered = true
		resume_button.release_focus()
